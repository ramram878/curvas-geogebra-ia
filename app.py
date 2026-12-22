import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import io
import json
import itertools
import random
import re
from PIL import Image
from google import genai
from google.genai import types

st.set_page_config(page_title="Explorador de Curvas IA", layout="wide")
st.title("Generador de Ecuaciones Estéticas para GeoGebra")

api_key = st.sidebar.text_input("Tu API Key de Google AI Studio:", type="password")
estilo = st.sidebar.text_input(
    "Estilo visual deseado:",
    "simétrica, con bucles cerrados y estética tipo tipografía",
)
max_pruebas = st.sidebar.slider("Combinaciones a iterar por plantilla:", 4, 24, 12)


def limpiar_json(texto):
    texto = texto.strip()
    texto = re.sub(r"^\`\`\`(?:json)?\s*|\s*\`\`\`$", "", texto)
    return json.loads(texto)


def generar_plantilla(client, estilo):
    prompt = f"""
    Eres un experto en geometría algebraica. Propón UNA ecuación implícita en x e y usando exactamente los 5 parámetros enteros: a, b, c, d, e.
    Debe ser compatible con sintaxis de Python/NumPy (usa ** para potencias, np.sin, np.cos, np.abs, etc.) y fácil de escribir en GeoGebra.
    Ejemplo de formato: (x**a + y**b)**c - (x**d - y**e)
    Estilo buscado: {estilo}

    Responde ÚNICAMENTE en formato JSON válido con estas dos claves:
    {{
      "expresion_py": "(x**a + y**b)**c - (x**d - y**e)",
      "valores_sugeridos": {{
        "a": [1, 2, 3],
        "b": [1, 2, 3],
        "c": [1, 2],
        "d": [1, 2, 3],
        "e": [1, 2, 3]
      }}
    }}
    """
    res = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    return limpiar_json(res.text)


def normalizar_lista(valor):
    if isinstance(valor, list) and valor:
        return [int(v) for v in valor]
    if isinstance(valor, (int, float)):
        return [int(valor)]
    return [1, 2]


def renderizar_contorno(expr_py, params):
    x = np.linspace(-3, 3, 400)
    y = np.linspace(-3, 3, 400)
    X, Y = np.meshgrid(x, y)

    entorno = {"x": X, "y": Y, "np": np, **params}
    try:
        with np.errstate(all="ignore"):
            Z = eval(expr_py, {"__builtins__": {}}, entorno)
        if not np.isfinite(Z).any():
            return None
        z_min, z_max = np.nanmin(Z), np.nanmax(Z)
        if z_min >= 0 or z_max <= 0:
            return None
    except Exception:
        return None

    fig, ax = plt.subplots(figsize=(3.5, 3.5), dpi=120)
    try:
        cs = ax.contour(X, Y, Z, levels=[0], colors="#111111", linewidths=2)
        if len(cs.allsegs) == 0 or len(cs.allsegs[0]) == 0:
            plt.close(fig)
            return None
    except Exception:
        plt.close(fig)
        return None

    ax.set_aspect("equal")
    ax.axis("off")
    buf = io.BytesIO()
    plt.savefig(buf, format="png", bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf)


def evaluar_estetica(client, img, estilo):
    prompt = f"""
    Analiza esta curva matemática. Busco contornos limpios, interesantes y estéticos ({estilo}).
    Descarta líneas rectas simples, puntos aislados, manchas llenas de ruido o figuras triviales.
    Responde solo con JSON: {{"aprobada": true, "motivo": "breve razón"}}
    """
    res = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[img, prompt],
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    return limpiar_json(res.text)


def formatear_geogebra(expr, params):
    ec = expr.replace("**", "^").replace("np.", "")
    for k, v in params.items():
        ec = re.sub(rf"\b{k}\b", str(v), ec)
    return f"{ec} = 0"


if st.button("Generar y Filtrar Ecuaciones"):
    if not api_key:
        st.error("Ingresa tu API Key en la barra lateral izquierda.")
    else:
        client = genai.Client(api_key=api_key)
        try:
            with st.spinner("1. La IA está diseñando una plantilla algebraica..."):
                datos = generar_plantilla(client, estilo)
                expr = datos["expresion_py"]
                rangos = datos["valores_sugeridos"]
                st.info(f"**Plantilla propuesta:** `{expr} = 0`")
        except Exception as err:
            st.error(f"No se pudo generar la plantilla: {err}")
            st.stop()

        combinaciones = list(
            itertools.product(
                normalizar_lista(rangos.get("a")),
                normalizar_lista(rangos.get("b")),
                normalizar_lista(rangos.get("c")),
                normalizar_lista(rangos.get("d")),
                normalizar_lista(rangos.get("e")),
            )
        )
        random.shuffle(combinaciones)
        combinaciones = combinaciones[:max_pruebas]

        st.write(f"2. Iterando {len(combinaciones)} combinaciones y filtrando visualmente con IA...")
        cols = st.columns(3)
        encontradas = 0

        for comb in combinaciones:
            params = dict(zip(["a", "b", "c", "d", "e"], comb))
            img = renderizar_contorno(expr, params)
            if img is None:
                continue
            try:
                veredicto = evaluar_estetica(client, img, estilo)
            except Exception as err:
                st.warning(f"Error al evaluar una curva: {err}")
                continue
            if veredicto.get("aprobada"):
                ec_geogebra = formatear_geogebra(expr, params)
                with cols[encontradas % 3]:
                    st.image(img, use_container_width=True)
                    st.code(ec_geogebra, language="text")
                    st.caption(veredicto.get("motivo", ""))
                encontradas += 1

        if encontradas == 0:
            st.warning("Ninguna combinación pasó el filtro estético esta vez. ¡Intenta generar de nuevo!")
