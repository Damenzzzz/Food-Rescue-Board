const offersEl = document.getElementById("offers");
const searchEl = document.getElementById("search");
const onlyAvailableEl = document.getElementById("only-available");

function offerBadge(offer) {
  if (offer.is_expired) return '<span class="badge expired">Expired</span>';
  if (offer.available_portions === 0) return '<span class="badge expired">Sold out</span>';
  let badge = '<span class="badge sale">-' + discountPercent(offer) + "%</span>";
  if (offer.available_portions <= 2) badge += ' <span class="badge low">Only ' + offer.available_portions + " left</span>";
  return badge;
}

function offerCard(offer, index) {
  return (
    '<article class="card" style="--i:' + index + '">' +
    '<div class="card-media"><img src="' + imageUrl(offer.image) + '" alt="' + esc(offer.title) + '" loading="lazy"></div>' +
    '<div class="card-body">' +
    "<h3>" + esc(offer.title) + "</h3>" +
    '<div class="price"><s>' + money(offer.original_price) + "</s><b>" + money(offer.discount_price) + "</b> " + offerBadge(offer) + "</div>" +
    '<div class="muted">Left: ' + offer.available_portions + " of " + offer.total_portions + " · until " + formatDate(offer.pickup_deadline) + "</div>" +
    '<a class="btn" href="offer.html?id=' + offer.id + '">Details</a>' +
    "</div></article>"
  );
}

async function loadOffers() {
  showSkeleton(offersEl, "card", 4);
  const params = new URLSearchParams();
  if (onlyAvailableEl.checked) params.set("available", "true");
  if (searchEl.value.trim()) params.set("q", searchEl.value.trim());

  try {
    const offers = await api("/offers?" + params.toString());
    if (offers.length === 0) {
      showState(offersEl, "empty", "Nothing here right now. Come back closer to the evening!");
      return;
    }
    offersEl.innerHTML = offers.map(offerCard).join("");
  } catch (e) {
    showState(offersEl, "error", e.message);
  }
}

let searchTimer;
searchEl.addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(loadOffers, 300);
});
onlyAvailableEl.addEventListener("change", loadOffers);

initPage().then(loadOffers);
