import sys
import random
import time
from conexion_base import DatabaseConnection
from jugador import Jugador 
from raza import Raza
from arma import Arma
from escudo import Escudo
from enemigo import Enemigo
from pocion import Pocion

# --- CATÁLOGO DE OBJETOS (Debe coincidir con seed_data de conexion_base) ---
# Formato: "Nombre": (ID_DB, Clase, Stat)
CATALOGO = {
    "Daga de Cobre":  (2, Arma, 10),
    "Espada Larga":   (3, Arma, 18),
    "Hacha Pesada":   (4, Arma, 28),
    "Broquel Ligero": (2, Escudo, 8),
    "Escudo de Acero":(3, Escudo, 18),
    "Escudo Real":    (4, Escudo, 35),
    "Poción Menor":   (1, Pocion, 20),
    "Poción Media":   (2, Pocion, 50),
    "Poción Mayor":   (3, Pocion, 100)
}

def limpiar_pantalla():
    print("\n" * 2) 

def mostrar_banner(texto):
    print("\n" + "="*40)
    print(f" {texto} ".center(40, " "))
    print("="*40)

def iniciar_juego():
    db = DatabaseConnection(use_mysql=True)
    try:
        db.initialize_schema()
        db.seed_data()
        print("✅ [Sistema] Base de datos sincronizada.")
    except Exception as e:
        print(f"❌ [Error] DB: {e}")
        return

    mostrar_banner("⚔️ AVENTURA RPG ⚔️")
    print(" 1. 🔑 Iniciar Sesión")
    print(" 2. 📝 Crear Personaje")
    opcion = input("\n>> Selecciona una opción: ")

    usuario_id, datos_pj = None, None
    raza_seleccionada = None

    if opcion == "2":
        mostrar_banner("📝 REGISTRO")
        u, p, n = input("👤 Usuario: "), input("🔐 Pass: "), input("🛡️ Nombre Personaje: ")
        
        print("\n🌿 Selecciona tu Raza:")
        razas = Raza.obtener_razas_disponibles()
        for idx, r in enumerate(razas):
            print(f" {idx + 1}. {r.nombre} (❤️ HP: {r.salud_base} | ⚔️ ATK: {r.ataque_base} | 🛡️ DEF: {r.defensa_base})")
        
        try:
            r_idx = int(input("\n>> Escoge el número de tu raza: ")) - 1
            raza_seleccionada = razas[r_idx] if 0 <= r_idx < len(razas) else razas[0]
        except:
            raza_seleccionada = razas[0]
        
        try:
            # AHORA PASAMOS LA RAZA AL REGISTRO
            usuario_id = db.register_player(u, p, n, raza_seleccionada.nombre)
            datos_pj = {"nombre": n, "nivel": 1, "salud": raza_seleccionada.salud_base, "experiencia": 0}
            print(f"\n✨ ¡Héroe {raza_seleccionada.nombre} registrado!")
            
            # Regalo inicial: 3 Pociones Menores (ID 1)
            for _ in range(3):
                db.add_item_to_inventory(usuario_id, item_id=1, item_type='potion')
        except ValueError as e:
            print(f"⚠️ {e}"); return

    elif opcion == "1":
        mostrar_banner("🔑 LOGIN")
        u, p = input("👤 Usuario: "), input("🔐 Pass: ")
        datos_pj = db.login_player(u, p)
        if datos_pj: 
            usuario_id = datos_pj['id']
            # RECUPERAMOS LA RAZA DE LA BASE DE DATOS
            nombre_raza_db = datos_pj.get('raza', 'Humano')
            # Buscamos el objeto Raza que coincida con el nombre
            raza_encontrada = next((r for r in Raza.obtener_razas_disponibles() if r.nombre == nombre_raza_db), None)
            raza_seleccionada = raza_encontrada if raza_encontrada else Raza.obtener_razas_disponibles()[0]
            
            print(f"\n✅ Bienvenido de vuelta, {datos_pj['nombre']}!")
        else: 
            print("❌ Credenciales incorrectas."); return
    else: return

    # Instanciar jugador
    player = Jugador(datos_pj['nombre'], raza_seleccionada, id_db=usuario_id)
    player._nivel = datos_pj['nivel']
    player.experiencia = datos_pj['experiencia']
    player._salud_maxima = raza_seleccionada.salud_base + ((player._nivel - 1) * 15)
    player._salud = min(datos_pj['salud'], player._salud_maxima)

    # --- CARGAR INVENTARIO Y AUTO-EQUIPAR ---
    items_db = db.get_inventory(usuario_id)
    if items_db:
        print(f"🎒 Cargando {len(items_db)} objetos...")
    
    for item in items_db:
        nombre = item['nombre_objeto']
        if not nombre: continue 
        
        obj_creado = None
        
        if item['item_type'] == 'weapon':
            obj_creado = Arma(nombre, item['danio'])
            # Auto-equipar si es mejor
            if not player.arma_equipada or obj_creado.danio > player.arma_equipada.danio:
                player.arma_equipada = obj_creado
                
        elif item['item_type'] == 'shield':
            obj_creado = Escudo(nombre, item['defensa'])
            # Auto-equipar si es mejor
            if not player.escudo_equipado or obj_creado.defensa > player.escudo_equipado.defensa:
                player.escudo_equipado = obj_creado
                
        elif item['item_type'] == 'potion':
            obj_creado = Pocion(nombre, item['curacion'])
        
        if obj_creado:
            player.inventario.agregar_item(obj_creado)

    def explorar_y_pelear():
        nombres = ["Goblin Maligno", "Orco Furioso", "Esqueleto Errante", "Lobo Alfa", "Bandido Sombrío"]
        enemigo = Enemigo(random.choice(nombres), player._nivel)
        mostrar_banner(f"⚠️ ¡ENEMIGO: {enemigo.nombre.upper()}!")

        while enemigo.esta_vivo() and player._salud > 0:
            print(f"\n📊 {player._nombre} ({player.raza.nombre}): {player._salud}/{player._salud_maxima} HP ❤️ | 👾 {enemigo.nombre}: {enemigo.salud} HP")
            input(" ⚔️ [Presiona ENTER para ATACAR]") 
            
            dano_atq = player.obtener_dano_ataque()
            print(f"⚔️ ¡Atacas a {enemigo.nombre} e infliges {dano_atq} de daño!")
            enemigo.recibir_dano(dano_atq)
            
            if enemigo.esta_vivo():
                time.sleep(0.4)
                enemigo.atacar(player)
                if player._salud <= 0: 
                    mostrar_banner("💀 HAS SIDO DERROTADO")
                    sys.exit()

        if player._salud > 0:
            print(f"\n🏆 ¡VICTORIA!")
            player.ganar_experiencia(35)
            
            # --- LÓGICA DE BOTÍN SINCRONIZADA ---
            if random.random() < 0.65:
                # Seleccionar aleatoriamente un nombre del catálogo
                nombre_drop = random.choice(list(CATALOGO.keys()))
                info = CATALOGO[nombre_drop]
                
                # Desempaquetar info del catálogo
                id_db_item, ClaseObj, stat = info
                
                # Determinar tipo para la DB string
                tipo_db = 'weapon'
                if issubclass(ClaseObj, Escudo): tipo_db = 'shield'
                elif issubclass(ClaseObj, Pocion): tipo_db = 'potion'
                
                # Crear objeto en RAM
                nuevo_item = ClaseObj(nombre_drop, stat)
                player.inventario.agregar_item(nuevo_item)
                
                # GUARDAR EN BASE DE DATOS
                db.add_item_to_inventory(usuario_id, id_db_item, tipo_db)
                
                print(f"\n🎁 ¡Encontraste: {nombre_drop}!")
            
            player.guardar_partida(db)

    def menu_equipar():
        mostrar_banner("⚙️ ARMERÍA")
        print(" 1. ⚔️ Equipar Arma\n 2. 🛡️ Equipar Escudo\n 3. 🔙 Volver")
        op = input("\n>> ")
        if op == "1":
            validos = [i for i in player.inventario.items if isinstance(i, Arma)]
            if not validos: print("❌ No tienes armas."); return
            for idx, i in enumerate(validos): print(f" {idx+1}. ⚔️ {i.tipo} [+{i.danio} ATK]")
            try:
                player.arma_equipada = validos[int(input(">> Selecciona: "))-1]
                print(f"✅ Equipado: {player.arma_equipada.tipo}")
            except: pass
        elif op == "2":
            validos = [i for i in player.inventario.items if isinstance(i, Escudo)]
            if not validos: print("❌ No tienes escudos."); return
            for idx, i in enumerate(validos): print(f" {idx+1}. 🛡️ {i.tipo} [+{i.defensa} DEF]")
            try:
                player.escudo_equipado = validos[int(input(">> Selecciona: "))-1]
                print(f"✅ Equipado: {player.escudo_equipado.tipo}")
            except: pass

    # Bucle Principal
    while True:
        print(f"\n{' '*5}👑 {player._nombre.upper()} ({player.raza.nombre}) | ⭐ Nivel: {player._nivel} | ❤️ HP: {player._salud}/{player._salud_maxima}")
        print(f"{' '*5}⚔️ Arma: {player.arma_equipada.tipo if player.arma_equipada else 'Puños'} | 🛡️ Escudo: {player.escudo_equipado.tipo if player.escudo_equipado else 'Ninguno'}")
        
        print("\n" + "—"*40)
        print(" 1. 🧭 Explorar y Pelear")
        print(" 2. 🎒 Ver Inventario")
        print(" 3. ⚙️ Gestionar Equipo")
        print(" 4. 🚪 Salir")
        print("—"*40)
        
        acc = input(">> ¿Qué deseas hacer?: ")
        
        if acc == "1": 
            explorar_y_pelear()
        elif acc == "2": 
            player.inventario.mostrar()
            items = player.inventario.items
            if items:
                print("\n A. 🧪 Usar Poción\n B. 🗑️ Descartar\n C. 🔙 Volver")
                sub = input(">> ").upper()
                if sub == "A":
                    pociones = [it for it in items if isinstance(it, Pocion)]
                    if pociones:
                        p = pociones[0]
                        if player._salud < player._salud_maxima:
                            player.inventario.buscar_y_quitar(p.nombre)
                            player.usarObjeto(p)
                            player.guardar_partida(db)
                        else: print("✨ Ya tienes la salud al máximo.")
                    else: print("❌ No tienes pociones.")
                elif sub == "B":
                    # Nota: El descarte aquí solo borra de RAM, requeriría un método remove en DB
                    try:
                        idx = int(input(">> Número a descartar: ")) - 1
                        player.inventario.items.pop(idx)
                        print("🗑️ Descartado (de la sesión actual).")
                    except: pass
        elif acc == "3": menu_equipar()
        elif acc == "4": break

if __name__ == "__main__":
    iniciar_juego()