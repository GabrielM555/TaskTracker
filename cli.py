class CLI:
    """Interfaz"""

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
        comandos = [
            ("N-Task", "Crear una nueva tarea"),
            ("L-Task", "Ver la lista de tareas"),
            ("Close", "Cerrar el script"),
        ]

        ancho_cmd = max(len(cmd) for cmd, _ in comandos) + 2
        ancho_desc = max(len(desc) for _, desc in comandos) + 2
        linea_sup = f"+{'-' * (ancho_cmd + 2)}+{'-' * (ancho_desc + 2)}+"

        print(linea_sup)
        for cmd, desc in comandos:
            print(f"| {cmd:<{ancho_cmd}} | {desc:<{ancho_desc}} |")
        print(linea_sup)
        print()
