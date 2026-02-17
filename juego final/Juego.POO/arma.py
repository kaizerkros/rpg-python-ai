class Arma:
    def __init__(self, tipo, danio, municion=0):
        self.tipo = tipo      # En el UML se llama 'tipo'
        self.danio = danio
        self.municion = municion
        
    def __str__(self):
        return f"{self.tipo} (Dmg: {self.danio})"