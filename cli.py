import os
import textwrap


class CLI:
    " Interfaz de linea de comandos"

    @staticmethod
    def _habilitar_ansi_windows():
        " Activa secuencias de escape ANSI en consolas de Windows si se permite"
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
        " Subraya el texto indicado usando secuencias ANSI "
        cls._habilitar_ansi_windows()
        return f"\033[4m{texto}\033[0m"

    @staticmethod
    def _envolver_texto(texto, ancho):
        " Se divide un texto en lineas que no superan el ancho indicado "
        texto_str = "" if texto is None else str(texto)
        if ancho <= 1:
            return [texto_str] if texto_str else [""]
        lineas = []
        for parrafo in texto_str.splitlines() or [""]:
            envueltas = textwrap.wrap(
                parrafo,
                width=ancho,
                break_long_words=True,
                break_on_hyphens=True,
            )
            lineas.extend(envueltas if envueltas else [""])
        return lineas if lineas else [""]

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
        " Se dibuja la cuadricula de N-Task con salto de linea dinamico para textos largos "
        ancho_campo = 22
        ancho_valor = 48
        borde = f"+{'-' * (ancho_campo + 2)}+{'-' * (ancho_valor + 2)}+"
        separador = f"+{'=' * (ancho_campo + 2)}+{'=' * (ancho_valor + 2)}+"

        etiqueta_titulo = f"{cls._subrayar('Titulo')}:"
        etiqueta_estatus = f"{cls._subrayar('Estatus')}:"
        etiqueta_desc = f"{cls._subrayar('Descripcion')}:"
        compensacion = len("\033[4m\033[0m")

        filas = [
            (etiqueta_titulo, cls._envolver_texto(titulo, ancho_valor)),
            (etiqueta_estatus, cls._envolver_texto(estatus, ancho_valor)),
            (etiqueta_desc, cls._envolver_texto(descripcion, ancho_valor)),
        ]

        print(f"\n{borde}")
        print(f"| {'N-Task - Nueva Tarea':<{ancho_campo + ancho_valor + 3}} |")
        print(separador)

        for idx_campo, (etiqueta, lineas_valor) in enumerate(filas):
            for idx_linea, linea in enumerate(lineas_valor):
                if idx_linea == 0:
                    campo_visible = f"{etiqueta:<{ancho_campo + compensacion}}"
                else:
                    campo_visible = f"{'':<{ancho_campo}}"
                print(f"| {campo_visible} | {linea:<{ancho_valor}} |")
            if idx_campo < len(filas) - 1:
                print(borde)

        print(borde)

    @classmethod
    def interfaz_nueva_tarea(cls):
        """
        Captura Titulo y Descripcion con Estatus fijo en 'En-Curso'.
        Permite guardar ('s'), descartar ('n') o revertir y reiniciar ('r').
        """
        estatus_fijo = "En-Curso"

        while True:
            cls._imprimir_cuadricula_ntask(estatus=estatus_fijo)

            while True:
                titulo = input("Ingresa el Titulo: ").strip()
                if titulo:
                    break
                print("[Error] El Titulo no puede estar vacío.")

            cls._imprimir_cuadricula_ntask(
                titulo=titulo,
                estatus=estatus_fijo,
            )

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

    @classmethod
    def mostrar_cuadricula_tareas(
        cls,
        columnas_ordenadas,
        totales_estatus,
        pagina,
        total_paginas,
        filas_por_pagina=6,
    ):
        """
        Dibuja una cuadrícula dinámica de 7 filas x 4 columnas (1 fila de encabezados + 6 filas de tareas),
        adaptando el ancho de cada columna según los títulos visibles sin romper el formato.
        """
        inicio = (pagina - 1) * filas_por_pagina

        encabezados = [
            "ID",
            f"0 - Realizadas - ({totales_estatus.get('Realizadas', 0)})",
            f"1 - No Realizadas - ({totales_estatus.get('No Realizadas', 0)})",
            f"2 - En Curso - ({totales_estatus.get('En Curso', 0)})",
        ]

        ids_pagina = [str(inicio + i) for i in range(filas_por_pagina)]
        ancho_id = max([len(encabezados[0])] + [len(x) for x in ids_pagina])

        anchos_col = []
        titulos_por_fila = []

        for col_idx in range(3):
            lista_col = columnas_ordenadas[col_idx]
            titulos_visibles = []
            for idx_fila in range(filas_por_pagina):
                pos = inicio + idx_fila
                if pos < len(lista_col):
                    titulos_visibles.append(str(lista_col[pos].get("titulo", "")))
                else:
                    titulos_visibles.append("")
            titulos_por_fila.append(titulos_visibles)

            max_titulo = max((len(t) for t in titulos_visibles), default=0)
            ancho_col = max(len(encabezados[col_idx + 1]), min(max(24, max_titulo), 52))
            anchos_col.append(ancho_col)

        anchos = [ancho_id] + anchos_col
        linea_borde = "+" + "+".join("-" * (a + 2) for a in anchos) + "+"
        linea_sep = "+" + "+".join("=" * (a + 2) for a in anchos) + "+"

        print(f"\n{linea_borde}")
        fila_enc = (
            "| "
            + " | ".join(
                f"{encabezados[i]:<{anchos[i]}}" for i in range(len(encabezados))
            )
            + " |"
        )
        print(fila_enc)
        print(linea_sep)

        for idx_fila in range(filas_por_pagina):
            lineas_col_0 = cls._envolver_texto(ids_pagina[idx_fila], ancho_id)
            lineas_cols = [
                cls._envolver_texto(titulos_por_fila[col_idx][idx_fila], anchos_col[col_idx])
                for col_idx in range(3)
            ]
            todas_las_lineas = [lineas_col_0] + lineas_cols
            alto_fila = max(len(lineas) for lineas in todas_las_lineas)

            for sub_idx in range(alto_fila):
                celdas = []
                for col_i, lineas_c in enumerate(todas_las_lineas):
                    texto_linea = lineas_c[sub_idx] if sub_idx < len(lineas_c) else ""
                    celdas.append(f"{texto_linea:<{anchos[col_i]}}")
                print("| " + " | ".join(celdas) + " |")

            if idx_fila < filas_por_pagina - 1:
                print(linea_borde)

        print(linea_borde)

        ancho_total = sum(a + 3 for a in anchos) + 1
        texto_pag = f"Pag {pagina}/{total_paginas}"
        print(f"{texto_pag:>{ancho_total}}\n")

    @classmethod
    def mostrar_detalle_tarea(cls, fila_id, col_idx, nombre_col, tarea):
        "Se muestra la ID (posición en su estatus), el titulo, estatus y descripcion completa dentro del margen"
        numero_en_estatus = fila_id + 1
        ancho_total = 72
        ancho_etiqueta = 12
        # Espacio interior restando bordes ("| "), separador (" : ") y borde derecho (" |")
        ancho_valor = ancho_total - (2 + ancho_etiqueta + 3 + 2)
        borde = "=" * ancho_total
        separador = "-" * ancho_total

        campos = [
            ("ID", f"{numero_en_estatus} (número {numero_en_estatus} de {nombre_col})"),
            ("Título", tarea.get("titulo", "")),
            ("Estatus", tarea.get("estatus", "")),
            ("Descripción", tarea.get("descripcion", "")),
        ]

        print(f"\n{borde}")
        print(f"|{'Detalle de la tarea'.center(ancho_total - 2)}|")
        print(separador)

        for etiqueta, valor in campos:
            lineas = cls._envolver_texto(valor, ancho_valor)
            for idx, linea in enumerate(lineas):
                etq_col = f"{etiqueta:<{ancho_etiqueta}}" if idx == 0 else f"{'':<{ancho_etiqueta}}"
                sep_col = " : " if idx == 0 else "   "
                contenido = f"{etq_col}{sep_col}{linea:<{ancho_valor}}"
                print(f"| {contenido} |")

        print(f"{borde}\n")

