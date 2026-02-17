class Pocion:
    def __init__(self, nombre, puntos_curacion):
        self.nombre = nombre
        self.tipo = nombre  # Fundamental para que no salga "Desconocido"
        self.puntos_curacion = puntos_curacion

    def usar(self, personaje):
        print(f"🧪 Usando {self.nombre}...")
        personaje.curar(self.puntos_curacion)