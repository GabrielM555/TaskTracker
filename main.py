import argparse
import json
import os
import sys

CARPETA_ACTUAL = os.path.dirname(os.path.abspath(__file__))
if CARPETA_ACTUAL not in sys.path:
    sys.path.insert(0, CARPETA_ACTUAL)

from cli import CLI


class Main:
    
    "funcion del json"

    def __init__(self, nombre_archivo="tasks.json"):
        self.ruta_archivo = os.path.join(CARPETA_ACTUAL, nombre_archivo)
        self.cli = CLI()

    def inicializar_almacenamiento(self):
        "Se crea el archivo JSON y se guarda las task"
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
                    raise ValueError("El formato raiz del JSON debe ser una lista")
                return datos

        except (OSError, json.JSONDecodeError, ValueError) as exc:
            print(
                f"[Advertencia] No se pudo leer/crear '{self.ruta_archivo}' ({exc}). "
                "Lista vacia en memoria por seguridad"
            )
            return []

    def construir_parser(self):
        "Configuracion de los argumentos posicionales de la linea de comandos"
        parser = argparse.ArgumentParser(
            prog="main.py",
            description="Task Tracker CLI - Interfaz inicial",
        )
        parser.add_argument(
            "accion",
            nargs="?",
            choices=["N-Task", "L-Task", "Close"],
            help="Accion a ejecutar: N-Task, L-Task o Close",
        )
        return parser

    def ejecutar(self, argv=None):
        "Punto de entrada principal"
        parser = self.construir_parser()

        try:
            args = parser.parse_args(argv)
        except SystemExit as exc:
            if exc.code != 0:
                print("\n[Error] Argumento no valido. Usa los comandos disponibles:\n")
                self.cli.mostrar_menu_comandos()
            return exc.code if isinstance(exc.code, int) else 0

        self.inicializar_almacenamiento()
        self.cli.mostrar_bienvenida()
        self.cli.mostrar_menu_comandos()

        accion = args.accion

        if accion is None:
            try:
                accion = input("Escribe un comando (N-Task, L-Task, Close): ").strip()
            except (KeyboardInterrupt, EOFError):
                print("\nSaliendo del Task Tracker...")
                return 0

        if accion == "Close":
            print("Cerrando... ¡Hasta pronto!")
            return 0
        elif accion == "N-Task":
            print("Comando 'N-Task' seleccionado (interfaz pendiente de implementar)...")
            return 0
        elif accion == "L-Task":
            print("Comando 'L-Task' seleccionado (interfaz pendiente de implementar)...")
            return 0
        else:
            print(f"[Error] Comando '{accion}' no reconocido. Usa N-Task, L-Task o Close.")
            return 1


if __name__ == "__main__":
    app = Main()
    sys.exit(app.ejecutar())