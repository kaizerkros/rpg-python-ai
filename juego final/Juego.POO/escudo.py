class Escudo:
    def __init__(self, tipo, defensa):
        self.tipo = tipo
        self.defensa = defensa

    def __str__(self):
        return f"{self.tipo} (+{self.defensa} Def)"