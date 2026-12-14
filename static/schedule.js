const $ = selector => document.querySelector(selector);
const day = $("#day");
const form = $("form");
const {room, start, end, title} = form.elements;
const slots = [...document.querySelectorAll(".slot")];
const statusLine = $("[role=status]");
const url = "/api/bookings";
let requestId = 0;

function today() {
  const now = new Date();
  day.valueAsDate = new Date(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()));
  changeDay();
}

function notify(text, error = false) {
  statusLine.textContent = text;
  statusLine.classList.toggle("error", error);
}

function highlight() {
  for (const cell of slots) {
    const {room: resource, time} = cell.dataset;
    const chosen = room.value === resource && start.value <= time && time < end.value;
    cell.classList.toggle("selected", chosen && !cell.disabled);
  }
}

function render(rows) {
  const items = $("#items");
  items.textContent = rows.length ? "" : "На эту дату пока нет занятий.";
  for (const row of rows) {
    const entry = document.createElement("div");
    entry.className = "entry";
    const time = document.createElement("b");
    time.textContent = row.start + " – " + row.end;
    const resource = document.createElement("span");
    resource.textContent = row.room;
    entry.append(time, resource, document.createTextNode(row.title));
    items.append(entry);
  }
  for (const cell of slots) {
    const {room, time} = cell.dataset;
    const busy = rows.find(r => r.room === room && r.start <= time && time < r.end);
    cell.disabled = Boolean(busy);
    cell.classList.toggle("busy", cell.disabled);
    cell.title = room + " · " + time + " · " + (busy?.title ?? "Свободно");
  }
  highlight();
}

async function load() {
  const id = ++requestId;
  $(".submit").disabled = true;
  for (const cell of slots) {
    cell.disabled = true;
    cell.classList.remove("busy", "selected");
    cell.title = "";
  }
  if (!day.checkValidity()) {
    $("#items").textContent = "Укажите дату.";
    $("#when").textContent = "";
    return;
  }
  $("#when").textContent = day.valueAsDate.toLocaleDateString("ru", {
    dateStyle: "full", timeZone: "UTC"
  });
  $("#items").textContent = "Загрузка…";
  try {
    const response = await fetch(url + "?day=" + day.value, {cache: "no-store"});
    const data = await response.json();
    if (id !== requestId) return;
    if (!response.ok) throw new Error();
    render(data);
    $(".submit").disabled = false;
  } catch {
    if (id === requestId) $("#items").textContent = "Расписание недоступно. Обновите страницу.";
  }
}

function changeDay() {
  notify("");
  load();
}

$("#today").onclick = today;
$("#back").onclick = () => { day.stepDown(); changeDay(); };
$("#next").onclick = () => { day.stepUp(); changeDay(); };
day.onchange = changeDay;
form.onchange = highlight;
start.onchange = () => {
  if (end.value <= start.value) end.selectedIndex = start.selectedIndex;
};
for (const cell of slots) {
  cell.onclick = () => {
    room.value = cell.dataset.room;
    start.value = cell.dataset.time;
    end.selectedIndex = start.selectedIndex;
    highlight();
    notify("");
    title.focus();
  };
}

form.onsubmit = async event => {
  event.preventDefault();
  if (!day.reportValidity()) return;
  const data = {day: day.value, ...Object.fromEntries(new FormData(form))};
  const controls = document.querySelectorAll("input, select, button");
  for (const control of controls) control.disabled = true;
  notify("Сохраняем…");
  try {
    const response = await fetch(url, {
      method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify(data)
    });
    const body = await response.json();
    if (response.ok) {
      title.value = "";
      notify("Бронь добавлена в расписание.");
    } else {
      notify(body.error, true);
    }
  } catch {
    notify("Ответ не получен. Проверьте расписание перед повтором.", true);
  } finally {
    for (const control of controls) control.disabled = false;
    await load();
  }
};
end.selectedIndex = 1;
today();
