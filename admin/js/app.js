const TYPES = ["channel", "chatbot", "site", "miniApp", "form"];

const state = {
  region: null,
  editing: null,
};

const loginView = document.getElementById("login-view");
const appView = document.getElementById("app-view");
const loginForm = document.getElementById("login-form");
const loginError = document.getElementById("login-error");
const flashEl = document.getElementById("flash");
const editor = document.getElementById("editor");
const editorForm = document.getElementById("editor-form");

async function api(path, options = {}) {
  const opts = {
    credentials: "include",
    ...options,
    headers: {
      ...(options.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
      ...(options.headers || {}),
    },
  };
  const res = await fetch(`/api/admin${path}`, opts);
  let data = null;
  const text = await res.text();
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = { detail: "Ошибка" };
    }
  }
  if (!res.ok) {
    const detail = data?.detail;
    const message =
      typeof detail === "string"
        ? detail
        : Array.isArray(detail)
          ? "Ошибка"
          : "Ошибка";
    const err = new Error(message);
    err.status = res.status;
    throw err;
  }
  return data;
}

function showFlash(message, isError = false) {
  flashEl.hidden = false;
  flashEl.textContent = message;
  flashEl.classList.toggle("error-flash", isError);
  clearTimeout(showFlash._timer);
  showFlash._timer = setTimeout(() => {
    flashEl.hidden = true;
  }, 3500);
}

function iconUrl(icon, folder) {
  if (!icon) return "";
  if (icon.startsWith("http://") || icon.startsWith("https://")) return icon;
  if (icon.includes("/")) return `/static/${icon}`;
  return `/static/${folder}/${icon}`;
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function setAuthed(miniappUrl) {
  loginView.classList.add("hidden");
  appView.classList.remove("hidden");
  const link = document.getElementById("miniapp-link");
  if (link && miniappUrl) {
    link.href = miniappUrl.endsWith("/") ? miniappUrl : `${miniappUrl}/`;
  }
}

function setGuest() {
  appView.classList.add("hidden");
  loginView.classList.remove("hidden");
  state.region = null;
}

async function bootstrap() {
  try {
    const me = await api("/me");
    setAuthed(me.miniapp_url);
    await loadRegion();
  } catch {
    setGuest();
  }
}

async function loadRegion() {
  state.region = await api("/region");
  renderAll();
}

function renderAll() {
  renderCategories();
  renderChannels();
  renderServices();
}

function switchTab(tab) {
  document.querySelectorAll(".tabs button").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.tab === tab);
  });
  document.querySelectorAll(".tab-panel").forEach((panel) => {
    panel.classList.toggle("hidden", panel.id !== `tab-${tab}`);
  });
}

document.getElementById("tabs").addEventListener("click", (event) => {
  const btn = event.target.closest("button[data-tab]");
  if (btn) switchTab(btn.dataset.tab);
});

loginForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  loginError.hidden = true;
  try {
    const me = await api("/login", {
      method: "POST",
      body: JSON.stringify({
        login: document.getElementById("login-input").value,
        password: document.getElementById("password-input").value,
      }),
    });
    setAuthed(me.miniapp_url);
    await loadRegion();
  } catch (err) {
    loginError.hidden = false;
    loginError.textContent = err.message || "Ошибка";
  }
});

document.getElementById("logout-btn").addEventListener("click", async () => {
  try {
    await api("/logout", { method: "POST" });
  } finally {
    setGuest();
  }
});

function itemCard(item, folder, kind) {
  const img = item.icon
    ? `<img class="thumb" src="${escapeHtml(iconUrl(item.icon, folder))}" alt="" />`
    : "";
  const cats = (item.category_ids || []).join(", ") || "—";
  const tags = (item.tags || []).join(", ") || "—";
  return `
    <article class="list-item" data-kind="${kind}" data-id="${escapeHtml(item.id)}">
      <div class="list-item-head">
        <div class="thumb-row">
          ${img}
          <div>
            <h3>${escapeHtml(item.name)}</h3>
            <div class="meta">
              <span>${escapeHtml(item.id)}</span>
              <span>${escapeHtml(item.type || "")}</span>
              <span>порядок ${item.sort_order ?? 0}</span>
              ${item.popular ? "<span>популярный</span>" : ""}
              ${item.federal ? "<span>федеральный</span>" : ""}
              ${item.show_on_main ? "<span>на главной</span>" : ""}
            </div>
          </div>
        </div>
        <div class="item-actions">
          <button type="button" class="btn-secondary" data-action="edit">Изменить</button>
          <button type="button" class="btn-danger" data-action="delete">Удалить</button>
        </div>
      </div>
      ${item.description ? `<p>${escapeHtml(item.description)}</p>` : ""}
      <div class="meta">
        ${kind !== "categories" ? `<span>категории: ${escapeHtml(cats)}</span>` : ""}
        ${kind !== "categories" ? `<span>теги: ${escapeHtml(tags)}</span>` : ""}
        ${item.link ? `<span>${escapeHtml(item.link)}</span>` : ""}
      </div>
    </article>
  `;
}

function renderCategories() {
  const list = document.getElementById("categories-list");
  const items = state.region?.categories || [];
  list.innerHTML = items.length
    ? items.map((item) => itemCard(item, "categories", "categories")).join("")
    : `<p class="muted">Пока нет категорий</p>`;
}

function renderChannels() {
  const list = document.getElementById("channels-list");
  const items = state.region?.channels || [];
  list.innerHTML = items.length
    ? items.map((item) => itemCard(item, "channels", "channels")).join("")
    : `<p class="muted">Пока нет каналов</p>`;
}

function renderServices() {
  const list = document.getElementById("services-list");
  const items = state.region?.services || [];
  list.innerHTML = items.length
    ? items.map((item) => itemCard(item, "services", "services")).join("")
    : `<p class="muted">Пока нет сервисов</p>`;
}

function field(name, label, value = "", attrs = "") {
  return `<label>${label}<input name="${name}" value="${escapeHtml(value)}" ${attrs} /></label>`;
}

function checkbox(name, label, checked = false) {
  return `<label class="check"><input type="checkbox" name="${name}" ${checked ? "checked" : ""} />${label}</label>`;
}

function categoryOptions(selected = []) {
  const set = new Set(selected);
  return (state.region?.categories || [])
    .map(
      (cat) =>
        `<option value="${escapeHtml(cat.id)}" ${set.has(cat.id) ? "selected" : ""}>${escapeHtml(cat.name)}</option>`
    )
    .join("");
}

function openEditor(kind, item = null) {
  state.editing = { kind, item };
  const isNew = !item;
  const title =
    kind === "categories"
      ? isNew
        ? "Новая категория"
        : "Категория"
      : kind === "channels"
        ? isNew
          ? "Новый канал"
          : "Канал"
        : isNew
          ? "Новый сервис"
          : "Сервис";

  const folder = kind;
  let html = `<h2>${title}</h2>`;

  if (kind === "categories") {
    html += `
      ${field("id", "ID", item?.id || "", isNew ? "required" : "readonly")}
      ${field("name", "Название", item?.name || "", "required")}
      <div class="upload-row">
        ${field("icon", "Иконка (файл или URL)", item?.icon || "")}
        <label>Загрузить<input type="file" name="upload" accept="image/*" /></label>
      </div>
      ${checkbox("show_on_main", "Показывать на главной", !!item?.show_on_main)}
      ${field("sort_order", "Порядок", item?.sort_order ?? 0, 'type="number"')}
    `;
  } else {
    html += `
      ${field("id", "ID", item?.id || "", isNew ? "required" : "readonly")}
      ${field("name", "Название", item?.name || "", "required")}
      <label>Описание<textarea name="description" required>${escapeHtml(item?.description || "")}</textarea></label>
      <div class="upload-row">
        ${field("icon", "Иконка (файл или URL)", item?.icon || "")}
        <label>Загрузить<input type="file" name="upload" accept="image/*" /></label>
      </div>
      <label>Тип
        <select name="type" required>
          ${TYPES.map((t) => `<option value="${t}" ${item?.type === t ? "selected" : ""}>${t}</option>`).join("")}
        </select>
      </label>
      ${field("owner", "Владелец", item?.owner || "", "required")}
      ${field("link", "Ссылка", item?.link || "", "required")}
      ${field("tags", "Теги через запятую", (item?.tags || []).join(", "))}
      <label>Категории
        <select name="category_ids" multiple size="6">${categoryOptions(item?.category_ids || [])}</select>
      </label>
      ${checkbox("popular", "Популярный", !!item?.popular)}
      ${checkbox("federal", "Федеральный", !!item?.federal)}
      ${field("sort_order", "Порядок", item?.sort_order ?? 0, 'type="number"')}
    `;
  }

  html += `
    <div class="editor-actions">
      <button type="button" class="btn-secondary" id="editor-cancel">Отмена</button>
      <button type="submit">Сохранить</button>
    </div>
  `;
  editorForm.innerHTML = html;
  editorForm.dataset.folder = folder;
  editor.showModal();

  document.getElementById("editor-cancel").onclick = () => editor.close();
  editorForm.querySelector('input[name="upload"]')?.addEventListener("change", async (event) => {
    const file = event.target.files?.[0];
    if (!file) return;
    const fd = new FormData();
    fd.append("file", file);
    try {
      const result = await api(`/upload/${folder}`, { method: "POST", body: fd });
      editorForm.querySelector('input[name="icon"]').value = result.filename;
      showFlash(`Загружено: ${result.filename}`);
    } catch (err) {
      showFlash(err.message || "Ошибка", true);
    }
  });
}

editorForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const { kind, item } = state.editing || {};
  if (!kind) return;
  const fd = new FormData(editorForm);
  const isNew = !item;

  try {
    if (kind === "categories") {
      const payload = {
        id: String(fd.get("id") || "").trim(),
        name: String(fd.get("name") || "").trim(),
        icon: String(fd.get("icon") || "").trim() || null,
        show_on_main: fd.get("show_on_main") === "on",
        sort_order: Number(fd.get("sort_order") || 0),
      };
      if (isNew) {
        await api("/categories", { method: "POST", body: JSON.stringify(payload) });
      } else {
        const { id, ...rest } = payload;
        await api(`/categories/${encodeURIComponent(id)}`, {
          method: "PUT",
          body: JSON.stringify(rest),
        });
      }
    } else {
      const selected = [...editorForm.querySelector('select[name="category_ids"]').selectedOptions].map(
        (opt) => opt.value
      );
      const payload = {
        id: String(fd.get("id") || "").trim(),
        name: String(fd.get("name") || "").trim(),
        description: String(fd.get("description") || "").trim(),
        icon: String(fd.get("icon") || "").trim() || null,
        type: String(fd.get("type") || "").trim(),
        owner: String(fd.get("owner") || "").trim(),
        link: String(fd.get("link") || "").trim(),
        tags: String(fd.get("tags") || "")
          .split(",")
          .map((t) => t.trim())
          .filter(Boolean),
        popular: fd.get("popular") === "on",
        federal: fd.get("federal") === "on",
        sort_order: Number(fd.get("sort_order") || 0),
        category_ids: selected,
      };
      const path = kind === "channels" ? "channels" : "services";
      if (isNew) {
        await api(`/${path}`, { method: "POST", body: JSON.stringify(payload) });
      } else {
        const { id, ...rest } = payload;
        await api(`/${path}/${encodeURIComponent(id)}`, {
          method: "PUT",
          body: JSON.stringify(rest),
        });
      }
    }
    editor.close();
    await loadRegion();
    showFlash("Сохранено");
  } catch (err) {
    showFlash(err.message || "Ошибка", true);
  }
});

async function onListClick(event) {
  const actionBtn = event.target.closest("[data-action]");
  const card = event.target.closest(".list-item");
  if (!actionBtn || !card) return;
  const kind = card.dataset.kind;
  const id = card.dataset.id;
  const collection =
    kind === "categories"
      ? state.region.categories
      : kind === "channels"
        ? state.region.channels
        : state.region.services;
  const item = collection.find((row) => row.id === id);
  if (!item) return;

  if (actionBtn.dataset.action === "edit") {
    openEditor(kind, item);
    return;
  }

  if (!confirm(`Удалить «${item.name}»?`)) return;
  try {
    const path =
      kind === "categories" ? "categories" : kind === "channels" ? "channels" : "services";
    await api(`/${path}/${encodeURIComponent(id)}`, { method: "DELETE" });
    await loadRegion();
    showFlash("Удалено");
  } catch (err) {
    showFlash(err.message || "Ошибка", true);
  }
}

document.getElementById("categories-list").addEventListener("click", onListClick);
document.getElementById("channels-list").addEventListener("click", onListClick);
document.getElementById("services-list").addEventListener("click", onListClick);

document.getElementById("add-category").addEventListener("click", () => openEditor("categories"));
document.getElementById("add-channel").addEventListener("click", () => openEditor("channels"));
document.getElementById("add-service").addEventListener("click", () => openEditor("services"));

bootstrap();
