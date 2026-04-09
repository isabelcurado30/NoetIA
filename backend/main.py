from transformers import pipeline
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, UploadFile, File, Form
import PyPDF2
import re
import io
import random

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ Modelo ligero que no congela la máquina
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline as hf_pipeline
tokenizer = AutoTokenizer.from_pretrained("sshleifer/distilbart-cnn-12-6")
model = AutoModelForSeq2SeqLM.from_pretrained("sshleifer/distilbart-cnn-12-6")
summarizer = hf_pipeline("text2text-generation", model=model, tokenizer=tokenizer, device=-1)


@app.get("/")
def home():
    return {"mensaje": "NoetIA esta viva"}


def extraer_texto(contents: bytes) -> str:
    pdf = PyPDF2.PdfReader(io.BytesIO(contents))
    text = ""
    for page in pdf.pages:
        text += (page.extract_text() or "").replace("\n", " ")
    return re.sub(r"\s+", " ", text).strip()


def generar_resumen(text: str) -> str:
    fragmento = text[:3000]  # antes 800, ahora procesa mucho más texto
    largo = len(fragmento.split())
    max_len = min(300, max(80, largo // 3))  # resumen más largo
    min_len = min(80, max_len - 20)          # mínimo más amplio

    resultado = summarizer(
        fragmento,
        max_length=max_len,
        min_length=min_len,
        do_sample=False
    )
    return resultado[0]["generated_text"]


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...), mode: str = Form(...)):
    mode = mode.strip().lower()
    print("MODE RECIBIDO:", repr(mode))

    contents = await file.read()
    texto = extraer_texto(contents)

    if not texto:
        return {"error": "No se pudo extraer texto del PDF."}

    # ✅ Protección por si el texto es muy corto
    if len(texto.split()) < 20:
        return {"error": "El PDF tiene muy poco texto para procesar."}

    resumen = generar_resumen(texto)

    # RESUMEN
    if mode == "resumen":
        return {
            "filename": file.filename,
            "resumen": resumen,
            "flashcards": []
        }

    # FLASHCARDS
    if mode == "flashcards":
        frases = [f.strip() for f in resumen.split(". ") if len(f.strip()) > 15]
        flashcards = []

        for frase in frases[:5]:
            palabras = frase.split()
            if len(palabras) > 4:
                concepto = " ".join(palabras[:3]) + "..."
                pregunta = "¿Qué se dice sobre: " + concepto + "?"
            else:
                pregunta = "¿Qué afirma el texto en este punto?"
            flashcards.append({"pregunta": pregunta, "respuesta": frase})

        if not flashcards:
            flashcards = [{"pregunta": "¿De qué trata el texto?", "respuesta": resumen}]

        return {"resumen": resumen, "flashcards": flashcards}

    # TEST
    if mode == "test":
        frases = [f.strip() for f in resumen.split(". ") if len(f.strip()) > 15]
        preguntas = []

        for i, frase in enumerate(frases[:4]):
            palabras = frase.split()
            if len(palabras) < 5:
                continue

            mitad = len(palabras) // 2
            correcta = " ".join(palabras[mitad:])
            inicio = " ".join(palabras[:mitad])

            otras = [f for j, f in enumerate(frases) if j != i]
            distractores = []
            for otra in otras[:3]:
                p = otra.split()
                if len(p) > 3:
                    distractores.append(" ".join(p[:4]) + "...")

            while len(distractores) < 3:
                distractores.append("Ninguna de las anteriores")

            opciones = distractores[:3] + [correcta]
            random.shuffle(opciones)

            preguntas.append({
                "pregunta": "¿Cómo continúa esta idea: " + inicio + "?",
                "opciones": opciones,
                "correcta": correcta
            })

        if not preguntas:
            op1 = resumen[:80]
            preguntas = [{
                "pregunta": "¿De qué trata el documento?",
                "opciones": [op1, "No se menciona", "Es un texto técnico", "El autor no especifica"],
                "correcta": op1
            }]

        return {"resumen": resumen, "test": preguntas}

    # EXPLICACION
    if mode == "explicacion":
        parrafos = resumen.split(". ")
        explicacion = []

        for i, p in enumerate(parrafos):
            if len(p.strip()) > 10:
                explicacion.append({
                    "titulo": "Punto " + str(i + 1),
                    "contenido": p.strip() + "."
                })

        if not explicacion:
            explicacion = [{"titulo": "Resumen general", "contenido": resumen}]

        return {"resumen": resumen, "explicacion": explicacion}

    return {"filename": file.filename, "resumen": resumen, "flashcards": []}