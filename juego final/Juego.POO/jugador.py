from personaje import Personaje
from inventario import Inventario
from arma import Arma
from escudo import Escudo   
from pocion import Pocion

class Jugador(Personaje): 
    def __init__(self, nombre, raza, id_db=None):
        super().__init__(nombre)
        self.raza = raza  
        self.id_db = id_db
        self.experiencia = 0
        self.inventario = Inventario() 
        
        # --- ESTADÍSTICAS BASADAS EN RAZA ---
        self._salud_maxima = raza.salud_base
        self._salud = self._salud_maxima
        self.ataque_base_raza = raza.ataque_base
        self.defensa_base_raza = raza.defensa_base
        
        self.arma_equipada = None 
        self.escudo_equipado = None

    def obtener_dano_ataque(self):
        # Ahora: Daño Base Raza + (Nivel - 1) * 2 + Arma
        # Así, a Nivel 1: 8 + (0) + 0 = 8.
        dano_progreso = (self._nivel - 1) * 2
        bonus_arma = self.arma_equipada.danio if self.arma_equipada else 0
        return self.ataque_base_raza + dano_progreso + bonus_arma
    
    def recibir_dano(self, cantidad):
        defensa_escudo = self.escudo_equipado.defensa if self.escudo_equipado else 0
        defensa_total = self.defensa_base_raza + defensa_escudo
        
        dano_real = max(0, cantidad - defensa_total)
        self._salud -= dano_real
        if self._salud < 0: self._salud = 0
        print(f"{self._nombre} recibió {dano_real} de daño real. HP: {self._salud}/{self._salud_maxima}")

    def __subir_nivel(self):
        """Aumenta el nivel y ajusta los límites de salud."""
        self.experiencia -= 100
        self._nivel += 1 
        
        # Aumentamos el tope máximo
        self._salud_maxima += 15 
        
        # Sincronizamos la salud actual con el nuevo tope (curación completa)
        self._salud = self._salud_maxima
        print(f"🎊 ¡Subiste al Nivel {self._nivel}! Tu salud máxima ahora es {self._salud_maxima}.")

    # (Los demás métodos guardar_partida, ganar_experiencia y usarObjeto permanecen igual)
    def guardar_partida(self, db_connection):
        if self.id_db is None: return
        db_connection.save_player_progress(
            player_id=self.id_db,
            nivel=self._nivel,
            experiencia=self.experiencia,
            salud=self._salud
        )
        print(">> ¡Partida guardada exitosamente!")

    def ganar_experiencia(self, puntos):
        self.experiencia += puntos
        print(f"{self._nombre} ganó {puntos} XP.")
        if self.experiencia >= 100:
            self.__subir_nivel()

    def usarObjeto(self, objeto):
        if objeto and hasattr(objeto, 'usar'):
            objeto.usar(self)
        else:
            print("❌ Este objeto no se puede usar.")