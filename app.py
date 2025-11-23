from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import mysql.connector
import bcrypt
from datetime import datetime, timedelta
import json
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

def get_db_connection():
    """Conexión a Clever Cloud MySQL"""
    try:
        conn = mysql.connector.connect(
            host=Config.MYSQL_HOST,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD,
            database=Config.MYSQL_DATABASE,
            port=Config.MYSQL_PORT
        )
        return conn
    except mysql.connector.Error as e:
        print(f"Error de conexión: {e}")
        return None

def init_database():
    """Inicializar base de datos con tablas y datos de prueba"""
    conn = get_db_connection()
    if not conn:
        return False
    
    cursor = conn.cursor()
    
    try:
        # Tabla de usuarios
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
        
        # Tabla de tipos de algas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tipos_alga (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(100) NOT NULL,
                factor_conversion DECIMAL(10,2) DEFAULT 1.0,
                descripcion TEXT
            )
        ''')
        
        # Tabla principal de producción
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
        
        # Insertar tipos de alga
        cursor.execute('''
            INSERT IGNORE INTO tipos_alga (id, nombre, factor_conversion, descripcion) VALUES
            (1, 'Alga Parda', 1.0, 'Alga parda para consumo directo'),
            (2, 'Alga Roja', 1.2, 'Alga roja para procesamiento'),
            (3, 'Alga Verde', 0.8, 'Alga verde para exportación')
        ''')
        
        # Crear usuario administrador por defecto
        admin_password = bcrypt.hashpw('admin123'.encode(), bcrypt.gensalt()).decode()
        cursor.execute('''
            INSERT IGNORE INTO usuarios (id, nombre, email, password_hash, rol) VALUES
            (1, 'Administrador', 'admin@algas.cl', %s, 'admin')
        ''', (admin_password,))
        
        # Crear usuario trabajador
        trabajador_password = bcrypt.hashpw('trabajador123'.encode(), bcrypt.gensalt()).decode()
        cursor.execute('''
            INSERT IGNORE INTO usuarios (id, nombre, email, password_hash, rol) VALUES
            (2, 'Juan Perez', 'trabajador@algas.cl', %s, 'trabajador')
        ''', (trabajador_password,))
        
        conn.commit()
        print("✅ Base de datos inicializada correctamente")
        return True
        
    except mysql.connector.Error as e:
        print(f"❌ Error inicializando BD: {e}")
        return False
    finally:
        cursor.close()
        conn.close()

# Routes
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        conn = get_db_connection()
        if not conn:
            flash('Error de conexión a la base de datos', 'danger')
            return render_template('login.html')
        
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM usuarios WHERE email = %s', (email,))
        user = cursor.fetchone()
        
        if user and bcrypt.checkpw(password.encode(), user['password_hash'].encode()):
            session['user_id'] = user['id']
            session['user_nombre'] = user['nombre']
            session['user_email'] = user['email']
            session['user_rol'] = user['rol']
            
            # Registrar acceso
            cursor.execute(
                'INSERT INTO control_accesos (usuario_id, ip_origen, tipo_acceso) VALUES (%s, %s, %s)',
                (user['id'], request.remote_addr, 'login_exitoso')
            )
            conn.commit()
            
            flash(f'¡Bienvenido {user["nombre"]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Credenciales inválidas', 'danger')
        
        cursor.close()
        conn.close()
    
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    if not conn:
        flash('Error de conexión a la base de datos', 'danger')
        return render_template('dashboard.html')
    
    cursor = conn.cursor(dictionary=True)
    
    # Estadísticas para el dashboard
    if session['user_rol'] == 'admin':
        # Total de registros
        cursor.execute('SELECT COUNT(*) as total FROM registro_produccion')
        total_registros = cursor.fetchone()['total']
        
        # Producción última semana
        cursor.execute('''
            SELECT SUM(cantidad_cosechada) as total_cosechado 
            FROM registro_produccion 
            WHERE fecha_registro >= DATE_SUB(NOW(), INTERVAL 7 DAY)
        ''')
        produccion_semanal = cursor.fetchone()['total_cosechado'] or 0
        
        # Últimos registros
        cursor.execute('''
            SELECT rp.*, u.nombre as trabajador, ta.nombre as tipo_alga
            FROM registro_produccion rp
            JOIN usuarios u ON rp.usuario_id = u.id
            JOIN tipos_alga ta ON rp.tipo_alga_id = ta.id
            ORDER BY rp.fecha_registro DESC LIMIT 5
        ''')
        ultimos_registros = cursor.fetchall()
        
    else:
        # Para trabajadores, solo sus registros
        cursor.execute('''
            SELECT COUNT(*) as total 
            FROM registro_produccion 
            WHERE usuario_id = %s
        ''', (session['user_id'],))
        total_registros = cursor.fetchone()['total']
        
        cursor.execute('''
            SELECT SUM(cantidad_cosechada) as total_cosechado 
            FROM registro_produccion 
            WHERE usuario_id = %s AND fecha_registro >= DATE_SUB(NOW(), INTERVAL 7 DAY)
        ''', (session['user_id'],))
        produccion_semanal = cursor.fetchone()['total_cosechado'] or 0
        
        cursor.execute('''
            SELECT rp.*, ta.nombre as tipo_alga
            FROM registro_produccion rp
            JOIN tipos_alga ta ON rp.tipo_alga_id = ta.id
            WHERE rp.usuario_id = %s
            ORDER BY rp.fecha_registro DESC LIMIT 5
        ''', (session['user_id'],))
        ultimos_registros = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('dashboard.html',
                         total_registros=total_registros,
                         produccion_semanal=produccion_semanal,
                         ultimos_registros=ultimos_registros)

@app.route('/registro', methods=['GET', 'POST'])
def registro_produccion():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if session['user_rol'] not in ['admin', 'trabajador']:
        flash('No tienes permisos para esta acción', 'danger')
        return redirect(url_for('dashboard'))
    
    conn = get_db_connection()
    if not conn:
        flash('Error de conexión a la base de datos', 'danger')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        tipo_alga_id = request.form['tipo_alga_id']
        cantidad_cosechada = request.form['cantidad_cosechada']
        volumen_procesado = request.form.get('volumen_procesado', 0)
        sector = request.form['sector']
        observaciones = request.form.get('observaciones', '')
        
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO registro_produccion 
                (usuario_id, tipo_alga_id, cantidad_cosechada, volumen_procesado, sector, observaciones)
                VALUES (%s, %s, %s, %s, %s, %s)
            ''', (session['user_id'], tipo_alga_id, cantidad_cosechada, volumen_procesado, sector, observaciones))
            
            conn.commit()
            flash('Registro de producción guardado exitosamente!', 'success')
            
        except mysql.connector.Error as e:
            flash(f'Error al guardar registro: {e}', 'danger')
        
        cursor.close()
        conn.close()
        return redirect(url_for('dashboard'))
    
    # GET - Mostrar formulario
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM tipos_alga')
    tipos_alga = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('registro_produccion.html', tipos_alga=tipos_alga)

@app.route('/reportes')
def reportes():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if session['user_rol'] not in ['admin', 'socio']:
        flash('No tienes permisos para ver reportes', 'danger')
        return redirect(url_for('dashboard'))
    
    conn = get_db_connection()
    if not conn:
        flash('Error de conexión a la base de datos', 'danger')
        return render_template('reportes.html')
    
    cursor = conn.cursor(dictionary=True)
    
    # Reporte de producción por tipo de alga
    cursor.execute('''
        SELECT ta.nombre, 
               SUM(rp.cantidad_cosechada) as total_cosechado,
               SUM(rp.volumen_procesado) as total_volumen,
               COUNT(rp.id) as total_registros
        FROM registro_produccion rp
        JOIN tipos_alga ta ON rp.tipo_alga_id = ta.id
        GROUP BY ta.id, ta.nombre
    ''')
    reporte_tipos = cursor.fetchall()
    
    # Producción por semana
    cursor.execute('''
        SELECT 
            YEARWEEK(fecha_registro) as semana,
            SUM(cantidad_cosechada) as total_cosechado,
            SUM(volumen_procesado) as total_volumen
        FROM registro_produccion
        GROUP BY YEARWEEK(fecha_registro)
        ORDER BY semana DESC
        LIMIT 8
    ''')
    reporte_semanas = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('reportes.html',
                         reporte_tipos=reporte_tipos,
                         reporte_semanas=reporte_semanas)

@app.route('/api/produccion-semanal')
def api_produccion_semanal():
    """API para gráficos"""
    if 'user_id' not in session:
        return jsonify({'error': 'No autorizado'}), 401
    
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Error de conexión'}), 500
    
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute('''
        SELECT 
            DATE(fecha_registro) as fecha,
            SUM(cantidad_cosechada) as total
        FROM registro_produccion
        WHERE fecha_registro >= DATE_SUB(NOW(), INTERVAL 30 DAY)
        GROUP BY DATE(fecha_registro)
        ORDER BY fecha
    ''')
    
    datos = cursor.fetchall()
    cursor.close()
    conn.close()
    
    return jsonify(datos)

@app.route('/logout')
def logout():
    session.clear()
    flash('Sesión cerrada correctamente', 'info')
    return redirect(url_for('login'))

if __name__ == '__main__':
    # Inicializar base de datos al iniciar
    print("🔄 Inicializando base de datos...")
    if init_database():
        print("✅ Aplicación lista para ejecutar")
        app.run(debug=True, host='0.0.0.0', port=5000)
    else:
        print("❌ Error al inicializar la base de datos")