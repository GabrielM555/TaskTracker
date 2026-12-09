# Task Tracker CLI (Go)

Aplicación de línea de comandos escrita en **Go puro** (solo librería estándar) para
gestionar tareas almacenadas en `tareas.json` dentro del directorio actual.

Cumple con la especificación del proyecto **Task Tracker** de roadmap.sh:
uso de **argumentos posicionales**, archivo JSON autocreado, sin dependencias externas.

## Estados permitidos

Cada tarea contiene cinco propiedades: `id`, `description`, `status`, `createdAt` y `updatedAt`.
El campo `status` admite **exactamente** tres valores:

- `todo`
- `in-progress`
- `done`

## Archivos del proyecto

| Archivo        | Rol                                                                   |
|----------------|-----------------------------------------------------------------------|
| `main.go`      | Punto de entrada. Parsea `os.Args` y despacha el comando correspondiente. |
| `tareas.go`    | Lógica: lectura/escritura segura del JSON, CRUD, cambio de estado y tabla formateada. |
| `go.mod`       | Módulo Go (se genera con `go mod init task-cli`).                     |
| `tareas.json`  | Archivo de datos. Se crea automáticamente si no existe.               |

## Requisitos

- Go 1.20 o superior (no usa dependencias de terceros).

Verifica tu versión:

```bash
go version
