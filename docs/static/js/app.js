/* GovDoc AI — Client Helpers (Tamil TTS, Checklist Toggle, AI Chat) */

function speakText(text, langCode) {
  if (!("speechSynthesis" in window)) {
    alert("Voice read-aloud is not supported in this browser.");
    return;
  }
  window.speechSynthesis.cancel();
  const utter = new SpeechSynthesisUtterance(text);
  utter.lang = langCode === "ta" ? "ta-IN" : "en-IN";
  utter.rate = 0.94;
  window.speechSynthesis.speak(utter);
}

function stopSpeech() {
  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }
}

async function toggleChecklistItem(appId, itemId, checkbox) {
  const row = document.getElementById("task-" + itemId);
  const completed = checkbox.checked;
  try {
    const resp = await fetch(`/applications/${appId}/checklist/${itemId}/toggle`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ completed }),
    });
    if (!resp.ok) throw new Error("Update failed");
    if (row) row.classList.toggle("done", completed);

    const boxes = document.querySelectorAll(".checklist-item input[type='checkbox']");
    const doneCount = Array.from(boxes).filter((b) => b.checked).length;
    const pct = boxes.length ? Math.round((doneCount / boxes.length) * 100) : 100;
    const bar = document.getElementById("checklist-progress-bar");
    const label = document.getElementById("checklist-progress-label");
    if (bar) bar.style.width = pct + "%";
    if (label) label.textContent = `${doneCount} / ${boxes.length} completed (${pct}%)`;
  } catch (err) {
    checkbox.checked = !completed;
    alert("Could not update checklist item. Please try again.");
  }
}

function fillDemoCreds(email, password) {
  const e = document.getElementById("email");
  const p = document.getElementById("password");
  if (e && p) {
    e.value = email;
    p.value = password;
  }
}

async function sendAssistantMessage(appId, lang) {
  const input = document.getElementById("assistant-input");
  const box = document.getElementById("chat-box");
  if (!input || !box) return;
  const question = input.value.trim();
  if (!question) return;

  const userDiv = document.createElement("div");
  userDiv.className = "msg msg-user";
  userDiv.textContent = question;
  box.appendChild(userDiv);
  input.value = "";
  box.scrollTop = box.scrollHeight;

  try {
    const resp = await fetch("/api/assistant/explain", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ application_id: appId, question, language: lang }),
    });
    const data = await resp.json();
    const aiDiv = document.createElement("div");
    aiDiv.className = "msg msg-ai";
    const ta = document.createElement("div");
    ta.style.fontWeight = "600";
    ta.textContent = data.answer_ta || "";
    const en = document.createElement("div");
    en.className = "msg-meta";
    en.textContent = data.answer_en || "";
    aiDiv.appendChild(ta);
    aiDiv.appendChild(en);
    box.appendChild(aiDiv);
    box.scrollTop = box.scrollHeight;
  } catch (err) {
    const errDiv = document.createElement("div");
    errDiv.className = "msg msg-ai";
    errDiv.textContent = "Unable to reach the assistant right now. Please try again.";
    box.appendChild(errDiv);
  }
}

function askQuickPrompt(appId, lang, promptText) {
  const input = document.getElementById("assistant-input");
  if (input) {
    input.value = promptText;
    sendAssistantMessage(appId, lang);
  }
}

/* ===== 3D Mouse-Tilt Card Effect ===== */
document.querySelectorAll(".card, .hero-preview").forEach((el) => {
  el.addEventListener("mousemove", (e) => {
    const rect = el.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;
    const cx = rect.width / 2;
    const cy = rect.height / 2;
    const dx = (x - cx) / cx;
    const dy = (y - cy) / cy;
    const rotateX = (dy * -6).toFixed(2);
    const rotateY = (dx * 6).toFixed(2);
    el.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) scale3d(1.02,1.02,1.02)`;
  });
  el.addEventListener("mouseleave", () => {
    el.style.transform = "perspective(1000px) rotateX(0) rotateY(0) scale3d(1,1,1)";
  });
});

/* ===== Scroll-Reveal 3D ===== */
const observer = new IntersectionObserver(
  (entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add("visible");
        observer.unobserve(entry.target);
      }
    });
  },
  { threshold: 0.12, rootMargin: "0px 0px -60px 0px" }
);
document.querySelectorAll(".reveal, .card, .stat-card, .section h2").forEach((el) =>
  observer.observe(el)
);

/* ===== Parallax Orbs on Move ===== */
document.addEventListener("mousemove", (e) => {
  const x = (e.clientX / window.innerWidth) * 100;
  const y = (e.clientY / window.innerHeight) * 100;
  document.querySelectorAll(".orb").forEach((orb, i) => {
    const speed = (i + 1) * 0.06;
    orb.style.transform = `translate(${x * speed}px, ${y * speed}px)`;
  });
});
