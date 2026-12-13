// Sends a question to /assistant/chat and shows the answer as it streams in.
const form = document.getElementById("chat-form");
const input = form.elements.message;
const log = document.getElementById("chat-log");

function addBubble(text, who) {
  const div = document.createElement("div");
  div.className = `bubble ${who}`;
  div.textContent = text;
  log.appendChild(div);
  log.scrollTop = log.scrollHeight;
  return div;
}

async function ask(message) {
  addBubble(message, "user");
  const answer = addBubble("...", "bot");
  const response = await fetch("/assistant/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message }),
  });
  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  answer.textContent = "";
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    answer.textContent += decoder.decode(value, { stream: true });
    log.scrollTop = log.scrollHeight;
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const message = input.value.trim();
  if (!message) return;
  input.value = "";
  ask(message);
});

document.querySelectorAll(".quick button").forEach((btn) =>
  btn.addEventListener("click", () => ask(btn.dataset.prompt))
);
