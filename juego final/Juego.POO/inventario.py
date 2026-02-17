class Inventario:
    # SE CORRIGE: Debe llevar doble guion bajo
    def __init__(self):
        self.items = []

    def agregar_item(self, item):
        # Ahora self.items sí existirá y no dará AttributeError
        self.items.append(item)
        if hasattr(item, 'tipo'):
            print(f"[Inventario] Has guardado: {item.tipo}")
        elif hasattr(item, 'nombre'):
            print(f"[Inventario] Has guardado: {item.nombre}")
        elif isinstance(item, dict):
             print(f"[Inventario] Has guardado: {item.get('nombre')}")
        else:
            print(f"[Inventario] Has guardado un objeto nuevo.")

    def buscar_y_quitar(self, nombre_item):
        """Busca un objeto por nombre o tipo, lo devuelve y lo borra del inventario."""
        for item in self.items:
            nombre_actual = getattr(item, 'nombre', getattr(item, 'tipo', None))

            if nombre_actual and nombre_actual.lower() == nombre_item.lower():
                self.items.remove(item)
                return item
        return None

    def mostrar(self):
        print(f"\n🎒 Tienes {len(self.items)} objetos en el inventario.")
        for i, item in enumerate(self.items, 1):
            nombre = getattr(item, 'nombre', getattr(item, 'tipo', "Objeto Desconocido"))
            print(f"  {i}. {nombre}")