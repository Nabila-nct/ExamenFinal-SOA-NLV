import logging
import os
import sys
from urllib.parse import urlparse
from spyne import Application, rpc, ServiceBase, Unicode, Array
from spyne.protocol.soap import Soap11
from spyne.server.wsgi import WsgiApplication
import mysql.connector
from wsgiref.simple_server import make_server
from dotenv import load_dotenv

# Carga variables de un archivo .env local si existe
load_dotenv()

# --- CONFIGURACIÓN DE CONEXIÓN (Railway) ---
def get_db_config():
    """Construye la configuración de conexión leyendo variables de entorno.

    Busca múltiples nombres comunes que usan distintas plataformas (Railway, ClearDB,
    variables con o sin guión bajo, MYSQL_URL, DATABASE_URL, etc.).
    """
    # Variables URL que suelen contener todo en una sola cadena
    candidates = [
        os.getenv('MYSQL_PUBLIC_URL'),
        os.getenv('MYSQL_URL'),
        os.getenv('DATABASE_URL'),
        os.getenv('CLEARDB_DATABASE_URL'),
        os.getenv('MYSQLDATABASE_URL'),
    ]
    for public in candidates:
        if public:
            try:
                parsed = urlparse(public)
                return {
                    'host': parsed.hostname,
                    'port': parsed.port or 3306,
                    'user': parsed.username,
                    'password': parsed.password,
                    'database': parsed.path.lstrip('/') if parsed.path else os.getenv('MYSQL_DATABASE') or os.getenv('MYSQLDATABASE') or ''
                }
            except Exception:
                # si falla el parseo, seguimos al siguiente candidato
                pass

    # Nombres individuales (con variantes comunes)
    host = os.getenv('MYSQLHOST') or os.getenv('MYSQL_HOST') or os.getenv('DB_HOST') or os.getenv('HOST')
    port = os.getenv('MYSQLPORT') or os.getenv('MYSQL_PORT') or os.getenv('DB_PORT')
    user = os.getenv('MYSQLUSER') or os.getenv('MYSQL_USER') or os.getenv('DB_USER') or os.getenv('USER')
    password = os.getenv('MYSQLPASSWORD') or os.getenv('MYSQL_PASSWORD') or os.getenv('DB_PASSWORD') or os.getenv('MYSQL_ROOT_PASSWORD')
    database = os.getenv('MYSQLDATABASE') or os.getenv('MYSQL_DATABASE') or os.getenv('DB_DATABASE') or os.getenv('DATABASE')

    return {
        'host': host or 'roundhouse.proxy.rlwy.net',
        'port': int(port) if port and str(port).isdigit() else 3306,
        'user': user or 'root',
        'password': password or '',
        'database': database or 'railway'
    }

DB_CONFIG = get_db_config()

def test_db_connection(timeout=5):
    """Intenta conectarse a la base de datos usando DB_CONFIG.
    Devuelve True si la conexión fue exitosa, False en caso contrario.
    """
    safe = {
        'host': DB_CONFIG.get('host'),
        'port': DB_CONFIG.get('port'),
        'user': DB_CONFIG.get('user'),
        'database': DB_CONFIG.get('database'),
        'password': '***' if DB_CONFIG.get('password') else ''
    }
    print(f"Comprobando conexión MySQL -> host={safe['host']} port={safe['port']} user={safe['user']} database={safe['database']}")
    try:
        conn = mysql.connector.connect(**DB_CONFIG, connection_timeout=timeout)
        conn.close()
        print("✅ Conexión a la base de datos: EXITOSA")
        return True
    except Exception as e:
        print(f"❌ No fue posible conectar a la base de datos: {e}")
        return False

# Inicialización de Tabla 'alumnos' (Requisito Examen)
def inicializar_db():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        sql = """
        CREATE TABLE IF NOT EXISTS alumnos (
            id INT AUTO_INCREMENT PRIMARY KEY,
            nombre VARCHAR(100),
            matricula VARCHAR(20) UNIQUE
        );
        """
        cursor.execute(sql)
        conn.commit()
        cursor.close()
        conn.close()
        print("✅ Tabla 'alumnos' verificada en Railway.")
    except Exception as e:
        print(f"⚠️ Error DB (puede que no esté lista): {e}")

class AlumnosService(ServiceBase):
    
    # 1. Registrar Alumno
    @rpc(Unicode, Unicode, _returns=Unicode)
    def registrar_alumno(ctx, nombre, matricula):
        try:
            conn = mysql.connector.connect(**DB_CONFIG)
            cursor = conn.cursor()
            sql = "INSERT INTO alumnos (nombre, matricula) VALUES (%s, %s)"
            cursor.execute(sql, (nombre, matricula))
            conn.commit()
            return f"Éxito: Alumno {nombre} registrado."
        except mysql.connector.Error as err:
            return f"Error BD: {err}"
        finally:
            if 'conn' in locals() and conn.is_connected(): conn.close()

    # 2. Eliminar Lista de Alumnos
    # Requisito: "Primero consultar... y posteriormente eliminar"
    @rpc(Array(Unicode), _returns=Array(Unicode))
    def eliminar_alumnos(ctx, lista_matriculas):
        resultados = []
        conn = None
        try:
            conn = mysql.connector.connect(**DB_CONFIG)
            cursor = conn.cursor()
            
            for mat in lista_matriculas:
                # Paso A: Consultar
                cursor.execute("SELECT id FROM alumnos WHERE matricula = %s", (mat,))
                existe = cursor.fetchone()
                
                if existe:
                    # Paso B: Eliminar
                    cursor.execute("DELETE FROM alumnos WHERE matricula = %s", (mat,))
                    conn.commit()
                    resultados.append(f"{mat}: Eliminado.")
                else:
                    resultados.append(f"{mat}: No encontrado.")
            
            return resultados
        except Exception as e:
            return [f"Error general: {str(e)}"]
        finally:
            if conn and conn.is_connected(): conn.close()

application = Application(
    [AlumnosService], 
    tns='uni.veracruzana.soap',
    in_protocol=Soap11(validator='lxml'), 
    out_protocol=Soap11()
)

wsgi_application = WsgiApplication(application)

if __name__ == '__main__':
    # CLI helpers: permitir ejecutar sólo la creación de la tabla o la prueba de conexión
    if '--create-table' in sys.argv:
        print("Modo: crear/verificar tabla 'alumnos' (solo).")
        inicializar_db()
        sys.exit(0)

    if '--test-db' in sys.argv:
        print("Modo: prueba de conexión a la base de datos (solo).")
        ok = test_db_connection()
        sys.exit(0 if ok else 2)

    if '--help' in sys.argv or '-h' in sys.argv:
        print("Opciones:\n  --create-table   Crear/verificar tabla 'alumnos' y salir\n  --test-db        Probar conexión a la BD y salir\n  (sin flags)      Inicia el servidor SOAP")
        sys.exit(0)

    # Primero intentamos comprobar la conexión para dar feedback rápido
    ok = test_db_connection()
    if ok:
        inicializar_db()
    else:
        print("Continuando sin inicializar la tabla (falló la conexión). Revisa las variables de entorno o la configuración de red.")

    # Intentar bindear en un puerto libre en el rango [PORT, PORT+9]
    start_port = int(os.getenv('PORT', 8003))
    max_tries = 10
    server = None
    used_port = None
    for i in range(max_tries):
        try_port = start_port + i
        try:
            server = make_server('0.0.0.0', try_port, wsgi_application)
            used_port = try_port
            break
        except OSError as e:
            # Si el puerto está en uso, intentamos el siguiente
            if getattr(e, 'errno', None) == 48 or 'Address already in use' in str(e):
                print(f"Puerto {try_port} en uso, intentando {try_port + 1}...")
                continue
            else:
                # Otros errores los re-lanzamos
                raise

    if server is None:
        raise OSError(f"No se pudo bindear a ningún puerto en el rango {start_port}-{start_port+max_tries-1}")

    print(f"🚀 Servidor SOAP corriendo en puerto {used_port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Servidor detenido por el usuario")