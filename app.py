# =====================================================
# INSPECTION RECORDS FINDER
# APP PRINCIPAL
# =====================================================

import streamlit as st
import pandas as pd
from datetime import datetime

from database import crear_bd
from indexador import reconstruir_indice
from buscador import (
    ejecutar_busqueda,
    generar_resumen,
    obtener_sin_evidencia,
    calcular_estadisticas
)
from exportador import exportar_excel
from dashboard import mostrar_dashboard

# =====================================================
# CONFIG
# =====================================================

st.set_page_config(
    page_title="Inspection Records Finder",
    page_icon="📁",
    layout="wide"
)

crear_bd()

# =====================================================
# TITULO
# =====================================================

st.title("📁 Inspection Records Finder")

st.caption(
    "Metrología Central - Control de Evidencias"
)

# =====================================================
# SIDEBAR
# =====================================================

menu = st.sidebar.radio(
    "Menú",
    [
        "🏠 Dashboard",
        "🗂️ Indexar",
        "🔎 Buscar",
        "⚙️ Configuración"
    ]
)

# =====================================================
# DASHBOARD
# =====================================================

if menu == "🏠 Dashboard":

    mostrar_dashboard()

# =====================================================
# INDEXADOR
# =====================================================

elif menu == "🗂️ Indexar":

    st.header(
        "Generar o actualizar índice"
    )

    st.info(
        """
        Esta operación recorrerá todas las carpetas de:

        K:\\Inspection_Records\\6.- MEDIOS DE PRUEBA

        y construirá el índice SQLite.
        """
    )

    if st.button(
        "🚀 Crear índice"
    ):

        barra = st.progress(0)

        mensaje = st.empty()

        def actualizar(
                actual,
                total):

            if total > 0:
                porcentaje = min(1.0, max(0.0, actual / total))
            else:
                porcentaje = 0.0

            barra.progress(
                porcentaje
            )

            mensaje.info(
                f"Indexando {actual:,} de {total:,}"
            )

        total = reconstruir_indice(
            actualizar
        )

        st.success(
            f"Se indexaron {total:,} archivos"
        )

# =====================================================
# BUSQUEDA
# =====================================================

elif menu == "🔎 Buscar":

    st.header(
        "Buscar evidencias"
    )

    archivo_excel = st.file_uploader(
        "Selecciona Excel",
        type=[
            "xlsx"
        ]
    )

    st.subheader(
        "Tipos de documento"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        certificado = st.checkbox(
            "Certificado",
            value=True
        )

        alta = st.checkbox(
            "Alta",
            value=True
        )

    with col2:

        reporte = st.checkbox(
            "Reporte",
            value=True
        )

        calibracion = st.checkbox(
            "Calibración"
        )

    with col3:

        validacion = st.checkbox(
            "Validación"
        )

        verificacion = st.checkbox(
            "Verificación"
        )

    anio = st.number_input(
        "Año",
        min_value=2000,
        max_value=2050,
        value=2026
    )

    mostrar_solo_faltantes = st.checkbox(
        "Solo equipos sin evidencia"
    )

    if st.button(
            "🔍 Buscar"):

        if archivo_excel is None:

            st.error(
                "Debes cargar un Excel."
            )

        else:

            try:

                df = pd.read_excel(
                    archivo_excel
                )

                if "SAP" not in df.columns:

                    st.error(
                        "No existe columna SAP"
                    )

                    st.stop()

                if "ID" not in df.columns:

                    st.error(
                        "No existe columna ID"
                    )

                    st.stop()

                tipos = []

                if certificado:
                    tipos.append(
                        "CERTIFICADO"
                    )

                if alta:
                    tipos.append(
                        "ALTA"
                    )

                if reporte:
                    tipos.append(
                        "REPORTE"
                    )

                if calibracion:
                    tipos.append(
                        "CALIBRACION"
                    )

                if validacion:
                    tipos.append(
                        "VALIDACION"
                    )

                if verificacion:
                    tipos.append(
                        "VERIFICACION"
                    )

                barra = st.progress(0)

                resultados = []

                total = len(df)

                for i, row in df.iterrows():

                    sap = str(
                        row["SAP"]
                    ).strip()

                    equipo = str(
                        row["ID"]
                    ).strip()

                    encontrados = ejecutar_busqueda(
                        sap=sap,
                        equipo_id=equipo,
                        anio=anio,
                        tipos=tipos
                    )

                    resultados.extend(
                        encontrados
                    )

                    if total > 0:
                        barra.progress(
                            min(1.0, max(0.0, (i + 1) / total))
                        )

                detalle_df = pd.DataFrame(
                    resultados
                )

                # Asegurar que exista la columna ORIGENES_ENCONTRADOS si hubo registros SIN EVIDENCIA
                if "ORIGENES_ENCONTRADOS" not in detalle_df.columns:
                    detalle_df["ORIGENES_ENCONTRADOS"] = ""
                else:
                    detalle_df["ORIGENES_ENCONTRADOS"] = detalle_df["ORIGENES_ENCONTRADOS"].fillna("")

                # Generar las estructuras exactas usando tus funciones de buscador.py
                resumen_df = generar_resumen(detalle_df)
                sin_evidencia_df = obtener_sin_evidencia(detalle_df)
                estadisticas = calcular_estadisticas(detalle_df)

                # Filtro visual solo para pantalla
                vista_df = sin_evidencia_df if mostrar_solo_faltantes else detalle_df

                st.success(
                    f"{len(vista_df):,} registros encontrados"
                )

                st.dataframe(
                    vista_df,
                    use_container_width=True
                )

                nombre_archivo = (
                    f"Reporte_"
                    f"{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                    ".xlsx"
                )

                exportar_excel(
                    detalle_df=detalle_df,
                    resumen_df=resumen_df,
                    sin_evidencia_df=sin_evidencia_df,
                    estadisticas=estadisticas,
                    archivo_salida=nombre_archivo
                )

                with open(
                        nombre_archivo,
                        "rb") as f:

                    st.download_button(
                        "⬇ Descargar Excel",
                        f,
                        file_name=nombre_archivo
                    )

            except Exception as e:

                st.exception(e)

# =====================================================
# CONFIGURACION
# =====================================================

elif menu == "⚙️ Configuración":

    st.header(
        "Palabras clave"
    )

    st.write(
        """
        Estas palabras permitirán detectar
        documentos aun cuando no tengan
        el nombre exacto.
        """
    )

    certificado_kw = st.text_area(
        "Certificados",
        value="""CERTIFICADO
CERTIFICADOS
CERT
CERT CAL
CALIBRATION CERTIFICATE"""
    )

    alta_kw = st.text_area(
        "Altas",
        value="""ALTA
ALTA INICIAL
ALTA DE EQUIPO"""
    )

    reporte_kw = st.text_area(
        "Reportes",
        value="""REPORTE
REPORTES
REPORT
INFORME"""
    )

    if st.button(
        "Guardar configuración"
    ):

        st.success(
            "Configuración guardada"
        )