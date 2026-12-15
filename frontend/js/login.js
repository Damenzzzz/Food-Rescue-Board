const form = document.getElementById("login-form");
const alertEl = document.getElementById("alert");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  hideAlert(alertEl);
  const email = document.getElementById("email").value.trim();
  const password = document.getElementById("password").value;

  if (!email || !password) {
    showAlert(alertEl, "error", "Enter email and password");
    return;
  }

  const button = form.querySelector("button");
  button.disabled = true;
  button.textContent = "Logging in...";
  try {
    const data = await api("/auth/login", { method: "POST", body: { email, password } });
    setToken(data.access_token);
    const me = await api("/auth/me");
    location.href = HOME_BY_ROLE[me.role];
  } catch (e) {
    showAlert(alertEl, "error", e.message);
    button.disabled = false;
    button.textContent = "Log in";
  }
});

initPage();
