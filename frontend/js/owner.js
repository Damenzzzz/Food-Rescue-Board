const statsEl = document.getElementById("stats");
const topEl = document.getElementById("top");
const usersEl = document.getElementById("users");
let me = null;

async function loadStats() {
  statsEl.innerHTML = '<div class="stats">' + '<div class="skeleton block"></div>'.repeat(4) + "</div>";
  showSkeleton(topEl, "block", 2);
  try {
    const s = await api("/stats");
    statsEl.innerHTML =
      '<div class="stats">' +
      '<div class="stat" style="--i:0"><b id="stat-revenue">0 ₸</b>Revenue from collected orders</div>' +
      '<div class="stat" style="--i:1"><b id="stat-portions">0</b>Portions rescued</div>' +
      '<div class="stat" style="--i:2"><b id="stat-active">0</b>Active reservations</div>' +
      '<div class="stat" style="--i:3"><b id="stat-offers">0</b>Items on showcase</div>' +
      "</div>";
    countUp(document.getElementById("stat-revenue"), s.revenue, money);
    countUp(document.getElementById("stat-portions"), s.collected_portions, String);
    countUp(document.getElementById("stat-active"), s.active_reservations, String);
    countUp(document.getElementById("stat-offers"), s.active_offers, String);

    if (s.top_offers.length === 0) {
      showState(topEl, "empty", "No collected orders yet");
      return;
    }
    topEl.innerHTML =
      "<table><thead><tr><th>Item</th><th>Portions</th><th>Revenue</th></tr></thead><tbody>" +
      s.top_offers.map((t, i) => '<tr style="--i:' + i + '"><td>' + esc(t.title) + "</td><td>" + t.portions + "</td><td>" + money(t.revenue) + "</td></tr>").join("") +
      "</tbody></table>";
  } catch (e) {
    showState(statsEl, "error", e.message);
    topEl.innerHTML = "";
  }
}

function roleSelect(user) {
  const disabled = user.id === me.id ? " disabled" : "";
  const options = Object.entries(ROLE_NAMES)
    .map(([value, name]) => '<option value="' + value + '"' + (value === user.role ? " selected" : "") + ">" + name + "</option>")
    .join("");
  return (
    '<label class="visually-hidden" for="role-' + user.id + '">Role</label>' +
    '<select id="role-' + user.id + '" data-user="' + user.id + '"' + disabled + ">" + options + "</select>"
  );
}

async function loadUsers() {
  showSkeleton(usersEl, "block", 3);
  try {
    const users = await api("/users");
    usersEl.innerHTML =
      "<table><thead><tr><th>Name</th><th>Email</th><th>Role</th><th>Joined</th></tr></thead><tbody>" +
      users.map((u, i) =>
        '<tr style="--i:' + i + '"><td>' + esc(u.full_name) + (u.id === me.id ? " (you)" : "") + "</td><td>" + esc(u.email) + "</td><td>" + roleSelect(u) + "</td><td>" + new Date(u.created_at).toLocaleDateString("en-US") + "</td></tr>"
      ).join("") +
      "</tbody></table>";
  } catch (e) {
    showState(usersEl, "error", e.message);
  }
}

usersEl.addEventListener("change", async (event) => {
  const userId = event.target.dataset.user;
  if (!userId) return;
  event.target.disabled = true;
  try {
    const user = await api("/users/" + userId + "/role", { method: "PATCH", body: { role: event.target.value } });
    toast(user.full_name + " is now: " + ROLE_NAMES[user.role]);
  } catch (e) {
    toast(e.message, "error");
    loadUsers();
  } finally {
    event.target.disabled = false;
  }
});

initPage(["owner"]).then((user) => {
  if (!user) return;
  me = user;
  loadStats();
  loadUsers();
});
