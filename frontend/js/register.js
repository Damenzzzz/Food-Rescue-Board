const form = document.getElementById("register-form");
const alertEl = document.getElementById("alert");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  hideAlert(alertEl);
  const full_name = document.getElementById("full_name").value.trim();
  const email = document.getElementById("email").value.trim();
  const password = document.getElementById("password").value;

  if (full_name.length < 2) return showAlert(alertEl, "error", "Name must be at least 2 characters");
  if (!email.includes("@")) return showAlert(alertEl, "error", "Enter a valid email");
  if (password.length < 8) return showAlert(alertEl, "error", "Password must be at least 8 characters");

  const button = form.querySelector("button");
  button.disabled = true;
  button.textContent = "Creating...";
  try {
    await api("/auth/register", { method: "POST", body: { full_name, email, password } });
    const data = await api("/auth/login", { method: "POST", body: { email, password } });
    setToken(data.access_token);
    location.href = "index.html";
  } catch (e) {
    showAlert(alertEl, "error", e.message);
    button.disabled = false;
    button.textContent = "Create account";
  }
});

initPage();
