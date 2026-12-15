const form = document.getElementById("offer-form");
const alertEl = document.getElementById("alert");
const listEl = document.getElementById("list");
const galleryEl = document.getElementById("gallery");
const submitBtn = document.getElementById("submit-btn");
const cancelEditBtn = document.getElementById("cancel-edit");
const fields = ["title", "description", "original_price", "discount_price", "total_portions", "pickup_deadline"];

let editingId = null;
let originalDeadline = null;
let offers = [];

function toLocalInput(date) {
  const d = new Date(date);
  return new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
}

function defaultDeadline() {
  const d = new Date();
  d.setHours(21, 0, 0, 0);
  if (d <= new Date()) d.setTime(Date.now() + 2 * 3600 * 1000);
  return toLocalInput(d);
}

function renderGallery(selected) {
  galleryEl.innerHTML = PRODUCT_IMAGES.map((name, i) =>
    '<label><input type="radio" name="image" value="' + name + '"' + (name === selected ? " checked" : "") + ">" +
    '<img src="' + imageUrl(name) + '" alt="Photo ' + (i + 1) + '"></label>'
  ).join("");
}

function resetForm() {
  editingId = null;
  originalDeadline = null;
  form.reset();
  renderGallery(PRODUCT_IMAGES[0]);
  document.getElementById("pickup_deadline").value = defaultDeadline();
  document.getElementById("form-title").textContent = "New item";
  submitBtn.textContent = "Post item";
  cancelEditBtn.hidden = true;
  hideAlert(alertEl);
}

function fillForm(offer) {
  editingId = offer.id;
  document.getElementById("title").value = offer.title;
  document.getElementById("description").value = offer.description;
  document.getElementById("original_price").value = offer.original_price;
  document.getElementById("discount_price").value = offer.discount_price;
  document.getElementById("total_portions").value = offer.total_portions;
  originalDeadline = toLocalInput(offer.pickup_deadline);
  document.getElementById("pickup_deadline").value = originalDeadline;
  renderGallery(offer.image);
  document.getElementById("form-title").textContent = "Edit item";
  submitBtn.textContent = "Save";
  cancelEditBtn.hidden = false;
  hideAlert(alertEl);
  form.scrollIntoView({ behavior: "smooth" });
}

function readForm() {
  const data = {
    title: document.getElementById("title").value.trim(),
    description: document.getElementById("description").value.trim(),
    image: form.querySelector('input[name="image"]:checked')?.value,
    original_price: Number(document.getElementById("original_price").value),
    discount_price: Number(document.getElementById("discount_price").value),
    total_portions: Number(document.getElementById("total_portions").value),
  };
  const deadline = document.getElementById("pickup_deadline").value;
  if (!editingId || deadline !== originalDeadline) {
    data.pickup_deadline = deadline ? new Date(deadline).toISOString() : "";
  }
  return data;
}

function validate(data) {
  if (data.title.length < 2) return "Title must be at least 2 characters";
  if (!data.image) return "Choose a photo";
  for (const key of ["original_price", "discount_price", "total_portions"]) {
    if (!Number.isInteger(data[key]) || data[key] < 1) return "Prices and portions must be whole numbers greater than 0";
  }
  if (data.discount_price >= data.original_price) return "Discount price must be lower than the original price";
  if ("pickup_deadline" in data && !data.pickup_deadline) return "Set a pickup deadline";
  if (data.pickup_deadline && new Date(data.pickup_deadline) <= new Date()) return "Pickup deadline must be in the future";
  return null;
}

function offerItem(offer, index) {
  const status = offer.is_expired
    ? '<span class="badge expired">Expired</span>'
    : offer.available_portions === 0
      ? '<span class="badge collected">Fully reserved</span>'
      : '<span class="badge active">On showcase</span>';
  return (
    '<div class="item" style="--i:' + index + '">' +
    '<img src="' + imageUrl(offer.image) + '" alt="' + esc(offer.title) + '">' +
    "<div>" +
    "<h3>" + esc(offer.title) + "</h3>" +
    '<div class="muted"><s>' + money(offer.original_price) + "</s> " + money(offer.discount_price) +
    " · left " + offer.available_portions + " of " + offer.total_portions + "</div>" +
    '<div class="muted">Until ' + formatDate(offer.pickup_deadline) + " · " + esc(offer.baker.full_name) + "</div>" +
    status +
    "</div>" +
    '<div class="actions">' +
    '<button class="btn small secondary" data-edit="' + offer.id + '">Edit</button>' +
    '<button class="btn small danger" data-delete="' + offer.id + '">Delete</button>' +
    "</div></div>"
  );
}

async function loadOffers() {
  showSkeleton(listEl, "block", 4);
  try {
    offers = await api("/offers/manage");
    if (offers.length === 0) {
      showState(listEl, "empty", "Nothing posted yet. Add your first item on the left.");
      return;
    }
    listEl.innerHTML = offers.map(offerItem).join("");
  } catch (e) {
    showState(listEl, "error", e.message);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  hideAlert(alertEl);
  const data = readForm();
  const error = validate(data);
  if (error) return showAlert(alertEl, "error", error);

  submitBtn.disabled = true;
  try {
    if (editingId) {
      await api("/offers/" + editingId, { method: "PATCH", body: data });
      toast("Changes saved");
    } else {
      await api("/offers", { method: "POST", body: data });
      toast("Item posted to the showcase");
    }
    resetForm();
    loadOffers();
  } catch (e) {
    showAlert(alertEl, "error", e.message);
  } finally {
    submitBtn.disabled = false;
  }
});

cancelEditBtn.addEventListener("click", resetForm);

listEl.addEventListener("click", async (event) => {
  const editId = event.target.dataset.edit;
  const deleteId = event.target.dataset.delete;

  if (editId) {
    const offer = offers.find((o) => o.id === Number(editId));
    if (offer) fillForm(offer);
  }

  if (deleteId) {
    if (!confirm("Delete this item?")) return;
    event.target.disabled = true;
    try {
      await api("/offers/" + deleteId, { method: "DELETE" });
      toast("Item deleted");
      if (editingId === Number(deleteId)) resetForm();
      loadOffers();
    } catch (e) {
      toast(e.message, "error");
      event.target.disabled = false;
    }
  }
});

initPage(["owner", "baker"]).then(async (me) => {
  if (!me) return;
  resetForm();
  await loadOffers();
  const editParam = new URLSearchParams(location.search).get("edit");
  if (editParam) {
    const offer = offers.find((o) => o.id === Number(editParam));
    if (offer) fillForm(offer);
  }
});
