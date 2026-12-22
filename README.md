# Explorador de Curvas IA

Generador de curvas implícitas estéticas, con ecuaciones listas para copiar en GeoGebra.

El programa toma una plantilla algebraica con cinco parámetros enteros (`a, b, c, d, e`), prueba combinaciones al azar, dibuja cada curva y conserva las que pasan un filtro estético.

## Contenido

| Archivo | Descripción |
| --- | --- |
| `index.html` | Versión web. Funciona en el navegador, con o sin clave de Gemini. |
| `app.py` | Versión para Streamlit. Necesita una clave de Google AI Studio. |
| `requirements.txt` | Dependencias de la versión para Streamlit. |

## Versión web

Descarga `index.html` y ábrelo en el navegador. Necesita conexión a internet para cargar los estilos y las fuentes.

- **Sin clave:** mezcla más de 20 familias de curvas incluidas y un filtro geométrico local (simetría, complejidad y proporciones).
- **Con clave de Google AI Studio:** Gemini propone la plantilla y evalúa cada curva.

En la versión publicada, cada curva tiene un botón de me gusta que la suma a «Favoritas del público», un carrusel compartido por todos los visitantes. Esa sección necesita el servidor del sitio, por lo que no aparece en el archivo descargado.

El generador compara la forma de cada curva y descarta las lemniscatas, las que ya están en Favoritas y las que se parecen mucho a otras ya mostradas.

Cada curva se puede ajustar en el editor, copiar como ecuación o descargar como PNG.

## Versión Streamlit

```bash
pip install -r requirements.txt
streamlit run app.py
```

Para publicarla en Streamlit Community Cloud, selecciona este repositorio y elige `app.py` como archivo principal.

## Clave de API

La clave se escribe en la interfaz al usar el programa. No la guardes en el código ni la subas al repositorio.
