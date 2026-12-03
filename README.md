# Inspection Records Finder

Aplicación web desarrollada en **Python** y **Streamlit** para la indexación, consulta rápida, visualización y exportación automatizada de registros de inspección de calidad mediante **SQLite**.

## Características principales

* **Indexación automatizada:** Lectura e ingesta estructurada de registros hacia una base de datos relacional local (`SQLite`).
* **Búsqueda multicriterio:** Filtrado instantáneo por fechas, lotes, estatus de inspección y parámetros clave.
* **Dashboard interactivo:** Visualización de métricas operativas y tendencias de cumplimiento en tiempo real.
* **Exportación de reportes:** Generación automática de reportes en formato Excel (`.xlsx`) listos para auditoría.

## Tecnologías utilizadas

* **Lenguaje:** Python 3
* **Interfaz Web:** Streamlit
* **Base de datos:** SQLite3
* **Procesamiento y Reportes:** `pandas`, `openpyxl`

## Estructura del proyecto

```text
inspection-records-finder/
├── app.py               # Punto de entrada de la interfaz web en Streamlit
├── requirements.txt     # Dependencias del proyecto
└── src/
    ├── config.py        # Configuración general y rutas del sistema
    ├── database.py      # Gestión de conexiones y consultas SQLite
    ├── indexador.py     # Motor de carga e indexación de registros
    ├── buscador.py      # Lógica de filtrado y búsqueda avanzada
    ├── dashboard.py     # Componentes visuales y métricas
    └── exportador.py    # Generación de reportes en Excel
```

## Instalación y ejecución local

1. Clona este repositorio:
   ```bash
   git clone [https://github.com/arenasgz/inspection-records-finder.git](https://github.com/arenasgz/inspection-records-finder.git)
   cd inspection-records-finder
   ```

2. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

3. Ejecuta la aplicación:
   ```bash
   streamlit run app.py
   ```
