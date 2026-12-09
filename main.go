package main

import (
	"fmt"
	"os"
	"strconv"
)

func imprimirUso() {
	fmt.Println("Uso:")
	fmt.Println(`  task-cli add "Descripción de la tarea"`)
	fmt.Println(`  task-cli update <id> "Nueva descripción"`)
	fmt.Println(`  task-cli delete <id>`)
	fmt.Println(`  task-cli mark-in-progress <id>`)
	fmt.Println(`  task-cli mark-done <id>`)
	fmt.Println(`  task-cli list                 # Lista todas`)
	fmt.Println(`  task-cli list todo            # Lista pendientes`)
	fmt.Println(`  task-cli list in-progress     # Lista en progreso`)
	fmt.Println(`  task-cli list done            # Lista completadas`)
	fmt.Println(`  task-cli list not-done        # Lista no completadas`)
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
	args := os.Args[1:]
	if len(args) == 0 {
		imprimirUso()
		os.Exit(1)
	}

	var err error
	switch args[0] {
	case "add":
		if len(args) < 2 {
			err = fmt.Errorf("falta la descripción")
			break
		}
		err = agregarTarea(args[1])

	case "update":
		var id int
		if id, err = parsearID(args, 1, "update"); err == nil {
			if len(args) < 3 {
				err = fmt.Errorf(`uso: task-cli update <id> "nueva descripción"`)
			} else {
				err = actualizarTarea(id, args[2])
			}
		}

	case "delete":
		var id int
		if id, err = parsearID(args, 1, "delete"); err == nil {
			err = eliminarTarea(id)
		}

	case "mark-in-progress":
		var id int
		if id, err = parsearID(args, 1, "mark-in-progress"); err == nil {
			err = cambiarEstado(id, EstadoInProgress)
		}

	case "mark-done":
		var id int
		if id, err = parsearID(args, 1, "mark-done"); err == nil {
			err = cambiarEstado(id, EstadoDone)
		}

	case "list":
		if len(args) == 1 {
			err = listarTodas()
		} else {
			switch args[1] {
			case "todo":
				err = listarPorEstado(EstadoTodo, "Tareas PENDIENTES (todo)", "No hay tareas pendientes.")
			case "in-progress":
				err = listarPorEstado(EstadoInProgress, "Tareas EN PROGRESO (in-progress)", "No hay tareas en progreso.")
			case "done":
				err = listarPorEstado(EstadoDone, "Tareas COMPLETADAS (done)", "No hay tareas completadas.")
			case "not-done":
				err = listarNoCompletadas()
			default:
				err = fmt.Errorf("filtro '%s' no válido (usa: todo, in-progress, done, not-done)", args[1])
			}
		}

	default:
		imprimirUso()
		os.Exit(1)
	}

	if err != nil {
		fmt.Fprintf(os.Stderr, "[Error] %v\n", err)
		os.Exit(1)
	}
}
