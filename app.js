/**
 * Matrix Transform Lab — single-file app logic.
 *
 * Handles matrix input, communicates with the Python server's
 * /api/manim/render endpoint, and displays the resulting video/image
 * in the main viewport.
 */

// ── DOM refs ──
const dimSelect     = document.getElementById("dimSelect");
const matrixAEl     = document.getElementById("matrixA");
const matrixBEl     = document.getElementById("matrixB");
const resultEl      = document.getElementById("resultMatrix");
const renderBtn     = document.getElementById("renderBtn");
const renderBtnText = document.getElementById("renderBtnText");
const renderSpinner = document.getElementById("renderSpinner");
const resetBtn      = document.getElementById("resetBtn");
const statusText    = document.getElementById("statusText");
const videoEl       = document.getElementById("manimVideo");
const imageEl       = document.getElementById("manimImage");
const placeholder   = document.getElementById("placeholder");

// ── state ──
let dimension = 2;

// ── defaults ──
const DEFAULTS = {
  1: { a: [[1.5]],              b: [[0.7]]             },
  2: { a: [[1, 1],[0, 1]],     b: [[0.8, -0.3],[0.4, 1.2]] },
  3: { a: [[1.1, 0.3, 0.15],[-0.2, 1.0, 0.2],[0.1, 0.25, 1.05]],
       b: [[0.9, -0.4, 0.15],[0.35, 1.15, -0.2],[0.05, 0.3, 1.1]] },
};

// ── helpers ──
function setStatus(msg)   { statusText.textContent = msg; }
function round3(v)        { return Math.round(v * 1000) / 1000; }

function buildGrid(parent, values, prefix) {
  parent.innerHTML = "";
  parent.className = `matrix-grid cols-${dimension}`;
  for (let r = 0; r < dimension; r++) {
    for (let c = 0; c < dimension; c++) {
      const input = document.createElement("input");
      input.type = "number";
      input.step = "0.01";
      input.className = "matrix-input";
      input.id = `${prefix}-${r}-${c}`;
      input.value = String(values[r][c]);
      parent.appendChild(input);
    }
  }
}

function readMatrix(prefix) {
  return Array.from({ length: dimension }, (_, r) =>
    Array.from({ length: dimension }, (_, c) => {
      const v = parseFloat(document.getElementById(`${prefix}-${r}-${c}`).value);
      return isFinite(v) ? v : 0;
    })
  );
}

function matMul(L, R) {
  const n = L.length;
  return Array.from({ length: n }, (_, r) =>
    Array.from({ length: n }, (_, c) => {
      let s = 0;
      for (let i = 0; i < n; i++) s += L[r][i] * R[i][c];
      return s;
    })
  );
}

function formatMatrix(M) {
  return M.map(row =>
    "[ " + row.map(v => round3(v).toFixed(3)).join("   ") + " ]"
  ).join("\n");
}

function renderInputs() {
  const d = DEFAULTS[dimension];
  buildGrid(matrixAEl, d.a, "a");
  buildGrid(matrixBEl, d.b, "b");
  resultEl.textContent = "—";
}

function showMedia(src, type) {
  placeholder.classList.add("hidden");
  if (type === "image") {
    videoEl.pause();
    videoEl.removeAttribute("src");
    videoEl.style.display = "none";
    imageEl.src = src;
    imageEl.style.display = "block";
  } else {
    imageEl.removeAttribute("src");
    imageEl.style.display = "none";
    videoEl.src = src;
    videoEl.style.display = "block";
    videoEl.load();
    videoEl.play().catch(() => {});
  }
}

function setLoading(on) {
  renderBtn.disabled = on;
  renderBtnText.textContent = on ? "Rendering…" : "Render Transformation";
  renderSpinner.classList.toggle("hidden", !on);
}

// ── events ──
dimSelect.addEventListener("change", () => {
  dimension = Number(dimSelect.value);
  renderInputs();
  setStatus(`Switched to ${dimension}×${dimension} matrices.`);
});

resetBtn.addEventListener("click", () => {
  renderInputs();
  videoEl.pause();
  videoEl.removeAttribute("src");
  videoEl.style.display = "none";
  imageEl.removeAttribute("src");
  imageEl.style.display = "none";
  placeholder.classList.remove("hidden");
  setStatus("Reset.");
});

renderBtn.addEventListener("click", async () => {
  const A = readMatrix("a");
  const B = readMatrix("b");
  const C = matMul(B, A);
  resultEl.textContent = formatMatrix(C);

  setLoading(true);
  setStatus("Rendering with Manim… this may take a few seconds.");

  try {
    const res = await fetch("/api/manim/render", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ matrixA: A, matrixB: B, dimension }),
    });
    const data = await res.json();

    if (!res.ok || !data.ok) throw new Error(data.error || "Unknown error");

    showMedia(`/${data.mediaPath}?v=${Date.now()}`, data.mediaType || "video");
    setStatus(
      data.mediaType === "image"
        ? "Render complete (still frame — install ffmpeg for video)."
        : "Render complete."
    );
  } catch (err) {
    setStatus(`Render failed: ${err.message}`);
  } finally {
    setLoading(false);
  }
});

// ── init ──
renderInputs();
