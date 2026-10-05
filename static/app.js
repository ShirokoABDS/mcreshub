const $ = s => document.querySelector(s);

const VERSIONS_FALLBACK = ["1.21.10", "1.21.9", "1.21.8", "1.21.7", "1.21.6", "1.21.5", "1.21.4", "1.21.3", "1.21.1", "1.21", "1.20.6", "1.20.4", "1.20.2", "1.20.1", "1.20", "1.19.4", "1.19.2", "1.18.2", "1.17.1", "1.16.5", "1.15.2", "1.14.4", "1.12.2", "1.8.9", "1.7.10"];

const SVG_DL = '<svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12"/><path d="M7 11l5 5 5-5"/><path d="M5 21h14"/></svg>';

const SVG_CHEV = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9l6 6 6-6"/></svg>';

const UI_SHAPE = "M63,37c-6.7-4-4-27-13-27s-6.3,23-13,27-27,4-27,13,20.3,9,27,13,4,27,13,27,6.3-23,13-27,27-4,27-13-20.3-9-27-13Z";

const LOADER_DEFS = '<defs><filter id="uishine"><feGaussianBlur stdDeviation="3"></feGaussianBlur></filter><mask id="uimask"><path d="' + UI_SHAPE + '" fill="white"></path></mask><radialGradient id="ug1" cx="50" cy="66" fx="50" fy="66" r="30" gradientTransform="translate(0 35) scale(1 0.5)" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="black" stop-opacity="0.3"></stop><stop offset="50%" stop-color="black" stop-opacity="0.1"></stop><stop offset="100%" stop-color="black" stop-opacity="0"></stop></radialGradient><radialGradient id="ug2" cx="55" cy="20" fx="55" fy="20" r="30" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="white" stop-opacity="0.3"></stop><stop offset="50%" stop-color="white" stop-opacity="0.1"></stop><stop offset="100%" stop-color="white" stop-opacity="0"></stop></radialGradient><radialGradient id="ug3" cx="85" cy="50" fx="85" fy="50" r="30" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="white" stop-opacity="0.3"></stop><stop offset="50%" stop-color="white" stop-opacity="0.1"></stop><stop offset="100%" stop-color="white" stop-opacity="0"></stop></radialGradient><radialGradient id="ug4" cx="50" cy="58" fx="50" fy="58" r="60" gradientTransform="translate(0 47) scale(1 0.2)"><stop offset="0%" stop-color="white" stop-opacity="0.3"></stop><stop offset="50%" stop-color="white" stop-opacity="0.1"></stop><stop offset="100%" stop-color="white" stop-opacity="0"></stop></radialGradient><linearGradient id="ug5" x1="50" y1="90" x2="50" y2="10" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="black" stop-opacity="0.2"></stop><stop offset="40%" stop-color="black" stop-opacity="0"></stop></linearGradient><path id="uishape" d="' + UI_SHAPE + '"></path></defs>';

const LOADER_G = '<use href="#uishape" fill="currentColor"></use><use href="#uishape" fill="url(#ug1)"></use><use href="#uishape" fill="none" stroke="white" opacity="0.3" stroke-width="3" filter="url(#uishine)" mask="url(#uimask)"></use><use href="#uishape" fill="url(#ug2)"></use><use href="#uishape" fill="url(#ug3)"></use><use href="#uishape" fill="url(#ug4)"></use><use href="#uishape" fill="url(#ug5)"></use>';

const LOADER_HTML = '<svg id="pegtopone" viewBox="0 0 100 100">' + LOADER_DEFS + '<g>' + LOADER_G + '</g></svg>' +
  '<svg id="pegtoptwo" viewBox="0 0 100 100"><g>' + LOADER_G + '</g></svg>' +
  '<svg id="pegtopthree" viewBox="0 0 100 100"><g>' + LOADER_G + '</g></svg>';

const TYPE_NAMES = { mod: "模组", modpack: "整合包", resourcepack: "资源包", shader: "光影", plugin: "插件", datapack: "数据包" };

const THEMES = [
  { id: "amber", c: "linear-gradient(135deg,#ffb020,#ff8a1e)" },
  { id: "violet", c: "linear-gradient(135deg,#8f6cff,#4f8cff)" },
  { id: "emerald", c: "linear-gradient(135deg,#34d399,#14b8a6)" },
  { id: "rose", c: "linear-gradient(135deg,#fb7185,#f472b6)" },
  { id: "azure", c: "linear-gradient(135deg,#38bdf8,#6366f1)" },
  { id: "lime", c: "linear-gradient(135deg,#a3e635,#22c55e)" }
];

const LAUNCHERS = [
  { name: "PCL2", rec: true, url: "https://afdian.com/a/LTCat", desc: "最推荐。经典稳定、知名度最高，作者龙腾猫跃，通过爱发电主页免费下载" },
  { name: "HMCL", url: "https://hmcl.huangyuhui.net/download/", desc: "老牌开源启动器，跨平台，功能完善，社区庞大" },
  { name: "XMCL", url: "https://xmcl.app/zh/", desc: "新生代启动器，现代化界面，多实例与联机体验出色" },
  { name: "Prism Launcher", url: "https://www.prismlauncher.cn/", desc: "新生代代表，MultiMC 系开源启动器，整合包管理极强" },
  { name: "BlockHelm Launcher", url: "https://www.bilibili.com/video/BV1Uwgm6kE9H", desc: "新生代启动器，通过 B 站视频页面获取下载" },
  { name: "Axolotl Launcher", url: "https://axlmc.org/", desc: "新生代启动器，界面现代，轻量易用" },
  { name: "LauncherX", url: "https://corona.studio/lx", desc: "新生代启动器，Corona Studio 出品，注重流畅体验" },
  { name: "QookiX Launcher", url: "https://www.qookix.cn/", desc: "新生代启动器，本地化友好，持续快速迭代" }
];

let SRC = [], cur = "", curSrc = null;
let offset = 0, total = 0, reqId = 0;
let detailData = null, jobsList = [], drawerOpen = false, lastDir = "", toastTimer = null;
let curTheme = "amber", verList = null;
let ddType, ddVer, ddLoader;
let loadTimer = null, searchAb = null, detailAb = null;
let pluginSub = "", linksCache = null;
let INSTS = [], detailType = "";
let batch = false, ddBatch = null;
let detailStack = [], verFilter = false;
let prevJobs = {}, updRows = [];
let ddUpdInst = null, ddPackInst = null;

const ICON_MOON = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z"/></svg>';

const ICON_SUN = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4.4"/><path d="M12 2.5v2.4M12 19.2V22M2 12h2.4M19.6 12H22M4.6 4.6l1.8 1.8M17.4 17.4l1.8 1.8M19.1 4.9l-1.8 1.8M6.7 17.3l-1.8 1.8"/></svg>';

const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const fmtN = n => { n = +n || 0; return n >= 10000 ? (n / 10000).toFixed(1) + "万" : "" + n; };
const fmtSize = b => { b = +b || 0; if (!b) return ""; const u = ["B", "KB", "MB", "GB"]; let i = 0; while (b >= 1024 && i < 3) { b /= 1024; i++; } return (i ? b.toFixed(1) : b) + u[i]; };

function toast(msg, err) {
  const t = $("#toast");
  t.textContent = msg;
  t.classList.toggle("err", !!err);
  t.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove("show"), 3200);
}

async function jget(u, signal) {
  const r = await fetch(u, { signal });
  const j = await r.json().catch(() => ({}));
  if (j.error) throw new Error(j.error);
  return j;
}

async function jpost(u, b) {
  const r = await fetch(u, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(b || {}) });
  const j = await r.json().catch(() => ({}));
  if (j.error) throw new Error(j.error);
  return j;
}

const srcById = id => SRC.find(x => x.id === id);

function typeLabel(it) {
  const t = (curSrc.types || []).find(x => x[0] === it.type);
  if (t) return t[1];
  return TYPE_NAMES[it.type] || "资源";
}

function cardHTML(it, i) {
  return `<article class="card glass" style="--i:${i % 28}" data-id="${esc(it.id)}" data-type="${esc(it.type || "")}">
    <div class="thumb"><span>${esc((it.title || "?").slice(0, 1))}</span>${it.icon ? `<img src="${esc(it.icon)}" loading="lazy" onerror="this.remove()">` : ""}</div>
    <div class="cbody">
      <div class="ctitle" title="${esc(it.title)}">${esc(it.title)}</div>
      <div class="cmeta">${SVG_DL}<span>${fmtN(it.downloads)}</span>${it.author ? `<span>· ${esc(it.author)}</span>` : ""}</div>
      <p class="cdesc">${esc(it.desc)}</p>
      <div class="ctags"><span class="tag">${esc(typeLabel(it))}</span><span class="tag">${esc(curSrc.name)}</span>${curSrc.server_only ? '<span class="tag warn">仅服务端</span>' : ""}</div>
    </div>
  </article>`;
}

async function doSearch(append) {
  if (searchAb) searchAb.abort();
  searchAb = new AbortController();
  clearTimeout(loadTimer);
  if (!append) { offset = 0; $("#grid").innerHTML = ""; $("#empty").classList.add("hidden"); updateBatchCount(); }
  $("#loading").classList.remove("hidden");
  loadTimer = setTimeout(() => $("#loadCancel").classList.remove("hidden"), 5000);
  const my = ++reqId;
  try {
    const p = new URLSearchParams({ source: cur, q: $("#q").value.trim(), type: ddType.val || "", offset: offset, limit: 24 });
    if (cur === "pluginhub" && pluginSub) p.set("sub", pluginSub);
    if (curSrc.version_filter && ddVer.val) p.set("version", ddVer.val);
    if (curSrc.loader_filter && curSrc.loaders.length && ddLoader.val) p.set("loader", ddLoader.val);
    const d = await jget("/api/search?" + p, searchAb.signal);
    if (my !== reqId) return;
    total = d.total || 0;
    $("#grid").insertAdjacentHTML("beforeend", d.items.map((it, i) => cardHTML(it, i)).join(""));
    offset += d.items.length;
    $("#more").classList.toggle("hidden", offset >= total || !d.items.length);
    if (!offset) $("#empty").classList.remove("hidden");
  } catch (e) {
    if (my === reqId && e.name !== "AbortError") {
      toast(e.message, 1);
      if (!offset) $("#empty").classList.remove("hidden");
    }
  } finally {
    if (my === reqId) {
      clearTimeout(loadTimer);
      $("#loadCancel").classList.add("hidden");
      $("#loading").classList.add("hidden");
    }
  }
}

function vrowHTML(v, i) {
  const bits = [];
  if (v.date) bits.push(v.date);
  if (v.loaders && v.loaders.length) bits.push(v.loaders.join(" / "));
  if (v.gvs && v.gvs.length) bits.push(v.gvs.slice(0, 4).join(", ") + (v.gvs.length > 4 ? " +" : ""));
  const sz = fmtSize(v.size);
  if (sz) bits.push(sz);
  return `<div class="vrow" style="--i:${i}">
    <div class="vmain">
      <div class="vname">${esc(v.name || v.vid || "")}</div>
      ${bits.length ? `<div class="vmeta">${esc(bits.join(" · "))}</div>` : ""}
    </div>
    <button class="btn sm" data-dl="${i}">${v.pack ? "下载整包" : "下载"}</button>
  </div>`;
}

function instSecHTML() {
  if (!INSTS.length || pluginSub || !["mod", "resourcepack", "shader"].includes(detailType)) return "";
  return `<h3>下载到本地版本</h3>
    <button type="button" class="dd-btn wfull" id="ddInstBtn"><span class="dd-cur">选择本地版本（${INSTS.length}）</span>${SVG_CHEV}</button>`;
}

const LDR_CN = { fabric: "Fabric", forge: "Forge", neoforge: "NeoForge", quilt: "Quilt" };

function depsHTML(d) {
  const ds = (d.deps || []).filter(x => x.id && x.name);
  if (!ds.length) return "";
  const chips = ds.map(x => `<button class="btn ghost sm depchip" data-dep="${esc(x.id)}">${esc(x.name)}<span class="dtg${x.type === "required" ? "" : " opt"}">${x.type === "required" ? "必需" : "可选"}</span></button>`).join("");
  return `<h3>前置模组</h3><div class="deplist">${chips}</div>`;
}

function vPass(v) {
  if (!verFilter || !INSTS.length) return true;
  const f = INSTS[0];
  if (f.mc && !(v.gvs || []).includes(f.mc)) return false;
  if (f.loader) {
    const ls = (v.loaders || []).map(x => String(x).toLowerCase());
    if (ls.length && !ls.includes(f.loader)) return false;
  }
  return true;
}

function renderVlist() {
  if (!detailData) return;
  const rows = (detailData.versions || []).filter(vPass).map((v, i) => vrowHTML(v, i));
  $("#vlist").innerHTML = rows.join("") || '<div class="empty">暂无可用版本</div>';
}

function renderDetail(d) {
  const vf = INSTS.length
    ? `<div class="vhead"><h3>版本列表</h3><button id="vfBtn" class="btn ghost sm${verFilter ? " on" : ""}">只显示兼容 ${esc(INSTS[0].mc || INSTS[0].ver)}${INSTS[0].loader ? " · " + esc(LDR_CN[INSTS[0].loader] || INSTS[0].loader) : ""}</button></div>`
    : "<h3>版本列表</h3>";
  return `
    ${detailStack.length ? `<button class="btn ghost sm mback" data-back="1">← 返回 ${esc(detailStack[detailStack.length - 1].title || "")}</button>` : ""}
    <div class="mhead">
      <div class="micon"><span>${esc((d.title || "?").slice(0, 1))}</span>${d.icon ? `<img src="${esc(d.icon)}" onerror="this.remove()">` : ""}</div>
      <div class="minfo">
        <h2>${esc(d.title)}</h2>
        <div class="mstats">${SVG_DL}<span>${fmtN(d.downloads)} 下载</span>${d.author ? `<span>· ${esc(d.author)}</span>` : ""}<span>· ${esc(curSrc.name)}${pluginSub ? " · " + (pluginSub === "modrinth" ? "Modrinth" : "Hangar") : ""}</span></div>
        ${d.link ? `<a class="mlink" href="${esc(d.link)}" target="_blank" rel="noreferrer">在浏览器打开项目主页 ↗</a>` : ""}
      </div>
    </div>
    <p class="mdesc">${esc(d.desc)}</p>
    ${curSrc.server_only ? '<div class="notice">插件仅能在服务端运行（Paper / Spigot / Folia 等服务端），无法装入客户端</div>' : ""}
    ${d.body ? `<div class="dbody">${esc(d.body)}</div>` : ""}
    ${depsHTML(d)}
    ${instSecHTML()}
    ${vf}
    <div id="vlist" class="vlist">${(d.versions || []).filter(vPass).map((v, i) => vrowHTML(v, i)).join("") || '<div class="empty">暂无可用版本</div>'}</div>`;
}

function closeDetail() {
  $("#modal").classList.add("hidden");
  if (detailAb) detailAb.abort();
  detailAb = null;
  detailData = null;
  detailStack = [];
  verFilter = false;
}

async function openDetail(id) {
  if (detailData && detailData.id && detailData.id !== id) {
    detailStack.push({ id: detailData.id, type: detailType, title: detailData.title || "" });
  } else if (!detailData) {
    detailStack = [];
    verFilter = false;
  }
  detailData = null;
  if (detailAb) detailAb.abort();
  const my = detailAb = new AbortController();
  $("#mBody").innerHTML = '<div class="empty">正在加载详情…</div><div style="text-align:center"><button id="dCancel" class="btn ghost sm hidden">取消加载</button></div>';
  $("#dCancel").onclick = closeDetail;
  const dTimer = setTimeout(() => {
    const b = $("#dCancel");
    if (b) b.classList.remove("hidden");
  }, 5000);
  $("#modal").classList.remove("hidden");
  try {
    let u = `/api/detail?source=${cur}&id=${encodeURIComponent(id)}`;
    if (cur === "pluginhub" && pluginSub) u += `&sub=${pluginSub}`;
    const d = await jget(u, my.signal);
    if (detailAb !== my) return;
    detailData = d;
    $("#mBody").innerHTML = renderDetail(d);
  } catch (e) {
    if (detailAb !== my) return;
    if (e.name !== "AbortError") toast(e.message, 1);
    $("#modal").classList.add("hidden");
  } finally {
    clearTimeout(dTimer);
  }
}

async function pollDL() {
  try {
    const d = await jget("/api/downloads");
    jobsList = d.downloads || [];
    lastDir = d.dir || lastDir;
    jobsList.forEach(j => {
      const prev = prevJobs[j.id];
      if (prev && prev !== j.status) {
        if (j.status === "已完成") toast("下载完成：" + j.name);
        else if (j.status === "失败" || j.status === "部分失败") toast("下载失败：" + j.name + (j.error ? "：" + j.error : ""), 1);
        else if (j.status === "已取消") toast("已取消：" + j.name);
      }
    });
    prevJobs = {};
    jobsList.forEach(j => { prevJobs[j.id] = j.status; });
    const act = jobsList.filter(j => j.status === "等待中" || j.status === "下载中").length;
    const badge = $("#dlBadge");
    badge.textContent = act;
    badge.classList.toggle("hidden", !act);
    if (drawerOpen) renderJobs();
  } catch (e) {}
}

function jobHTML(j) {
  let pct = 0, sub = "";
  if (j.files_total > 1) {
    pct = j.files_total ? j.files_done / j.files_total * 100 : 0;
    sub = `${j.files_done}/${j.files_total} 个文件 · ${fmtSize(j.done)}`;
  } else if (j.total > 0) {
    pct = j.done / j.total * 100;
    sub = `${fmtSize(j.done)} / ${fmtSize(j.total)}`;
  } else if (j.status === "已完成") {
    pct = 100;
  }
  const active = j.status === "等待中" || j.status === "下载中";
  const canOpen = !active && j.dir && (j.status === "已完成" || j.files_total > 1);
  return `<div class="job">
    <div class="jrow"><span class="jname">${esc(j.name)}</span><span class="jstatus ${esc(j.status)}">${esc(j.status)}</span></div>
    <div class="bar"><i style="width:${pct.toFixed(1)}%"></i></div>
    <div class="jmeta"><span>${esc(sub || j.dir)}</span>${active ? `<button class="jcancel" data-cancel="${j.id}">取消</button>` : (canOpen ? `<button class="jcancel" data-open="${esc(j.dir)}">打开目录</button>` : "")}</div>
    ${j.error ? `<div class="jerr">${esc(j.error)}</div>` : ""}
  </div>`;
}

function renderJobs() {
  $("#dlList").innerHTML = jobsList.length ? jobsList.map(jobHTML).join("") : '<div class="empty">暂无下载任务</div>';
  $("#dlDir").textContent = "保存目录：" + lastDir;
}

function toggleDrawer(open) {
  drawerOpen = open;
  $("#drawer").classList.toggle("open", open);
  $("#dmask").classList.toggle("hidden", !open);
  if (open) { pollDL(); renderJobs(); }
}

function renderPills() {
  $("#srcs").innerHTML = SRC.map(s => {
    if (s.id === "pluginhub") {
      const lbl = pluginSub === "modrinth" ? "Modrinth" : (pluginSub === "hangar" ? "Hangar" : "选来源");
      return `<button class="pill${cur === "pluginhub" ? " on" : ""}" data-src="pluginhub">插件专栏<span class="pill-sub">${lbl}</span></button>`;
    }
    return `<button class="pill${s.id === cur ? " on" : ""}" data-src="${s.id}">${esc(s.name)}</button>`;
  }).join("");
}

function buildFilters() {
  ddType.set(curSrc.types.map(x => ({ v: x[0], label: x[1] })), false);
  $("#ddType").hidden = curSrc.types.length < 2;
  ddVer.set([{ v: "", label: "全部版本" }].concat(verList.map(v => ({ v: v, label: v }))), false);
  $("#ddVer").hidden = !curSrc.version_filter;
  const ls = (curSrc.loaders || []).map(x => ({ v: x[0], label: x[1] }));
  ddLoader.set([{ v: "", label: "全部加载器" }].concat(ls), false);
  $("#ddLoader").hidden = !(curSrc.loader_filter && curSrc.loaders.length);
}

function closeDDs() {
  document.querySelectorAll(".dd.open").forEach(d => {
    d.classList.remove("open");
    const m = d.querySelector(".dd-menu");
    if (m) m.classList.add("hidden");
  });
  closeInstDD();
}

function closeInstDD() {
  const m = $("#ddInstMenu");
  if (m) m.classList.add("hidden");
}

function openInstDD() {
  const btn = $("#ddInstBtn");
  const m = $("#ddInstMenu");
  if (!btn || !m) return;
  const was = !m.classList.contains("hidden");
  m.classList.add("hidden");
  if (was) return;
  const rows = INSTS.map(v => `<div class="dd-item" data-inst="${esc(JSON.stringify({ path: v.path, ver: v.ver, mc: v.mc || "", loader: v.loader || "" }))}">
    <span class="iname2">下载到 ${esc(v.mc || v.ver)}${v.loader ? " · " + esc({ fabric: "Fabric", forge: "Forge", neoforge: "NeoForge", quilt: "Quilt" }[v.loader] || v.loader) : ""}</span>
    <span class="ipath">${esc(v.target)}</span>
  </div>`).join("");
  m.innerHTML = rows;
  const r = btn.getBoundingClientRect();
  const w = Math.max(r.width, 340);
  m.style.left = Math.min(r.left, Math.max(12, window.innerWidth - w - 12)) + "px";
  m.style.minWidth = w + "px";
  const below = window.innerHeight - r.bottom - 26;
  const above = r.top - 20;
  let top, h;
  if (below >= 140 || below >= above) {
    h = Math.max(120, Math.min(232, below));
    top = r.bottom + 8;
  } else {
    h = Math.max(120, Math.min(232, above));
    top = r.top - 8 - h;
  }
  m.style.top = top + "px";
  m.style.maxHeight = h + "px";
  m.classList.remove("hidden");
}

function createDD(id, placeholder, onChange) {
  const root = $("#" + id);
  root.innerHTML = '<button type="button" class="dd-btn"><span class="dd-cur"></span>' + SVG_CHEV + '</button><div class="dd-menu glass hidden"></div>';
  const menu = root.querySelector(".dd-menu");
  const label = root.querySelector(".dd-cur");
  let items = [], value = "";
  function sync() {
    const o = items.find(x => x.v === value);
    label.textContent = o ? o.label : "";
    menu.querySelectorAll(".dd-item").forEach(n => n.classList.toggle("sel", n.dataset.v === value));
  }
  function set(list, keep) {
    items = list;
    if (!keep || !items.some(o => o.v === value)) value = items.length ? items[0].v : "";
    menu.innerHTML = items.map(o => `<div class="dd-item${o.v === value ? " sel" : ""}" data-v="${esc(o.v)}">${esc(o.label)}</div>`).join("");
    sync();
  }
  root.querySelector(".dd-btn").addEventListener("click", e => {
    e.stopPropagation();
    const was = root.classList.contains("open");
    closeDDs();
    if (!was) { root.classList.add("open"); menu.classList.remove("hidden"); }
  });
  menu.addEventListener("click", e => {
    const it = e.target.closest(".dd-item");
    if (!it) return;
    value = it.dataset.v;
    sync();
    closeDDs();
    if (onChange) onChange();
  });
  return { set, get val() { return value; } };
}

function applyTheme(t) {
  if (!THEMES.some(x => x.id === t)) t = "amber";
  curTheme = t;
  document.documentElement.dataset.theme = t;
}

function applyMode(m) {
  if (m !== "light") m = "dark";
  document.documentElement.dataset.mode = m;
  $("#modeBtn").innerHTML = m === "light" ? ICON_SUN : ICON_MOON;
}

function buildSwatches(sel) {
  $("#themeRow").innerHTML = THEMES.map(x =>
    `<button class="sw${x.id === sel ? " sel" : ""}" data-t="${x.id}" style="background:${x.c}" title="${x.id}"></button>`
  ).join("");
}

function applyBgMask(pct) {
  document.documentElement.style.setProperty("--mask", String(pct));
}

function applyBgBlur(px) {
  document.documentElement.style.setProperty("--bg-blur", px + "px");
}

function setBg() {
  $("#bg").src = "/api/bg?t=" + Date.now();
}

function openPicker(title, html) {
  $("#pickTitle").textContent = title;
  $("#pickBody").innerHTML = html;
  $("#pickm").classList.remove("hidden");
}

function openLaunchers() {
  openPicker("下载启动器", LAUNCHERS.map(l =>
    `<div class="lrow">
      <div class="lmain">
        <div class="lname">${esc(l.name)}${l.rec ? '<span class="tag warn">最推荐</span>' : ""}</div>
        <div class="ldesc2">${esc(l.desc)}</div>
      </div>
      <button class="btn sm" data-open="${esc(l.url)}">下载</button>
    </div>`).join(""));
}

async function openLinks() {
  openPicker("友情链接", '<div class="empty" style="padding:40px 0">正在加载友链…</div>');
  try {
    const d = await jget("/api/links");
    linksCache = d.links || [];
    $("#pickBody").innerHTML = linksCache.length ? linksCache.map(l =>
      `<div class="lrow">
        <div class="lmain"><div class="lname">${esc(l.name)}：</div><div class="lurl2">${esc(l.url)}</div></div>
        <button class="btn ghost sm" data-open="${esc(l.url)}">打开网站</button>
      </div>`).join("") : '<div class="empty" style="padding:40px 0">暂无友链</div>';
  } catch (e) {
    $("#pickm").classList.add("hidden");
    toast(e.message, 1);
  }
}

function openPluginPicker() {
  openPicker("插件专栏 · 选择插件源", `
    <div class="pickhead">插件仅能在服务端运行（Paper / Spigot / Folia 等），无法装入客户端</div>
    <div class="lrow"><div class="lmain"><div class="lname">Modrinth 插件源</div><div class="ldesc2">资源量大，覆盖 Paper / Fabric / NeoForge 等服务端插件</div></div><button class="btn sm" data-sub-pick="modrinth">使用</button></div>
    <div class="lrow"><div class="lmain"><div class="lname">Hangar 插件源</div><div class="ldesc2">PaperMC 官方插件平台，专注服务端插件</div></div><button class="btn sm" data-sub-pick="hangar">使用</button></div>`);
}

function pickSub(sub) {
  pluginSub = sub;
  cur = "pluginhub";
  curSrc = srcById("pluginhub");
  $("#pickm").classList.add("hidden");
  renderPills();
  buildFilters();
  doSearch(false);
}

function toggleBgLocalRow(show) {
  $("#bgLocalRow").classList.toggle("hidden", !show);
}

async function openSettings() {
  try {
    const c = await jget("/api/config");
    $("#cfgDir").value = c.download_dir || "";
    $("#cfgConc").value = c.conc ?? 3;
    $("#concVal").textContent = c.conc ?? 3;
    $("#cfgMask").value = c.bgMask ?? 40;
    $("#maskVal").textContent = (c.bgMask ?? 40) + "%";
    $("#cfgBlur").value = c.bgBlur ?? 40;
    $("#blurVal").textContent = (c.bgBlur ?? 40) + "px";
    const bgSrc = c.bgSrc || "api";
    (bgSrc === "local" ? $("#bgLocal") : $("#bgApi")).checked = true;
    toggleBgLocalRow(bgSrc === "local");
    $("#cfgBgLocal").value = c.bgLocal || "";
    buildSwatches(c.theme || curTheme);
    if (window.pywebview && window.pywebview.api && window.pywebview.api.choose_dir) {
      $("#pickDir").classList.remove("hidden");
      $("#pickBg").classList.remove("hidden");
      $("#pickMcDir").classList.remove("hidden");
    }
    loadInstances();
    $("#setm").classList.remove("hidden");
  } catch (e) { toast(e.message, 1); }
}

async function saveSettings() {
  try {
    await jpost("/api/config", {
      download_dir: $("#cfgDir").value,
      conc: parseInt($("#cfgConc").value, 10) || 3,
      theme: curTheme,
      bgMask: parseInt($("#cfgMask").value, 10) || 0,
      bgBlur: parseInt($("#cfgBlur").value, 10) || 0,
      bgSrc: $("#bgLocal").checked ? "local" : "api",
      bgLocal: $("#cfgBgLocal").value
    });
    toast("设置已保存");
    $("#setm").classList.add("hidden");
    applyBgMask(parseInt($("#cfgMask").value, 10) / 100);
    applyBgBlur(parseInt($("#cfgBlur").value, 10));
    setBg();
    const d = await jget("/api/sources");
    SRC = d.sources;
    curSrc = srcById(cur);
    renderPills();
  } catch (e) { toast(e.message, 1); }
}

function wire() {
  $("#goBtn").onclick = () => doSearch(false);
  $("#q").addEventListener("keydown", e => { if (e.key === "Enter") doSearch(false); });
  $("#more").onclick = () => doSearch(true);
  $("#srcs").addEventListener("click", e => {
    const p = e.target.closest(".pill");
    if (!p) return;
    if (p.dataset.src === "pluginhub") {
      openPluginPicker();
      return;
    }
    if (p.dataset.src === cur) return;
    cur = p.dataset.src;
    curSrc = srcById(cur);
    pluginSub = "";
    renderPills();
    buildFilters();
    if (batch && !batchOk()) setBatch(false);
    doSearch(false);
  });
  $("#grid").addEventListener("click", e => {
    const c = e.target.closest(".card");
    if (!c) return;
    if (batch) {
      c.classList.toggle("sel");
      updateBatchCount();
      return;
    }
    detailType = c.dataset.type || "";
    openDetail(c.dataset.id);
  });
  $("#mBody").addEventListener("click", e => {
    const bk = e.target.closest("[data-back]");
    if (bk) {
      const prev = detailStack.pop();
      if (prev) {
        detailData = null;
        detailType = prev.type || "mod";
        openDetail(prev.id);
      }
      return;
    }
    const dep = e.target.closest("[data-dep]");
    if (dep) {
      openDetail(dep.dataset.dep);
      return;
    }
    const vf = e.target.closest("#vfBtn");
    if (vf) {
      verFilter = !verFilter;
      vf.classList.toggle("on", verFilter);
      renderVlist();
      return;
    }
    const db = e.target.closest("#ddInstBtn");
    if (db) {
      e.stopPropagation();
      openInstDD();
      return;
    }
    const b = e.target.closest("[data-dl]");
    if (!b || !detailData) return;
    const v = detailData.versions[+b.dataset.dl];
    if (v) startDownload(v, b);
  });
  $("#ddInstMenu").addEventListener("click", e => {
    const it = e.target.closest("[data-inst]");
    if (!it) return;
    e.stopPropagation();
    closeInstDD();
    try { startInstall(JSON.parse(it.dataset.inst), $("#ddInstBtn")); } catch (err) {}
  });
  document.addEventListener("wheel", e => {
    const m = e.target.closest(".dd-menu");
    if (!m || m.scrollHeight <= m.clientHeight) return;
    e.preventDefault();
    e.stopPropagation();
    m.scrollTop += e.deltaY;
  }, { passive: false });
  $("#mBody").addEventListener("scroll", closeDDs, true);
  $("#mClose").onclick = closeDetail;
  $("#modal").addEventListener("click", e => { if (e.target.id === "modal") closeDetail(); });
  $("#setBtn").onclick = openSettings;
  $("#cfgSave").onclick = saveSettings;
  $("#setmClose").onclick = () => $("#setm").classList.add("hidden");
  $("#setm").addEventListener("click", e => { if (e.target.id === "setm") $("#setm").classList.add("hidden"); });
  $("#pickClose").onclick = () => $("#pickm").classList.add("hidden");
  $("#pickm").addEventListener("click", e => { if (e.target.id === "pickm") $("#pickm").classList.add("hidden"); });
  $("#pickBody").addEventListener("click", e => {
    const o = e.target.closest("[data-open]");
    if (o) {
      const url = o.dataset.open;
      if (window.pywebview && window.pywebview.api && window.pywebview.api.open_url) {
        window.pywebview.api.open_url(url).catch(() => window.open(url, "_blank", "noopener,noreferrer"));
      } else {
        window.open(url, "_blank", "noopener,noreferrer");
      }
      return;
    }
    const sb = e.target.closest("[data-sub-pick]");
    if (sb) pickSub(sb.dataset.subPick);
  });
  $("#launchBtn").onclick = openLaunchers;
  $("#linksBtn").onclick = () => openLinks();
  $("#modeBtn").onclick = () => {
    const nm = document.documentElement.dataset.mode === "light" ? "dark" : "light";
    applyMode(nm);
    jpost("/api/config", { mode: nm }).catch(() => {});
  };
  $("#loadCancel").onclick = () => {
    if (searchAb) searchAb.abort();
    reqId++;
    clearTimeout(loadTimer);
    $("#loadCancel").classList.add("hidden");
    $("#loading").classList.add("hidden");
    $("#more").classList.add("hidden");
    if (!$("#grid").children.length) $("#empty").classList.remove("hidden");
  };
  $("#themeRow").addEventListener("click", e => {
    const s = e.target.closest(".sw");
    if (!s) return;
    applyTheme(s.dataset.t);
    jpost("/api/config", { theme: s.dataset.t }).then(() => toast("配色已切换")).catch(() => {});
  });
  $("#pickDir").onclick = async () => {
    try {
      const d = await window.pywebview.api.choose_dir();
      if (d) $("#cfgDir").value = Array.isArray(d) ? d[0] : d;
    } catch (e) { toast("选择目录失败", 1); }
  };
  $("#pickBg").onclick = async () => {
    try {
      const d = await window.pywebview.api.choose_file();
      if (d) {
        $("#cfgBgLocal").value = Array.isArray(d) ? d[0] : d;
        $("#bgLocal").checked = true;
        toggleBgLocalRow(true);
      }
    } catch (e) { toast("选择背景失败", 1); }
  };
  $("#pickMcDir").onclick = async () => {
    try {
      const d = await window.pywebview.api.choose_dir();
      if (d) $("#cfgMcDir").value = Array.isArray(d) ? d[0] : d;
    } catch (e) { toast("选择目录失败", 1); }
  };
  $("#addMcDir").onclick = addMcDir;
  $("#rescanBtn").onclick = async () => {
    try {
      await jpost("/api/instances/refresh", {});
      await loadInstances();
      toast("扫描完成，发现 " + INSTS.length + " 个版本");
    } catch (e) { toast(e.message, 1); }
  };
  $("#instList").addEventListener("click", e => {
    const b = e.target.closest("[data-rminst]");
    if (!b) return;
    jpost("/api/instances/remove", { path: b.dataset.rminst }).then(loadInstances).catch(err => toast(err.message, 1));
  });
  $("#cfgMask").addEventListener("input", e => {
    $("#maskVal").textContent = e.target.value + "%";
    applyBgMask(e.target.value / 100);
  });
  $("#cfgConc").addEventListener("input", e => {
    $("#concVal").textContent = e.target.value;
  });
  $("#cfgBlur").addEventListener("input", e => {
    $("#blurVal").textContent = e.target.value + "px";
    applyBgBlur(e.target.value);
  });
  $("#bgApi").addEventListener("change", () => toggleBgLocalRow(false));
  $("#bgLocal").addEventListener("change", () => toggleBgLocalRow(true));
  $("#dlBtn").onclick = () => toggleDrawer(!drawerOpen);
  $("#dlClose").onclick = () => toggleDrawer(false);
  $("#dmask").onclick = () => toggleDrawer(false);
  $("#dlClear").onclick = () => jpost("/api/downloads/clear").then(pollDL).catch(() => {});
  $("#dlList").addEventListener("click", e => {
    const o = e.target.closest("[data-open]");
    if (o) {
      const p = o.dataset.open;
      if (window.pywebview && window.pywebview.api && window.pywebview.api.open_path) {
        window.pywebview.api.open_path(p).catch(() => {});
      } else {
        toast("桌面壳不可用，目录：" + p);
      }
      return;
    }
    const b = e.target.closest("[data-cancel]");
    if (b) jpost("/api/downloads/cancel", { id: b.dataset.cancel }).catch(() => {});
  });
  document.addEventListener("keydown", e => {
    if (e.key === "Escape") {
      closeDDs();
      closeDetail();
      $("#setm").classList.add("hidden");
      $("#pickm").classList.add("hidden");
      $("#updm").classList.add("hidden");
      $("#packm").classList.add("hidden");
      toggleDrawer(false);
      if (!$("#loading").classList.contains("hidden")) {
        if (searchAb) searchAb.abort();
        reqId++;
        clearTimeout(loadTimer);
        $("#loadCancel").classList.add("hidden");
        $("#loading").classList.add("hidden");
        if (!$("#grid").children.length) $("#empty").classList.remove("hidden");
      }
    }
  });
}

async function loadInstances() {
  try {
    const d = await jget("/api/instances");
    INSTS = d.instances || [];
  } catch (e) { INSTS = []; }
  renderInstList();
  if (ddBatch) buildBatchDD();
}

function batchOk() {
  return ["mod", "resourcepack", "shader"].some(t => (curSrc.types || []).some(x => x[0] === t));
}

function updateBatchCount() {
  const n = document.querySelectorAll(".card.sel").length;
  const el = $("#batchCount");
  if (el) el.textContent = "已选 " + n;
  const go = $("#batchGo");
  if (go) go.disabled = !n;
}

function clearBatchSel() {
  document.querySelectorAll(".card.sel").forEach(c => c.classList.remove("sel"));
  updateBatchCount();
}

function buildBatchDD() {
  if (!ddBatch) return;
  const LN = { fabric: "Fabric", forge: "Forge", neoforge: "NeoForge", quilt: "Quilt" };
  const items = [{ v: "", label: "下载到默认目录" }].concat(INSTS.map(v => ({
    v: JSON.stringify({ path: v.path, ver: v.ver, mc: v.mc || "", loader: v.loader || "" }),
    label: "装入 " + (v.mc || v.ver) + (v.loader ? " · " + (LN[v.loader] || v.loader) : "")
  })));
  ddBatch.set(items, false);
}

function setBatch(on) {
  batch = on;
  document.body.classList.toggle("batch", on);
  $("#batchBtn").classList.toggle("on", on);
  $("#batchBar").classList.toggle("hidden", !on);
  if (on) buildBatchDD();
  else clearBatchSel();
  toast(on ? "批量模式已开启：点选卡片，选好位置后点「开始下载」" : "已退出批量模式");
}

async function batchGo() {
  const cards = [...document.querySelectorAll(".card.sel")];
  if (!cards.length) return;
  const btn = $("#batchGo");
  btn.disabled = true;
  btn.textContent = "处理中…";
  const raw = ddBatch ? ddBatch.val : "";
  let tgt = null;
  try { tgt = raw ? JSON.parse(raw) : null; } catch (e) { tgt = null; }
  let ok = 0, fail = 0, skip = 0, lastErr = "";
  for (const c of cards) {
    const type = c.dataset.type || "mod";
    if (!["mod", "resourcepack", "shader"].includes(type)) { skip++; continue; }
    try {
      if (tgt) {
        await jpost("/api/install", { source: cur, sub: pluginSub || "", id: c.dataset.id, path: tgt.path, ver: tgt.ver, mc: tgt.mc, loader: tgt.loader, type });
      } else {
        await jpost("/api/install", { source: cur, sub: pluginSub || "", id: c.dataset.id, mc: "", loader: "", type });
      }
      ok++;
    } catch (e) { fail++; lastErr = e.message; }
  }
  cards.forEach(c => c.classList.remove("sel"));
  updateBatchCount();
  if (fail) toast("已加入 " + ok + " 个，失败 " + fail + " 个" + (lastErr ? "：" + lastErr : ""), 1);
  else if (ok) toast("已加入 " + ok + " 个下载任务");
  if (skip) toast(skip + " 个资源类型不支持按版本安装，已跳过", 1);
  btn.textContent = "开始下载";
  pollDL();
}

function exportBatch() {
  const cards = [...document.querySelectorAll(".card.sel")];
  if (!cards.length) { toast("请先勾选要导出的资源", 1); return; }
  const lines = cards.map(c => {
    const t = c.querySelector(".ctitle");
    const name = t ? t.textContent.trim() : c.dataset.id;
    let url = "[" + curSrc.name + " " + c.dataset.id + "]";
    if (cur === "modrinth") url = "https://modrinth.com/mod/" + c.dataset.id;
    else if (cur === "curseforge") url = "https://www.curseforge.com/projects/" + c.dataset.id;
    return "- " + name + "  " + url;
  });
  const txt = "MCRESHUB 下载清单（" + curSrc.name + "）\n" + lines.join("\n");
  navigator.clipboard.writeText(txt).then(() => toast("已复制 " + cards.length + " 项清单到剪贴板")).catch(() => toast("复制失败，请手动记录", 1));
}

function buildUpdDD() {
  if (!ddUpdInst) return;
  const items = INSTS.map(v => ({
    v: JSON.stringify({ dir: v.target, mc: v.mc || "", loader: v.loader || "" }),
    label: (v.mc || v.ver) + (v.loader ? " · " + (LDR_CN[v.loader] || v.loader) : "") + "（" + v.inst + "）"
  }));
  ddUpdInst.set(items, false);
}

async function updCheck() {
  if (!INSTS.length) { toast("未发现本地版本", 1); return; }
  const raw = ddUpdInst ? ddUpdInst.val : "";
  if (!raw) { toast("请选择版本", 1); return; }
  let t;
  try { t = JSON.parse(raw); } catch (e) { toast("参数错误", 1); return; }
  $("#updGo").disabled = true;
  $("#updGo").textContent = "检查中…";
  $("#updList").innerHTML = '<div class="empty">正在按文件哈希比对最新版本，可能需要一点时间…</div>';
  $("#updRun").classList.add("hidden");
  $("#updAll").classList.add("hidden");
  try {
    const d = await jpost("/api/mods/check", { dir: t.dir, mc: t.mc, loader: t.loader });
    updRows = d.items || [];
    if (!updRows.length) {
      $("#updList").innerHTML = '<div class="empty">全部都是最新版本 ✓</div>';
    } else {
      $("#updList").innerHTML = updRows.map((r, i) => `<div class="vrow">
        <input type="checkbox" class="updk" data-i="${i}" checked>
        <div class="vmain">
          <div class="vname">${esc(r.name)}</div>
          <div class="vmeta">${esc(r.old)} → ${esc(r.new)} · ${esc(r.source)}${r.date ? " · " + esc(r.date) : ""}</div>
        </div>
      </div>`).join("");
      $("#updAll").classList.remove("hidden");
      $("#updRun").classList.remove("hidden");
      toast("发现 " + updRows.length + " 个可更新模组");
    }
  } catch (e) {
    $("#updList").innerHTML = "";
    toast(e.message, 1);
  }
  $("#updGo").disabled = false;
  $("#updGo").textContent = "开始检查";
}

async function updRun() {
  const boxes = [...document.querySelectorAll(".updk")].filter(b => b.checked);
  if (!boxes.length) { toast("请勾选要更新的模组", 1); return; }
  const btn = $("#updRun");
  btn.disabled = true;
  btn.textContent = "处理中…";
  let ok = 0, fail = 0, lastErr = "";
  for (const b of boxes) {
    const r = updRows[+b.dataset.i];
    if (!r) continue;
    try {
      await jpost("/api/install", { source: r.source, id: r.pid, vid: r.vid, dir: r.dir, type: "mod" });
      ok++;
    } catch (e) { fail++; lastErr = e.message; }
  }
  toast("更新任务已加入 " + ok + " 个" + (fail ? "，失败 " + fail + " 个" + (lastErr ? "：" + lastErr : "") : ""), fail ? 1 : 0);
  pollDL();
  btn.disabled = false;
  btn.textContent = "更新所选";
  if (ok) $("#updm").classList.add("hidden");
}

function buildPackDD() {
  if (!ddPackInst) return;
  const items = [{ v: "", label: "下载到默认目录" }].concat(INSTS.map(v => ({
    v: v.target,
    label: "装入 " + (v.mc || v.ver) + (v.loader ? " · " + (LDR_CN[v.loader] || v.loader) : "")
  })));
  ddPackInst.set(items, false);
}

async function packParse() {
  const p = $("#packFile").value.trim();
  if (!p) { toast("请先选择清单文件", 1); return; }
  try {
    const d = await jpost("/api/pack/parse", { file: p });
    const n = d.count || (d.rows || []).length;
    $("#packInfo").textContent = "解析成功：共 " + n + " 个文件 · MC " + (d.mc || "未知") + (d.loader ? " · " + d.loader : "");
    $("#packGo").disabled = !n;
    toast("解析成功：" + n + " 个文件");
  } catch (e) {
    $("#packInfo").textContent = "";
    $("#packGo").disabled = true;
    toast(e.message, 1);
  }
}

async function packRun() {
  const p = $("#packFile").value.trim();
  if (!p) { toast("请先选择清单文件", 1); return; }
  const btn = $("#packGo");
  btn.disabled = true;
  btn.textContent = "导入中…";
  try {
    const d = await jpost("/api/pack/run", { file: p, dir: ddPackInst ? ddPackInst.val : "" });
    toast("已加入 " + d.added + " 个下载任务" + (d.skipped ? "，跳过 " + d.skipped + " 个" : ""));
    pollDL();
    $("#packm").classList.add("hidden");
  } catch (e) { toast(e.message, 1); }
  btn.disabled = false;
  btn.textContent = "开始导入";
}

function renderInstList() {
  const el = $("#instList");
  if (!el) return;
  if (!INSTS.length) {
    el.innerHTML = '<div class="empty">未发现本地 Minecraft，可手动添加目录</div>';
    return;
  }
  el.innerHTML = INSTS.map(v => `<div class="vrow">
    <div class="vmain">
      <div class="vname">${esc(v.inst)} · ${esc(v.ver)}${v.loader ? " · " + esc({ fabric: "Fabric", forge: "Forge", neoforge: "NeoForge", quilt: "Quilt" }[v.loader] || v.loader) : ""}</div>
      <div class="vmeta">${esc(v.target)}</div>
    </div>
    ${v.user ? '<button class="btn ghost sm" data-rminst="' + esc(v.path) + '">移除</button>' : ""}
  </div>`).join("");
}

async function addMcDir() {
  const p = $("#cfgMcDir").value.trim();
  if (!p) return;
  try {
    const d = await jpost("/api/instances/add", { path: p });
    $("#cfgMcDir").value = "";
    await loadInstances();
    toast(d.ok ? "已添加" : "已添加");
  } catch (e) { toast(e.message, 1); }
}

function startInstall(v, btn) {
  if (!v || !detailData) return;
  const lbl = btn.querySelector(".dd-cur");
  btn.disabled = true;
  lbl.textContent = "处理中…";
  jpost("/api/install", {
    source: cur,
    sub: pluginSub || "",
    id: detailData.id,
    path: v.path,
    ver: v.ver,
    mc: v.mc || "",
    loader: v.loader || "",
    type: detailType
  }).then(() => {
    toast("已加入下载队列");
    pollDL();
    lbl.textContent = "已加入下载队列";
    setTimeout(() => { btn.disabled = false; lbl.textContent = "选择本地版本（" + INSTS.length + "）"; }, 2500);
  }).catch(e => {
    toast(e.message, 1);
    btn.disabled = false;
    lbl.textContent = "选择本地版本";
  });
}

async function startDownload(v, btn) {
  if (!detailData) return;
  if (btn) { btn.disabled = true; btn.textContent = "处理中…"; }
  try {
    await jpost("/api/download", { source: cur, sub: pluginSub || "", id: detailData.id, vid: v.vid, filename: v.filename || "", title: detailData.title || "", ver_name: v.name || "" });
    toast("已加入下载队列");
    pollDL();
  } catch (e) {
    toast(e.message, 1);
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.textContent = v.pack ? "下载整包" : "下载";
    }
  }
}

(async function main() {
  document.querySelector("#loading .loader").innerHTML = LOADER_HTML;
  document.addEventListener("click", closeDDs);
  try {
    const d = await jget("/api/sources");
    SRC = d.sources;
  } catch (e) {
    toast("无法连接后端: " + e.message, 1);
    return;
  }
  cur = (SRC.find(s => s.id === "modrinth") || SRC[0]).id;
  curSrc = srcById(cur);
  loadInstances();
  try {
    const c = await jget("/api/config");
    applyTheme(c.theme || "amber");
    applyMode(c.mode || "dark");
    applyBgMask((c.bgMask ?? 40) / 100);
    applyBgBlur(c.bgBlur ?? 40);
    $("#cfgMask").value = c.bgMask ?? 40;
    $("#maskVal").textContent = (c.bgMask ?? 40) + "%";
    $("#cfgBlur").value = c.bgBlur ?? 40;
    $("#blurVal").textContent = (c.bgBlur ?? 40) + "px";
    const bgSrc = c.bgSrc || "api";
    (bgSrc === "local" ? $("#bgLocal") : $("#bgApi")).checked = true;
    toggleBgLocalRow(bgSrc === "local");
    $("#cfgBgLocal").value = c.bgLocal || "";
    setBg();
  } catch (e) {
    applyMode("dark");
    applyBgMask(0.4);
    applyBgBlur(40);
    setBg();
  }
  try {
    const d = await jget("/api/versions");
    if (d.versions && d.versions.length) verList = d.versions;
  } catch (e) {
    verList = VERSIONS_FALLBACK;
  }
  ddType = createDD("ddType", "类型", () => doSearch(false));
  ddVer = createDD("ddVer", "全部版本", () => doSearch(false));
  ddLoader = createDD("ddLoader", "全部加载器", () => doSearch(false));
  ddBatch = createDD("ddBatch", "下载位置", () => {});
  ddUpdInst = createDD("ddUpdInst", "选择版本", () => {});
  ddPackInst = createDD("ddPackInst", "下载位置", () => {});
  buildBatchDD();
  $("#batchBtn").onclick = () => setBatch(!batch);
  $("#batchGo").onclick = batchGo;
  $("#batchExp").onclick = exportBatch;
  $("#updBtn").onclick = () => {
    if (!INSTS.length) { toast("未发现本地 Minecraft，请先在设置里添加", 1); return; }
    buildUpdDD();
    $("#updList").innerHTML = "";
    $("#updRun").classList.add("hidden");
    $("#updAll").classList.add("hidden");
    $("#updm").classList.remove("hidden");
  };
  $("#updClose").onclick = () => $("#updm").classList.add("hidden");
  $("#updm").addEventListener("click", e => { if (e.target.id === "updm") $("#updm").classList.add("hidden"); });
  $("#updGo").onclick = updCheck;
  $("#updAll").onclick = () => {
    const bs = [...document.querySelectorAll(".updk")];
    const on = bs.some(b => !b.checked);
    bs.forEach(b => { b.checked = on; });
  };
  $("#updRun").onclick = updRun;
  $("#packBtn").onclick = () => {
    buildPackDD();
    if (window.pywebview && window.pywebview.api && window.pywebview.api.choose_pack) $("#packPick").classList.remove("hidden");
    $("#packm").classList.remove("hidden");
  };
  $("#packClose").onclick = () => $("#packm").classList.add("hidden");
  $("#packm").addEventListener("click", e => { if (e.target.id === "packm") $("#packm").classList.add("hidden"); });
  $("#packPick").onclick = async () => {
    try {
      const d = await window.pywebview.api.choose_pack();
      if (d) {
        $("#packFile").value = Array.isArray(d) ? d[0] : d;
        packParse();
      }
    } catch (e) { toast("选择文件失败", 1); }
  };
  $("#packFile").addEventListener("change", packParse);
  $("#packGo").onclick = packRun;
  $("#batchClear").onclick = clearBatchSel;
  wire();
  renderPills();
  buildFilters();
  doSearch(false);
  setInterval(pollDL, 2500);
  pollDL();
})();
