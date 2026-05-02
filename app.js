// API base. When the page is served by Flask, it sits at the same origin.
// For development you can override by setting window.API_BASE before this file loads.
const API_BASE = window.API_BASE || `${window.location.origin}/api`;

const state = {
  currentUser: null,
  cards: [],
  decks: [],
  selectedDeckId: null,
};

const els = {
  status: document.getElementById("status"),
  userPanel: document.getElementById("userPanel"),
  currentUsername: document.getElementById("currentUsername"),
  logoutBtn: document.getElementById("logoutBtn"),
  authView: document.getElementById("authView"),
  appShell: document.getElementById("appShell"),
  loginForm: document.getElementById("loginForm"),
  registerForm: document.getElementById("registerForm"),
  tabs: document.querySelectorAll(".tab"),
  views: document.querySelectorAll("#appShell .view"),
  cardSearchForm: document.getElementById("cardSearchForm"),
  clearFiltersBtn: document.getElementById("clearFiltersBtn"),
  cardGrid: document.getElementById("cardGrid"),
  cardResultCount: document.getElementById("cardResultCount"),
  visibleSetCount: document.getElementById("visibleSetCount"),
  visibleRarityCount: document.getElementById("visibleRarityCount"),
  loadCollectionBtn: document.getElementById("loadCollectionBtn"),
  collectionGrid: document.getElementById("collectionGrid"),
  collectionTotalCards: document.getElementById("collectionTotalCards"),
  collectionUniquePrintings: document.getElementById("collectionUniquePrintings"),
  loadDecksBtn: document.getElementById("loadDecksBtn"),
  createDeckForm: document.getElementById("createDeckForm"),
  deckList: document.getElementById("deckList"),
  deckDetailTitle: document.getElementById("deckDetailTitle"),
  deckDetailMeta: document.getElementById("deckDetailMeta"),
  manaCurve: document.getElementById("manaCurve"),
  deckCards: document.getElementById("deckCards"),
  loadPublicDecksBtn: document.getElementById("loadPublicDecksBtn"),
  publicDeckList: document.getElementById("publicDeckList"),
  addToDeckModal: document.getElementById("addToDeckModal"),
  addToDeckForm: document.getElementById("addToDeckForm"),
  addToDeckSelect: document.getElementById("addToDeckSelect"),
  addToDeckQty: document.getElementById("addToDeckQty"),
  addToDeckCardName: document.getElementById("addToDeckCardName"),
};

const addToDeckPending = { printingId: null };

function showStatus(message, type = "success") {
  els.status.textContent = message;
  els.status.className = `status ${type}`;
  window.clearTimeout(showStatus.timer);
  showStatus.timer = window.setTimeout(() => {
    els.status.className = "status hidden";
  }, 4200);
}

async function apiFetch(path, options = {}) {
  const config = {
    credentials: "include",
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  };

  const response = await fetch(`${API_BASE}${path}`, config);
  const text = await response.text();
  const data = text ? JSON.parse(text) : null;

  if (!response.ok) {
    const message = data?.error || data?.message || `Request failed: ${response.status}`;
    const err = new Error(message);
    err.status = response.status;
    throw err;
  }

  return data;
}

function normalizeList(payload) {
  if (Array.isArray(payload)) return payload;
  if (Array.isArray(payload?.items)) return payload.items;
  if (Array.isArray(payload?.cards)) return payload.cards;
  if (Array.isArray(payload?.decks)) return payload.decks;
  if (Array.isArray(payload?.collection)) return payload.collection;
  return [];
}

function setActiveView(viewId) {
  els.tabs.forEach(tab => tab.classList.toggle("active", tab.dataset.view === viewId));
  els.views.forEach(view => view.classList.toggle("active", view.id === viewId));
}

function emptyState(title = "No results yet", body = "Try loading this section or adjusting your filters.") {
  return `<div class="empty-state"><h3>${title}</h3><p>${body}</p></div>`;
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function cardImage(card) {
  if (card.image_url) {
    return `<img src="${escapeHtml(card.image_url)}" alt="${escapeHtml(card.name)}" loading="lazy" />`;
  }
  return `<div class="placeholder-art">${escapeHtml((card.name || "?").slice(0, 1))}</div>`;
}

function cardTags(card) {
  const values = [
    card.set_code && `Set ${card.set_code}`,
    card.rarity,
    card.mana_cost || `MV ${card.mana_value ?? "N/A"}`,
    card.collector_number && `#${card.collector_number}`,
  ].filter(Boolean);

  return values.map(value => `<span class="tag">${escapeHtml(value)}</span>`).join("");
}

function requireDeck() {
  if (!state.selectedDeckId) {
    showStatus("Please select a deck first.", "error");
    setActiveView("decksView");
    return false;
  }
  return true;
}

// ---------- Auth ----------

function showAuthView() {
  state.currentUser = null;
  els.authView.classList.remove("hidden");
  els.authView.classList.add("active");
  els.appShell.classList.add("hidden");
  els.userPanel.classList.add("hidden");
}

function showAppShell(user) {
  state.currentUser = user;
  els.currentUsername.textContent = user.username;
  els.userPanel.classList.remove("hidden");
  els.authView.classList.add("hidden");
  els.authView.classList.remove("active");
  els.appShell.classList.remove("hidden");
}

async function checkSession() {
  try {
    const user = await apiFetch("/me");
    showAppShell(user);
    await Promise.all([searchCards(), loadDecks(), loadCollection()]);
  } catch (error) {
    if (error.status === 401) {
      showAuthView();
    } else {
      showStatus(`Could not reach API. ${error.message}`, "error");
      showAuthView();
    }
  }
}

async function handleLogin(event) {
  event.preventDefault();
  const username = document.getElementById("loginIdentifier").value.trim();
  const password = document.getElementById("loginPassword").value;

  try {
    const user = await apiFetch("/login", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    });
    event.target.reset();
    showStatus(`Welcome back, ${user.username}.`);
    showAppShell(user);
    await Promise.all([searchCards(), loadDecks(), loadCollection()]);
  } catch (error) {
    showStatus(error.message, "error");
  }
}

async function handleRegister(event) {
  event.preventDefault();
  const username = document.getElementById("registerUsername").value.trim();
  const email = document.getElementById("registerEmail").value.trim();
  const password = document.getElementById("registerPassword").value;

  try {
    const user = await apiFetch("/register", {
      method: "POST",
      body: JSON.stringify({ username, email, password }),
    });
    event.target.reset();
    showStatus(`Account created. Welcome, ${user.username}.`);
    showAppShell(user);
    await Promise.all([searchCards(), loadDecks(), loadCollection()]);
  } catch (error) {
    showStatus(error.message, "error");
  }
}

async function handleLogout() {
  try {
    await apiFetch("/logout", { method: "POST" });
  } catch (_) {
    // even if it fails, drop local state
  }
  state.decks = [];
  state.selectedDeckId = null;
  showStatus("Logged out.");
  showAuthView();
}

// ---------- Cards ----------

function searchParamsFromForm(form) {
  const params = new URLSearchParams();
  const formData = new FormData(form);

  for (const [key, value] of formData.entries()) {
    const trimmed = String(value).trim();
    if (trimmed) params.append(key, trimmed);
  }

  return params.toString();
}

async function searchCards(event) {
  event?.preventDefault();
  const query = searchParamsFromForm(els.cardSearchForm);

  try {
    const data = await apiFetch(`/cards${query ? `?${query}` : ""}`);
    state.cards = normalizeList(data);
    renderCards(state.cards, els.cardGrid);
    updateCardSummary(state.cards);
  } catch (error) {
    showStatus(`Card search failed. ${error.message}`, "error");
    els.cardGrid.innerHTML = emptyState("Could not load cards", "Check that your Flask /api/cards route is running.");
  }
}

function updateCardSummary(cards) {
  els.cardResultCount.textContent = cards.length;
  els.visibleSetCount.textContent = new Set(cards.map(card => card.set_code).filter(Boolean)).size;
  els.visibleRarityCount.textContent = new Set(cards.map(card => card.rarity).filter(Boolean)).size;
}

function renderCards(cards, container, context = "catalog") {
  if (!cards.length) {
    container.innerHTML = emptyState("No cards found", "Try a different name, type, set code, mana value, or rarity.");
    return;
  }

  container.innerHTML = cards.map(card => {
    const printingId = escapeHtml(card.printing_id);
    const collectionActions = context === "collection"
      ? `
        <button class="secondary" data-action="update-collection" data-printing-id="${printingId}">Update Qty</button>
        <button class="danger" data-action="remove-collection" data-printing-id="${printingId}">Remove</button>
      `
      : `
        <button data-action="add-collection" data-printing-id="${printingId}">Add Owned</button>
        <button class="secondary" data-action="add-deck" data-printing-id="${printingId}">Add to Deck</button>
      `;

    return `
      <article class="card">
        <div class="card-image-wrap">${cardImage(card)}</div>
        <div class="card-body">
          <h3>${escapeHtml(card.name)}</h3>
          <div class="tag-row">${cardTags(card)}</div>
          <p class="muted">${escapeHtml(card.type_line || "Unknown type")}</p>
          ${card.oracle_text ? `<p class="oracle-text">${escapeHtml(card.oracle_text)}</p>` : ""}
          ${context === "collection" ? `<p><strong>Owned:</strong> ${escapeHtml(card.qty ?? card.quantity ?? 0)}</p>` : ""}
          <div class="card-actions">${collectionActions}</div>
        </div>
      </article>
    `;
  }).join("");
}

// ---------- Collection ----------

async function addToCollection(printingId) {
  if (!state.currentUser) return;
  const qty = Number(prompt("How many copies do you own?", "1"));
  if (!Number.isFinite(qty) || qty < 0) return;

  try {
    await apiFetch("/collection", {
      method: "POST",
      body: JSON.stringify({ printing_id: printingId, qty }),
    });
    showStatus("Card added to collection.");
    loadCollection();
  } catch (error) {
    showStatus(error.message, "error");
  }
}

async function loadCollection() {
  if (!state.currentUser) return;

  try {
    const data = await apiFetch("/collection");
    const collection = normalizeList(data);
    renderCards(collection, els.collectionGrid, "collection");
    const total = collection.reduce((sum, card) => sum + Number(card.qty ?? card.quantity ?? 0), 0);
    els.collectionTotalCards.textContent = total;
    els.collectionUniquePrintings.textContent = collection.length;
  } catch (error) {
    showStatus(`Could not load collection. ${error.message}`, "error");
    els.collectionGrid.innerHTML = emptyState("Could not load collection", "Check your /api/collection route.");
  }
}

async function updateCollection(printingId) {
  const qty = Number(prompt("New owned quantity:", "1"));
  if (!Number.isFinite(qty) || qty < 0) return;

  try {
    await apiFetch(`/collection/${encodeURIComponent(printingId)}`, {
      method: "PUT",
      body: JSON.stringify({ qty }),
    });
    showStatus("Collection quantity updated.");
    loadCollection();
  } catch (error) {
    showStatus(error.message, "error");
  }
}

async function removeFromCollection(printingId) {
  if (!confirm("Remove this printing from your collection?")) return;

  try {
    await apiFetch(`/collection/${encodeURIComponent(printingId)}`, { method: "DELETE" });
    showStatus("Removed from collection.");
    loadCollection();
  } catch (error) {
    showStatus(error.message, "error");
  }
}

// ---------- Decks ----------

async function loadDecks() {
  if (!state.currentUser) return;

  try {
    const data = await apiFetch("/decks");
    state.decks = normalizeList(data);
    renderDeckList();
  } catch (error) {
    showStatus(`Could not load decks. ${error.message}`, "error");
    els.deckList.innerHTML = emptyState("Could not load decks", "Check your /api/decks route.");
  }
}

function renderDeckList() {
  els.deckList.innerHTML = state.decks.length
    ? state.decks.map(deck => `
        <article class="deck-item ${String(deck.deck_id) === String(state.selectedDeckId) ? "selected" : ""}">
          <h3>${escapeHtml(deck.deck_name)}</h3>
          <p class="muted">${escapeHtml(deck.deck_format || "No format")} · ${escapeHtml(deck.total_cards ?? 0)} cards</p>
          <div class="row-actions">
            <button data-action="view-deck" data-deck-id="${escapeHtml(deck.deck_id)}">View</button>
            <button class="secondary" data-action="rename-deck" data-deck-id="${escapeHtml(deck.deck_id)}">Rename</button>
            <button class="danger" data-action="delete-deck" data-deck-id="${escapeHtml(deck.deck_id)}">Delete</button>
          </div>
        </article>
      `).join("")
    : emptyState("No decks yet", "Create your first deck with the form above.");
}

async function createDeck(event) {
  event.preventDefault();
  if (!state.currentUser) return;

  const deck_name = document.getElementById("deckName").value.trim();
  const deck_format = document.getElementById("deckFormat").value.trim();

  try {
    await apiFetch("/decks", {
      method: "POST",
      body: JSON.stringify({ deck_name, deck_format }),
    });
    event.target.reset();
    showStatus(`Created deck ${deck_name}.`);
    loadDecks();
  } catch (error) {
    showStatus(error.message, "error");
  }
}

async function viewDeck(deckId, publicView = false) {
  try {
    state.selectedDeckId = String(deckId);
    renderDeckList();
    const path = publicView ? `/public-decks/${encodeURIComponent(deckId)}` : `/decks/${encodeURIComponent(deckId)}`;
    const deck = await apiFetch(path);
    renderDeckDetail(deck);
  } catch (error) {
    showStatus(`Could not load deck detail. ${error.message}`, "error");
  }
}

function renderDeckDetail(deck) {
  const cards = normalizeList(deck.cards || deck.items || deck.deck_cards || deck);
  const totalCards = cards.reduce((sum, card) => sum + Number(card.qty ?? card.quantity ?? 0), 0);

  els.deckDetailTitle.textContent = deck.deck_name || "Deck Detail";
  els.deckDetailMeta.innerHTML = `
    <p>${escapeHtml(deck.deck_format || "No format")} · ${totalCards} total cards ${deck.username ? `· by ${escapeHtml(deck.username)}` : ""}</p>
  `;
  renderManaCurve(cards);

  els.deckCards.innerHTML = cards.length
    ? cards.map(card => `
        <article class="compact-row">
          <strong>${escapeHtml(card.name)}</strong>
          <p class="muted">${escapeHtml(card.mana_cost || "")} ${escapeHtml(card.type_line || "")} · ${escapeHtml(card.rarity || "")}</p>
          <div class="row-actions">
            <span class="tag">Qty ${escapeHtml(card.qty ?? card.quantity ?? 0)}</span>
            <button class="secondary" data-action="update-deck-card" data-printing-id="${escapeHtml(card.printing_id)}">Update Qty</button>
            <button class="danger" data-action="remove-deck-card" data-printing-id="${escapeHtml(card.printing_id)}">Remove</button>
          </div>
        </article>
      `).join("")
    : emptyState("Deck is empty", "Add cards from the card search page.");
}

function renderManaCurve(cards) {
  const curve = new Map();
  cards.forEach(card => {
    const key = String(Number(card.mana_value ?? 0));
    curve.set(key, (curve.get(key) || 0) + Number(card.qty ?? card.quantity ?? 0));
  });

  const entries = [...curve.entries()].sort((a, b) => Number(a[0]) - Number(b[0]));
  const max = Math.max(1, ...entries.map(([, count]) => count));

  els.manaCurve.innerHTML = entries.length
    ? entries.map(([mana, count]) => `
        <div class="curve-row">
          <strong>MV ${escapeHtml(mana)}</strong>
          <div class="curve-bar-track"><div class="curve-bar" style="width:${Math.max(6, (count / max) * 100)}%"></div></div>
          <span>${escapeHtml(count)}</span>
        </div>
      `).join("")
    : "";
}

async function addCardToDeck(printingId) {
  if (!state.currentUser) {
    showStatus("Log in to add cards to a deck.", "error");
    return;
  }

  if (!state.decks.length) {
    try {
      await loadDecks();
    } catch (_) { /* loadDecks already surfaces errors */ }
  }

  if (!state.decks.length) {
    showStatus("Create a deck first.", "error");
    setActiveView("decksView");
    return;
  }

  openAddToDeckModal(printingId);
}

function openAddToDeckModal(printingId) {
  addToDeckPending.printingId = printingId;

  els.addToDeckSelect.innerHTML = state.decks
    .map(deck => `<option value="${escapeHtml(deck.deck_id)}">${escapeHtml(deck.deck_name)}${deck.deck_format ? ` (${escapeHtml(deck.deck_format)})` : ""}</option>`)
    .join("");

  if (state.selectedDeckId && state.decks.some(d => String(d.deck_id) === String(state.selectedDeckId))) {
    els.addToDeckSelect.value = String(state.selectedDeckId);
  }

  const card = state.cards.find(c => String(c.printing_id) === String(printingId));
  els.addToDeckCardName.textContent = card?.name ? `Card: ${card.name}` : "";

  els.addToDeckQty.value = "1";
  els.addToDeckModal.classList.remove("hidden");
  els.addToDeckSelect.focus();
}

function closeAddToDeckModal() {
  els.addToDeckModal.classList.add("hidden");
  addToDeckPending.printingId = null;
}

async function submitAddToDeck(event) {
  event.preventDefault();
  const printingId = addToDeckPending.printingId;
  if (!printingId) return;

  const deckId = els.addToDeckSelect.value;
  const qty = Number(els.addToDeckQty.value);
  if (!deckId || !Number.isFinite(qty) || qty <= 0) {
    showStatus("Pick a deck and a positive quantity.", "error");
    return;
  }

  try {
    await apiFetch(`/decks/${encodeURIComponent(deckId)}/cards`, {
      method: "POST",
      body: JSON.stringify({ printing_id: printingId, qty }),
    });
    showStatus("Card added to deck.");
    state.selectedDeckId = String(deckId);
    closeAddToDeckModal();
    if (document.getElementById("decksView").classList.contains("active")) {
      viewDeck(deckId);
    }
  } catch (error) {
    showStatus(error.message, "error");
  }
}

async function updateDeckCard(printingId) {
  if (!requireDeck()) return;
  const qty = Number(prompt("New deck quantity:", "1"));
  if (!Number.isFinite(qty) || qty <= 0) return;

  try {
    await apiFetch(`/decks/${encodeURIComponent(state.selectedDeckId)}/cards/${encodeURIComponent(printingId)}`, {
      method: "PUT",
      body: JSON.stringify({ qty }),
    });
    showStatus("Deck card quantity updated.");
    viewDeck(state.selectedDeckId);
  } catch (error) {
    showStatus(error.message, "error");
  }
}

async function removeDeckCard(printingId) {
  if (!requireDeck()) return;
  if (!confirm("Remove this card from the selected deck?")) return;

  try {
    await apiFetch(`/decks/${encodeURIComponent(state.selectedDeckId)}/cards/${encodeURIComponent(printingId)}`, {
      method: "DELETE",
    });
    showStatus("Card removed from deck.");
    viewDeck(state.selectedDeckId);
  } catch (error) {
    showStatus(error.message, "error");
  }
}

async function renameDeck(deckId) {
  const deck = state.decks.find(item => String(item.deck_id) === String(deckId));
  const deck_name = prompt("New deck name:", deck?.deck_name || "");
  if (!deck_name) return;

  try {
    await apiFetch(`/decks/${encodeURIComponent(deckId)}`, {
      method: "PUT",
      body: JSON.stringify({ deck_name }),
    });
    showStatus("Deck renamed.");
    loadDecks();
  } catch (error) {
    showStatus(error.message, "error");
  }
}

async function deleteDeck(deckId) {
  if (!confirm("Delete this deck? This also removes its deck_contains rows.")) return;

  try {
    await apiFetch(`/decks/${encodeURIComponent(deckId)}`, { method: "DELETE" });
    if (String(state.selectedDeckId) === String(deckId)) {
      state.selectedDeckId = null;
      els.deckDetailTitle.textContent = "Select a deck";
      els.deckDetailMeta.textContent = "";
      els.manaCurve.textContent = "";
      els.deckCards.textContent = "";
    }
    showStatus("Deck deleted.");
    loadDecks();
  } catch (error) {
    showStatus(error.message, "error");
  }
}

async function loadPublicDecks() {
  try {
    const data = await apiFetch("/public-decks");
    const decks = normalizeList(data);

    els.publicDeckList.innerHTML = decks.length
      ? decks.map(deck => `
          <article class="deck-item">
            <h3>${escapeHtml(deck.deck_name)}</h3>
            <p class="muted">By ${escapeHtml(deck.username || "unknown")} · ${escapeHtml(deck.deck_format || "No format")} · ${escapeHtml(deck.total_cards ?? 0)} cards</p>
            <div class="row-actions">
              <button data-action="view-public-deck" data-deck-id="${escapeHtml(deck.deck_id)}">View Deck</button>
            </div>
          </article>
        `).join("")
      : emptyState("No public decks found", "Create a deck first, then refresh this list.");
  } catch (error) {
    showStatus(`Could not load public decks. ${error.message}`, "error");
    els.publicDeckList.innerHTML = emptyState("Could not load public decks", "Check your /api/public-decks route.");
  }
}

function clearFilters() {
  els.cardSearchForm.reset();
  searchCards();
}

function handleDocumentClick(event) {
  const button = event.target.closest("button[data-action]");
  if (!button) return;

  const { action, printingId, deckId } = button.dataset;

  const actions = {
    "add-collection": () => addToCollection(printingId),
    "update-collection": () => updateCollection(printingId),
    "remove-collection": () => removeFromCollection(printingId),
    "add-deck": () => addCardToDeck(printingId),
    "view-deck": () => viewDeck(deckId),
    "rename-deck": () => renameDeck(deckId),
    "delete-deck": () => deleteDeck(deckId),
    "update-deck-card": () => updateDeckCard(printingId),
    "remove-deck-card": () => removeDeckCard(printingId),
    "view-public-deck": () => viewDeck(deckId, true),
    "close-add-to-deck": () => closeAddToDeckModal(),
  };

  actions[action]?.();
}

function bindEvents() {
  els.tabs.forEach(tab => tab.addEventListener("click", () => setActiveView(tab.dataset.view)));
  els.loginForm.addEventListener("submit", handleLogin);
  els.registerForm.addEventListener("submit", handleRegister);
  els.logoutBtn.addEventListener("click", handleLogout);
  els.cardSearchForm.addEventListener("submit", searchCards);
  els.clearFiltersBtn.addEventListener("click", clearFilters);
  els.loadCollectionBtn.addEventListener("click", loadCollection);
  els.loadDecksBtn.addEventListener("click", loadDecks);
  els.createDeckForm.addEventListener("submit", createDeck);
  els.loadPublicDecksBtn.addEventListener("click", loadPublicDecks);
  els.addToDeckForm.addEventListener("submit", submitAddToDeck);
  document.addEventListener("click", handleDocumentClick);
  document.addEventListener("keydown", event => {
    if (event.key === "Escape" && !els.addToDeckModal.classList.contains("hidden")) {
      closeAddToDeckModal();
    }
  });
}

async function init() {
  bindEvents();
  await checkSession();
}

init();
