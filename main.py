import argparse
import json
import os
import sys

CARPETA_ACTUAL = os.path.dirname(os.path.abspath(__file__))
if CARPETA_ACTUAL not in sys.path:
    sys.path.insert(0, CARPETA_ACTUAL)

from cli import CLI
from l_task import LTask


class Main:
    """Clase principal que coordina la ejecución y el almacenamiento JSON."""

    COMANDOS_VALIDOS = {
        "n-task": "N-Task",
        "l-task": "L-Task",
        "close": "Close",
    }

    def __init__(self, nombre_archivo="tasks.json"):
        self.ruta_archivo = os.path.join(os.getcwd(), nombre_archivo)
        self.cli = CLI()
        self.l_task = LTask(self.cli)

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
        """Delega la vista y navegación de L-Task al módulo LTask."""
        self.l_task.ejecutar(self.inicializar_almacenamiento)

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
