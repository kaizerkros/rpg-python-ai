import random

class Enemigo:
    # EL ERROR ESTABA AQUÍ: Debe ser __init__
    def __init__(self, nombre, nivel):
        self.nombre = nombre
        self.nivel = nivel
        self.salud = 30 + (nivel * 10) # Salud base + bonus por nivel
        self.dano_base = 2 + (nivel * 2)

    def esta_vivo(self):
        return self.salud > 0

    def atacar(self, jugador):
        # Calculamos el daño aleatorio (mínimo 1)
        damage = max(1, random.randint(self.dano_base - 2, self.dano_base + 2))
        print(f"⚠️ {self.nombre} te ataca y te hace {damage} de daño.")
        
        # Llamamos al método recibir_dano del jugador
        jugador.recibir_dano(damage) 
        return damage

    def recibir_dano(self, cantidad):
        self.salud -= cantidad
        if self.salud < 0: 
            self.salud = 0