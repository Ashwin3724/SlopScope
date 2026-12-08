const textEl = document.getElementById("text");
const resultEl = document.getElementById("result");
const scoreCircle = document.getElementById("score-circle");
const scoreValue = document.getElementById("score-value");
const labelEl = document.getElementById("label");
const confidenceEl = document.getElementById("confidence");
const wordCountEl = document.getElementById("word-count");
const sentCountEl = document.getElementById("sent-count");
const notesEl = document.getElementById("notes");
const signalsEl = document.getElementById("signals");

const SAMPLE = `In today's fast-paced digital landscape, it is important to note that artificial intelligence continues to play a crucial role in transforming industries. By leveraging cutting-edge algorithms and robust frameworks, organizations can unlock the potential of data-driven decision making. This paradigm shift empowers teams to navigate the complexities of modern markets with seamless efficiency. In conclusion, embracing these holistic solutions is a testament to forward-thinking leadership.`;

document.getElementById("sample").addEventListener("click", () => {
  textEl.value = SAMPLE;
});

document.getElementById("clear").addEventListener("click", () => {
  textEl.value = "";
  resultEl.classList.add("hidden");
});

document.getElementById("analyze").addEventListener("click", async () => {
  const text = textEl.value.trim();
  if (!text) {
    textEl.focus();
    return;
  }

  const btn = document.getElementById("analyze");
  btn.disabled = true;
  btn.textContent = "Analyzing\u2026";

  try {
    const res = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
    });
    if (!res.ok) throw new Error("Request failed");
    const data = await res.json();
    render(data);
  } catch (err) {
    alert("Analysis failed. Is the server running?");
  } finally {
    btn.disabled = false;
    btn.textContent = "Analyze";
  }
});

function render(data) {
  resultEl.classList.remove("hidden");
  scoreValue.textContent = data.overall_score;
  labelEl.textContent = data.label;
  confidenceEl.textContent = data.confidence;
  wordCountEl.textContent = data.word_count;
  sentCountEl.textContent = data.sentence_count;

  scoreCircle.classList.remove("ai", "human", "mid");
  if (data.overall_score >= 65) scoreCircle.classList.add("ai");
  else if (data.overall_score <= 38) scoreCircle.classList.add("human");
  else scoreCircle.classList.add("mid");

  notesEl.innerHTML = "";
  if (data.notes && data.notes.length) {
    notesEl.innerHTML = data.notes.map((n) => `<div>${escapeHtml(n)}</div>`).join("");
  }

  signalsEl.innerHTML = data.signals
    .map((s) => {
      const cls = s.score >= 60 ? "ai" : s.score <= 35 ? "human" : "";
      return `
        <div class="signal">
          <div class="signal-head">
            <span>${escapeHtml(s.name)}</span>
            <span>${s.score}</span>
          </div>
          <div class="signal-bar ${cls}"><i style="width:${s.score}%"></i></div>
          <p>${escapeHtml(s.explanation)}</p>
        </div>`;
    })
    .join("");

  resultEl.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}
