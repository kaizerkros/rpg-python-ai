class Raza:
    def __init__(self, nombre, salud_base, ataque_base, defensa_base, habilidades=None):
        self.nombre = nombre
        self.salud_base = salud_base
        self.ataque_base = ataque_base
        self.defensa_base = defensa_base
        self.habilidades = habilidades if habilidades else []

    @staticmethod
    def obtener_razas_disponibles():
        """Retorna las instancias de razas con sus estadísticas únicas."""
        return [
            # Raza(Nombre, Salud, Ataque, Defensa, Habilidades)
            Raza("Humano", 100, 5, 2, ["📜 Versatilidad", "🛡️ Determinación"]),
            Raza("Orco", 130, 8, 1, ["🪓 Furia", "💪 Resistencia"]),
            Raza("Elfo", 85, 6, 4, ["🏹 Agilidad", "✨ Conexión Arcana"])
        ]