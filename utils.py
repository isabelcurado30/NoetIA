"""
utils.py — Funciones de procesamiento de PDF y búsqueda semántica
"""

import pdfplumber
import numpy as np
from sentence_transformers import SentenceTransformer
import streamlit as st
import json
import re


@st.cache_resource(show_spinner="Cargando modelo de IA...")
def cargar_modelo_embeddings():
    """Carga el modelo de sentence transformers (solo la primera vez)."""
    return SentenceTransformer('all-MiniLM-L6-v2')


def extraer_texto_pdf(archivo_pdf) -> tuple:
    """Extrae todo el texto de un PDF página a página. Devuelve (texto, num_paginas)."""
    texto = ""
    with pdfplumber.open(archivo_pdf) as pdf:
        num_paginas = len(pdf.pages)
        for pagina in pdf.pages:
            contenido = pagina.extract_text()
            if contenido:
                texto += contenido + "\n"
    return texto.strip(), num_paginas


def dividir_en_fragmentos(texto: str, tamano: int = 400, solapamiento: int = 50) -> list:
    """
    Divide el texto en fragmentos con solapamiento para mejor búsqueda semántica.
    El solapamiento evita que se pierda contexto entre fragmentos.
    """
    palabras = texto.split()
    fragmentos = []
    for i in range(0, len(palabras), tamano - solapamiento):
        fragmento = " ".join(palabras[i:i + tamano])
        if fragmento:
            fragmentos.append(fragmento)
    return fragmentos


def generar_embeddings(fragmentos: list, modelo: SentenceTransformer) -> np.ndarray:
    """Genera embeddings vectoriales para cada fragmento de texto."""
    return modelo.encode(fragmentos, show_progress_bar=False)


def buscar_fragmentos_relevantes(
    consulta: str,
    fragmentos: list,
    embeddings: np.ndarray,
    modelo: SentenceTransformer,
    top_k: int = 4
) -> list:
    """
    Encuentra los fragmentos más relevantes para una consulta
    usando similitud coseno entre embeddings.
    """
    embedding_consulta = modelo.encode([consulta])
    similitudes = np.dot(embeddings, embedding_consulta.T).flatten()
    indices_top = np.argsort(similitudes)[-top_k:][::-1]
    return [fragmentos[i] for i in indices_top]


def extraer_json(texto: str):
    """Extrae y parsea el primer bloque JSON de tipo array de una cadena de texto."""
    match = re.search(r'\[[\s\S]*\]', texto)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            return None
    return None


def cargar_css(ruta: str) -> str:
    """Lee un archivo CSS y lo devuelve como string."""
    with open(ruta, "r", encoding="utf-8") as f:
        return f.read()