class Personaje:
    def __init__(self, nombre):
        self._nombre = nombre
        self._nivel = 1
        self._salud_maxima = 100
        self._salud = 100 # Salud inicial base

    def recibir_dano(self, cantidad):
        self._salud -= cantidad
        if self._salud < 0:
            self._salud = 0
        print(f"{self._nombre} recibió {cantidad} de daño. Salud restante: {self._salud}")

    def curar(self, cantidad):
        """Aumenta la salud actual sin sobrepasar la salud máxima."""
        self._salud += cantidad
        if self._salud > self._salud_maxima:
            self._salud = self._salud_maxima
            print(f"✨ {self._nombre} se ha curado por completo. Salud: {self._salud}/{self._salud_maxima}")
        else:
            print(f"🧪 {self._nombre} se curó {cantidad} puntos. Salud actual: {self._salud}/{self._salud_maxima}")