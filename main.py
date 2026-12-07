import argparse
import json
import os
import re
import sys

CARPETA_ACTUAL = os.path.dirname(os.path.abspath(__file__))
if CARPETA_ACTUAL not in sys.path:
    sys.path.insert(0, CARPETA_ACTUAL)

from cli import CLI


class Main:
    """Clase principal que coordina la ejecución y el almacenamiento JSON."""

    COMANDOS_VALIDOS = {
        "n-task": "N-Task",
        "l-task": "L-Task",
        "close": "Close",
    }

    COLUMNAS_ESTATUS = [
        (0, "Realizadas", ("Realizadas", "Realizada")),
        (1, "No Realizadas", ("No Realizadas", "No Realizada")),
        (2, "En Curso", ("En Curso", "En-Curso")),
    ]

    FILAS_POR_PAGINA = 6

    def __init__(self, nombre_archivo="tasks.json"):
        self.ruta_archivo = os.path.join(os.getcwd(), nombre_archivo)
        self.cli = CLI()

    @classmethod
    def normalizar_comando(cls, comando):
        """Normaliza un comando a su forma canónica sin importar mayúsculas/minúsculas."""
        if not comando:
            return None
        return cls.COMANDOS_VALIDOS.get(comando.strip().lower())

    def inicializar_almacenamiento(self):
        """Crea el archivo JSON en el directorio actual si no existe o está corrupto."""
        try:
            if not os.path.exists(self.ruta_archivo):
                with open(self.ruta_archivo, "w", encoding="utf-8") as archivo:
                    json.dump([], archivo, indent=4, ensure_ascii=False)
                return []

            with open(self.ruta_archivo, "r", encoding="utf-8") as archivo:
                contenido = archivo.read().strip()
                if not contenido:
                    return []
                datos = json.loads(contenido)
                if not isinstance(datos, list):
                    raise ValueError("El formato raíz del JSON debe ser una lista.")
                return datos

        except (OSError, json.JSONDecodeError, ValueError) as exc:
            print(
                f"[Advertencia] No se pudo leer/crear '{self.ruta_archivo}' ({exc}). "
                "Se usará una lista vacía en memoria por seguridad."
            )
            return []

    def guardar_tareas(self, tareas):
        """Guarda la lista completa de tareas en el archivo JSON."""
        try:
            with open(self.ruta_archivo, "w", encoding="utf-8") as archivo:
                json.dump(tareas, archivo, indent=4, ensure_ascii=False)
            return True
        except OSError as exc:
            print(f"[Error] No se pudo guardar en '{self.ruta_archivo}': {exc}")
            return False

    def _organizar_columnas(self, tareas):
        """
        Agrupa las tareas por columna (0: Realizadas, 1: No Realizadas, 2: En Curso)
        ordenadas de la más reciente a la más vieja, y calcula totales y páginas.
        """
        columnas = [[], [], []]
        totales = {
            "Realizadas": 0,
            "No Realizadas": 0,
            "En Curso": 0,
        }

        for tarea in reversed(tareas):
            if not isinstance(tarea, dict):
                continue
            estatus_raw = str(tarea.get("estatus", "")).strip().lower()
            for col_idx, etiqueta_canonica, variantes in self.COLUMNAS_ESTATUS:
                if estatus_raw in [v.lower() for v in variantes]:
                    columnas[col_idx].append(tarea)
                    totales[etiqueta_canonica] += 1
                    break

        max_tareas_en_columna = max((len(col) for col in columnas), default=0)
        total_paginas = max(
            1, (max_tareas_en_columna + self.FILAS_POR_PAGINA - 1) // self.FILAS_POR_PAGINA
        )

        return columnas, totales, total_paginas

    def manejar_nueva_tarea(self):
        """Ejecuta el flujo de N-Task y persiste la tarea si se confirma."""
        tareas = self.inicializar_almacenamiento()
        nueva_tarea = self.cli.interfaz_nueva_tarea()

        if nueva_tarea is not None:
            siguiente_id = (
                max((t.get("id", 0) for t in tareas if isinstance(t, dict)), default=0)
                + 1
            )
            registro = {
                "id": siguiente_id,
                "titulo": nueva_tarea["titulo"],
                "estatus": nueva_tarea["estatus"],
                "descripcion": nueva_tarea["descripcion"],
            }
            tareas.append(registro)
            if self.guardar_tareas(tareas):
                print(
                    f"Tarea #{siguiente_id} guardada correctamente en "
                    f"'{os.path.basename(self.ruta_archivo)}'."
                )

    def manejar_listar_tareas(self):
        """Ejecuta el flujo interactivo de L-Task con cuadrícula, paginación y detalle."""
        pagina_actual = 1

        while True:
            tareas = self.inicializar_almacenamiento()
            columnas, totales, total_paginas = self._organizar_columnas(tareas)

            if pagina_actual > total_paginas:
                pagina_actual = total_paginas

            self.cli.mostrar_cuadricula_tareas(
                columnas_ordenadas=columnas,
                totales_estatus=totales,
                pagina=pagina_actual,
                total_paginas=total_paginas,
            )

            print(
                "Opciones: 'task-<fila>/<columna>' (ej. task-0/0) para ver detalle, "
                "'pag-<numero>' (ej. pag-2) para cambiar de página, o 'menu' para volver."
            )

            try:
                entrada = input("Ingresa una opción: ").strip()
            except (KeyboardInterrupt, EOFError):
                print("\nVolviendo al menú principal...")
                return

            if not entrada:
                continue

            cmd_lower = entrada.lower()

            if cmd_lower in ("menu", "volver", "salir"):
                return

            match_pag = re.fullmatch(r"pag-(\d+)", cmd_lower)
            if match_pag:
                nueva_pag = int(match_pag.group(1))
                if 1 <= nueva_pag <= total_paginas:
                    pagina_actual = nueva_pag
                else:
                    print(
                        f"[Error] La página {nueva_pag} no existe. "
                        f"Rango disponible: 1 a {total_paginas}."
                    )
                continue

            match_task = re.fullmatch(r"task-(\d+)/([0-2])", cmd_lower)
            if match_task:
                fila_id = int(match_task.group(1))
                col_idx = int(match_task.group(2))
                lista_col = columnas[col_idx]

                if 0 <= fila_id < len(lista_col):
                    nombre_col = self.COLUMNAS_ESTATUS[col_idx][1]
                    self.cli.mostrar_detalle_tarea(
                        fila_id=fila_id,
                        col_idx=col_idx,
                        nombre_col=nombre_col,
                        tarea=lista_col[fila_id],
                    )
                    try:
                        input("Presiona Enter para volver a la lista...")
                    except (KeyboardInterrupt, EOFError):
                        return
                else:
                    print(
                        f"[Error] No hay ninguna tarea en la fila {fila_id} "
                        f"de la columna {col_idx} ({self.COLUMNAS_ESTATUS[col_idx][1]})."
                    )
                continue

            print(
                f"[Error] Entrada '{entrada}' no válida. "
                "Usa 'task-<fila>/<columna>', 'pag-<numero>' o 'menu'."
            )

    def construir_parser(self):
        """Configura los argumentos posicionales de la línea de comandos."""
        parser = argparse.ArgumentParser(
            prog="main.py",
            description="Task Tracker CLI",
        )
        parser.add_argument(
            "accion",
            nargs="?",
            help="Acción a ejecutar: N-Task, L-Task o Close (insensible a mayúsculas/minúsculas)",
        )
        return parser

    def ejecutar(self, argv=None):
        """Punto de entrada principal del programa."""
        parser = self.construir_parser()

        try:
            args = parser.parse_args(argv)
        except SystemExit as exc:
            if exc.code != 0:
                print("\n[Error] Argumentos inválidos en la línea de comandos.\n")
                self.cli.mostrar_menu_comandos()
            return exc.code if isinstance(exc.code, int) else 0

        self.inicializar_almacenamiento()
        comando_inicial = self.normalizar_comando(args.accion)

        if args.accion is not None and comando_inicial is None:
            print(f"\n[Error] Comando '{args.accion}' no reconocido.")
            self.cli.mostrar_bienvenida()
            self.cli.mostrar_menu_comandos()

        while True:
            if comando_inicial is not None:
                accion = comando_inicial
                comando_inicial = None
            else:
                self.cli.mostrar_bienvenida()
                self.cli.mostrar_menu_comandos()
                try:
                    entrada = input("Escribe un comando (N-Task, L-Task, Close): ")
                except (KeyboardInterrupt, EOFError):
                    print("\nSaliendo del Task Tracker...")
                    return 0

                accion = self.normalizar_comando(entrada)
                if accion is None:
                    print(
                        f"\n[Error] Comando '{entrada.strip()}' no reconocido. "
                        "Usa N-Task, L-Task o Close."
                    )
                    continue

            if accion == "Close":
                print("Cerrando el script. ¡Hasta pronto!")
                return 0
            elif accion == "N-Task":
                try:
                    self.manejar_nueva_tarea()
                except (KeyboardInterrupt, EOFError):
                    print("\nCreación de tarea cancelada. Volviendo al menú...")
            elif accion == "L-Task":
                try:
                    self.manejar_listar_tareas()
                except (KeyboardInterrupt, EOFError):
                    print("\nVolviendo al menú principal...")


if __name__ == "__main__":
    app = Main()
    sys.exit(app.ejecutar())
