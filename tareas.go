package main

import (
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"regexp"
	"runtime"
	"strconv"
	"strings"
	"syscall"
	"time"
	"unicode/utf8"
	"unsafe"
)

const (
	nombreArchivo = "tareas.json"

	EstadoTodo       = "todo"
	EstadoInProgress = "in-progress"
	EstadoDone       = "done"
)

type Tarea struct {
	ID          int    `json:"id"`
	Description string `json:"description"`
	Status      string `json:"status"`
	CreatedAt   string `json:"createdAt"`
	UpdatedAt   string `json:"updatedAt"`
}

// ---------------- Colores ANSI ----------------

func rojo(s string) string     { return "\033[31m" + s + "\033[0m" }
func verde(s string) string    { return "\033[32m" + s + "\033[0m" }
func amarillo(s string) string { return "\033[33m" + s + "\033[0m" }
func cian(s string) string     { return "\033[36m" + s + "\033[0m" }
func gris(s string) string     { return "\033[90m" + s + "\033[0m" }
func negrita(s string) string  { return "\033[1m" + s + "\033[0m" }
func titulo(s string) string   { return "\033[1;36m" + s + "\033[0m" }
func borde(s string) string    { return "\033[90m" + s + "\033[0m" }

// ---------------- ANSI en Windows ----------------

func habilitarANSI() {
	if runtime.GOOS != "windows" {
		return
	}
	kernel32 := syscall.NewLazyDLL("kernel32.dll")
	setConsoleMode := kernel32.NewProc("SetConsoleMode")
	getConsoleMode := kernel32.NewProc("GetConsoleMode")

	handle := syscall.Handle(os.Stdout.Fd())
	var mode uint32
	r, _, _ := getConsoleMode.Call(uintptr(handle), uintptr(unsafe.Pointer(&mode)))
	if r == 0 {
		return
	}
	const enableVirtualTerminalProcessing = 0x0004
	mode |= enableVirtualTerminalProcessing
	_, _, _ = setConsoleMode.Call(uintptr(handle), uintptr(mode))
}

// limpiarPantalla usa secuencias ANSI (instantáneo en cualquier sistema).
func limpiarPantalla() {
	fmt.Print("\033[H\033[2J")
}

// ---------------- Mensajes de estado ----------------

func exito(msg string)     { fmt.Printf("%s %s\n", verde("✓"), msg) }
func advertencia(msg string) { fmt.Printf("%s %s\n", amarillo("⚠"), msg) }
func errorMsg(msg string)  { fmt.Fprintf(os.Stderr, "%s %s\n", rojo("✗"), msg) }

// ---------------- Estado visual ----------------

func iconoEstado(estado string) string {
	switch estado {
	case EstadoTodo:
		return amarillo("[ ]")
	case EstadoInProgress:
		return cian("[~]")
	case EstadoDone:
		return verde("[X]")
	default:
		return gris("[?]")
	}
}

func colorEstado(estado string) string {
	switch estado {
	case EstadoTodo:
		return amarillo(estado)
	case EstadoInProgress:
		return cian(estado)
	case EstadoDone:
		return verde(estado)
	default:
		return gris(estado)
	}
}

// ---------------- Anchos (sin contar colores ANSI) ----------------

var ansiRe = regexp.MustCompile(`\x1b\[[0-9;]*m`)

func visibleLen(s string) int {
	return utf8.RuneCountInString(ansiRe.ReplaceAllString(s, ""))
}

func padDer(s string, ancho int) string {
	l := visibleLen(s)
	if l >= ancho {
		return s
	}
	return s + strings.Repeat(" ", ancho-l)
}

func padIzq(s string, ancho int) string {
	l := visibleLen(s)
	if l >= ancho {
		return s
	}
	return strings.Repeat(" ", ancho-l) + s
}

// ---------------- Fechas ----------------

func ahoraISO() string { return time.Now().Format("2006-01-02T15:04:05") }

func formatearFecha(iso string) string {
	if iso == "" {
		return ""
	}
	s := strings.Replace(iso, "T", " ", 1)
	runes := []rune(s)
	if len(runes) > 16 {
		runes = runes[:16]
	}
	return string(runes)
}

// ---------------- Envolver texto (multilínea) ----------------

func envolverTexto(texto string, ancho int) []string {
	if ancho <= 1 {
		return []string{texto}
	}
	var lineas []string
	parrafos := strings.Split(texto, "\n")
	if len(parrafos) == 0 {
		parrafos = []string{""}
	}
	for _, p := range parrafos {
		if p == "" {
			lineas = append(lineas, "")
			continue
		}
		palabras := strings.Split(p, " ")
		actual := ""
		for _, palabra := range palabras {
			if utf8.RuneCountInString(palabra) > ancho {
				if actual != "" {
					lineas = append(lineas, actual)
					actual = ""
				}
				r := []rune(palabra)
				for i := 0; i < len(r); i += ancho {
					fin := i + ancho
					if fin > len(r) {
						fin = len(r)
					}
					lineas = append(lineas, string(r[i:fin]))
				}
			} else if actual == "" {
				actual = palabra
			} else if utf8.RuneCountInString(actual)+1+utf8.RuneCountInString(palabra) <= ancho {
				actual += " " + palabra
			} else {
				lineas = append(lineas, actual)
				actual = palabra
			}
		}
		if actual != "" {
			lineas = append(lineas, actual)
		}
	}
	if len(lineas) == 0 {
		lineas = []string{""}
	}
	return lineas
}

// ---------------- Tabla bonita ----------------

func imprimirTabla(tareas []Tarea, tituloTexto, mensajeVacio string) {
	fmt.Println()
	fmt.Printf("  %s  %s\n\n", titulo(tituloTexto), gris(fmt.Sprintf("(%d tarea(s))", len(tareas))))

	if len(tareas) == 0 {
		fmt.Printf("  %s %s\n\n", gris("•"), gris(mensajeVacio))
		return
	}

	// Anchos de contenido (sin bordes ni espacios)
	anchoID := 2
	anchoEstado := utf8.RuneCountInString("ESTADO")
	anchoDesc := utf8.RuneCountInString("DESCRIPCIÓN")
	anchoFecha := utf8.RuneCountInString("ACTUALIZADO")

	for _, t := range tareas {
		if l := len(strconv.Itoa(t.ID)); l > anchoID {
			anchoID = l
		}
		estadoTxt := iconoEstado(t.Status) + " " + t.Status
		if l := visibleLen(estadoTxt); l > anchoEstado {
			anchoEstado = l
		}
		if l := utf8.RuneCountInString(t.Description); l > anchoDesc {
			anchoDesc = l
		}
	}
	if anchoDesc > 50 {
		anchoDesc = 50
	}
	if anchoDesc < 20 {
		anchoDesc = 20
	}
	if anchoFecha < 16 {
		anchoFecha = 16
	}

	// Bordes
	bTop := "┌" + strings.Repeat("─", anchoID+2) + "┬" +
		strings.Repeat("─", anchoEstado+2) + "┬" +
		strings.Repeat("─", anchoDesc+2) + "┬" +
		strings.Repeat("─", anchoFecha+2) + "┐"
	bMid := "├" + strings.Repeat("─", anchoID+2) + "┼" +
		strings.Repeat("─", anchoEstado+2) + "┼" +
		strings.Repeat("─", anchoDesc+2) + "┼" +
		strings.Repeat("─", anchoFecha+2) + "┤"
	bBot := "└" + strings.Repeat("─", anchoID+2) + "┴" +
		strings.Repeat("─", anchoEstado+2) + "┴" +
		strings.Repeat("─", anchoDesc+2) + "┴" +
		strings.Repeat("─", anchoFecha+2) + "┘"

	// Cabecera
	fmt.Println(borde(bTop))
	fmt.Printf("│ %s │ %s │ %s │ %s │\n",
		padIzq(negrita("ID"), anchoID),
		padDer(negrita("ESTADO"), anchoEstado),
		padDer(negrita("DESCRIPCIÓN"), anchoDesc),
		padDer(negrita("ACTUALIZADO"), anchoFecha),
	)
	fmt.Println(borde(bMid))

	// Filas
	for _, t := range tareas {
		fecha := formatearFecha(t.UpdatedAt)
		if fecha == "" {
			fecha = formatearFecha(t.CreatedAt)
		}
		lineas := envolverTexto(t.Description, anchoDesc)

		for i, linea := range lineas {
			idCell, estadoCell, fechaCell := "", "", ""
			if i == 0 {
				idCell = padIzq(cian(strconv.Itoa(t.ID)), anchoID)
				estadoCell = padDer(iconoEstado(t.Status)+" "+colorEstado(t.Status), anchoEstado)
				fechaCell = padDer(gris(fecha), anchoFecha)
			} else {
				idCell = padDer("", anchoID)
				estadoCell = padDer("", anchoEstado)
				fechaCell = padDer("", anchoFecha)
			}
			fmt.Printf("│ %s │ %s │ %s │ %s │\n",
				idCell, estadoCell, padDer(linea, anchoDesc), fechaCell)
		}
	}

	fmt.Println(borde(bBot))

	// Resumen por estado
	var nTodo, nProg, nDone int
	for _, t := range tareas {
		switch t.Status {
		case EstadoTodo:
			nTodo++
		case EstadoInProgress:
			nProg++
		case EstadoDone:
			nDone++
		}
	}
	fmt.Printf("\n  %s   %s   %s   %s\n\n",
		gris(fmt.Sprintf("Total: %d", len(tareas))),
		amarillo(fmt.Sprintf("[ ] %d", nTodo)),
		cian(fmt.Sprintf("[~] %d", nProg)),
		verde(fmt.Sprintf("[X] %d", nDone)),
	)
}

// ---------------- Persistencia ----------------

func leerTareas() ([]Tarea, error) {
	if _, err := os.Stat(nombreArchivo); errors.Is(err, os.ErrNotExist) {
		if err := escribirTareas([]Tarea{}); err != nil {
			return nil, fmt.Errorf("no se pudo crear %s: %w", nombreArchivo, err)
		}
		return []Tarea{}, nil
	}

	data, err := os.ReadFile(nombreArchivo)
	if err != nil {
		return nil, fmt.Errorf("no se pudo leer %s: %w", nombreArchivo, err)
	}
	if len(strings.TrimSpace(string(data))) == 0 {
		return []Tarea{}, nil
	}

	var tareas []Tarea
	if err := json.Unmarshal(data, &tareas); err != nil {
		advertencia(fmt.Sprintf("El archivo %s está corrupto, se reinicia.", nombreArchivo))
		_ = escribirTareas([]Tarea{})
		return []Tarea{}, nil
	}
	return tareas, nil
}

func escribirTareas(tareas []Tarea) error {
	data, err := json.MarshalIndent(tareas, "", "    ")
	if err != nil {
		return err
	}
	return os.WriteFile(nombreArchivo, data, 0644)
}

func buscarTareaPorID(tareas []Tarea, id int) *Tarea {
	for i := range tareas {
		if tareas[i].ID == id {
			return &tareas[i]
		}
	}
	return nil
}

// ---------------- Acciones ----------------

func agregarTarea(descripcion string) error {
	descripcion = strings.TrimSpace(descripcion)
	if descripcion == "" {
		return errors.New("la descripción no puede estar vacía")
	}
	tareas, err := leerTareas()
	if err != nil {
		return err
	}
	maxID := 0
	for _, t := range tareas {
		if t.ID > maxID {
			maxID = t.ID
		}
	}
	nuevoID := maxID + 1
	ahora := ahoraISO()
	tareas = append(tareas, Tarea{
		ID:          nuevoID,
		Description: descripcion,
		Status:      EstadoTodo,
		CreatedAt:   ahora,
		UpdatedAt:   ahora,
	})
	if err := escribirTareas(tareas); err != nil {
		return err
	}
	exito(fmt.Sprintf("Tarea creada correctamente (ID: %s)", cian(strconv.Itoa(nuevoID))))
	return nil
}

func actualizarTarea(id int, descripcion string) error {
	descripcion = strings.TrimSpace(descripcion)
	if descripcion == "" {
		return errors.New("la descripción no puede estar vacía")
	}
	tareas, err := leerTareas()
	if err != nil {
		return err
	}
	tarea := buscarTareaPorID(tareas, id)
	if tarea == nil {
		return fmt.Errorf("no existe ninguna tarea con el ID %d", id)
	}
	tarea.Description = descripcion
	tarea.UpdatedAt = ahoraISO()
	if err := escribirTareas(tareas); err != nil {
		return err
	}
	exito(fmt.Sprintf("Tarea %s actualizada correctamente", cian(strconv.Itoa(id))))
	return nil
}

func eliminarTarea(id int) error {
	tareas, err := leerTareas()
	if err != nil {
		return err
	}
	if buscarTareaPorID(tareas, id) == nil {
		return fmt.Errorf("no existe ninguna tarea con el ID %d", id)
	}
	restantes := make([]Tarea, 0, len(tareas)-1)
	for _, t := range tareas {
		if t.ID != id {
			restantes = append(restantes, t)
		}
	}
	if err := escribirTareas(restantes); err != nil {
		return err
	}
	exito(fmt.Sprintf("Tarea %s eliminada correctamente", cian(strconv.Itoa(id))))
	return nil
}

func cambiarEstado(id int, nuevoEstado string) error {
	tareas, err := leerTareas()
	if err != nil {
		return err
	}
	tarea := buscarTareaPorID(tareas, id)
	if tarea == nil {
		return fmt.Errorf("no existe ninguna tarea con el ID %d", id)
	}
	tarea.Status = nuevoEstado
	tarea.UpdatedAt = ahoraISO()
	if err := escribirTareas(tareas); err != nil {
		return err
	}
	exito(fmt.Sprintf("Tarea %s marcada como %s",
		cian(strconv.Itoa(id)), iconoEstado(nuevoEstado)+" "+colorEstado(nuevoEstado)))
	return nil
}

func listarTodas() error {
	tareas, err := leerTareas()
	if err != nil {
		return err
	}
	imprimirTabla(tareas, "TODAS LAS TAREAS", "No hay tareas registradas todavía.")
	return nil
}

func listarPorEstado(estado, tituloTexto, mensajeVacio string) error {
	tareas, err := leerTareas()
	if err != nil {
		return err
	}
	var filtradas []Tarea
	for _, t := range tareas {
		if t.Status == estado {
			filtradas = append(filtradas, t)
		}
	}
	imprimirTabla(filtradas, tituloTexto, mensajeVacio)
	return nil
}

func listarNoCompletadas() error {
	tareas, err := leerTareas()
	if err != nil {
		return err
	}
	var filtradas []Tarea
	for _, t := range tareas {
		if t.Status != EstadoDone {
			filtradas = append(filtradas, t)
		}
	}
	imprimirTabla(filtradas, "TAREAS NO COMPLETADAS", "No hay tareas no completadas.")
	return nil
}
