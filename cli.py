class CLI:
    """Interfaz de línea de comandos para el Task Tracker."""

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
