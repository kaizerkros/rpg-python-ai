class Equipo:
    def __init__(self, nombre):
        self.nombre = nombre
        self.jugadores = [] # Jugador[0..*]

    def añadir_jugador(self, jugador):
        self.jugadores.append(jugador)