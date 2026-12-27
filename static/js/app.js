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
