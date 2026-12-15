const listEl = document.getElementById("list");
const codeEl = document.getElementById("code");
const statusEl = document.getElementById("status");

function row(r, index) {
  const action = r.status === "active"
    ? '<button class="btn small" data-collect="' + r.id + '">Collect</button>'
    : r.collected_at ? '<span class="muted">' + formatDate(r.collected_at) + "</span>" : "";
  return (
    '<tr style="--i:' + index + '">' +
    '<td class="code">' + esc(r.pickup_code) + "</td>" +
    "<td>" + esc(r.user.full_name) + '<div class="muted">' + esc(r.user.email) + "</div></td>" +
    "<td>" + esc(r.offer.title) + "</td>" +
    "<td>" + r.quantity + "</td>" +
    "<td>" + money(r.total_price) + "</td>" +
    "<td>" + formatDate(r.offer.pickup_deadline) + "</td>" +
    '<td><span class="badge ' + r.status + '">' + STATUS_NAMES[r.status] + "</span></td>" +
    "<td>" + action + "</td>" +
    "</tr>"
  );
}

async function loadReservations() {
  showSkeleton(listEl, "block", 3);
  const params = new URLSearchParams();
  if (statusEl.value) params.set("status", statusEl.value);
  if (codeEl.value.trim()) params.set("code", codeEl.value.trim().toUpperCase());

  try {
    const items = await api("/reservations?" + params.toString());
    if (items.length === 0) {
      showState(listEl, "empty", "No reservations found");
      return;
    }
    listEl.innerHTML =
      "<table><thead><tr><th>Code</th><th>Customer</th><th>Item</th><th>Qty</th><th>Total</th><th>Pick up before</th><th>Status</th><th></th></tr></thead><tbody>" +
      items.map(row).join("") +
      "</tbody></table>";
  } catch (e) {
    showState(listEl, "error", e.message);
  }
}

document.getElementById("filters").addEventListener("submit", (event) => {
  event.preventDefault();
  loadReservations();
});
statusEl.addEventListener("change", loadReservations);

listEl.addEventListener("click", async (event) => {
  const id = event.target.dataset.collect;
  if (!id) return;
  event.target.disabled = true;
  try {
    const r = await api("/reservations/" + id + "/collect", { method: "POST" });
    toast("Order " + r.pickup_code + " collected");
    loadReservations();
  } catch (e) {
    toast(e.message, "error");
    event.target.disabled = false;
  }
});

initPage(["owner", "cashier"]).then((me) => {
  if (me) loadReservations();
});
