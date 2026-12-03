# ============================================================
# EXPORTADOR.PY
# INSPECTION RECORDS FINDER
# ============================================================

import pandas as pd

from openpyxl import load_workbook
from openpyxl.styles import Font
from openpyxl.styles import PatternFill
from openpyxl.styles import Alignment

# ============================================================
# COLORES
# ============================================================

VERDE = PatternFill(
    "solid",
    fgColor="C6EFCE"
)

AMARILLO = PatternFill(
    "solid",
    fgColor="FFF2CC"
)

ROJO = PatternFill(
    "solid",
    fgColor="FFC7CE"
)

ENCABEZADO = PatternFill(
    "solid",
    fgColor="4472C4"
)

FUENTE_BLANCA = Font(
    color="FFFFFF",
    bold=True
)

# ============================================================
# AJUSTAR COLUMNAS
# ============================================================

def ajustar_columnas(ws):

    for columna in ws.columns:

        largo = 0

        letra = columna[0].column_letter

        for celda in columna:

            try:

                valor = str(
                    celda.value
                )

                if len(valor) > largo:

                    largo = len(valor)

            except:
                pass

        ws.column_dimensions[
            letra
        ].width = min(
            largo + 5,
            80
        )

# ============================================================
# FORMATO ENCABEZADOS
# ============================================================

def formatear_encabezados(ws):

    for celda in ws[1]:

        celda.fill = ENCABEZADO

        celda.font = FUENTE_BLANCA

        celda.alignment = (
            Alignment(
                horizontal="center"
            )
        )

# ============================================================
# FORMATO ESTADO
# ============================================================

def colorear_estado(ws):

    encabezados = [

        c.value
        for c in ws[1]
    ]

    if "ESTADO" not in encabezados:

        return

    idx = (
        encabezados.index(
            "ESTADO"
        ) + 1
    )

    for fila in range(
            2,
            ws.max_row + 1):

        celda = ws.cell(
            fila,
            idx
        )

        valor = str(
            celda.value
        ).upper()

        if valor == "COMPLETO":

            celda.fill = VERDE

        elif valor == "INCOMPLETO":

            celda.fill = AMARILLO

        elif valor == "SIN EVIDENCIA":

            celda.fill = ROJO

# ============================================================
# HIPERVINCULOS
# ============================================================

def activar_links(ws):

    encabezados = [

        c.value
        for c in ws[1]
    ]

    for nombre_columna in [

        "ABRIR_CARPETA",

        "ABRIR_ARCHIVO"

    ]:

        if nombre_columna not in encabezados:

            continue

        idx = (
            encabezados.index(
                nombre_columna
            ) + 1
        )

        for fila in range(
                2,
                ws.max_row + 1):

            celda = ws.cell(
                fila,
                idx
            )

            if celda.value:

                celda.style = (
                    "Hyperlink"
                )

# ============================================================
# FILTRO AUTOMATICO
# ============================================================

def aplicar_filtro(ws):

    ws.auto_filter.ref = (
        ws.dimensions
    )

    ws.freeze_panes = "A2"

# ============================================================
# HOJA ESTADISTICAS
# ============================================================

def crear_estadisticas(
        writer,
        estadisticas):

    df = pd.DataFrame({

        "Concepto": [

            "Equipos Analizados",

            "Con Certificado",

            "Con Alta",

            "Con Reporte",

            "Sin Evidencia"

        ],

        "Cantidad": [

            estadisticas[
                "equipos"
            ],

            estadisticas[
                "certificados"
            ],

            estadisticas[
                "altas"
            ],

            estadisticas[
                "reportes"
            ],

            estadisticas[
                "sin_evidencia"
            ]

        ]

    })

    df.to_excel(

        writer,

        sheet_name=
        "ESTADISTICAS",

        index=False

    )

# ============================================================
# EXPORTACION PRINCIPAL
# ============================================================

def exportar_excel(

        detalle_df,

        resumen_df,

        sin_evidencia_df,

        estadisticas,

        archivo_salida

):

    with pd.ExcelWriter(

            archivo_salida,

            engine="openpyxl"

    ) as writer:

        # =====================================
        # RESUMEN
        # =====================================

        resumen_df.to_excel(

            writer,

            sheet_name="RESUMEN",

            index=False

        )

        # =====================================
        # DETALLE
        # =====================================

        detalle_df.to_excel(

            writer,

            sheet_name="DETALLE",

            index=False

        )

        # =====================================
        # SIN EVIDENCIA
        # =====================================

        sin_evidencia_df.to_excel(

            writer,

            sheet_name=
            "SIN_EVIDENCIA",

            index=False

        )

        # =====================================
        # ESTADISTICAS
        # =====================================

        crear_estadisticas(

            writer,

            estadisticas

        )

    # =========================================
    # FORMATO OPENPYXL
    # =========================================

    wb = load_workbook(
        archivo_salida
    )

    for hoja in wb.sheetnames:

        ws = wb[hoja]

        formatear_encabezados(
            ws
        )

        ajustar_columnas(
            ws
        )

        aplicar_filtro(
            ws
        )

        colorear_estado(
            ws
        )

        activar_links(
            ws
        )

    wb.save(
        archivo_salida
    )

    return archivo_salida

# ============================================================
# EXPORTAR VACIO
# ============================================================

def exportar_vacio(
        archivo_salida):

    vacio = pd.DataFrame()

    estadisticas = {

        "equipos": 0,

        "certificados": 0,

        "altas": 0,

        "reportes": 0,

        "sin_evidencia": 0

    }

    exportar_excel(

        detalle_df=vacio,

        resumen_df=vacio,

        sin_evidencia_df=vacio,

        estadisticas=estadisticas,

        archivo_salida=
        archivo_salida

    )

# ============================================================
# PRUEBA
# ============================================================

if __name__ == "__main__":

    df = pd.DataFrame({

        "SAP": [

            "500001"

        ],

        "ID": [

            "EQ001"

        ],

        "ESTADO": [

            "COMPLETO"

        ]

    })

    exportar_excel(

        detalle_df=df,

        resumen_df=df,

        sin_evidencia_df=pd.DataFrame(),

        estadisticas={

            "equipos": 1,

            "certificados": 1,

            "altas": 1,

            "reportes": 1,

            "sin_evidencia": 0

        },

        archivo_salida=
        "prueba.xlsx"

    )

    print(
        "Excel generado"
    )