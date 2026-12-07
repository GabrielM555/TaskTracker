import os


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
    def _imprimir_cuadricula_ntask(cls, titulo="", estatus="En-Curso", descripcion=""):
        """Dibuja la cuadrícula de formación para N-Task."""
        ancho_campo = 28
        ancho_valor = 36
        borde = f"+{'-' * (ancho_campo + 2)}+{'-' * (ancho_valor + 2)}+"
        separador = f"+{'=' * (ancho_campo + 2)}+{'=' * (ancho_valor + 2)}+"

        etiqueta_titulo = f"{cls._subrayar('Titulo')}:"
        etiqueta_estatus = f"{cls._subrayar('Estatus')}:"
        etiqueta_desc = f"{cls._subrayar('Descripcion')}:"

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
        Captura Titulo y Descripcion con Estatus fijo en 'En-Curso'.
        Permite guardar ('s'), descartar ('n') o revertir y reiniciar ('r').
        Retorna un dict con la tarea si se elige 's', o None si se elige 'n'.
        """
        estatus_fijo = "En-Curso"

        while True:
            cls._imprimir_cuadricula_ntask(estatus=estatus_fijo)

            while True:
                titulo = input("Ingresa el Titulo: ").strip()
                if titulo:
                    break
                print("[Error] El Titulo no puede estar vacío.")

            while True:
                descripcion = input("Ingresa la Descripcion: ").strip()
                if descripcion:
                    break
                print("[Error] La Descripcion no puede estar vacía.")

            cls._imprimir_cuadricula_ntask(
                titulo=titulo,
                estatus=estatus_fijo,
                descripcion=descripcion,
            )

            while True:
                opcion = (
                    input(
                        "\n¿Deseas guardar los cambios? ([s] Si / [n] No / [r] Revertir y empezar de nuevo): "
                    )
                    .strip()
                    .lower()
                )

                if opcion == "s":
                    return {
                        "titulo": titulo,
                        "estatus": estatus_fijo,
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

    @staticmethod
    def _recortar_celda(texto, ancho):
        """Adapta el texto a un ancho fijo sin romper la cuadrícula."""
        texto = str(texto)
        if len(texto) <= ancho:
            return texto
        if ancho <= 3:
            return texto[:ancho]
        return f"{texto[: ancho - 3]}..."

    @classmethod
    def mostrar_cuadricula_tareas(cls, columnas_ordenadas, totales_estatus, pagina, total_paginas):
        """
        Dibuja una cuadrícula de 7 filas x 4 columnas (1 fila de encabezados + 6 filas de tareas).
        columnas_ordenadas: lista de 3 listas (col 0: Realizadas, col 1: No Realizadas, col 2: En Curso),
        cada una ordenada de más reciente a más vieja.
        """
        filas_por_pagina = 6
        inicio = (pagina - 1) * filas_por_pagina
        fin = inicio + filas_por_pagina

        encabezados = [
            "ID",
            f"0 - Realizadas - ({totales_estatus.get('Realizadas', 0)})",
            f"1 - No Realizadas - ({totales_estatus.get('No Realizadas', 0)})",
            f"2 - En Curso - ({totales_estatus.get('En Curso', 0)})",
        ]

        ancho_id = 6
        ancho_col = 28
        anchos = [ancho_id, ancho_col, ancho_col, ancho_col]

        linea_borde = "+" + "+".join("-" * (a + 2) for a in anchos) + "+"
        linea_sep = "+" + "+".join("=" * (a + 2) for a in anchos) + "+"

        print(f"\n{linea_borde}")
        fila_enc = (
            "| "
            + " | ".join(
                f"{cls._recortar_celda(enc, anchos[i]):<{anchos[i]}}"
                for i, enc in enumerate(encabezados)
            )
            + " |"
        )
        print(fila_enc)
        print(linea_sep)

        for idx_fila in range(filas_por_pagina):
            id_fila = inicio + idx_fila
            celdas = [f"{id_fila:<{ancho_id}}"]

            for col_idx in range(3):
                lista_col = columnas_ordenadas[col_idx]
                if id_fila < len(lista_col):
                    titulo_tarea = lista_col[id_fila].get("titulo", "")
                else:
                    titulo_tarea = ""
                celdas.append(f"{cls._recortar_celda(titulo_tarea, ancho_col):<{ancho_col}}")

            print("| " + " | ".join(celdas) + " |")
            if idx_fila < filas_por_pagina - 1:
                print(linea_borde)

        print(linea_borde)

        ancho_total = sum(a + 3 for a in anchos) + 1
        texto_pag = f"Pag {pagina}/{total_paginas}"
        print(f"{texto_pag:>{ancho_total}}\n")

    @staticmethod
    def mostrar_detalle_tarea(fila_id, col_idx, nombre_col, tarea):
        """Muestra solo ID (posición en su estatus), título, estatus y descripción."""
        numero_en_estatus = fila_id + 1
        ancho = 58
        borde = "=" * ancho
        print(f"\n{borde}")
        print("Detalle de la tarea".center(ancho))
        print(borde)
        print(f"ID          : {numero_en_estatus} (número {numero_en_estatus} de {nombre_col})")
        print(f"Título      : {tarea.get('titulo', '')}")
        print(f"Estatus     : {tarea.get('estatus', '')}")
        print(f"Descripción : {tarea.get('descripcion', '')}")
        print(f"{borde}\n")

