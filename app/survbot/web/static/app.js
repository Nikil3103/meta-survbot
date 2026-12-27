const $ = id => document.getElementById(id);
const settings = $("settings");

async function api(path, body) {
  const options = body === undefined ? {} : {
    method: "POST",
    headers: {"Content-Type": "application/json", "X-Survbot": "1"},
    body: body instanceof Blob ? body : JSON.stringify(body)
  };
  const r = await fetch(path, options);
  if (r.status === 401) { location.href = "/login"; throw new Error("login required"); }
  const data = await r.json();
  if (!r.ok) throw new Error(data.error);
  return data;
}

function banner(text) {
  $("banner").textContent = text;
  $("banner").hidden = !text;
}

// ---- status, refreshed every second ----
function list(element, items) {
  element.replaceChildren(...items.map(item => {
    const li = document.createElement("li");
    const badge = document.createElement("span");
    badge.className = "badge " + item.state;
    badge.textContent = item.text;
    li.append(item.label, badge);
    return li;
  }));
}

let emergency = false;
let retryStream = 0;

async function refresh() {
  try {
    const s = await api("/api/status");
    list($("alerts"), s.alerts);
    list($("hardware"), s.hardware);
    emergency = s.emergency;
    $("emergency").textContent = emergency ? "Reset emergency stop" : "Emergency stop";
    $("emergency").classList.toggle("active", emergency);
    document.querySelectorAll("[data-servo]").forEach(
      b => b.classList.toggle("active", b.dataset.servo === s.servo));
    showCamera(s.hardware[0].state === "ok");
    banner(s.default_login ? "You are using admin / admin. Change it in Settings." : "");
  } catch {
    banner("Connection to the robot lost.");
  }
  setTimeout(refresh, 1000);
}

function showCamera(connected) {
  const img = $("stream");
  if (!connected) {
    img.removeAttribute("src");
  } else if (!img.getAttribute("src") || Date.now() > retryStream && retryStream) {
    retryStream = 0;
    img.src = "/stream?t=" + Date.now();
  }
  img.hidden = !connected;
  $("no-video").hidden = connected;
}
$("stream").onerror = () => { retryStream = Date.now() + 2000; };

// ---- driving: hold a button or key ----
let heartbeat = null;
let driving = false;

function drive(command) {
  clearInterval(heartbeat);
  driving = command !== "stop";
  document.querySelectorAll("[data-cmd]").forEach(
    b => b.classList.toggle("active", driving && b.dataset.cmd === command));
  const send = () => api("/api/move", {command}).catch(() => {});
  send();
  if (driving) heartbeat = setInterval(send, 400);
}
const release = () => { if (driving) drive("stop"); };

document.querySelectorAll("[data-cmd]").forEach(b => {
  b.addEventListener("pointerdown", e => { e.preventDefault(); drive(b.dataset.cmd); });
  ["pointerup", "pointercancel", "pointerleave"].forEach(ev => b.addEventListener(ev, release));
});

const keys = {ArrowUp: "forward", w: "forward", ArrowDown: "backward", s: "backward",
              ArrowLeft: "left", a: "left", ArrowRight: "right", d: "right", " ": "stop"};
document.addEventListener("keydown", e => {
  if (settings.open || !keys[e.key]) return;
  e.preventDefault();
  if (!e.repeat) drive(keys[e.key]);
});
document.addEventListener("keyup", e => { if (!settings.open && keys[e.key]) release(); });
window.addEventListener("blur", release);

$("speed").oninput = e => { $("speed-text").textContent = e.target.value + "%"; };
$("speed").onchange = e => {
  api("/api/speed", {speed: Number(e.target.value)}).catch(err => banner(err.message));
  e.target.blur();   // so that the arrow keys drive again
};
$("emergency").onclick = () =>
  api("/api/emergency", {active: !emergency}).catch(err => banner(err.message));
document.querySelectorAll("[data-servo]").forEach(b => {
  b.onclick = () => api("/api/servo", {position: b.dataset.servo}).catch(err => banner(err.message));
});
document.querySelectorAll("[data-test]").forEach(b => {
  b.onclick = async () => {
    b.disabled = true;
    try { await api("/api/test", {device: b.dataset.test}); }
    catch (err) { banner(err.message); }
    b.disabled = false;
  };
});
$("logout").onclick = async () => { await api("/api/logout", {}); location.href = "/login"; };

// ---- settings ----
const say = text => { $("message").textContent = text; settings.scrollTop = 0; };

async function loadFaces() {
  const faces = await api("/api/faces");
  $("faces").replaceChildren(...faces.map(face => {
    const li = document.createElement("li");
    const remove = document.createElement("button");
    remove.type = "button";
    remove.textContent = "Delete";
    remove.onclick = () => api("/api/faces/delete", {file: face.file})
      .then(loadFaces).catch(err => say(err.message));
    li.append(`${face.name} (${face.file})`, remove);
    return li;
  }));
}

$("open-settings").onclick = async () => {
  release();
  const s = await api("/api/settings");
  const f = $("general").elements;
  for (const key of ["sender_email", "receiver_email", "stop_distance_cm"]) f[key].value = s[key];
  f.require_sensor.checked = s.require_sensor;
  f.email_password.value = "";
  f.email_password.placeholder = s.email_password_set ? "Saved. Leave empty to keep it" : "";
  $("account").elements.username.value = s.username;
  say("");
  await loadFaces();
  settings.showModal();
};
$("close-settings").onclick = () => settings.close();

$("general").onsubmit = async e => {
  e.preventDefault();
  const data = Object.fromEntries(new FormData(e.target));
  data.require_sensor = e.target.elements.require_sensor.checked;
  try { await api("/api/settings", data); say("Saved."); }
  catch (err) { say(err.message); }
};
$("face").onsubmit = async e => {
  e.preventDefault();
  const f = e.target.elements;
  try {
    await api("/api/faces?name=" + encodeURIComponent(f.name.value), f.photo.files[0]);
    f.photo.value = "";
    say("Photo added.");
    await loadFaces();
  } catch (err) { say(err.message); }
};
$("account").onsubmit = async e => {
  e.preventDefault();
  try {
    await api("/api/account", Object.fromEntries(new FormData(e.target)));
    location.href = "/login";
  } catch (err) { say(err.message); }
};

refresh();
