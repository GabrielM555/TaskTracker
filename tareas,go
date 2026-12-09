package main

import (
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"strconv"
	"strings"
	"time"
	"unicode/utf8"
)

const (
	nombreArchivo = "tareas.json"

	EstadoTodo       = "todo"
	EstadoInProgress = "in-progress"
	EstadoDone       = "done"
)

// Tarea mantiene los nombres EXACTOS de campo del enunciado.
type Tarea struct {
	ID          int    `json:"id"`
	Description string `json:"description"`
	Status      string `json:"status"`
	CreatedAt   string `json:"createdAt"`
	UpdatedAt   string `json:"updatedAt"`
}

// ---------- Persistencia ----------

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
		fmt.Printf("[Advertencia] El archivo %s está corrupto (%v).\n", nombreArchivo, err)
		fmt.Println("[Info] Se reiniciará la lista de tareas.")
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

// ---------- Helpers ----------

func ahoraISO() string { return time.Now().Format("2006-01-02T15:04:05") }

func formatearFecha(iso string) string {
	if iso == "" {
		return "Sin fecha"
	}
	s := strings.Replace(iso, "T", " ", 1)
	if utf8.RuneCountInString(s) > 16 {
		s = string([]rune(s)[:16])
	}
	return s
}

func rellenarDerecha(s string, ancho int) string {
	l := utf8.RuneCountInString(s)
	if l >= ancho {
		return s
	}
	return s + strings.Repeat(" ", ancho-l)
}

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
			if len(palabra) > ancho {
				if actual != "" {
					lineas = append(lineas, actual)
					actual = ""
				}
				for i := 0; i < len(palabra); i += ancho {
					fin := i + ancho
					if fin > len(palabra) {
						fin = len(palabra)
					}
					lineas = append(lineas, palabra[i:fin])
				}
			} else if actual == "" {
				actual = palabra
			} else if len(actual)+1+len(palabra) <= ancho {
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

func imprimirTabla(tareas []Tarea, titulo, mensajeVacio string) {
	fmt.Printf("\n=== %s (%d) ===\n\n", titulo, len(tareas))
	if len(tareas) == 0 {
		fmt.Println(mensajeVacio)
		return
	}

	anchoID, anchoEstado, anchoDesc, anchoFecha := 3, 13, 24, 19
	for _, t := range tareas {
		if l := len(strconv.Itoa(t.ID)); l > anchoID {
			anchoID = l
		}
		if l := utf8.RuneCountInString(t.Status); l > anchoEstado {
			anchoEstado = l
		}
		if l := utf8.RuneCountInString(t.Description); l > anchoDesc {
			anchoDesc = l
		}
	}
	if anchoDesc > 46 {
		anchoDesc = 46
	}

	encabezado := rellenarDerecha("ID", anchoID) + " | " +
		rellenarDerecha("ESTADO", anchoEstado) + " | " +
		rellenarDerecha("DESCRIPCIÓN", anchoDesc) + " | " +
		rellenarDerecha("FECHA ACTUALIZACIÓN", anchoFecha)
	fmt.Println(encabezado)
	fmt.Println(strings.Repeat("-", utf8.RuneCountInString(encabezado)))

	for _, t := range tareas {
		fechaMostrar := t.UpdatedAt
		if fechaMostrar == "" {
			fechaMostrar = t.CreatedAt
		}
		for i, linea := range envolverTexto(t.Description, anchoDesc) {
			colID, colEstado, colFecha := "", "", ""
			if i == 0 {
				colID = strconv.Itoa(t.ID)
				colEstado = t.Status
				colFecha = formatearFecha(fechaMostrar)
			}
			fmt.Println(rellenarDerecha(colID, anchoID) + " | " +
				rellenarDerecha(colEstado, anchoEstado) + " | " +
				rellenarDerecha(linea, anchoDesc) + " | " +
				rellenarDerecha(colFecha, anchoFecha))
		}
	}
}

func buscarTareaPorID(tareas []Tarea, id int) *Tarea {
	for i := range tareas {
		if tareas[i].ID == id {
			return &tareas[i]
		}
	}
	return nil
}

// ---------- Acciones (equivalentes a tareas.py) ----------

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
	fmt.Printf("Task added successfully (ID: %d)\n", nuevoID)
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
	fmt.Printf("Task updated successfully (ID: %d)\n", id)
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
	fmt.Printf("Task deleted successfully (ID: %d)\n", id)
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
	fmt.Printf("Task marked as %s (ID: %d)\n", nuevoEstado, id)
	return nil
}

func listarTodas() error {
	tareas, err := leerTareas()
	if err != nil {
		return err
	}
	imprimirTabla(tareas, "Todas las Tareas", "No hay tareas registradas todavía.")
	return nil
}

func listarPorEstado(estado, titulo, mensajeVacio string) error {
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
	imprimirTabla(filtradas, titulo, mensajeVacio)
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
	imprimirTabla(filtradas, "Tareas NO COMPLETADAS (not-done)", "No hay tareas no completadas.")
	return nil
}
