const listEl = document.getElementById("list");

function reservationItem(r, index) {
  const cancelBtn = r.status === "active"
    ? '<button class="btn small danger" data-cancel="' + r.id + '">Cancel</button>'
    : "";
  const code = r.status === "active" ? '<div class="code">' + esc(r.pickup_code) + "</div>" : "";

  return (
    '<div class="item" style="--i:' + index + '">' +
    '<img src="' + imageUrl(r.offer.image) + '" alt="' + esc(r.offer.title) + '">' +
    "<div>" +
    '<h3><a href="offer.html?id=' + r.offer.id + '">' + esc(r.offer.title) + "</a></h3>" +
    '<div class="muted">' + r.quantity + " × " + money(r.unit_price) + " = <b>" + money(r.total_price) + "</b></div>" +
    '<div class="muted">Pick up before ' + formatDate(r.offer.pickup_deadline) + "</div>" +
    code +
    "</div>" +
    '<div class="actions"><span class="badge ' + r.status + '">' + STATUS_NAMES[r.status] + "</span>" + cancelBtn + "</div>" +
    "</div>"
  );
}

async function loadReservations() {
  showSkeleton(listEl, "block", 3);
  try {
    const items = await api("/reservations/me");
    if (items.length === 0) {
      listEl.innerHTML = '<div class="state">You have no reservations yet. <a href="index.html">Go to the showcase</a></div>';
      return;
    }
    listEl.innerHTML = items.map(reservationItem).join("");
  } catch (e) {
    showState(listEl, "error", e.message);
  }
}

listEl.addEventListener("click", async (event) => {
  const id = event.target.dataset.cancel;
  if (!id) return;
  if (!confirm("Cancel this reservation? The portions will go back to the showcase.")) return;
  event.target.disabled = true;
  try {
    await api("/reservations/" + id + "/cancel", { method: "POST" });
    toast("Reservation cancelled");
    loadReservations();
  } catch (e) {
    toast(e.message, "error");
    event.target.disabled = false;
  }
});

initPage(["customer"]).then((me) => {
  if (me) loadReservations();
});
