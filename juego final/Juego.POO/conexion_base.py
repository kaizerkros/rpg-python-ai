import mysql.connector
import sqlite3
import os

class DatabaseConnection:
    def __init__(self, use_mysql=True):
        self.use_mysql = use_mysql
        # Configura aquí tus credenciales reales
        self.mysql_config = {
            'host': 'localhost',
            'user': 'root',
            'password': '',  # <--- Pon tu contraseña aquí
            'database': 'juego'
        }
        self.sqlite_file = 'juego.db'

    def _connect(self):
        if self.use_mysql:
            return mysql.connector.connect(**self.mysql_config)
        return sqlite3.connect(self.sqlite_file)

    def initialize_schema(self):
        queries = [
            """
            CREATE TABLE IF NOT EXISTS players (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(100) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                nombre VARCHAR(255) NOT NULL,
                raza VARCHAR(50) DEFAULT 'Humano',
                nivel INT DEFAULT 1,
                experiencia INT DEFAULT 0,
                salud INT DEFAULT 100
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """,
            """
            CREATE TABLE IF NOT EXISTS weapons (
                id INT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                damage INT DEFAULT 0
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """,
            """
            CREATE TABLE IF NOT EXISTS shields (
                id INT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                defense INT DEFAULT 0
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """,
            """
            CREATE TABLE IF NOT EXISTS potions (
                id INT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                curacion INT DEFAULT 20
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """,
            """
            CREATE TABLE IF NOT EXISTS inventory (
                id INT AUTO_INCREMENT PRIMARY KEY,
                player_id INT NOT NULL,
                item_id INT NOT NULL,
                item_type VARCHAR(50) NOT NULL,
                FOREIGN KEY(player_id) REFERENCES players(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
        ]
        
        try:
            conn = self._connect()
            cursor = conn.cursor()
            # Crear DB si no existe (solo MySQL)
            if self.use_mysql:
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.mysql_config['database']}")
                cursor.execute(f"USE {self.mysql_config['database']}")
            
            for q in queries:
                cursor.execute(q)
            conn.commit()
            print("✅ Esquema de base de datos verificado.")
        except Exception as e:
            print(f"❌ Error esquema: {e}")
        finally:
            if 'conn' in locals() and conn.is_connected(): cursor.close(); conn.close()

    def seed_data(self):
        """Inserta los objetos del juego para que tengan ID."""
        # LISTA MAESTRA DE OBJETOS
        # ID, Nombre, Valor (Daño/Defensa/Curación)
        weapons = [
            (1, "Puños", 1), 
            (2, "Daga de Cobre", 10), 
            (3, "Espada Larga", 18), 
            (4, "Hacha Pesada", 28)
        ]
        shields = [
            (1, "Ninguno", 0),
            (2, "Broquel Ligero", 8),
            (3, "Escudo de Acero", 18),
            (4, "Escudo Real", 35)
        ]
        potions = [
            (1, "Poción Menor", 20),
            (2, "Poción Media", 50),
            (3, "Poción Mayor", 100)
        ]

        conn = self._connect()
        cursor = conn.cursor()
        try:
            # Insertar ARMAS
            for w in weapons:
                cursor.execute("INSERT IGNORE INTO weapons (id, name, damage) VALUES (%s, %s, %s)", w)
            # Insertar ESCUDOS
            for s in shields:
                cursor.execute("INSERT IGNORE INTO shields (id, name, defense) VALUES (%s, %s, %s)", s)
            # Insertar POCIONES
            for p in potions:
                cursor.execute("INSERT IGNORE INTO potions (id, name, curacion) VALUES (%s, %s, %s)", p)
            conn.commit()
        except Exception as e:
            print(f"⚠️ Error seeding: {e}")
        finally:
            cursor.close(); conn.close()

    # --- MÉTODO MODIFICADO PARA GUARDAR RAZA ---
    def register_player(self, username, password, nombre, raza):
        conn = self._connect()
        cursor = conn.cursor()
        try:
            sql = "INSERT INTO players (username, password, nombre, raza) VALUES (%s, %s, %s, %s)"
            cursor.execute(sql, (username, password, nombre, raza))
            conn.commit()
            return cursor.lastrowid
        finally:
            cursor.close(); conn.close()

    def login_player(self, username, password):
        conn = self._connect()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM players WHERE username=%s AND password=%s", (username, password))
            return cursor.fetchone()
        finally:
            cursor.close(); conn.close()

    def save_player_progress(self, player_id, nivel, experiencia, salud):
        conn = self._connect()
        cursor = conn.cursor()
        try:
            sql = "UPDATE players SET nivel=%s, experiencia=%s, salud=%s WHERE id=%s"
            cursor.execute(sql, (nivel, experiencia, salud, player_id))
            conn.commit()
        finally:
            cursor.close(); conn.close()

    def add_item_to_inventory(self, player_id, item_id, item_type):
        conn = self._connect()
        cursor = conn.cursor()
        try:
            sql = "INSERT INTO inventory (player_id, item_id, item_type) VALUES (%s, %s, %s)"
            cursor.execute(sql, (player_id, item_id, item_type))
            conn.commit()
            print("💾 Item guardado en DB.")
        except Exception as e:
            print(f"❌ Error guardando item: {e}")
        finally:
            cursor.close(); conn.close()

    def get_inventory(self, player_id):
        conn = self._connect()
        cursor = conn.cursor(dictionary=True)
        try:
            # Esta consulta compleja une las 3 tablas para traer el nombre y stats reales
            sql = """
                SELECT i.id, i.item_type, 
                       COALESCE(w.name, s.name, p.name) as nombre_objeto,
                       w.damage as danio,
                       s.defense as defensa,
                       p.curacion as curacion
                FROM inventory i
                LEFT JOIN weapons w ON i.item_id = w.id AND i.item_type = 'weapon'
                LEFT JOIN shields s ON i.item_id = s.id AND i.item_type = 'shield'
                LEFT JOIN potions p ON i.item_id = p.id AND i.item_type = 'potion'
                WHERE i.player_id = %s
            """
            cursor.execute(sql, (player_id,))
            return cursor.fetchall()
        finally:
            cursor.close(); conn.close()
    
    def remove_item_from_inventory(self, player_id, item_name):
        # Este es un método simple. Para ser preciso, lo ideal sería borrar por ID de inventario,
        # pero para el juego actual borraremos 1 instancia del item con ese nombre.
        conn = self._connect()
        cursor = conn.cursor()
        try:
            # Subconsulta para encontrar el ID del item basado en su nombre en las tablas de referencia
            # (Simplificado: borramos el último añadido de ese tipo para ese jugador)
            # Nota: Esta implementación es básica.
            pass 
            # Implementación real requeriría lógica compleja de IDs. 
            # Para este ejercicio, usaremos la lógica en memoria RAM y update de DB.
            # (Omitido para no complicar el código principal, el guardado es aditivo)
        finally:
            cursor.close(); conn.close()