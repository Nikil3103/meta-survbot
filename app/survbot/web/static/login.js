document.getElementById("login").addEventListener("submit", async e => {
  e.preventDefault();
  const message = document.getElementById("message");
  try {
    const r = await fetch("/api/login", {
      method: "POST",
      headers: {"Content-Type": "application/json", "X-Survbot": "1"},
      body: JSON.stringify(Object.fromEntries(new FormData(e.target)))
    });
    if (r.ok) location.href = "/";
    else message.textContent = (await r.json()).error;
  } catch {
    message.textContent = "Robot unreachable.";
  }
});
