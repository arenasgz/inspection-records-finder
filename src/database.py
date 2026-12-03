# ============================================================
# DATABASE.PY
# INSPECTION RECORDS FINDER
# ============================================================

import sqlite3
from pathlib import Path

# ============================================================
# CONFIG
# ============================================================

DATA_DIR = Path("data")

DATA_DIR.mkdir(
    exist_ok=True
)

DB_PATH = DATA_DIR / "inspection_records.db"

# ============================================================
# CONEXION
# ============================================================

def get_connection():

    conn = sqlite3.connect(
        DB_PATH
    )

    conn.row_factory = sqlite3.Row

    return conn

# ============================================================
# CREAR BASE DE DATOS
# ============================================================

def crear_bd():

    conn = get_connection()

    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS archivos(

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            sap TEXT,

            equipo_id TEXT,

            origen TEXT,

            tipo_documento TEXT,

            archivo TEXT,

            extension TEXT,

            carpeta TEXT,

            ruta_completa TEXT,

            ruta_upper TEXT,

            fecha_creacion TEXT,

            fecha_modificacion TEXT,

            fecha_indexado TEXT

        )
        """
    )

    conn.commit()

    conn.close()

# ============================================================
# CREAR INDICES
# ============================================================

def crear_indices():

    conn = get_connection()

    cur = conn.cursor()

    cur.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_ruta
        ON archivos(ruta_upper)
        """
    )

    cur.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_archivo
        ON archivos(archivo)
        """
    )

    cur.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_tipo
        ON archivos(tipo_documento)
        """
    )

    cur.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_origen
        ON archivos(origen)
        """
    )

    conn.commit()

    conn.close()

# ============================================================
# LIMPIAR INDICE
# ============================================================

def limpiar_indice():

    conn = get_connection()

    cur = conn.cursor()

    cur.execute(
        """
        DELETE FROM archivos
        """
    )

    conn.commit()

    conn.close()

# ============================================================
# INSERTAR ARCHIVO
# ============================================================

def insertar_archivo(

        sap,
        equipo_id,
        origen,
        tipo_documento,
        archivo,
        extension,
        carpeta,
        ruta_completa,
        fecha_creacion,
        fecha_modificacion

):

    conn = get_connection()

    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO archivos(

            sap,
            equipo_id,
            origen,
            tipo_documento,
            archivo,
            extension,
            carpeta,
            ruta_completa,
            ruta_upper,
            fecha_creacion,
            fecha_modificacion,
            fecha_indexado

        )

        VALUES(

            ?,?,?,?,?,?,
            ?,?,?,?,?,?

        )
        """,

        (

            sap,
            equipo_id,
            origen,
            tipo_documento,
            archivo,
            extension,
            carpeta,
            ruta_completa,
            ruta_completa.upper(),
            fecha_creacion,
            fecha_modificacion,
            str(__import__("datetime").datetime.now())

        )

    )

    conn.commit()

    conn.close()

# ============================================================
# INSERT MASIVO
# ============================================================

def insertar_lote(registros):

    conn = get_connection()

    cur = conn.cursor()

    cur.executemany(

        """
        INSERT INTO archivos(

            sap,
            equipo_id,
            origen,
            tipo_documento,
            archivo,
            extension,
            carpeta,
            ruta_completa,
            ruta_upper,
            fecha_creacion,
            fecha_modificacion,
            fecha_indexado

        )

        VALUES(

            ?,?,?,?,?,?,
            ?,?,?,?,?,?

        )
        """,

        registros

    )

    conn.commit()

    conn.close()

# ============================================================
# CONTAR REGISTROS
# ============================================================

def contar_archivos():

    conn = get_connection()

    cur = conn.cursor()

    cur.execute(
        """
        SELECT COUNT(*)
        FROM archivos
        """
    )

    total = cur.fetchone()[0]

    conn.close()

    return total

# ============================================================
# BUSCAR POR SAP / ID
# ============================================================

def buscar_por_clave(clave):

    conn = get_connection()

    cur = conn.cursor()

    cur.execute(
        """
        SELECT *
        FROM archivos

        WHERE ruta_upper LIKE ?
        """,

        (

            f"%{clave.upper()}%",
        )

    )

    datos = cur.fetchall()

    conn.close()

    return datos

# ============================================================
# BUSQUEDA AVANZADA
# ============================================================

def buscar_avanzado(
        clave,
        tipos=None,
        origenes=None):

    conn = get_connection()

    query = """
    SELECT *
    FROM archivos
    WHERE ruta_upper LIKE ?
    """

    parametros = [

        f"%{clave.upper()}%"
    ]

    if tipos:

        query += (
            " AND tipo_documento IN ("
            + ",".join(
                ["?"] * len(tipos)
            )
            + ")"
        )

        parametros.extend(
            tipos
        )

    if origenes:

        query += (
            " AND origen IN ("
            + ",".join(
                ["?"] * len(origenes)
            )
            + ")"
        )

        parametros.extend(
            origenes
        )

    cur = conn.cursor()

    cur.execute(
        query,
        parametros
    )

    datos = cur.fetchall()

    conn.close()

    return datos

# ============================================================
# DASHBOARD
# ============================================================

def estadisticas():

    conn = get_connection()

    cur = conn.cursor()

    resultado = {}

    cur.execute(
        """
        SELECT COUNT(*)
        FROM archivos
        """
    )

    resultado["total"] = (
        cur.fetchone()[0]
    )

    cur.execute(
        """
        SELECT origen,
               COUNT(*)
        FROM archivos
        GROUP BY origen
        """
    )

    resultado["origenes"] = (
        cur.fetchall()
    )

    cur.execute(
        """
        SELECT tipo_documento,
               COUNT(*)

        FROM archivos

        GROUP BY tipo_documento
        """
    )

    resultado["tipos"] = (
        cur.fetchall()
    )

    conn.close()

    return resultado

# ============================================================
# OBTENER TODOS LOS ORIGENES
# ============================================================

def obtener_origenes():

    conn = get_connection()

    cur = conn.cursor()

    cur.execute(
        """
        SELECT DISTINCT origen
        FROM archivos
        ORDER BY origen
        """
    )

    datos = [

        x[0]
        for x in cur.fetchall()
    ]

    conn.close()

    return datos

# ============================================================
# OBTENER TIPOS
# ============================================================

def obtener_tipos():

    conn = get_connection()

    cur = conn.cursor()

    cur.execute(
        """
        SELECT DISTINCT tipo_documento
        FROM archivos
        ORDER BY tipo_documento
        """
    )

    datos = [

        x[0]
        for x in cur.fetchall()
    ]

    conn.close()

    return datos

# ============================================================
# COMPROBAR SI EXISTE INDICE
# ============================================================

def indice_existe():

    if not DB_PATH.exists():

        return False

    return contar_archivos() > 0

# ============================================================
# INICIALIZACION
# ============================================================

def inicializar():

    crear_bd()

    crear_indices()