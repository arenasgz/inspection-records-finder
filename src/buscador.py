# ============================================================
# BUSCADOR.PY
# INSPECTION RECORDS FINDER
# ============================================================

import os
import pandas as pd

from datetime import datetime

from database import (
    buscar_por_clave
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
        "ALTA DE EQUIPO",
        "ALTA EQUIPO"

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
# VALIDAR AÑO (ESTRICTO POR FECHA DE MODIFICACIÓN)
# ============================================================

def cumple_anio(
        archivo,
        fecha_creacion,
        fecha_modificacion,
        anio):

    if not fecha_modificacion:
        return False

    try:

        fm = datetime.fromisoformat(
            str(fecha_modificacion)
        )

        return fm.year == int(anio)

    except:

        return False

# ============================================================
# DETECTAR TIPO
# ============================================================

def detectar_tipo_documento(texto):

    texto = texto.upper()

    for tipo, palabras in TIPOS_DOCUMENTO.items():

        for palabra in palabras:

            if palabra.upper() in texto:

                return tipo

    return "OTRO"

# ============================================================
# CREAR HIPERVINCULO
# ============================================================

def crear_hipervinculo_carpeta(ruta_archivo):

    try:

        carpeta = os.path.dirname(
            ruta_archivo
        )

        return (
            f'=HYPERLINK("{carpeta}",'
            f'"Abrir Carpeta")'
        )

    except:

        return ""

# ============================================================
# CREAR HIPERVINCULO ARCHIVO
# ============================================================

def crear_hipervinculo_archivo(ruta_archivo):

    try:

        return (
            f'=HYPERLINK("{ruta_archivo}",'
            f'"Abrir Archivo")'
        )

    except:

        return ""

# ============================================================
# EVALUAR ESTADO
# ============================================================

def obtener_estado(

        tiene_certificado,
        tiene_alta,
        tiene_reporte

):

    total = sum([

        tiene_certificado,

        tiene_alta,

        tiene_reporte

    ])

    if total == 0:

        return "SIN EVIDENCIA"

    if total == 3:

        return "COMPLETO"

    return "INCOMPLETO"

# ============================================================
# BUSQUEDA PRINCIPAL
# ============================================================

def ejecutar_busqueda(

        sap,
        equipo_id,
        anio,
        tipos

):

    coincidencias = []

    if sap:

        coincidencias.extend(
            buscar_por_clave(sap)
        )

    if equipo_id:

        coincidencias.extend(
            buscar_por_clave(equipo_id)
        )

    if not coincidencias:

        return [

            {

                "SAP": sap,

                "ID": equipo_id,

                "ORIGEN": "",

                "TIPO": "",

                "ARCHIVO": "",

                "RUTA": "",

                "ABRIR_CARPETA": "",

                "ABRIR_ARCHIVO": "",

                "CERTIFICADO": "NO",

                "ALTA": "NO",

                "REPORTE": "NO",

                "ORIGENES_ENCONTRADOS": "",

                "ESTADO": "SIN EVIDENCIA"

            }

        ]

    detalle = []

    tiene_certificado = False
    tiene_alta = False
    tiene_reporte = False

    origenes = set()

    for item in coincidencias:

        try:

            origen = item["origen"]

            tipo_documento = item[
                "tipo_documento"
            ]

            archivo = item["archivo"]

            ruta = item[
                "ruta_completa"
            ]

            fecha_creacion = item[
                "fecha_creacion"
            ]

            fecha_modificacion = item[
                "fecha_modificacion"
            ]

            if tipos:

                if tipo_documento not in tipos:

                    continue

            if not cumple_anio(

                archivo,

                fecha_creacion,

                fecha_modificacion,

                anio

            ):

                continue

            origenes.add(
                origen
            )

            if tipo_documento == "CERTIFICADO":

                tiene_certificado = True

            elif tipo_documento == "ALTA":

                tiene_alta = True

            elif tipo_documento == "REPORTE":

                tiene_reporte = True

            detalle.append({

                "SAP":
                    sap,

                "ID":
                    equipo_id,

                "ORIGEN":
                    origen,

                "TIPO":
                    tipo_documento,

                "ARCHIVO":
                    archivo,

                "RUTA":
                    ruta,

                "FECHA_CREACION":
                    fecha_creacion,

                "FECHA_MODIFICACION":
                    fecha_modificacion,

                "ABRIR_CARPETA":
                    crear_hipervinculo_carpeta(
                        ruta
                    ),

                "ABRIR_ARCHIVO":
                    crear_hipervinculo_archivo(
                        ruta
                    )

            })

        except:

            pass

    # ========================================================
    # NO SE ENCONTRÓ EVIDENCIA
    # ========================================================

    if not detalle:

        return [

            {

                "SAP": sap,

                "ID": equipo_id,

                "ORIGEN": "",

                "TIPO": "",

                "ARCHIVO": "",

                "RUTA": "",

                "ABRIR_CARPETA": "",

                "ABRIR_ARCHIVO": "",

                "CERTIFICADO": "NO",

                "ALTA": "NO",

                "REPORTE": "NO",

                "ORIGENES_ENCONTRADOS": "",

                "ESTADO": "SIN EVIDENCIA"

            }

        ]

    # ========================================================
    # AGREGAR ESTADO GENERAL
    # ========================================================

    estado = obtener_estado(

        tiene_certificado,

        tiene_alta,

        tiene_reporte

    )

    for fila in detalle:

        fila["CERTIFICADO"] = (
            "SI"
            if tiene_certificado
            else "NO"
        )

        fila["ALTA"] = (
            "SI"
            if tiene_alta
            else "NO"
        )

        fila["REPORTE"] = (
            "SI"
            if tiene_reporte
            else "NO"
        )

        fila["ESTADO"] = estado

        fila["ORIGENES_ENCONTRADOS"] = (
            ", ".join(
                sorted(origenes)
            )
        )

    return detalle

# ============================================================
# GENERAR RESUMEN
# ============================================================

def generar_resumen(df):

    if df.empty:

        return pd.DataFrame()

    columnas = [

        "SAP",

        "ID",

        "ORIGENES_ENCONTRADOS",

        "CERTIFICADO",

        "ALTA",

        "REPORTE",

        "ESTADO"

    ]

    resumen = (

        df[

            columnas

        ]

        .drop_duplicates()

        .reset_index(
            drop=True
        )

    )

    return resumen

# ============================================================
# EQUIPOS SIN EVIDENCIA
# ============================================================

def obtener_sin_evidencia(df):

    if df.empty:

        return pd.DataFrame()

    return df[

        df["ESTADO"]
        ==
        "SIN EVIDENCIA"

    ].copy()

# ============================================================
# ESTADISTICAS
# ============================================================

def calcular_estadisticas(df):

    if df.empty:

        return {

            "equipos": 0,

            "certificados": 0,

            "altas": 0,

            "reportes": 0,

            "sin_evidencia": 0

        }

    resumen = generar_resumen(df)

    return {

        "equipos":

            len(resumen),

        "certificados":

            (
                resumen[
                    "CERTIFICADO"
                ] == "SI"
            ).sum(),

        "altas":

            (
                resumen[
                    "ALTA"
                ] == "SI"
            ).sum(),

        "reportes":

            (
                resumen[
                    "REPORTE"
                ] == "SI"
            ).sum(),

        "sin_evidencia":

            (
                resumen[
                    "ESTADO"
                ] == "SIN EVIDENCIA"
            ).sum()

    }

# ============================================================
# PRUEBA
# ============================================================

if __name__ == "__main__":

    resultado = ejecutar_busqueda(

        sap="50012345",

        equipo_id="",

        anio=2026,

        tipos=[

            "CERTIFICADO",

            "ALTA",

            "REPORTE"

        ]

    )

    print(

        f"Resultados: "
        f"{len(resultado)}"

    )