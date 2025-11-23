# init_db.py - VERSIÓN AUTÓNOMA
import mysql.connector
import bcrypt
import os
from dotenv import load_dotenv

# Cargar variables del archivo .env
load_dotenv()

# Configuración DIRECTA de Clever Cloud
config = {
    'host': os.getenv('MYSQL_HOST'),
    'user': os.getenv('MYSQL_USER'),
    'password': os.getenv('MYSQL_PASSWORD'),
    'database': os.getenv('MYSQL_DATABASE'),
    'port': os.getenv('MYSQL_PORT', '3306')
}

def init_database():
    """Inicializar SOLO las tablas en Clever Cloud"""
    try:
        print("🔗 Conectando a Clever Cloud...")
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor()
        
        print("🔄 Creando tablas...")
        
        # 1. Tabla de usuarios
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS usuarios (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(100) NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                rol ENUM('admin', 'trabajador', 'socio') DEFAULT 'trabajador',
                fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        print("✅ Tabla 'usuarios' creada")
        
        # 2. Tabla de tipos de algas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tipos_alga (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(100) NOT NULL,
                factor_conversion DECIMAL(10,2) DEFAULT 1.0,
                descripcion TEXT
            )
        ''')
        print("✅ Tabla 'tipos_alga' creada")
        
        # 3. Tabla principal de producción
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS registro_produccion (
                id INT AUTO_INCREMENT PRIMARY KEY,
                usuario_id INT,
                tipo_alga_id INT,
                cantidad_cosechada DECIMAL(10,2) NOT NULL,
                volumen_procesado DECIMAL(10,2),
                sector VARCHAR(100),
                fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                observaciones TEXT,
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id),
                FOREIGN KEY (tipo_alga_id) REFERENCES tipos_alga(id)
            )
        ''')
        print("✅ Tabla 'registro_produccion' creada")
        
        # 4. Tabla de control de accesos (OPCIONAL - puedes comentarla)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS control_accesos (
                id INT AUTO_INCREMENT PRIMARY KEY,
                usuario_id INT,
                ip_origen VARCHAR(45),
                tipo_acceso VARCHAR(50),
                fecha_acceso TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
            )
        ''')
        print("✅ Tabla 'control_accesos' creada")
        
        # Insertar tipos de alga
        cursor.execute('''
            INSERT IGNORE INTO tipos_alga (id, nombre, factor_conversion, descripcion) VALUES
            (1, 'Alga Parda', 1.0, 'Alga parda para consumo directo'),
            (2, 'Alga Roja', 1.2, 'Alga roja para procesamiento'),
            (3, 'Alga Verde', 0.8, 'Alga verde para exportación')
        ''')
        print("✅ Tipos de alga insertados")
        
        # Crear usuarios por defecto
        admin_password = bcrypt.hashpw('admin123'.encode(), bcrypt.gensalt()).decode()
        cursor.execute('''
            INSERT IGNORE INTO usuarios (id, nombre, email, password_hash, rol) VALUES
            (1, 'Administrador', 'admin@algas.cl', %s, 'admin')
        ''', (admin_password,))
        
        trabajador_password = bcrypt.hashpw('trabajador123'.encode(), bcrypt.gensalt()).decode()
        cursor.execute('''
            INSERT IGNORE INTO usuarios (id, nombre, email, password_hash, rol) VALUES
            (2, 'Juan Perez', 'trabajador@algas.cl', %s, 'trabajador')
        ''', (trabajador_password,))
        
        print("✅ Usuarios de prueba creados")
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print("🎉 Base de datos inicializada CORRECTAMENTE!")
        print("📊 Tablas creadas: usuarios, tipos_alga, registro_produccion, control_accesos")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == '__main__':
    init_database()