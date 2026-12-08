import re


class LTask:
    """Gestiona la lógica de visualización, paginación y consulta de L-Task."""

    COLUMNAS_ESTATUS = [
        (0, "Realizadas", ("Realizadas", "Realizada")),
        (1, "No Realizadas", ("No Realizadas", "No Realizada")),
        (2, "En Curso", ("En Curso", "En-Curso")),
    ]

    FILAS_POR_PAGINA = 6

    def __init__(self, cli):
        self.cli = cli
        self.pagina_actual = 1

    def organizar_columnas(self, tareas):
        """
        Agrupa tareas por columna (0: Realizadas, 1: No Realizadas, 2: En Curso)
        ordenadas de más reciente a más vieja, y calcula totales y páginas.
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
            1,
            (max_tareas_en_columna + self.FILAS_POR_PAGINA - 1) // self.FILAS_POR_PAGINA,
        )

        return columnas, totales, total_paginas

    def ejecutar(self, obtener_tareas_callback):
        """Ejecuta el bucle interactivo de L-Task recibiendo una función que lee las tareas."""
        while True:
            tareas = obtener_tareas_callback()
            columnas, totales, total_paginas = self.organizar_columnas(tareas)

            if self.pagina_actual > total_paginas:
                self.pagina_actual = total_paginas

            self.cli.mostrar_cuadricula_tareas(
                columnas_ordenadas=columnas,
                totales_estatus=totales,
                pagina=self.pagina_actual,
                total_paginas=total_paginas,
                filas_por_pagina=self.FILAS_POR_PAGINA,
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
                    self.pagina_actual = nueva_pag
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
