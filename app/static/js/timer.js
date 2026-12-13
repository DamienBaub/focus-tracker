// Pomodoro timer. Runs in the browser; tells the server when a focus block ends.
const display = document.getElementById("timer-display");
const modeLabel = document.getElementById("timer-mode");
const ring = document.getElementById("timer-ring");
const button = document.getElementById("timer-button");
const cycle = document.getElementById("timer-cycle");

let mode = "focus";          // "focus" or "break"
let totalSeconds = 25 * 60;
let remaining = totalSeconds;
let intervalId = null;

function cycleMinutes() {
  const [focus, rest] = cycle.value.split("/").map(Number);
  return { focus, rest };
}

function render() {
  const m = String(Math.floor(remaining / 60)).padStart(2, "0");
  const s = String(remaining % 60).padStart(2, "0");
  display.textContent = `${m}:${s}`;
  modeLabel.textContent = mode === "focus" ? "Focus" : "Break";
  ring.style.setProperty("--p", (100 * remaining) / totalSeconds);
  document.title = intervalId ? `${m}:${s} · ${modeLabel.textContent}` : "AI Engineer Focus Tracker";
}

function reset(newMode) {
  mode = newMode;
  const { focus, rest } = cycleMinutes();
  totalSeconds = (mode === "focus" ? focus : rest) * 60;
  remaining = totalSeconds;
  render();
}

async function logFocus(minutes) {
  await fetch("/focus", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({ minutes }),
  });
  htmx.trigger(document.body, "data-changed");  // refresh the cards that listen for it
}

function tick() {
  remaining -= 1;
  if (remaining <= 0) {
    stop();
    if (mode === "focus") {
      logFocus(cycleMinutes().focus);
      reset("break");
      button.textContent = "Start Break";
    } else {
      reset("focus");
      button.textContent = "Start Focus Session";
    }
    return;
  }
  render();
}

function stop() {
  clearInterval(intervalId);
  intervalId = null;
}

button.addEventListener("click", () => {
  if (intervalId) {
    stop();
    button.textContent = "Resume";
  } else {
    intervalId = setInterval(tick, 1000);
    button.textContent = "Pause";
  }
  render();
});

cycle.addEventListener("change", () => { stop(); reset("focus"); button.textContent = "Start Focus Session"; });

reset("focus");
