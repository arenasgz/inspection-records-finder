# ============================================================
# INDEXADOR.PY
# INSPECTION RECORDS FINDER
# ============================================================

import os
import traceback
import logging

from datetime import datetime

from database import (
    insertar_lote,
    limpiar_indice
)

from config import RUTA_BASE

# ============================================================
# LOG
# ============================================================

logging.basicConfig(
    filename="indexador.log",
    level=logging.ERROR,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

# ============================================================
# PALABRAS CLAVE
# ============================================================

TIPOS_DOCUMENTO = {
    "CERTIFICADO": [
        "CERTIFICADO",
        "CERTIFICADOS",
        "CERT",
        "CERT CAL",
        "CALIBRATION CERTIFICATE"
    ],
    "ALTA": [
        "ALTA",
        "ALTA INICIAL",
        "ALTA EQUIPO",
        "ALTA DE EQUIPO"
    ],
    "REPORTE": [
        "REPORTE",
        "REPORTES",
        "REPORT",
        "INFORME"
    ],
    "CALIBRACION": [
        "CALIBRACION",
        "CALIBRATION",
        "CALIBRADO"
    ],
    "VALIDACION": [
        "VALIDACION",
        "VALIDAR"
    ],
    "VERIFICACION": [
        "VERIFICACION",
        "VERIFICAR"
    ]
}

# ============================================================
# DETECTAR ORIGEN
# ============================================================

def detectar_origen(ruta_archivo):

    try:
        relativo = os.path.relpath(
            ruta_archivo,
            RUTA_BASE
        )

        partes = relativo.split(os.sep)

        if len(partes) > 0:
            return partes[0]

    except Exception:
        pass

    return "NO_IDENTIFICADO"

# ============================================================
# DETECTAR TIPO DOCUMENTO
# ============================================================

def detectar_tipo_documento(ruta):

    texto = ruta.upper()

    for tipo, palabras in TIPOS_DOCUMENTO.items():

        for palabra in palabras:

            if palabra.upper() in texto:
                return tipo

    return "OTRO"

# ============================================================
# FECHAS
# ============================================================

def obtener_fechas(ruta):

    try:

        stat = os.stat(ruta)

        fecha_creacion = datetime.fromtimestamp(
            stat.st_ctime
        )

        fecha_modificacion = datetime.fromtimestamp(
            stat.st_mtime
        )

        return (
            str(fecha_creacion),
            str(fecha_modificacion)
        )

    except Exception:

        return (
            None,
            None
        )

# ============================================================
# CONTAR ARCHIVOS
# ============================================================

def contar_archivos():

    total = 0

    for _, _, archivos in os.walk(RUTA_BASE):
        total += len(archivos)

    return total

# ============================================================
# INDEXAR
# ============================================================

def reconstruir_indice(callback=None):

    limpiar_indice()

    registros = []

    lote = 1000

    total_archivos = contar_archivos()

    actual = 0

    for raiz, _, archivos in os.walk(RUTA_BASE):

        for archivo in archivos:

            actual += 1

            if callback:
                callback(
                    actual,
                    total_archivos
                )

            try:

                ruta_completa = os.path.join(
                    raiz,
                    archivo
                )

                origen = detectar_origen(
                    ruta_completa
                )

                tipo_documento = detectar_tipo_documento(
                    ruta_completa
                )

                extension = os.path.splitext(
                    archivo
                )[1]

                fecha_creacion, fecha_mod = obtener_fechas(
                    ruta_completa
                )

                carpeta = os.path.dirname(
                    ruta_completa
                )

                registro = (

                    "",  # SAP

                    "",  # ID

                    origen,

                    tipo_documento,

                    archivo,

                    extension,

                    carpeta,

                    ruta_completa,

                    ruta_completa.upper(),  # <-- CAMPO FALTANTE

                    fecha_creacion,

                    fecha_mod,

                    str(
                        datetime.now()
                    )

                )

                if len(registro) != 12:
                    raise ValueError(
                        f"Registro inválido ({len(registro)} campos): {registro}"
                    )

                registros.append(
                    registro
                )

                if len(registros) >= lote:

                    insertar_lote(
                        registros
                    )

                    registros = []

            except Exception:

                logging.error(
                    traceback.format_exc()
                )

    if registros:

        insertar_lote(
            registros
        )

    return total_archivos

# ============================================================
# ACTUALIZAR INDICE
# ============================================================

def actualizar_indice(callback=None):

    return reconstruir_indice(
        callback
    )

# ============================================================
# PRUEBA LOCAL
# ============================================================

if __name__ == "__main__":

    total = reconstruir_indice()

    print(
        f"{total:,} archivos indexados"
    )