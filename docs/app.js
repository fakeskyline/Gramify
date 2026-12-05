(() => {
  const OWNER = "fakeskyline";
  const REPO = "zeed";
  const BRANCH = "main";
  const API = `https://api.github.com/repos/${OWNER}/${REPO}/git/trees/${BRANCH}?recursive=1`;
  const RAW = `https://raw.githubusercontent.com/${OWNER}/${REPO}/${BRANCH}/`;
  const WEB = `https://github.com/${OWNER}/${REPO}/blob/${BRANCH}/`;
  const list = document.getElementById("file-list");
  const preview = document.getElementById("file-preview");
  const crumbs = document.getElementById("breadcrumbs");
  const count = document.getElementById("repo-count");
  let entries = [];
  let currentPath = "";
  let selectedPath = "";

  const escapeHTML = value => String(value).replace(/[&<>"']/g, char => ({
    "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"
  }[char]));

  function childrenOf(path) {
    const prefix = path ? path + "/" : "";
    const found = new Map();
    for (const entry of entries) {
      if (!entry.path.startsWith(prefix)) continue;
      const rest = entry.path.slice(prefix.length);
      if (!rest) continue;
      const slash = rest.indexOf("/");
      if (slash >= 0) {
        const name = rest.slice(0, slash);
        if (!found.has(name)) found.set(name, {name, path: prefix + name, type:"tree", size:0});
      } else {
        found.set(rest, entry);
      }
    }
    return [...found.values()].sort((a,b) => {
      if (a.type !== b.type) return a.type === "tree" ? -1 : 1;
      return a.name.localeCompare(b.name, "ru", {numeric:true, sensitivity:"base"});
    });
  }

  function renderBreadcrumbs() {
    const parts = currentPath ? currentPath.split("/") : [];
    let path = "";
    const buttons = [`<button data-path="">zeed</button>`];
    parts.forEach((part, index) => {
      path = path ? path + "/" + part : part;
      buttons.push(`<span class="crumb-separator">/</span><button data-path="${escapeHTML(path)}">${escapeHTML(part)}</button>`);
    });
    crumbs.innerHTML = buttons.join("");
    crumbs.querySelectorAll("button").forEach(button => button.addEventListener("click", () => {
      currentPath = button.dataset.path;
      renderList();
    }));
  }

  function iconFor(entry) {
    if (entry.type === "tree") return "▰";
    const ext = entry.name.split(".").pop().toLowerCase();
    if (["py","pyi"].includes(ext)) return "Py";
    if (["md","txt"].includes(ext)) return "≡";
    if (["yml","yaml","toml","json"].includes(ext)) return "◇";
    if (["cpp","c","h","hpp"].includes(ext)) return "C";
    return "·";
  }

  function renderList() {
    renderBreadcrumbs();
    const children = childrenOf(currentPath);
    count.textContent = children.length + (children.length === 1 ? " элемент" : " элементов");
    if (!children.length) {
      list.innerHTML = '<div class="preview-empty"><strong>Папка пуста</strong></div>';
      return;
    }
    list.innerHTML = children.map(entry => {
      const folder = entry.type === "tree";
      const active = entry.path === selectedPath ? " selected" : "";
      const meta = folder ? "Папка" : formatSize(entry.size);
      return `<button class="file-row ${folder ? "folder" : "file"}${active}" data-path="${escapeHTML(entry.path)}" data-type="${entry.type}">
        <span class="file-icon">${iconFor(entry)}</span><span class="file-name">${escapeHTML(entry.name)}${folder ? "/" : ""}</span><span class="file-meta">${meta}</span>
      </button>`;
    }).join("");
    list.querySelectorAll(".file-row").forEach(row => row.addEventListener("click", () => {
      const path = row.dataset.path;
      if (row.dataset.type === "tree") {
        currentPath = path;
        renderList();
      } else {
        selectedPath = path;
        list.querySelectorAll(".file-row").forEach(item => item.classList.toggle("selected", item.dataset.path === path));
        showFile(path);
      }
    }));
  }

  function formatSize(size) {
    if (!size) return "Файл";
    if (size < 1024) return size + " Б";
    return (size / 1024).toFixed(1) + " КБ";
  }

  function languageFor(path) {
    const ext = path.split(".").pop().toLowerCase();
    return ({py:"Python",js:"JavaScript",ts:"TypeScript",json:"JSON",toml:"TOML",md:"Markdown",yml:"YAML",yaml:"YAML",cpp:"C++",c:"C",h:"C",hpp:"C++",txt:"Text",ini:"INI",sh:"Shell",gitignore:"Text"})[ext] || "Text";
  }

  async function showFile(path) {
    const name = path.split("/").pop();
    preview.innerHTML = `<div class="preview-head"><span>${escapeHTML(path)}</span><a href="${WEB + path}" target="_blank" rel="noreferrer">GitHub ↗</a></div><div class="preview-message">Загружаем содержимое файла…</div>`;
    try {
      const response = await fetch(RAW + path);
      if (!response.ok) throw new Error("Не удалось загрузить файл");
      const text = await response.text();
      const limit = 18000;
      const display = text.length > limit ? text.slice(0, limit) + "\n\n… Файл обрезан в предпросмотре. Полная версия доступна на GitHub." : text;
      preview.innerHTML = `<div class="preview-head"><span>${escapeHTML(name)} · ${languageFor(path)}</span><a href="${WEB + path}" target="_blank" rel="noreferrer">Открыть ↗</a></div><pre class="preview-code"><code>${escapeHTML(display)}</code></pre>`;
    } catch (error) {
      preview.innerHTML = `<div class="preview-empty"><strong>Не удалось показать файл</strong><span>${escapeHTML(error.message)}. Открой его непосредственно на GitHub.</span><a class="text-link" href="${WEB + path}" target="_blank" rel="noreferrer">Открыть на GitHub ↗</a></div>`;
    }
  }

  async function init() {
    try {
      const response = await fetch(API, {headers:{"Accept":"application/vnd.github+json"}});
      if (!response.ok) throw new Error(response.status === 403 ? "GitHub временно ограничил запросы к API." : "GitHub API вернул ошибку.");
      const data = await response.json();
      if (!Array.isArray(data.tree)) throw new Error("GitHub не вернул список файлов.");
      entries = data.tree.filter(item => item.path && item.type === "blob").map(item => ({
        name:item.path.split("/").pop(), path:item.path, type:"blob", size:item.size || 0
      }));
      renderList();
    } catch (error) {
      count.textContent = "Нет соединения";
      list.innerHTML = `<div class="preview-empty"><strong>Не удалось загрузить структуру</strong><span>${escapeHTML(error.message)} Попробуй обновить страницу или открой репозиторий на GitHub.</span><a class="text-link" href="https://github.com/fakeskyline/zeed/tree/main" target="_blank" rel="noreferrer">Открыть репозиторий ↗</a></div>`;
    }
  }

  init();
})();