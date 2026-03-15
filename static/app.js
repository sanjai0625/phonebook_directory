/**
 * Phonebook Directory — app.js
 * Manages state, fetch calls, table rendering, and UI interactions.
 */

// ── State ──────────────────────────────────────────────────────────────────
const state = {
  skip:    0,
  limit:   20,
  query:   "",
  loading: false,
  hasMore: false,
};

// ── DOM references ─────────────────────────────────────────────────────────
const contactsBody   = document.getElementById("contactsBody");
const loadMoreBtn    = document.getElementById("loadMoreBtn");
const allLoadedMsg   = document.getElementById("allLoadedMsg");
const loadingSpinner = document.getElementById("loadingSpinner");
const emptyState     = document.getElementById("emptyState");
const tableWrap      = document.getElementById("tableWrap");
const searchInput    = document.getElementById("searchInput");
const addForm        = document.getElementById("addForm");
const nameInput      = document.getElementById("nameInput");
const phoneInput     = document.getElementById("phoneInput");
const addBtn         = document.getElementById("addBtn");
const formError      = document.getElementById("formError");
const formSuccess    = document.getElementById("formSuccess");
const totalCount     = document.getElementById("totalCount");

// ── Utility — debounce ─────────────────────────────────────────────────────
function debounce(fn, delay) {
  let timer;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), delay);
  };
}

// ── Loading state helper ───────────────────────────────────────────────────
function setLoading(on) {
  state.loading = on;
  loadingSpinner.classList.toggle("hidden", !on);
  addBtn.disabled    = on;
  loadMoreBtn.disabled = on;
}

// ── Render a single table row ──────────────────────────────────────────────
function createRow(contact, index) {
  const tr = document.createElement("tr");
  tr.classList.add("row-enter");
  tr.setAttribute("data-id", contact.id);

  const displayPhone = formatPhone(contact.phone_number);

  tr.innerHTML = `
    <td class="col-index">${index}</td>
    <td class="col-name">${escapeHtml(contact.name)}</td>
    <td class="col-phone">${escapeHtml(displayPhone)}</td>
    <td class="col-actions">
      <button
        class="btn btn--danger"
        aria-label="Delete ${escapeHtml(contact.name)}"
        onclick="deleteContact('${contact.id}')"
      >Delete</button>
    </td>
  `;
  return tr;
}

/** Pretty-print stored digits as +X (XXX) XXX-XXXX if possible */
function formatPhone(raw) {
  if (!raw) return "—";
  // International with country code +1XXXXXXXXXX → +1 (XXX) XXX-XXXX
  const m = raw.match(/^\+1(\d{3})(\d{3})(\d{4})$/);
  if (m) return `+1 (${m[1]}) ${m[2]}-${m[3]}`;
  return raw;
}

/** Basic HTML escape to prevent XSS */
function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

// ── Fetch contacts from API ────────────────────────────────────────────────
async function fetchContacts(reset = false) {
  if (state.loading) return;

  if (reset) {
    state.skip = 0;
    contactsBody.innerHTML = "";
  }

  setLoading(true);
  emptyState.classList.add("hidden");
  tableWrap.classList.remove("hidden");

  const params = new URLSearchParams({
    q:     state.query,
    skip:  state.skip,
    limit: state.limit,
  });

  try {
    const res  = await fetch(`/api/contacts?${params}`);
    if (!res.ok) throw new Error(`Server error: ${res.status}`);
    const data = await res.json();

    const startIndex = state.skip + 1;

    if (data.contacts.length === 0 && state.skip === 0) {
      tableWrap.classList.add("hidden");
      emptyState.classList.remove("hidden");
    } else {
      data.contacts.forEach((c, i) => {
        contactsBody.appendChild(createRow(c, startIndex + i));
      });
    }

    state.skip   += data.contacts.length;
    state.hasMore = data.has_more;

    // Update Load More button visibility
    loadMoreBtn.classList.toggle("hidden", !data.has_more);
    allLoadedMsg.classList.toggle(
      "hidden",
      data.has_more || state.skip === 0
    );

  } catch (err) {
    console.error("fetchContacts:", err);
  } finally {
    setLoading(false);
  }
}

// ── Fetch total contact count for header badge ─────────────────────────────
async function refreshStats() {
  try {
    const res  = await fetch("/api/stats");
    const data = await res.json();
    totalCount.textContent = data.total.toLocaleString();
  } catch (_) { /* non-critical */ }
}

// ── Add contact ────────────────────────────────────────────────────────────
async function addContact(e) {
  e.preventDefault();
  formError.textContent   = "";
  formSuccess.textContent = "";

  const name  = nameInput.value.trim();
  const phone = phoneInput.value.trim();

  // Basic client-side validation
  let err = "";
  if (!name)  err = "Name is required.";
  else if (!phone) err = "Phone number is required.";

  if (err) {
    formError.textContent = err;
    return;
  }

  addBtn.disabled = true;
  addBtn.textContent = "Adding…";

  try {
    const res  = await fetch("/api/contacts", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ name, phone_number: phone }),
    });
    const data = await res.json();

    if (!res.ok) {
      formError.textContent = data.error || "Failed to add contact.";
      return;
    }

    formSuccess.textContent = `✅ "${data.contact.name}" added successfully!`;
    nameInput.value  = "";
    phoneInput.value = "";

    // Reset search and reload directory
    searchInput.value = "";
    state.query = "";
    await fetchContacts(true);
    await refreshStats();

    // Clear success message after 3s
    setTimeout(() => { formSuccess.textContent = ""; }, 3000);

  } catch (err) {
    formError.textContent = "Network error — please try again.";
    console.error("addContact:", err);
  } finally {
    addBtn.disabled    = false;
    addBtn.innerHTML   = '<span class="btn-icon" aria-hidden="true">+</span> Add Contact';
  }
}

// ── Delete contact ─────────────────────────────────────────────────────────
async function deleteContact(id) {
  const row = document.querySelector(`tr[data-id="${id}"]`);
  if (!row) return;

  // Optimistic UI: fade out immediately
  row.style.transition = "opacity 0.2s, transform 0.2s";
  row.style.opacity    = "0";
  row.style.transform  = "translateX(10px)";

  try {
    const res = await fetch(`/api/contacts/${id}`, { method: "DELETE" });
    if (res.ok) {
      row.remove();
      renumberRows();
      await refreshStats();
    } else {
      // Restore if server rejected
      row.style.opacity   = "1";
      row.style.transform = "none";
    }
  } catch (err) {
    row.style.opacity   = "1";
    row.style.transform = "none";
    console.error("deleteContact:", err);
  }
}

/** Re-number the # column after a deletion */
function renumberRows() {
  const rows = contactsBody.querySelectorAll("tr");
  rows.forEach((tr, i) => {
    const indexCell = tr.querySelector(".col-index");
    if (indexCell) indexCell.textContent = i + 1;
  });
}

// ── Search (debounced) ─────────────────────────────────────────────────────
const handleSearch = debounce((value) => {
  state.query = value.trim();
  fetchContacts(true);
}, 300);

// ── Event listeners ────────────────────────────────────────────────────────
addForm.addEventListener("submit", addContact);

loadMoreBtn.addEventListener("click", () => fetchContacts(false));

searchInput.addEventListener("input", (e) => handleSearch(e.target.value));

// Clear form error when user starts typing again
[nameInput, phoneInput].forEach(el => {
  el.addEventListener("input", () => { formError.textContent = ""; });
});

// ── Initialise ─────────────────────────────────────────────────────────────
(async () => {
  await Promise.all([fetchContacts(true), refreshStats()]);
})();
