import os
import sys


class CLI:
    """Interfaz de línea de comandos para el Task Tracker."""

    @staticmethod
    def _habilitar_ansi_windows():
        """Activa secuencias de escape ANSI en consolas de Windows si es posible."""
        if os.name == "nt":
            try:
                import ctypes

                kernel32 = ctypes.windll.kernel32
                handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
                mode = ctypes.c_ulong()
                if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                    kernel32.SetConsoleMode(handle, mode.value | 0x0004)
            except Exception:
                pass

    @classmethod
    def _subrayar(cls, texto):
        """Subraya el texto indicado usando secuencias ANSI."""
        cls._habilitar_ansi_windows()
        return f"\033[4m{texto}\033[0m"

    @staticmethod
    def mostrar_bienvenida():
        ancho = 54
        borde = "=" * ancho
        titulo = "Bienvenido a tu Task Tracker"
        print(f"\n{borde}")
        print(titulo.center(ancho))
        print(f"{borde}\n")
        print("¿Que desea hacer?\n")

    @staticmethod
    def mostrar_menu_comandos():
        encabezado_cmd = "Comandos"
        encabezado_desc = "Funcion"

        comandos = [
            ("N-Task", "Crear una nueva tarea"),
            ("L-Task", "Ver la lista de tareas"),
            ("Close", "Cerrar el script"),
        ]

        ancho_cmd = max(
            [len(encabezado_cmd)] + [len(cmd) for cmd, _ in comandos]
        ) + 2
        ancho_desc = max(
            [len(encabezado_desc)] + [len(desc) for _, desc in comandos]
        ) + 2

        linea_borde = f"+{'-' * (ancho_cmd + 2)}+{'-' * (ancho_desc + 2)}+"
        linea_separadora = f"+{'=' * (ancho_cmd + 2)}+{'=' * (ancho_desc + 2)}+"

        print(linea_borde)
        print(f"| {encabezado_cmd:<{ancho_cmd}} | {encabezado_desc:<{ancho_desc}} |")
        print(linea_separadora)
        for cmd, desc in comandos:
            print(f"| {cmd:<{ancho_cmd}} | {desc:<{ancho_desc}} |")
        print(linea_borde)
        print()

    @classmethod
    def _imprimir_cuadricula_ntask(cls, titulo="", estatus="", descripcion=""):
        """Dibuja la cuadrícula de formación para N-Task."""
        ancho_campo = 28
        ancho_valor = 36
        borde = f"+{'-' * (ancho_campo + 2)}+{'-' * (ancho_valor + 2)}+"
        separador = f"+{'=' * (ancho_campo + 2)}+{'=' * (ancho_valor + 2)}+"

        etiqueta_titulo = f"{cls._subrayar('Titulo')}:"
        etiqueta_estatus = f"{cls._subrayar('Estatus')}:"
        etiqueta_desc = f"{cls._subrayar('Descripcion')}:"

        # Compensación visual por los 8 caracteres invisibles de \033[4m...\033[0m
        compensacion = len("\033[4m\033[0m")

        print(f"\n{borde}")
        print(f"| {'N-Task - Nueva Tarea':<{ancho_campo + ancho_valor + 3}} |")
        print(separador)
        print(f"| {etiqueta_titulo:<{ancho_campo + compensacion}} | {titulo:<{ancho_valor}} |")
        print(borde)
        print(f"| {etiqueta_estatus:<{ancho_campo + compensacion}} | {estatus:<{ancho_valor}} |")
        print(borde)
        print(f"| {etiqueta_desc:<{ancho_campo + compensacion}} | {descripcion:<{ancho_valor}} |")
        print(borde)

    @classmethod
    def interfaz_nueva_tarea(cls):
        """
        Muestra la cuadrícula de N-Task, captura Titulo, Estatus y Descripcion,
        y gestiona guardar (s/n) o revertir (r).
        Retorna un dict con la tarea si se elige guardar ('s'), o None si se descarta ('n').
        """
        estatus_subrayado = cls._subrayar("Estatus")
        prompt_estatus = f'{estatus_subrayado}: "Realizado o En-Curso": '

        while True:
            cls._imprimir_cuadricula_ntask()

            # 1. Titulo
            while True:
                titulo = input("Ingresa el Titulo: ").strip()
                if titulo:
                    break
                print("[Error] El Titulo no puede estar vacío.")

            # 2. Estatus
            while True:
                estatus = input(prompt_estatus).strip()
                if estatus in ("Realizado", "En-Curso"):
                    break
                print('[Error] Estatus no válido. Escribe exactamente "Realizado" o "En-Curso".')

            # 3. Descripcion
            while True:
                descripcion = input("Ingresa la Descripcion: ").strip()
                if descripcion:
                    break
                print("[Error] La Descripcion no puede estar vacía.")

            # Cuadrícula completa con los valores ingresados
            cls._imprimir_cuadricula_ntask(
                titulo=titulo,
                estatus=estatus,
                descripcion=descripcion,
            )

            # Confirmación: s = guardar, n = no guardar/descartar, r = revertir y reiniciar
            while True:
                opcion = input(
                    "\n¿Deseas guardar los cambios? ([s] Si / [n] No / [r] Revertir y empezar de nuevo): "
                ).strip().lower()

                if opcion == "s":
                    return {
                        "titulo": titulo,
                        "estatus": estatus,
                        "descripcion": descripcion,
                    }
                elif opcion == "n":
                    print("Cambios descartados. No se guardó la tarea.")
                    return None
                elif opcion == "r":
                    print("Revirtiendo datos ingresados... Reiniciando formulario.")
                    break
                else:
                    print("[Error] Opción no válida. Usa 's', 'n' o 'r'.")
