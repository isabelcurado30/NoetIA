let mode = "resumen";

document.addEventListener("DOMContentLoaded", () => {  // Bug 1: "DOMContentLoader" → "DOMContentLoaded"

    document.getElementById("fileInput").setAttribute("accept", ".pdf");

    document.getElementById("fileInput").addEventListener("change", function () {
        const file = this.files[0];
        if (file && !file.name.endsWith(".pdf")) {
            alert("Solo se admiten archivos PDF");
            this.value = "";
            document.getElementById("fileName").innerText = "Ningún Archivo Seleccionado";
            return;
        }
        document.getElementById("fileName").innerText = file?.name || "Ningún Archivo Seleccionado";
    });

    document.querySelectorAll(".mode").forEach(btn => {
        btn.addEventListener("click", () => {
            document.querySelectorAll(".mode").forEach(b => b.classList.remove("active"));
            btn.classList.add("active");
            mode = btn.dataset.mode;

            const placeholders = {
                resumen: "Aquí aparecerá tu resumen...",
                flashcards: "Aquí aparecerán tus flashcards...",
                test: "Aquí aparecerá tu test...",
                explicacion: "Aquí aparecerá la explicación..."
            };
            document.getElementById("output").innerHTML = placeholders[mode] || "";
        });
    });
});

async function uploadFile() {
    const fileInput = document.getElementById("fileInput");
    const output = document.getElementById("output");
    const file = fileInput.files[0];

    if (!file) {
        alert("Selecciona un archivo primero");
        return;
    }

    const formData = new FormData();
    formData.append("file", file);
    formData.append("mode", mode);  // Bug 2: era append("file", mode) — campo duplicado y con nombre incorrecto

    try {
        output.innerHTML = `
            <div style="text-align: center; padding: 2rem; opacity: 0.7;">
                <div class="spinner"></div>
                <p>Generando contenido...</p>
            </div>
        `;

        const response = await fetch("http://localhost:8080/upload", {
            method: "POST",
            body: formData
        });

        if (!response.ok) {
            const err = await response.json().catch(() => ({}));
            throw new Error(err.detail || "Error en el servidor");
        }

        const data = await response.json();
        console.log("DATA:", JSON.stringify(data, null, 2));

        if (data.error) {
            output.innerHTML = `<p style="color: red">${data.error}</p>`;
            return;
        }

        // RESUMEN
        if (mode === "resumen") {
            output.innerHTML = `<p>${data.resumen || "No se pudo generar el resumen"}</p>`;  // Bug 3: comillas simples impedían que funcionara el template literal
        }

        // FLASHCARDS
        else if (mode === "flashcards") {
            if (!data.flashcards || data.flashcards.length === 0) {
                output.innerHTML = `<p>No se generaron flashcards</p>`;
                return;
            }
            output.innerHTML = data.flashcards.map(card => `
                <div class="flashcard">
                    <div class="card-inner">
                        <div class="card-front">${card.pregunta}</div>
                        <div class="card-back">${card.respuesta}</div>
                    </div>
                </div>
            `).join("");
        }

        // TEST
        else if (mode === "test") {
            if (!data.test || data.test.length === 0) {
                output.innerHTML = `<p>No se pudo generar el test</p>`;
                return;
            }
            output.innerHTML = data.test.map((q, i) => `
                <div class="test-question">
                    <p><strong>Pregunta ${i + 1}:</strong> ${q.pregunta}</p>
                    <div class="test-options">
                        ${q.opciones.map(op => `
                            <button class="test-option" onclick="checkAnswer(this, '${escapar(op)}', '${escapar(q.correcta)}')">
                                ${op}
                            </button>
                        `).join("")}
                    </div>
                </div>
            `).join("");
        }

        // EXPLICACIÓN
        else if (mode === "explicacion") {
            if (!data.explicacion || data.explicacion.length === 0) {
                output.innerHTML = `<p>${data.resumen || "Sin explicación disponible"}</p>`;
                return;
            }
            output.innerHTML = data.explicacion.map(punto => `  
                <div class="explicacion-punto">
                    <h4>${punto.titulo}</h4>
                    <p>${punto.contenido}</p>
                </div>
            `).join("");
        }

    } catch (error) {
        console.error(error);
        output.innerHTML = `<p style="color: red">Error: ${error.message}</p>`;  // Bug 6: "colo" → "color"
    }
}

function checkAnswer(btn, seleccionada, correcta) {
    const contenedor = btn.closest(".test-options");
    contenedor.querySelectorAll(".test-option").forEach(b => b.disabled = true);

    if (seleccionada === correcta) {
        btn.style.background = "#22C55E";
        btn.style.color = "white";  // Bug 5: "#white" → "white"
    } else {
        btn.style.background = "#EF4444";
        btn.style.color = "white";
        contenedor.querySelectorAll(".test-option").forEach(b => {
            if (b.textContent.trim() === correcta) {
                b.style.background = "#22C55E";
                b.style.color = "white";
            }
        });
    }
}

function escapar(str) {
    return str.replace(/'/g, "\\'").replace(/"/g, "&quot;");
}