# ============================================================
# DASHBOARD.PY
# INSPECTION RECORDS FINDER
# ============================================================

import streamlit as st
import pandas as pd

from database import (
    estadisticas,
    obtener_origenes,
    obtener_tipos,
    contar_archivos
)

# ============================================================
# GRAFICA ORIGENES
# ============================================================

def mostrar_origenes():

    datos = estadisticas()

    origenes = datos["origenes"]

    if not origenes:

        st.warning(
            "No hay datos indexados."
        )

        return

    df = pd.DataFrame(

        origenes,

        columns=[
            "ORIGEN",
            "TOTAL"
        ]

    )

    st.subheader(
        "Archivos por origen"
    )

    st.bar_chart(

        data=df,

        x="ORIGEN",

        y="TOTAL"

    )

    st.dataframe(
        df,
        use_container_width=True
    )

# ============================================================
# GRAFICA TIPOS
# ============================================================

def mostrar_tipos():

    datos = estadisticas()

    tipos = datos["tipos"]

    if not tipos:

        return

    df = pd.DataFrame(

        tipos,

        columns=[
            "TIPO",
            "TOTAL"
        ]

    )

    st.subheader(
        "Archivos por tipo"
    )

    st.bar_chart(

        data=df,

        x="TIPO",

        y="TOTAL"

    )

    st.dataframe(
        df,
        use_container_width=True
    )

# ============================================================
# KPI PRINCIPALES
# ============================================================

def mostrar_kpis():

    datos = estadisticas()

    total_archivos = datos["total"]

    total_origenes = len(
        obtener_origenes()
    )

    total_tipos = len(
        obtener_tipos()
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(

            "Archivos Indexados",

            f"{total_archivos:,}"

        )

    with col2:

        st.metric(

            "Orígenes",

            f"{total_origenes:,}"

        )

    with col3:

        st.metric(

            "Tipos Detectados",

            f"{total_tipos:,}"

        )

# ============================================================
# RESUMEN GENERAL
# ============================================================

def mostrar_resumen():

    total = contar_archivos()

    st.info(

        f"""
        Actualmente existen
        **{total:,} archivos**
        indexados dentro de:

        K:\\Inspection_Records\\6.- MEDIOS DE PRUEBA
        """

    )

# ============================================================
# ULTIMOS ORIGENES
# ============================================================

def mostrar_lista_origenes():

    origenes = obtener_origenes()

    if not origenes:

        return

    st.subheader(
        "Orígenes detectados"
    )

    df = pd.DataFrame({

        "ORIGEN": origenes

    })

    st.dataframe(

        df,

        use_container_width=True

    )

# ============================================================
# ULTIMOS TIPOS
# ============================================================

def mostrar_lista_tipos():

    tipos = obtener_tipos()

    if not tipos:

        return

    st.subheader(
        "Tipos documentales"
    )

    df = pd.DataFrame({

        "TIPO": tipos

    })

    st.dataframe(

        df,

        use_container_width=True

    )

# ============================================================
# DASHBOARD PRINCIPAL
# ============================================================

def mostrar_dashboard():

    st.header(
        "Dashboard General"
    )

    try:

        mostrar_kpis()

        st.divider()

        mostrar_resumen()

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            mostrar_origenes()

        with col2:

            mostrar_tipos()

        st.divider()

        col3, col4 = st.columns(2)

        with col3:

            mostrar_lista_origenes()

        with col4:

            mostrar_lista_tipos()

    except Exception as e:

        st.error(
            str(e)
        )

# ============================================================
# PRUEBA
# ============================================================

if __name__ == "__main__":

    print(
        "Dashboard cargado"
    )