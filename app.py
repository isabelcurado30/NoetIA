"""
app.py — NoetIA: Asistente inteligente de estudio
Entrada principal de la aplicación Streamlit.
"""

import streamlit as st
from utils import (
    cargar_modelo_embeddings,
    extraer_texto_pdf,
    dividir_en_fragmentos,
    generar_embeddings,
    buscar_fragmentos_relevantes,
    extraer_json,
    cargar_css,
)
from ai import (
    generar_resumen,
    responder_pregunta,
    generar_flashcards,
    generar_examen,
)

# ─────────────────────────────────────────
# CONFIGURACIÓN DE LA PÁGINA
# ─────────────────────────────────────────
st.set_page_config(
    page_title="NoetIA",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Google Fonts + Bootstrap Icons
st.markdown(
    '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lexend:wght@300;400;500;600;700&display=swap">'
    '<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css">',
    unsafe_allow_html=True
)

# CSS externo
css = cargar_css("styles.css")
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

# ─────────────────────────────────────────
# PANEL LATERAL
# ─────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 0.5rem 0 1rem;">
        <div style="font-size:1.8rem; color:#4a8f52;"><i class="bi bi-journal-bookmark-fill"></i></div>
        <div style="font-family:'Lexend',sans-serif; font-size:1.4rem; font-weight:700;
                    color:#1e3328; letter-spacing:-0.5px;">NoetIA</div>
        <div style="font-family:'Lexend',sans-serif; font-size:0.75rem; color:#90a898;
                    font-weight:300; margin-top:2px;">Asistente de estudio con IA</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown(
        '<div style="font-family:\'Lexend\',sans-serif; font-size:0.78rem; font-weight:600;'
        'color:#1e3328; text-transform:uppercase; letter-spacing:0.06em; margin-bottom:4px;">'
        '<i class="bi bi-key" style="margin-right:5px; color:#6fa870;"></i>Groq API Key</div>',
        unsafe_allow_html=True
    )
    api_key = st.text_input(
        "Groq API Key",
        type="password",
        placeholder="Pega aquí tu API key...",
        label_visibility="collapsed",
    )

    if api_key:
        st.success("API conectada")
    else:
        st.info("Introduce tu API key para empezar")
        st.markdown(
            '<a href="https://console.groq.com/keys" target="_blank" '
            'style="font-family:\'Lexend\',sans-serif; font-size:0.85rem; '
            'color:#4a8f52; text-decoration:none; display:inline-flex; '
            'align-items:center; gap:5px;">'
            '<i class="bi bi-box-arrow-up-right"></i> Obtener API key gratuita</a>',
            unsafe_allow_html=True
        )

    st.markdown("---")

    st.markdown("""
    <div style="font-family:'Lexend',sans-serif;">
        <div style="font-weight:600; font-size:0.82rem; color:#1e3a28; margin-bottom:0.6rem;">
            ¿Cómo funciona?
        </div>
        <div class="sidebar-step">
            <span class="sidebar-step-num">1</span>
            <span>Sube tu PDF con apuntes</span>
        </div>
        <div class="sidebar-step">
            <span class="sidebar-step-num">2</span>
            <span>La IA analiza el contenido</span>
        </div>
        <div class="sidebar-step">
            <span class="sidebar-step-num">3</span>
            <span>Pregunta, repasa o practica</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Mostrar info del doc si está cargado
    if "archivo_procesado" in st.session_state:
        st.markdown(f"""
        <div class="sidebar-doc-info">
            <div style="font-size:0.72rem; color:#8aab98; font-weight:500;
                        text-transform:uppercase; letter-spacing:0.08em; margin-bottom:0.4rem;">
                Documento activo
            </div>
            <div style="font-weight:600; color:#1e3a28; font-size:0.85rem;
                        word-break:break-word;">
                <i class="bi bi-file-earmark-pdf" style="color:#6fa870;margin-right:4px;"></i>{st.session_state.archivo_procesado}
            </div>
            <div style="font-size:0.78rem; color:#4a7060; margin-top:0.3rem;">
                {st.session_state.get('num_paginas', '—')} pág · {len(st.session_state.get('fragmentos', []))} fragmentos
            </div>
        </div>
        """, unsafe_allow_html=True)

# ─────────────────────────────────────────
# CABECERA PRINCIPAL
# ─────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <div class="header-badge"><i class="bi bi-stars"></i> IA generativa · RAG · Embeddings semánticos</div>
    <h1 style="font-family:'Lexend',sans-serif;">NoetIA</h1>
    <p style="font-family:'Lexend',sans-serif;">Sube tus apuntes y deja que la IA te ayude a estudiar</p>
    <div class="header-pills">
        <span class="header-pill"><i class="bi bi-clipboard-data"></i> Resumen</span>
        <span class="header-pill"><i class="bi bi-chat-dots"></i> Chat Q&amp;A</span>
        <span class="header-pill"><i class="bi bi-layers"></i> Flashcards</span>
        <span class="header-pill"><i class="bi bi-pencil-square"></i> Examen</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
# SUBIDA DEL PDF
# ─────────────────────────────────────────
archivo = st.file_uploader(
    "Sube tus apuntes en PDF",
    type=["pdf"],
)

# ─────────────────────────────────────────
# PANTALLA DE BIENVENIDA
# ─────────────────────────────────────────
if not archivo:

    # Cómo funciona — 3 pasos
    st.markdown("""
    <div style="margin: 2rem 0 1rem;">
        <h3 style="font-family:'Lexend',sans-serif; color:#1e3a28;
                   text-align:center; font-weight:600; font-size:1.25rem; margin-bottom:0.3rem;">
            ¿Cómo funciona?
        </h3>
        <p style="font-family:'Lexend',sans-serif; color:#8aab98; text-align:center;
                  font-size:0.85rem; margin-bottom:1.5rem;">
            Tres pasos y tu estudio se transforma
        </p>
    </div>
    """, unsafe_allow_html=True)

    paso1, paso2, paso3 = st.columns(3)
    with paso1:
        st.markdown("""
        <div class="step-card">
            <div class="step-number">01</div>
            <div class="step-icon-wrap"><div class="icon-circle"><i class="bi bi-cloud-upload"></i></div></div>
            <h4 style="font-family:'Lexend',sans-serif; color:#1e3328;">Sube tu PDF</h4>
            <p style="font-family:'Lexend',sans-serif; color:#4a6b54;">
                Cualquier apunte, libro o documento. La IA extrae y procesa todo el texto automáticamente.
            </p>
        </div>
        """, unsafe_allow_html=True)
    with paso2:
        st.markdown("""
        <div class="step-card">
            <div class="step-number">02</div>
            <div class="step-icon-wrap"><div class="icon-circle"><i class="bi bi-cpu"></i></div></div>
            <h4 style="font-family:'Lexend',sans-serif; color:#1e3328;">La IA analiza</h4>
            <p style="font-family:'Lexend',sans-serif; color:#4a6b54;">
                Fragmenta el contenido, genera embeddings vectoriales y lo indexa para búsqueda semántica.
            </p>
        </div>
        """, unsafe_allow_html=True)
    with paso3:
        st.markdown("""
        <div class="step-card">
            <div class="step-number">03</div>
            <div class="step-icon-wrap"><div class="icon-circle"><i class="bi bi-graph-up-arrow"></i></div></div>
            <h4 style="font-family:'Lexend',sans-serif; color:#1e3328;">Estudia mejor</h4>
            <p style="font-family:'Lexend',sans-serif; color:#4a6b54;">
                Pregunta lo que quieras, genera flashcards o ponte a prueba con un examen tipo test.
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='margin: 2rem 0 1rem;'>", unsafe_allow_html=True)
    st.markdown("""
    <h3 style="font-family:'Lexend',sans-serif; color:#1e3a28;
               text-align:center; font-weight:600; font-size:1.25rem; margin-bottom:0.3rem;">
        ¿Qué puedes hacer con NoetIA?
    </h3>
    <p style="font-family:'Lexend',sans-serif; color:#8aab98; text-align:center;
              font-size:0.85rem; margin-bottom:1.5rem;">
        Todo lo que necesitas para estudiar, en un solo lugar
    </p>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon"><div class="icon-circle"><i class="bi bi-chat-dots"></i></div></div>
            <h3 style="font-family:'Lexend',sans-serif;">Chat con tus apuntes</h3>
            <p style="font-family:'Lexend',sans-serif;">Haz preguntas y obtén respuestas
            basadas únicamente en tu propio material de estudio. Sin inventarse nada.</p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon"><div class="icon-circle"><i class="bi bi-layers"></i></div></div>
            <h3 style="font-family:'Lexend',sans-serif;">Flashcards automáticas</h3>
            <p style="font-family:'Lexend',sans-serif;">Genera tarjetas con los conceptos clave.
            Gíralas, navega entre ellas y repasa cuando quieras.</p>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon"><div class="icon-circle"><i class="bi bi-pencil-square"></i></div></div>
            <h3 style="font-family:'Lexend',sans-serif;">Examen de práctica</h3>
            <p style="font-family:'Lexend',sans-serif;">Preguntas tipo test generadas a partir de tus apuntes,
            con corrección automática y puntuación.</p>
        </div>
        """, unsafe_allow_html=True)

    # Tech badges
    st.markdown("""
    <div class="tech-section">
        <div style="font-family:'Lexend',sans-serif; font-size:0.78rem; color:#90a898;
                    text-align:center; margin-bottom:0.8rem; text-transform:uppercase;
                    letter-spacing:0.08em;">Tecnologías</div>
        <div class="tech-badges">
            <span class="tech-badge"><i class="bi bi-robot"></i> Llama 3.3 70B</span>
            <span class="tech-badge"><i class="bi bi-lightning-charge"></i> Groq API</span>
            <span class="tech-badge"><i class="bi bi-diagram-3"></i> Sentence Transformers</span>
            <span class="tech-badge"><i class="bi bi-file-earmark-pdf"></i> pdfplumber</span>
            <span class="tech-badge"><i class="bi bi-code-slash"></i> Python</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.stop()

# ─────────────────────────────────────────
# PROCESADO DEL PDF
# ─────────────────────────────────────────
if api_key and (
    "archivo_procesado" not in st.session_state
    or st.session_state.archivo_procesado != archivo.name
):
    with st.spinner("Analizando tu documento..."):
        texto, num_paginas = extraer_texto_pdf(archivo)
        if not texto:
            st.error("No se pudo extraer texto. ¿Es un PDF escaneado?")
            st.stop()

        fragmentos = dividir_en_fragmentos(texto)
        modelo_emb = cargar_modelo_embeddings()
        embeddings = generar_embeddings(fragmentos, modelo_emb)
        resumen = generar_resumen(texto, api_key)
        num_palabras = len(texto.split())

        st.session_state.texto = texto
        st.session_state.fragmentos = fragmentos
        st.session_state.embeddings = embeddings
        st.session_state.resumen = resumen
        st.session_state.archivo_procesado = archivo.name
        st.session_state.num_paginas = num_paginas
        st.session_state.num_palabras = num_palabras
        st.session_state.historial_chat = []
        for key in ["examen", "examen_enviado", "respuestas_usuario",
                    "tarjetas", "tarjeta_actual", "mostrar_reverso"]:
            st.session_state.pop(key, None)

    st.success(f"**'{archivo.name}'** procesado correctamente")

elif not api_key:
    st.warning("Introduce tu API key de Groq en el panel lateral.")
    st.stop()

# ─────────────────────────────────────────
# MÉTRICAS DEL DOCUMENTO
# ─────────────────────────────────────────
num_palabras = st.session_state.get("num_palabras", 0)
num_paginas  = st.session_state.get("num_paginas", 0)
num_frags    = len(st.session_state.get("fragmentos", []))

st.markdown(f"""
<div class="metrics-row">
    <div class="metric-card">
        <div class="metric-icon"><i class="bi bi-file-earmark-text"></i></div>
        <div class="metric-value">{num_paginas}</div>
        <div class="metric-label">páginas</div>
    </div>
    <div class="metric-card">
        <div class="metric-icon"><i class="bi bi-scissors"></i></div>
        <div class="metric-value">{num_frags}</div>
        <div class="metric-label">fragmentos</div>
    </div>
    <div class="metric-card">
        <div class="metric-icon"><i class="bi bi-fonts"></i></div>
        <div class="metric-value">{num_palabras:,}</div>
        <div class="metric-label">palabras</div>
    </div>
    <div class="metric-card metric-card--active">
        <div class="metric-icon"><i class="bi bi-check2-circle"></i></div>
        <div class="metric-value">Listo</div>
        <div class="metric-label">para consultar</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
# RESUMEN AUTOMÁTICO
# ─────────────────────────────────────────
with st.expander("Resumen automático del documento", expanded=True):
    st.markdown(st.session_state.resumen)

st.markdown("---")

# ─────────────────────────────────────────
# PESTAÑAS
# ─────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["Chat con tus apuntes", "Flashcards", "Examen de práctica"])

# ══════════════════════════════════════════
# PESTAÑA 1: CHAT / Q&A
# ══════════════════════════════════════════
with tab1:
    st.markdown("<h3 style=\"font-family:'Lexend',sans-serif;color:#1e3a28;\"><i class='bi bi-chat-dots' style='margin-right:8px;color:#6fa870;'></i>Pregunta lo que quieras sobre tus apuntes</h3>", unsafe_allow_html=True)
    st.markdown("<p style=\"font-family:'Lexend',sans-serif;color:#8aab98;font-size:0.85rem;\">El sistema busca en tu documento y responde basándose únicamente en tu contenido.</p>", unsafe_allow_html=True)

    for mensaje in st.session_state.get("historial_chat", []):
        with st.chat_message(mensaje["rol"]):
            st.markdown(mensaje["contenido"])

    pregunta = st.chat_input("Escribe tu pregunta aquí...")

    if pregunta:
        st.session_state.historial_chat.append({"rol": "user", "contenido": pregunta})
        with st.chat_message("user"):
            st.markdown(pregunta)

        with st.chat_message("assistant"):
            with st.spinner("Buscando en tus apuntes..."):
                modelo_emb = cargar_modelo_embeddings()
                fragmentos_relevantes = buscar_fragmentos_relevantes(
                    pregunta,
                    st.session_state.fragmentos,
                    st.session_state.embeddings,
                    modelo_emb
                )
                contexto = "\n\n---\n\n".join(fragmentos_relevantes)
                respuesta = responder_pregunta(pregunta, contexto, api_key)
                st.markdown(respuesta)
                st.session_state.historial_chat.append({"rol": "assistant", "contenido": respuesta})

# ══════════════════════════════════════════
# PESTAÑA 2: FLASHCARDS
# ══════════════════════════════════════════
with tab2:
    st.markdown("<h3 style=\"font-family:'Lexend',sans-serif;color:#1e3a28;\"><i class='bi bi-layers' style='margin-right:8px;color:#6fa870;'></i>Flashcards de estudio</h3>", unsafe_allow_html=True)
    st.markdown("<p style=\"font-family:'Lexend',sans-serif;color:#8aab98;font-size:0.85rem;\">Genera tarjetas con los conceptos más importantes de tus apuntes.</p>", unsafe_allow_html=True)

    col_cfg1, col_cfg2 = st.columns([2, 1])
    with col_cfg1:
        num_tarjetas = st.slider("Número de flashcards a generar", 3, 15, 6)
    with col_cfg2:
        st.markdown("<br>", unsafe_allow_html=True)
        generar_btn = st.button("Generar flashcards", use_container_width=True, type="primary")

    if generar_btn:
        with st.spinner("Creando tus flashcards..."):
            respuesta_raw = generar_flashcards(st.session_state.texto, num_tarjetas, api_key)
            tarjetas = extraer_json(respuesta_raw)
            if tarjetas:
                st.session_state.tarjetas = tarjetas
                st.session_state.tarjeta_actual = 0
                st.session_state.mostrar_reverso = False
                st.success(f"{len(tarjetas)} flashcards generadas")
            else:
                st.error("No se pudieron generar las flashcards. Inténtalo de nuevo.")

    if "tarjetas" in st.session_state and st.session_state.tarjetas:
        tarjetas = st.session_state.tarjetas
        idx = st.session_state.tarjeta_actual

        st.markdown("---")
        st.progress((idx + 1) / len(tarjetas), text=f"Tarjeta {idx + 1} de {len(tarjetas)}")

        _, col_card, _ = st.columns([1, 4, 1])
        with col_card:
            if st.session_state.mostrar_reverso:
                etiqueta = '<i class="bi bi-arrow-repeat"></i> Reverso — Respuesta'
                contenido = tarjetas[idx]["reverso"]
                color_bg = "linear-gradient(135deg, #dde3db, #f3f5f2)"
            else:
                etiqueta = '<i class="bi bi-question-circle"></i> Frente — Pregunta'
                contenido = tarjetas[idx]["frente"]
                color_bg = "linear-gradient(135deg, #e4f2df, #b5d5a8)"

            st.markdown(f"""
            <div class="flashcard" style="background: {color_bg};">
                <small>{etiqueta}</small>
                <h2>{contenido}</h2>
            </div>
            """, unsafe_allow_html=True)

            b1, b2, b3 = st.columns(3)
            with b1:
                if st.button("◀ Anterior", disabled=(idx == 0), use_container_width=True):
                    st.session_state.tarjeta_actual -= 1
                    st.session_state.mostrar_reverso = False
                    st.rerun()
            with b2:
                if st.button("Girar tarjeta", use_container_width=True):
                    st.session_state.mostrar_reverso = not st.session_state.mostrar_reverso
                    st.rerun()
            with b3:
                if st.button("Siguiente ▶", disabled=(idx == len(tarjetas) - 1), use_container_width=True):
                    st.session_state.tarjeta_actual += 1
                    st.session_state.mostrar_reverso = False
                    st.rerun()

# ══════════════════════════════════════════
# PESTAÑA 3: EXAMEN TIPO TEST
# ══════════════════════════════════════════
with tab3:
    st.markdown("<h3 style=\"font-family:'Lexend',sans-serif;color:#1e3a28;\"><i class='bi bi-pencil-square' style='margin-right:8px;color:#6fa870;'></i>Examen de práctica</h3>", unsafe_allow_html=True)
    st.markdown("<p style=\"font-family:'Lexend',sans-serif;color:#8aab98;font-size:0.85rem;\">Genera preguntas tipo test y comprueba cuánto has aprendido.</p>", unsafe_allow_html=True)

    col_q1, col_q2 = st.columns([2, 1])
    with col_q1:
        num_preguntas = st.slider("Número de preguntas", 3, 10, 5)
    with col_q2:
        st.markdown("<br>", unsafe_allow_html=True)
        generar_examen_btn = st.button("Generar examen", use_container_width=True, type="primary")

    if generar_examen_btn:
        with st.spinner("Preparando tu examen..."):
            respuesta_raw = generar_examen(st.session_state.texto, num_preguntas, api_key)
            preguntas = extraer_json(respuesta_raw)
            if preguntas:
                st.session_state.examen = preguntas
                st.session_state.respuestas_usuario = {}
                st.session_state.examen_enviado = False
                st.success(f"Examen generado con {len(preguntas)} preguntas")
            else:
                st.error("No se pudo generar el examen. Inténtalo de nuevo.")

    if "examen" in st.session_state and not st.session_state.get("examen_enviado", False):
        st.markdown("---")
        for i, pregunta in enumerate(st.session_state.examen):
            st.markdown(f"**{i + 1}. {pregunta['pregunta']}**")
            respuesta = st.radio(
                f"Pregunta {i + 1}",
                pregunta["opciones"],
                key=f"pregunta_{i}",
                label_visibility="collapsed"
            )
            st.session_state.respuestas_usuario[i] = respuesta[0] if respuesta else None
            st.markdown("")

        st.markdown("---")
        if st.button("Enviar respuestas y ver corrección", use_container_width=True, type="primary"):
            st.session_state.examen_enviado = True
            st.rerun()

    if st.session_state.get("examen_enviado", False) and "examen" in st.session_state:
        st.markdown("---")
        st.markdown("<h3 style=\"font-family:'Lexend',sans-serif;color:#1e3a28;\"><i class='bi bi-bar-chart' style='margin-right:8px;color:#6fa870;'></i>Resultados del examen</h3>", unsafe_allow_html=True)

        aciertos = 0
        bloques_html = ""
        for i, pregunta in enumerate(st.session_state.examen):
            respuesta_usuario = st.session_state.respuestas_usuario.get(i)
            es_correcta = respuesta_usuario == pregunta["correcta"]
            if es_correcta:
                aciertos += 1

            # Colores según resultado
            if es_correcta:
                color_bg     = "#edf7ed"
                color_border = "#4a8f52"
                color_header = "#1e3a28"
                color_icon   = "#4a8f52"
                icono        = "✓"
            else:
                color_bg     = "#fdecea"
                color_border = "#c0392b"
                color_header = "#6b1a1a"
                color_icon   = "#c0392b"
                icono        = "✗"

            # Opciones en HTML
            opciones_html = ""
            for opcion in pregunta["opciones"]:
                letra = opcion[0]
                if letra == pregunta["correcta"]:
                    opciones_html += (
                        f'<div style="display:flex;align-items:baseline;gap:6px;padding:0.35rem 0;">'
                        f'<span style="color:#4a8f52;font-weight:700;">&#10003;</span>'
                        f'<span style="color:#1e3a28;font-weight:600;">{opcion}</span>'
                        f'<span style="color:#8aab98;font-size:0.78rem;">← correcta</span>'
                        f'</div>'
                    )
                elif letra == respuesta_usuario:
                    opciones_html += (
                        f'<div style="display:flex;align-items:baseline;gap:6px;padding:0.35rem 0;">'
                        f'<span style="color:#c0392b;font-weight:700;">&#10007;</span>'
                        f'<span style="color:#c0392b;text-decoration:line-through;">{opcion}</span>'
                        f'<span style="color:#e07070;font-size:0.78rem;">← tu respuesta</span>'
                        f'</div>'
                    )
                else:
                    opciones_html += (
                        f'<div style="padding:0.35rem 0 0.35rem 1.4rem;color:#6b8070;">{opcion}</div>'
                    )

            explicacion = pregunta.get("explicacion", "")

            bloques_html += f"""
<details style="
    background:{color_bg};
    border:1.5px solid {color_border};
    border-radius:12px;
    margin-bottom:0.6rem;
    overflow:hidden;
    font-family:'Lexend',sans-serif;
">
  <summary style="
    padding:0.75rem 1rem;
    cursor:pointer;
    font-weight:600;
    font-size:0.95rem;
    color:{color_header};
    list-style:none;
    display:flex;
    align-items:center;
    gap:0.55rem;
    user-select:none;
  ">
    <span style="
        display:inline-flex;align-items:center;justify-content:center;
        width:1.4rem;height:1.4rem;border-radius:50%;
        background:{color_border};color:white;font-size:0.8rem;font-weight:700;
        flex-shrink:0;
    ">{icono}</span>
    Pregunta {i+1}: {pregunta['pregunta']}
  </summary>
  <div style="
    padding:0.85rem 1.2rem 1rem;
    border-top:1px solid {color_border}40;
  ">
    {opciones_html}
    <div style="
        margin-top:0.8rem;
        padding:0.65rem 0.9rem;
        background:rgba(255,255,255,0.75);
        border-radius:8px;
        border-left:3px solid {color_border};
        font-size:0.87rem;
        color:#4a6b54;
        line-height:1.6;
    ">
      {explicacion}
    </div>
  </div>
</details>
"""

        st.markdown(bloques_html, unsafe_allow_html=True)

        total = len(st.session_state.examen)
        porcentaje = (aciertos / total) * 100
        st.markdown("---")

        if porcentaje >= 80:
            st.balloons()
            st.success(f"¡Excelente! Has acertado **{aciertos}/{total}** ({porcentaje:.0f}%)")
        elif porcentaje >= 60:
            st.warning(f"Bien, pero puedes mejorar. Has acertado **{aciertos}/{total}** ({porcentaje:.0f}%)")
        else:
            st.error(f"Necesitas repasar más. Has acertado **{aciertos}/{total}** ({porcentaje:.0f}%)")

        if st.button("Hacer otro examen", use_container_width=True):
            del st.session_state.examen
            del st.session_state.respuestas_usuario
            st.session_state.examen_enviado = False
            st.rerun()