ackage main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

var reader = bufio.NewReader(os.Stdin)

func leerEntrada(prompt string) string {
	fmt.Print(prompt)
	texto, _ := reader.ReadString('\n')
	return strings.TrimSpace(texto)
}

func mostrarMenuInteractivo() {
	fmt.Println()
	fmt.Println(titulo("=================================================="))
	fmt.Println(titulo("             GESTOR DE TAREAS (CLI)               "))
	fmt.Println(titulo("=================================================="))
	fmt.Println("1.  Agregar Tarea (estado por defecto: todo)")
	fmt.Println("2.  Actualizar Tarea (cambiar descripción)")
	fmt.Println("3.  Eliminar Tarea")
	fmt.Println("4.  Marcar tarea como EN PROGRESO")
	fmt.Println("5.  Marcar tarea como COMPLETADA")
	fmt.Println("6.  Marcar tarea como PENDIENTE")
	fmt.Println("7.  Listar TODAS las tareas")
	fmt.Println("8.  Listar SOLO las tareas PENDIENTES")
	fmt.Println("9.  Listar SOLO las tareas EN PROGRESO")
	fmt.Println("10. Listar SOLO las tareas COMPLETADAS")
	fmt.Println("0.  Salir")
	fmt.Println(titulo("=================================================="))
}

func modoInteractivo() {
	for {
		limpiarPantalla()
		
		// Mostrar siempre la lista completa de tareas primero
		_ = listarTodas()

		// Mostrar el menú idéntico al de Python
		mostrarMenuInteractivo()

		opcion := leerEntrada("Selecciona una opción (0-10): ")
		
		// Limpiamos la pantalla para mostrar solo el resultado de la acción
		limpiarPantalla()

		switch opcion {
		case "0":
			fmt.Println(verde("Saliendo del Gestor de Tareas. ¡Hasta pronto!"))
			return
			
		case "1":
			desc := leerEntrada("Ingresa la descripción de la tarea: ")
			if err := agregarTarea(desc); err != nil {
				errorMsg(err.Error())
			}
			
		case "2":
			idStr := leerEntrada("Ingresa el ID de la tarea a actualizar: ")
			id, err := strconv.Atoi(idStr)
			if err != nil {
				errorMsg("El ID debe ser un número entero.")
				break
			}
			desc := leerEntrada("Ingresa la nueva descripción: ")
			if err := actualizarTarea(id, desc); err != nil {
				errorMsg(err.Error())
			}
			
		case "3":
			idStr := leerEntrada("Ingresa el ID de la tarea a eliminar: ")
			id, err := strconv.Atoi(idStr)
			if err != nil {
				errorMsg("El ID debe ser un número entero.")
				break
			}
			if err := eliminarTarea(id); err != nil {
				errorMsg(err.Error())
			}
			
		case "4":
			idStr := leerEntrada("Ingresa el ID de la tarea a marcar en progreso: ")
			id, err := strconv.Atoi(idStr)
			if err != nil {
				errorMsg("El ID debe ser un número entero.")
				break
			}
			if err := cambiarEstado(id, EstadoInProgress); err != nil {
				errorMsg(err.Error())
			}
			
		case "5":
			idStr := leerEntrada("Ingresa el ID de la tarea a completar: ")
			id, err := strconv.Atoi(idStr)
			if err != nil {
				errorMsg("El ID debe ser un número entero.")
				break
			}
			if err := cambiarEstado(id, EstadoDone); err != nil {
				errorMsg(err.Error())
			}
			
		case "6":
			idStr := leerEntrada("Ingresa el ID de la tarea a marcar como pendiente: ")
			id, err := strconv.Atoi(idStr)
			if err != nil {
				errorMsg("El ID debe ser un número entero.")
				break
			}
			if err := cambiarEstado(id, EstadoTodo); err != nil {
				errorMsg(err.Error())
			}
			
		case "7":
			_ = listarTodas()
			
		case "8":
			_ = listarPorEstado(EstadoTodo, "TAREAS PENDIENTES", "No hay tareas pendientes.")
			
		case "9":
			_ = listarPorEstado(EstadoInProgress, "TAREAS EN PROGRESO", "No hay tareas en progreso.")
			
		case "10":
			_ = listarPorEstado(EstadoDone, "TAREAS COMPLETADAS", "No hay tareas completadas.")
			
		default:
			errorMsg("La opción no es válida. Elige un número del 0 al 10.")
		}
		
		if opcion != "0" {
			leerEntrada("\nPresiona Enter para volver al menú...")
		}
	}
}

func imprimirUso() {
	fmt.Println()
	fmt.Println(titulo("  TASK TRACKER CLI (Modo Argumentos)  "))
	fmt.Println()
	fmt.Println(gris("  Uso: ") + negrita("task-cli <comando> [argumentos]"))
	fmt.Println()
	fmt.Println(negrita("  Comandos:"))
	fmt.Printf("    %s \"Descripción\"          %s\n", cian("add"), gris("Añadir una nueva tarea"))
	fmt.Printf("    %s <id> \"Descripción\"    %s\n", cian("update"), gris("Actualizar la descripción"))
	fmt.Printf("    %s <id>                   %s\n", cian("delete"), gris("Eliminar una tarea"))
	fmt.Printf("    %s <id>          %s\n", cian("mark-in-progress"), gris("Marcar en progreso"))
	fmt.Printf("    %s <id>                 %s\n", cian("mark-done"), gris("Marcar completada"))
	fmt.Printf("    %s                           %s\n", cian("list"), gris("Listar todas las tareas"))
	fmt.Println()
	fmt.Println(gris("  (Ejecuta el programa sin argumentos para abrir el menú interactivo)"))
	fmt.Println()
}

func parsearID(args []string, idx int, flag string) (int, error) {
	if len(args) <= idx {
		return 0, fmt.Errorf("falta el ID para '%s'", flag)
	}
	id, err := strconv.Atoi(args[idx])
	if err != nil || id <= 0 {
		return 0, fmt.Errorf("'%s' no es un ID válido (entero positivo)", args[idx])
	}
	return id, nil
}

func main() {
	habilitarANSI()

	args := os.Args[1:]
	
	// Si no hay argumentos, abrimos el menú interactivo
	if len(args) == 0 {
		modoInteractivo()
		return
	}

	// Si hay argumentos, ejecutamos el modo CLI
	limpiarPantalla()
	var err error
	switch args[0] {
	case "add":
		if len(args) < 2 {
			err = fmt.Errorf("falta la descripción")
			break
		}
		if err = agregarTarea(args[1]); err == nil {
			_ = listarTodas()
		}
	case "update":
		var id int
		if id, err = parsearID(args, 1, "update"); err == nil {
			if len(args) < 3 {
				err = fmt.Errorf(`uso: task-cli update <id> "nueva descripción"`)
			} else if err = actualizarTarea(id, args[2]); err == nil {
				_ = listarTodas()
			}
		}
	case "delete":
		var id int
		if id, err = parsearID(args, 1, "delete"); err == nil {
			if err = eliminarTarea(id); err == nil {
				_ = listarTodas()
			}
		}
	case "mark-in-progress":
		var id int
		if id, err = parsearID(args, 1, "mark-in-progress"); err == nil {
			if err = cambiarEstado(id, EstadoInProgress); err == nil {
				_ = listarTodas()
			}
		}
	case "mark-done":
		var id int
		if id, err = parsearID(args, 1, "mark-done"); err == nil {
			if err = cambiarEstado(id, EstadoDone); err == nil {
				_ = listarTodas()
			}
		}
	case "list":
		if len(args) == 1 {
			err = listarTodas()
		} else {
			switch args[1] {
			case "todo":
				err = listarPorEstado(EstadoTodo, "TAREAS PENDIENTES", "No hay tareas pendientes.")
			case "in-progress":
				err = listarPorEstado(EstadoInProgress, "TAREAS EN PROGRESO", "No hay tareas en progreso.")
			case "done":
				err = listarPorEstado(EstadoDone, "TAREAS COMPLETADAS", "No hay tareas completadas.")
			case "not-done":
				err = listarNoCompletadas()
			default:
				err = fmt.Errorf("filtro '%s' no válido (usa: todo, in-progress, done, not-done)", args[1])
			}
		}
	case "help", "-h", "--help":
		imprimirUso()
		return
	default:
		imprimirUso()
		os.Exit(1)
	}

	if err != nil {
		errorMsg(err.Error())
		os.Exit(1)
	}
}
