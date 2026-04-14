"""
app.py — StudyAI: Asistente inteligente de estudio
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
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Cargar Google Fonts via <link> (más fiable que @import dinámico)
st.markdown(
    '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,600;0,700;1,400&family=Lexend:wght@300;400;500;600;700&display=swap">',
    unsafe_allow_html=True
)

# Cargar estilos CSS desde archivo externo
css = cargar_css("styles.css")
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

# ─────────────────────────────────────────
# PANEL LATERAL
# ─────────────────────────────────────────
with st.sidebar:
    st.markdown("## NoetIA")
    st.markdown("---")

    api_key = st.text_input(
        "Groq API Key",
        type="password",
        placeholder="Pega Aquí tu API Key...",
        help="Obtén tu API Key Gratuita en console.groq.com"
    )

    if api_key:
        st.success("✅ API Conectada")
    else:
        st.info("Introduce tu API Key para Empezar")
        st.markdown("👉 [Obtener API Key Gratuita] (https://console.groq.com/keys)")

    st.markdown("---")
    st.markdown("**¿Cómo Funciona?**")
    st.markdown("1. 📤 Sube tu PDF con Apuntes")
    st.markdown("2. 🤖 La IA Analiza el Contenido")
    st.markdown("3. 💬 Pregunta, Flashcards o Test")
    st.markdown("---")
    st.markdown("*Powered by Groq + Sentence Transformers*")

# ─────────────────────────────────────────
# CABECERA PRINCIPAL
# ─────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1 style="font-family:'Lexend',sans-serif;">NoetIA</h1>
    <p style="font-family:'Lexend',sans-serif;">Sube tus Apuntes y Deja que la IA te Ayude a Estudiar</p>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
# SUBIDA DEL PDF
# ─────────────────────────────────────────
archivo = st.file_uploader(
    "📤 Sube tus Apuntes en PDF",
    type=["pdf"],
    help="Sube un Documento PDF con Apuntes o Material de Estudio"
)

# Pantalla de bienvenida si no hay archivo
if not archivo:
    st.markdown("<h3 style=\"font-family:'Lexend',sans-serif;color:#3d2c4e;\">¿Qué Puedes Hacer con NoetIA?</h3>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div class="feature-card">
            <h3 style="font-family:'Lexend',sans-serif;">Chat con tus Apuntes</h3>
            <p style="font-family:'Lexend',sans-serif;">Haz Preguntas sobre Cualquier Tema y Obtén Respuestas
            basadas Únicamente en tu Propio Material de Estudio.</p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="feature-card">
            <h3 style="font-family:'Lexend',sans-serif;">Flashcards Automáticas</h3>
            <p style="font-family:'Lexend',sans-serif;">Genera Tarjetas con los Conceptos Clave.
            Gíralas, Navega entre Ellas y Repasa cuando Quieras.</p>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class="feature-card">
            <h3 style="font-family:'Lexend',sans-serif;">Examen de Práctica</h3>
            <p style="font-family:'Lexend',sans-serif;">Preguntas Tipo Test Generadas a Partir de tus Apuntes,
            con Corrección Automática y Puntuación.</p>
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
    with st.spinner("🔍 Analizando tu Documento..."):
        texto = extraer_texto_pdf(archivo)
        if not texto:
            st.error("❌ No se Pudo Extraer Texto. ¿Es un PDF Escaneado?")
            st.stop()

        fragmentos = dividir_en_fragmentos(texto)
        modelo_emb = cargar_modelo_embeddings()
        embeddings = generar_embeddings(fragmentos, modelo_emb)
        resumen = generar_resumen(texto, api_key)

        st.session_state.texto = texto
        st.session_state.fragmentos = fragmentos
        st.session_state.embeddings = embeddings
        st.session_state.resumen = resumen
        st.session_state.archivo_procesado = archivo.name
        st.session_state.historial_chat = []

    st.success(f"✅ **'{archivo.name}'** Procesado — {len(fragmentos)} Fragmentos Analizados")

elif not api_key:
    st.warning("⚠️ Introduce tu API Key de Groq en el Panel Lateral.")
    st.stop()

# ─────────────────────────────────────────
# RESUMEN AUTOMÁTICO
# ─────────────────────────────────────────
with st.expander("Resumen Automático del Documento", expanded=True):
    st.markdown(st.session_state.resumen)

st.markdown("---")

# ─────────────────────────────────────────
# PESTAÑAS DE FUNCIONALIDADES
# ─────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["Chat con tus Apuntes", "Flashcards", "Examen de Práctica"])

# ══════════════════════════════════════════
# PESTAÑA 1: CHAT / Q&A
# ══════════════════════════════════════════
with tab1:
    st.markdown("<h3 style=\"font-family:'Lexend',sans-serif;color:#3d2c4e;\">💬 Pregunta lo que quieras sobre tus apuntes</h3>", unsafe_allow_html=True)
    st.markdown("<p style=\"font-family:'Lexend',sans-serif;color:#b89ec4;font-size:0.85rem;\">El sistema busca en tu documento y responde basándose únicamente en tu contenido.</p>", unsafe_allow_html=True)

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
    st.markdown("<h3 style=\"font-family:'Lexend',sans-serif;color:#3d2c4e;\">🃏 Flashcards de estudio</h3>", unsafe_allow_html=True)
    st.markdown("<p style=\"font-family:'Lexend',sans-serif;color:#b89ec4;font-size:0.85rem;\">Genera tarjetas con los conceptos más importantes de tus apuntes.</p>", unsafe_allow_html=True)

    col_cfg1, col_cfg2 = st.columns([2, 1])
    with col_cfg1:
        num_tarjetas = st.slider("Número de flashcards a generar", 3, 15, 6)
    with col_cfg2:
        st.markdown("<br>", unsafe_allow_html=True)
        generar_btn = st.button("✨ Generar flashcards", use_container_width=True, type="primary")

    if generar_btn:
        with st.spinner("Creando tus flashcards..."):
            respuesta_raw = generar_flashcards(st.session_state.texto, num_tarjetas, api_key)
            tarjetas = extraer_json(respuesta_raw)
            if tarjetas:
                st.session_state.tarjetas = tarjetas
                st.session_state.tarjeta_actual = 0
                st.session_state.mostrar_reverso = False
                st.success(f"✅ {len(tarjetas)} flashcards generadas")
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
                etiqueta = "📖 Reverso — Respuesta"
                contenido = tarjetas[idx]["reverso"]
                color_bg = "linear-gradient(135deg, #f8bbd0, #f3e5f5)"
            else:
                etiqueta = "❓ Frente — Pregunta"
                contenido = tarjetas[idx]["frente"]
                color_bg = "linear-gradient(135deg, #f3e5f5, #e1bee7)"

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
                if st.button("🔄 Girar tarjeta", use_container_width=True):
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
    st.markdown("<h3 style=\"font-family:'Lexend',sans-serif;color:#3d2c4e;\">📝 Examen de práctica</h3>", unsafe_allow_html=True)
    st.markdown("<p style=\"font-family:'Lexend',sans-serif;color:#b89ec4;font-size:0.85rem;\">Genera preguntas tipo test y comprueba cuánto has aprendido.</p>", unsafe_allow_html=True)

    col_q1, col_q2 = st.columns([2, 1])
    with col_q1:
        num_preguntas = st.slider("Número de preguntas", 3, 10, 5)
    with col_q2:
        st.markdown("<br>", unsafe_allow_html=True)
        generar_examen_btn = st.button("🎯 Generar examen", use_container_width=True, type="primary")

    if generar_examen_btn:
        with st.spinner("Preparando tu examen..."):
            respuesta_raw = generar_examen(st.session_state.texto, num_preguntas, api_key)
            preguntas = extraer_json(respuesta_raw)
            if preguntas:
                st.session_state.examen = preguntas
                st.session_state.respuestas_usuario = {}
                st.session_state.examen_enviado = False
                st.success(f"✅ Examen generado con {len(preguntas)} preguntas")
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
        if st.button("✅ Enviar respuestas y ver corrección", use_container_width=True, type="primary"):
            st.session_state.examen_enviado = True
            st.rerun()

    if st.session_state.get("examen_enviado", False) and "examen" in st.session_state:
        st.markdown("---")
        st.markdown("<h3 style=\"font-family:'Lexend',sans-serif;color:#3d2c4e;\">📊 Resultados del examen</h3>", unsafe_allow_html=True)

        aciertos = 0
        for i, pregunta in enumerate(st.session_state.examen):
            respuesta_usuario = st.session_state.respuestas_usuario.get(i)
            es_correcta = respuesta_usuario == pregunta["correcta"]
            if es_correcta:
                aciertos += 1

            icono = "✅" if es_correcta else "❌"
            with st.expander(f"{icono} Pregunta {i + 1}: {pregunta['pregunta']}"):
                for opcion in pregunta["opciones"]:
                    letra = opcion[0]
                    if letra == pregunta["correcta"]:
                        st.markdown(f"✅ **{opcion}** ← Respuesta correcta")
                    elif letra == respuesta_usuario:
                        st.markdown(f"❌ ~~{opcion}~~ ← Tu respuesta")
                    else:
                        st.markdown(f"&nbsp;&nbsp;&nbsp;{opcion}")
                st.info(f"💡 {pregunta['explicacion']}")

        total = len(st.session_state.examen)
        porcentaje = (aciertos / total) * 100
        st.markdown("---")

        if porcentaje >= 80:
            st.balloons()
            st.success(f"🎉 ¡Excelente! Has acertado **{aciertos}/{total}** ({porcentaje:.0f}%)")
        elif porcentaje >= 60:
            st.warning(f"👍 Bien, pero puedes mejorar. Has acertado **{aciertos}/{total}** ({porcentaje:.0f}%)")
        else:
            st.error(f"📚 Necesitas repasar más. Has acertado **{aciertos}/{total}** ({porcentaje:.0f}%)")

        if st.button("🔄 Hacer otro examen", use_container_width=True):
            del st.session_state.examen
            del st.session_state.respuestas_usuario
            st.session_state.examen_enviado = False
            st.rerun()