const offerEl = document.getElementById("offer");
const offerId = new URLSearchParams(location.search).get("id");
let me = null;

function reserveBlock(offer) {
  if (offer.is_expired) return '<div class="state">Pickup deadline has passed</div>';
  if (offer.available_portions === 0) return '<div class="state">All portions are already reserved</div>';
  if (!me) return '<div class="state"><a href="login.html">Log in</a> as a customer to make a reservation</div>';
  if (me.role !== "customer") return '<div class="state">Only customers can make reservations</div>';

  return (
    '<form id="reserve-form" class="panel" novalidate>' +
    '<div id="reserve-alert" class="alert"></div>' +
    '<div class="field"><label for="quantity">How many portions</label>' +
    '<input type="number" id="quantity" min="1" max="' + offer.available_portions + '" step="1" value="1" required></div>' +
    '<button class="btn" type="submit">Reserve</button>' +
    "</form>"
  );
}

function editBlock(offer) {
  if (!me) return "";
  if (me.role === "owner" || (me.role === "baker" && me.id === offer.baker.id)) {
    return '<p><a class="btn secondary" href="baker.html?edit=' + offer.id + '">Edit</a></p>';
  }
  return "";
}

function renderOffer(offer) {
  offerEl.innerHTML =
    '<div class="detail">' +
    '<img src="' + imageUrl(offer.image) + '" alt="' + esc(offer.title) + '">' +
    "<div>" +
    "<h1>" + esc(offer.title) + "</h1>" +
    "<p>" + esc(offer.description || "No description") + "</p>" +
    '<p class="price"><s>' + money(offer.original_price) + "</s><b>" + money(offer.discount_price) + '</b> <span class="badge sale">-' + discountPercent(offer) + "%</span></p>" +
    '<p class="muted">Portions left: <b>' + offer.available_portions + "</b> of " + offer.total_portions + "</p>" +
    '<p class="muted">Pick up before: <b>' + formatDate(offer.pickup_deadline) + "</b></p>" +
    '<p class="muted">Baker: ' + esc(offer.baker.full_name) + "</p>" +
    editBlock(offer) +
    reserveBlock(offer) +
    "</div></div>";

  const form = document.getElementById("reserve-form");
  if (form) form.addEventListener("submit", reserve);
}

async function reserve(event) {
  event.preventDefault();
  const alertEl = document.getElementById("reserve-alert");
  const button = event.target.querySelector("button");
  const quantity = Number(document.getElementById("quantity").value);
  hideAlert(alertEl);

  if (!Number.isInteger(quantity) || quantity < 1) {
    showAlert(alertEl, "error", "Enter a whole number of portions, at least 1");
    return;
  }

  button.disabled = true;
  button.textContent = "Reserving...";
  try {
    const reservation = await api("/offers/" + offerId + "/reservations", { method: "POST", body: { quantity } });
    toast("Done! Your pickup code: " + reservation.pickup_code);
    await loadOffer();
  } catch (e) {
    showAlert(alertEl, "error", e.message);
    button.disabled = false;
    button.textContent = "Reserve";
  }
}

async function loadOffer() {
  if (!offerId) {
    showState(offerEl, "error", "Item is not specified");
    return;
  }
  try {
    const offer = await api("/offers/" + encodeURIComponent(offerId));
    document.title = offer.title + " — Sweet Rescue";
    renderOffer(offer);
  } catch (e) {
    showState(offerEl, "error", e.message);
  }
}

showState(offerEl, "loading", "Loading...");
initPage().then((user) => {
  me = user;
  loadOffer();
});
