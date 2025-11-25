 Sistema de Gestion de Algas

 Descripcion del Proyecto

Sistema web para la gestion de produccion de algas marinas. Permite el registro digital de cosechas, control de usuarios por roles y generacion de reportes. Desarrollado para empresas del rubro acuicultura que necesitan digitalizar sus procesos manuales.

 Caracteristicas Principales

- Autenticacion de usuarios con roles (Administrador, Trabajador)
- Registro de produccion diaria de algas
- Base de datos MySQL en la nube (Clever Cloud)
- Generacion de reportes de produccion
- Interfaz web responsive
- Sistema de seguridad con hash de contraseñas

 Tecnologias Utilizadas

 Backend
- Python 3.x
- Flask (Framework web)
- MySQL Connector
- Bcrypt (Encriptacion)

 Frontend
- HTML5
- CSS3
- Bootstrap 5
- JavaScript

 Base de Datos
- MySQL en Clever Cloud
- Tablas: usuarios, tipos_alga, registro_produccion


 Instalacion y Configuracion

 Prerequisitos
- Python 3.8 o superior
- Cuenta en Clever Cloud para base de datos MySQL
- Git 

 Pasos de Instalacion

1. Clonar o descargar el proyecto
2. Crear entorno virtual:  
3. Instalar dependencias:   
4. Configurar base de datos:
     
5. Ejecutar la aplicacion:
   
   python app_completo.py
   
6. Abrir navegador en: http://localhost:5000

 Usuarios de Prueba

El sistema incluye usuarios preconfigurados:

- Administrador:
  Email: admin@algas.cl
  Password: admin123

- Trabajador:
  Email: trabajador@algas.cl  
  Password: trabajador123

 Funcionalidades

 Para Administradores
- Ver dashboard con estadisticas generales
- Gestionar usuarios (pendiente de implementar)
- Generar reportes completos de produccion
- Ver todos los registros del sistema

 Para Trabajadores
- Registrar produccion diaria de algas
- Ver su historial de registros
- Acceder desde dispositivos moviles

 Flujos Principales

1. Login con credenciales
2. Dashboard segun rol de usuario
3. Registro de produccion (solo trabajadores)
4. Visualizacion de reportes (solo administradores)
5. Logout del sistema

 Base de Datos

 Estructura de Tablas

- usuarios: Gestion de usuarios y roles
- tipos_alga: Catalogo de tipos de algas
- registro_produccion: Registros diarios de produccion

 Modelo de Datos

usuarios:
- id, nombre, email, password_hash, rol, fecha_creacion

tipos_alga:
- id, nombre, factor_conversion, descripcion

registro_produccion:
- id, usuario_id, tipo_alga_id, cantidad_cosechada, volumen_procesado, sector, fecha_registro, observaciones

 Pruebas del Sistema

El proyecto incluye suite de pruebas automatizadas:


python test_app.py


Las pruebas cubren:
- Conexion a base de datos
- Login de usuarios
- Control de acceso
- Registro de produccion
- Generacion de reportes
- Logout del sistema

 Seguridad Implementada

- Hash de contraseñas con bcrypt
- Validacion de entradas en formularios
- Control de sesiones
- Proteccion de rutas por roles
- Manejo de errores controlado


 Mantenimiento

 Respaldos
- Configurar respaldos automaticos en Clever Cloud
- Mantener respaldo de archivos de configuracion

 Licencia

Proyecto desarrollado para fines academicos y de evaluacion.
