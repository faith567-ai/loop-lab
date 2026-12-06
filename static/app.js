const $ = (sel) => document.querySelector(sel);
let demos = [];
let current = null;
let steps = [];

async function init() {
  const res = await fetch("/api/demos");
  demos = await res.json();
  const nav = $("#nav");
  for (const demo of demos) {
    const btn = document.createElement("button");
    btn.textContent = demo.title;
    btn.dataset.id = demo.id;
    btn.addEventListener("click", () => select(demo.id));
    nav.append(btn);
  }
  select(demos[0].id);
  loadHistory();
}

function select(id) {
  current = demos.find((d) => d.id === id);
  for (const btn of document.querySelectorAll("nav button")) {
    btn.setAttribute("aria-current", btn.dataset.id === id ? "true" : "false");
  }
  $("#title").textContent = current.title;
  $("#summary").textContent = current.summary;
  $("#code").textContent = current.code;
  $("#error").textContent = "";
  $("#output").hidden = true;

  const fields = $("#fields");
  fields.replaceChildren();
  for (const f of current.fields) {
    const label = document.createElement("label");
    label.textContent = f.label;
    const input = document.createElement("input");
    input.type = f.type;
    input.name = f.name;
    input.value = f.default;
    label.append(input);
    fields.append(label);
  }
}

$("#form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const params = {};
  for (const input of $("#fields").querySelectorAll("input")) {
    params[input.name] = input.value;
  }
  $("#error").textContent = "";
  try {
    const res = await fetch(`/api/run/${current.id}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(params),
    });
    const data = await res.json();
    if (!res.ok) {
      $("#error").textContent = data.error || "Something went wrong.";
      $("#output").hidden = true;
      return;
    }
    render(data);
    loadHistory();
  } catch {
    $("#error").textContent = "Could not reach the server. Is app.py running?";
  }
});

function render(data) {
  steps = data.steps;
  $("#output").hidden = false;

  const tape = $("#tape");
  tape.replaceChildren();
  steps.forEach((s, index) => {
    const cell = document.createElement("button");
    cell.type = "button";
    cell.className = `cell ${s.status}`;
    cell.textContent = Object.values(s.vars).join(" ");
    cell.title = s.note;
    cell.addEventListener("click", () => show(index));
    tape.append(cell);
  });

  const scrub = $("#scrub");
  scrub.disabled = steps.length === 0;
  scrub.max = Math.max(steps.length - 1, 0);
  scrub.value = 0;
  scrub.oninput = () => show(Number(scrub.value));

  const after = $("#after");
  after.replaceChildren();
  for (const [name, value] of Object.entries(data.after)) {
    const row = document.createElement("div");
    const dt = document.createElement("dt");
    dt.textContent = name;
    const dd = document.createElement("dd");
    dd.textContent = value;
    row.append(dt, dd);
    after.append(row);
  }
  $("#lesson").textContent = data.lesson;

  if (steps.length) {
    show(0);
  } else {
    $("#vars").replaceChildren();
    $("#note").textContent = "The loop body never ran, so the loop variable was never assigned.";
    $("#count").textContent = "0 of 0";
  }
}

function show(index) {
  const step = steps[index];
  const vars = $("#vars");
  vars.replaceChildren();
  for (const [name, value] of Object.entries(step.vars)) {
    const box = document.createElement("div");
    const label = document.createElement("small");
    label.textContent = name;
    const val = document.createElement("strong");
    val.textContent = value;
    box.append(label, val);
    vars.append(box);
  }
  $("#note").textContent = step.note;
  $("#count").textContent = `${index + 1} of ${steps.length}`;
  $("#scrub").value = index;
  document.querySelectorAll(".cell").forEach((cell, i) => cell.classList.toggle("active", i === index));
}

async function loadHistory() {
  const res = await fetch("/api/history");
  const runs = await res.json();
  const list = $("#history");
  list.replaceChildren();
  if (!runs.length) return;
  for (const run of runs) {
    const li = document.createElement("li");
    li.textContent = `${run.demo}: ${run.iterations} iterations`;
    list.append(li);
  }
}

init();
