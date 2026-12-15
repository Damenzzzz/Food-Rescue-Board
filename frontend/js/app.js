const API_URL = "/api";

const ROLE_NAMES = { owner: "Owner", baker: "Baker", cashier: "Cashier", customer: "Customer" };
const STATUS_NAMES = { active: "Active", cancelled: "Cancelled", collected: "Collected" };
const HOME_BY_ROLE = { owner: "owner.html", baker: "baker.html", cashier: "cashier.html", customer: "index.html" };

function getToken() {
  return localStorage.getItem("token");
}

function setToken(token) {
  localStorage.setItem("token", token);
}

function logout() {
  localStorage.removeItem("token");
  location.href = "login.html";
}

function errorText(data, status) {
  if (data && typeof data.detail === "string") return data.detail;
  if (data && Array.isArray(data.detail)) {
    return data.detail.map((d) => String(d.msg).replace("Value error, ", "")).join("; ");
  }
  return "Request failed (" + status + ")";
}

async function api(path, options = {}) {
  const headers = { "Content-Type": "application/json" };
  const token = getToken();
  if (token) headers.Authorization = "Bearer " + token;

  let response;
  try {
    response = await fetch(API_URL + path, {
      method: options.method || "GET",
      headers,
      body: options.body ? JSON.stringify(options.body) : undefined,
    });
  } catch (e) {
    throw new Error("Server is unavailable, please try again later");
  }

  if (response.status === 204) return null;
  const data = await response.json().catch(() => null);

  if (!response.ok) {
    if (response.status === 401 && token) localStorage.removeItem("token");
    throw new Error(errorText(data, response.status));
  }
  return data;
}

function esc(value) {
  return String(value ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
}

function money(value) {
  return Number(value).toLocaleString("en-US") + " ₸";
}

function formatDate(value) {
  return new Date(value).toLocaleString("en-US", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
}

function imageUrl(name) {
  return "img/products/" + encodeURIComponent(name);
}

function discountPercent(offer) {
  return Math.round((1 - offer.discount_price / offer.original_price) * 100);
}

function showState(el, type, text) {
  el.innerHTML = '<div class="state state-' + type + '" role="status">' + esc(text) + "</div>";
}

function showAlert(el, type, text) {
  el.className = "alert show " + type;
  el.textContent = text;
}

function hideAlert(el) {
  el.className = "alert";
  el.textContent = "";
}

function toast(text, type = "success") {
  const el = document.createElement("div");
  el.className = "toast " + type;
  el.setAttribute("role", "status");
  el.textContent = text;
  document.body.appendChild(el);
  requestAnimationFrame(() => el.classList.add("show"));
  setTimeout(() => el.classList.remove("show"), 3200);
  setTimeout(() => el.remove(), 3600);
}

function showSkeleton(el, kind, count) {
  const card = '<div class="skeleton-card"><div class="skeleton media"></div><div class="lines"><div class="skeleton line title"></div><div class="skeleton line"></div><div class="skeleton line short"></div></div></div>';
  const block = '<div class="skeleton block"></div>';
  el.innerHTML = Array(count).fill(kind === "card" ? card : block).join("");
}

function countUp(el, value, format) {
  const duration = 900;
  const start = performance.now();
  function frame(now) {
    const progress = Math.min((now - start) / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    el.textContent = format(Math.round(value * eased));
    if (progress < 1) requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}

async function loadMe() {
  if (!getToken()) return null;
  try {
    return await api("/auth/me");
  } catch (e) {
    return null;
  }
}

function renderNav(me) {
  const header = document.getElementById("header");
  const page = location.pathname.split("/").pop() || "index.html";
  const links = [["index.html", "Showcase"]];

  if (me) {
    if (me.role === "customer") links.push(["my.html", "My reservations"]);
    if (me.role === "baker" || me.role === "owner") links.push(["baker.html", "Items"]);
    if (me.role === "cashier" || me.role === "owner") links.push(["cashier.html", "Pickup"]);
    if (me.role === "owner") links.push(["owner.html", "Owner dashboard"]);
  }

  const linksHtml = links
    .map(([href, text]) => '<a href="' + href + '"' + (page === href ? ' class="active" aria-current="page"' : "") + ">" + text + "</a>")
    .join("");

  const userHtml = me
    ? '<span class="user">' + esc(me.full_name) + " · " + ROLE_NAMES[me.role] + '</span><button class="btn small secondary" id="logout-btn">Log out</button>'
    : '<a href="login.html">Log in</a><a class="btn small" href="register.html">Sign up</a>';

  header.className = "header";
  header.innerHTML =
    '<div class="container"><a class="logo" href="index.html">Sweet<span>Rescue</span></a><nav class="nav" aria-label="Main menu">' +
    linksHtml + userHtml + "</nav></div>";

  const logoutBtn = document.getElementById("logout-btn");
  if (logoutBtn) logoutBtn.addEventListener("click", logout);
}

async function initPage(roles) {
  const me = await loadMe();
  renderNav(me);
  if (roles) {
    if (!me) {
      location.href = "login.html";
      return null;
    }
    if (!roles.includes(me.role)) {
      location.href = HOME_BY_ROLE[me.role];
      return null;
    }
  }
  return me;
}