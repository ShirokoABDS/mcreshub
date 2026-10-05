import json
import hashlib
import os
import re
import socket
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
import uuid
import webbrowser
import zipfile
from concurrent.futures import ThreadPoolExecutor

if sys.stdout is None:
    class _NullStream:
        def write(self, *a, **k):
            return 0

        def flush(self):
            pass

    sys.stdout = _NullStream()
    sys.stderr = sys.stdout

FROZEN = bool(getattr(sys, "frozen", False))
if FROZEN:
    ROOT = os.path.dirname(sys.executable)
    ASSET_ROOT = getattr(sys, "_MEIPASS", ROOT)
else:
    ROOT = os.path.dirname(os.path.abspath(__file__))
    ASSET_ROOT = ROOT

try:
    from flask import Flask, request
except ImportError:
    if FROZEN:
        raise
    print("首次运行，正在安装 flask ...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "flask"])
    from flask import Flask, request

import logging
logging.getLogger("werkzeug").setLevel(logging.ERROR)

CONFIG_PATH = os.path.join(ROOT, "config.json")
DEFAULTS = {"download_dir": "", "conc": 3, "theme": "amber", "mode": "dark", "bgMask": 40, "bgBlur": 40, "bgSrc": "api", "bgLocal": "", "mc_dirs": []}
THEMES = ("amber", "violet", "emerald", "rose", "azure", "lime")
MODES = ("dark", "light")
VERSIONS_FALLBACK = ["1.21.10", "1.21.9", "1.21.8", "1.21.7", "1.21.6", "1.21.5", "1.21.4", "1.21.3", "1.21.1",
                     "1.21", "1.20.6", "1.20.4", "1.20.2", "1.20.1", "1.20", "1.19.4", "1.19.2", "1.18.2",
                     "1.17.1", "1.16.5", "1.15.2", "1.14.4", "1.12.2", "1.8.9", "1.7.10"]


def load_config():
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            cfg = json.load(f)
    except Exception:
        cfg = {}
    for k, v in DEFAULTS.items():
        cfg.setdefault(k, v)
    return cfg


CONFIG = load_config()


def save_config():
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(CONFIG, f, ensure_ascii=False, indent=2)


def get_download_dir():
    d = CONFIG.get("download_dir") or os.path.join(os.path.expanduser("~"), "Downloads", "MC资源下载")
    os.makedirs(d, exist_ok=True)
    return d


UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36 MCModDownloader/1.0"


def http_get(url, headers=None, timeout=25):
    h = {"User-Agent": UA}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def http_json(url, headers=None, timeout=25):
    return json.loads(http_get(url, headers, timeout).decode("utf-8", "ignore"))


def http_json_post(url, body, timeout=30):
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"),
                                 headers={"User-Agent": UA, "Content-Type": "application/json", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "ignore"))


def _sha1_file(p):
    h = hashlib.sha1()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def _cf_fp(p):
    try:
        with open(p, "rb") as f:
            data = f.read()
    except Exception:
        return None
    data = bytes((b + 32) if 65 <= b <= 90 else b for b in data)
    m = 0x5BD1E995
    h = (1 ^ len(data)) & 0xFFFFFFFF
    i = 0
    n = len(data)
    while n - i >= 4:
        k = int.from_bytes(data[i:i + 4], "little")
        k = (k * m) & 0xFFFFFFFF
        k ^= k >> 24
        k = (k * m) & 0xFFFFFFFF
        h = ((h * m) & 0xFFFFFFFF) ^ k
        i += 4
    tail = n - i
    if tail == 3:
        h ^= data[i + 2] << 16
    if tail >= 2:
        h ^= data[i + 1] << 8
    if tail >= 1:
        h ^= data[i]
        h = (h * m) & 0xFFFFFFFF
    h ^= h >> 13
    h = (h * m) & 0xFFFFFFFF
    h ^= h >> 15
    return h


def strip_html(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]*>", " ", s or "")).strip()


def safe_name(name):
    name = re.sub(r'[\\/:*?"<>|]+', "_", str(name or "")).strip()
    return name or "download.bin"


def safe_rel(rel):
    parts = [p for p in str(rel or "").replace("\\", "/").split("/") if p not in ("", ".", "..")]
    return os.path.join(*parts) if parts else "file.bin"


def unique_name(d, name):
    name = safe_name(name)
    p = os.path.join(d, name)
    if not os.path.exists(p):
        return name
    base, ext = os.path.splitext(name)
    i = 2
    while os.path.exists(os.path.join(d, "%s(%d)%s" % (base, i, ext))):
        i += 1
    return "%s(%d)%s" % (base, i, ext)


def fmt_ts(v):
    try:
        return time.strftime("%Y-%m-%d", time.localtime(int(v)))
    except Exception:
        return str(v or "")[:10]


class Source:
    id = ""
    name = ""
    home = ""
    types = []
    loaders = []
    version_filter = True
    loader_filter = True
    pack_download = False
    server_only = False
    show = True

    def search(self, q, ptype, ver, loader, offset, limit):
        raise NotImplementedError

    def detail(self, pid):
        raise NotImplementedError

    def resolve(self, pid, vid):
        raise NotImplementedError

    def pick_file(self, pid, ver, loader):
        raise RuntimeError("该来源暂不支持按游戏版本自动安装，请在版本列表手动下载")

    def pack_files(self, pid, vid):
        return None


class Modrinth(Source):
    id = "modrinth"
    name = "Modrinth"
    home = "https://modrinth.com"
    types = [("mod", "模组"), ("modpack", "整合包"), ("resourcepack", "资源包"),
             ("shader", "光影"), ("datapack", "数据包")]
    loaders = [("fabric", "Fabric"), ("forge", "Forge"), ("neoforge", "NeoForge"), ("quilt", "Quilt")]

    def search(self, q, ptype, ver, loader, offset, limit):
        facets = []
        if ptype:
            facets.append(["project_type:" + ptype])
        if ver:
            facets.append(["versions:" + ver])
        if loader:
            facets.append(["categories:" + loader.lower()])
        params = {"query": q or "", "limit": limit, "offset": offset, "index": "relevance"}
        if facets:
            params["facets"] = json.dumps(facets)
        qs = urllib.parse.urlencode(params)
        if q and re.search(r"[\u4e00-\u9fff]", q):
            try:
                data = http_json("https://mod.mcimirror.top/modrinth/v2/search?" + qs)
            except Exception:
                data = http_json("https://api.modrinth.com/v2/search?" + qs)
        else:
            data = http_json("https://api.modrinth.com/v2/search?" + qs)
        items = []
        for h in data.get("hits", []):
            items.append({
                "id": str(h.get("project_id") or h.get("slug") or ""),
                "title": h.get("title") or h.get("slug") or "",
                "desc": h.get("description", ""),
                "author": h.get("author", ""),
                "downloads": h.get("downloads", 0),
                "icon": h.get("icon_url") or "",
                "type": h.get("project_type", ""),
            })
        return {"items": items, "total": data.get("total_hits", len(items))}

    def detail(self, pid):
        p = http_json("https://api.modrinth.com/v2/project/" + urllib.parse.quote(str(pid)))
        vs = http_json("https://api.modrinth.com/v2/project/%s/version" % urllib.parse.quote(str(pid)))
        versions = []
        deps = []
        try:
            depmap = {}
            for v in vs[:6]:
                for d in v.get("dependencies") or []:
                    dpid = str(d.get("project_id") or "")
                    if not dpid:
                        continue
                    dt = str(d.get("dependency_type") or "required")
                    if dpid not in depmap or (depmap[dpid] != "required" and dt == "required"):
                        depmap[dpid] = dt
            if depmap:
                prs = http_json("https://api.modrinth.com/v2/projects?ids=" + urllib.parse.quote(json.dumps(list(depmap.keys()))))
                for pr in prs or []:
                    pid2 = str(pr.get("id") or "")
                    if not pid2:
                        continue
                    deps.append({"id": str(pr.get("slug") or pid2), "name": pr.get("title") or "", "type": depmap.get(pid2, "required")})
            deps.sort(key=lambda x: (x["type"] != "required", x["name"].lower()))
        except Exception:
            deps = []
        for v in vs[:60]:
            fs = v.get("files") or [{}]
            f = next((x for x in fs if x.get("primary")), fs[0])
            versions.append({
                "vid": v.get("id", ""),
                "name": v.get("name") or v.get("version_number") or "",
                "date": (v.get("date_published") or "")[:10],
                "loaders": v.get("loaders") or [],
                "gvs": (v.get("game_versions") or [])[:6],
                "file_id": "",
                "filename": f.get("filename", ""),
                "size": f.get("size", 0),
            })
        return {
            "id": pid,
            "title": p.get("title", ""),
            "desc": p.get("description", ""),
            "body": strip_html(p.get("body", "")),
            "author": p.get("author", ""),
            "downloads": p.get("downloads", 0),
            "icon": p.get("icon_url") or "",
            "link": "https://modrinth.com/project/%s" % (p.get("slug") or pid),
            "versions": versions,
            "deps": deps,
        }

    def resolve(self, pid, vid):
        v = http_json("https://api.modrinth.com/v2/version/" + urllib.parse.quote(str(vid)))
        fs = v.get("files") or [{}]
        f = next((x for x in fs if x.get("primary")), fs[0])
        return f.get("url", ""), f.get("filename") or ("download-%s.bin" % vid)

    def pick_file(self, pid, ver, loader):
        vs = http_json("https://api.modrinth.com/v2/project/%s/version" % urllib.parse.quote(str(pid)))
        for v in vs:
            if ver and ver not in (v.get("game_versions") or []):
                continue
            lds = [str(x).lower() for x in (v.get("loaders") or [])]
            if loader and lds and loader.lower() not in lds:
                continue
            fs = v.get("files") or [{}]
            f = next((x for x in fs if x.get("primary")), fs[0])
            return f.get("url", ""), f.get("filename") or ""
        raise RuntimeError("没有匹配 %s 的可用文件" % ver)


CF_LOADER_NAME = {"forge": "Forge", "fabric": "Fabric", "quilt": "Quilt", "neoforge": "NeoForge"}


class CurseForge(Source):
    id = "curseforge"
    name = "CurseForge"
    home = "https://www.curseforge.com"
    types = [("mod", "模组"), ("modpack", "整合包"), ("resourcepack", "资源包")]
    loaders = [("forge", "Forge"), ("fabric", "Fabric"), ("quilt", "Quilt"), ("neoforge", "NeoForge")]
    API = "https://mod.mcimirror.top/curseforge"

    def search(self, q, ptype, ver, loader, offset, limit):
        cls = {"mod": 6, "modpack": 4471, "resourcepack": 12}.get(ptype, 6)
        params = {"gameId": 432, "classId": cls, "sortField": 5, "sortOrder": "desc",
                  "offset": int(offset), "pageSize": int(limit)}
        if q:
            params["searchFilter"] = q
        if ver:
            params["gameVersion"] = ver
        if loader:
            lt = {"forge": 1, "fabric": 4, "quilt": 5, "neoforge": 6}.get(loader)
            if lt:
                params["modLoaderType"] = lt
        data = http_json(self.API + "/v1/mods/search?" + urllib.parse.urlencode(params))
        items = []
        for m in data.get("data") or []:
            logo = m.get("logo") or {}
            authors = m.get("authors") or []
            a0 = authors[0] if authors and isinstance(authors[0], dict) else {}
            items.append({
                "id": str(m.get("id", "")),
                "title": m.get("name", ""),
                "desc": strip_html(m.get("summary", "")),
                "author": a0.get("name", "") if isinstance(a0, dict) else "",
                "downloads": m.get("downloadCount", 0),
                "icon": logo.get("thumbnailUrl") or logo.get("url") or "",
                "type": ptype,
            })
        total = (data.get("pagination") or {}).get("totalCount", len(items))
        return {"items": items, "total": total}

    def detail(self, pid):
        pid = str(pid)
        mod = http_json(self.API + "/v1/mods/" + urllib.parse.quote(pid)).get("data") or {}
        files = http_json(self.API + "/v1/mods/%s/files" % urllib.parse.quote(pid)).get("data") or []
        files.sort(key=lambda f: f.get("fileDate") or "", reverse=True)
        versions = []
        for f in files[:60]:
            loaders = set()
            for g in f.get("gameVersions") or []:
                nm = CF_LOADER_NAME.get(str(g).lower())
                if nm:
                    loaders.add(nm)
            versions.append({
                "vid": str(f.get("id", "")),
                "name": f.get("displayName") or f.get("fileName") or "",
                "date": (f.get("fileDate") or "")[:10],
                "loaders": sorted(loaders),
                "gvs": (f.get("gameVersions") or [])[:6],
                "file_id": f.get("id"),
                "filename": f.get("fileName", ""),
                "size": f.get("fileLength", 0),
            })
        links = mod.get("links") or {}
        logo = mod.get("logo") or {}
        authors = mod.get("authors") or []
        a0 = authors[0] if authors and isinstance(authors[0], dict) else {}
        deps = []
        try:
            ids = []
            tmap = {}
            for r in (files[0].get("relations") or []) if files else []:
                mid = str(r.get("modId") or "")
                if not mid or mid == pid:
                    continue
                rt = r.get("relationType")
                dt = {3: "required", 2: "optional", 1: "embedded"}.get(rt, "required")
                if mid not in tmap or (tmap[mid] != "required" and dt == "required"):
                    tmap[mid] = dt
                    ids.append(mid)
            if ids:
                names = http_json_post(self.API + "/v1/mods", {"modIds": [int(x) for x in ids[:40]]}).get("data") or []
                for pr in names:
                    mid = str(pr.get("id") or "")
                    if not mid:
                        continue
                    deps.append({"id": mid, "name": pr.get("name") or "", "type": tmap.get(mid, "required")})
            deps.sort(key=lambda x: (x["type"] != "required", x["name"].lower()))
        except Exception:
            deps = []
        return {
            "id": pid,
            "title": mod.get("name", ""),
            "desc": strip_html(mod.get("summary", "")),
            "body": "",
            "author": a0.get("name", ""),
            "downloads": mod.get("downloadCount", 0),
            "icon": logo.get("thumbnailUrl") or logo.get("url") or "",
            "link": links.get("websiteUrl", ""),
            "versions": versions,
            "deps": deps,
        }

    def resolve(self, pid, vid):
        pid = urllib.parse.quote(str(pid))
        try:
            files = http_json(self.API + "/v1/mods/%s/files" % pid).get("data") or []
            for f in files:
                if str(f.get("id")) == str(vid):
                    u = self._dl_url(f)
                    if u:
                        return u, str(f.get("fileName") or "")
        except Exception:
            pass
        return "https://www.curseforge.com/api/v1/mods/%s/files/%s/download" % (pid, urllib.parse.quote(str(vid))), ""

    @staticmethod
    def _dl_url(f):
        u = str(f.get("downloadUrl") or "")
        if u and "mediafilez.forgecdn.net" not in u:
            u = u.replace("https://edge.forgecdn.net", "https://mod.mcimirror.top")
        return u

    def pick_file(self, pid, ver, loader):
        files = http_json(self.API + "/v1/mods/%s/files" % urllib.parse.quote(str(pid))).get("data") or []
        want = str(ver).lower()
        ldr = str(loader or "").lower()

        def ok(f):
            gv = [str(g).lower() for g in f.get("gameVersions") or []]
            if want and want not in gv:
                return False
            if ldr:
                names = {str(CF_LOADER_NAME.get(g, g)).lower() for g in gv}
                if names and ldr not in names:
                    return False
            return True

        files = sorted((f for f in files if ok(f)), key=lambda f: f.get("fileDate") or "", reverse=True)
        for f in files:
            u = self._dl_url(f)
            if u:
                return u, str(f.get("fileName") or "")
        raise RuntimeError("没有匹配 %s 的可用文件" % ver)


class FTB(Source):
    id = "ftb"
    name = "FTB 整合包"
    home = "https://www.feed-the-beast.com"
    types = [("modpack", "整合包")]
    loaders = []
    version_filter = False
    loader_filter = False
    pack_download = True
    API = "https://api.modpacks.ch/public"

    def _ids(self, data):
        if isinstance(data, list):
            return [x for x in data if isinstance(x, (int, str))]
        if isinstance(data, dict):
            v = data.get("packs") or data.get("modpacks") or data.get("result") or data.get("results")
            if isinstance(v, list):
                return [x for x in v if isinstance(x, (int, str))]
        return []

    def _icon(self, o):
        ic = o.get("icon")
        if isinstance(ic, dict) and ic.get("url"):
            return ic["url"]
        best, bs = "", -1
        for i in (o.get("art") or o.get("icons") or []):
            if isinstance(i, dict) and i.get("url"):
                try:
                    sz = int(i.get("size") or 0)
                except Exception:
                    sz = 0
                if sz > bs:
                    best, bs = i["url"], sz
        return best

    def _hydrate(self, ids, q):
        term = (q or "").strip().lower()
        items = []

        def one(pid):
            try:
                d = http_json(self.API + "/modpack/" + str(pid), timeout=25)
            except Exception:
                return None
            names = []
            for a in d.get("authors") or []:
                names.append(a.get("name", "") if isinstance(a, dict) else str(a))
            return {
                "id": str(d.get("id", pid)),
                "title": d.get("name", ""),
                "desc": d.get("synopsis") or "",
                "author": ", ".join([n for n in names if n])[:48],
                "downloads": d.get("installs", 0),
                "icon": self._icon(d),
                "type": "modpack",
            }

        with ThreadPoolExecutor(max_workers=8) as ex:
            for r in ex.map(one, ids):
                if r:
                    items.append(r)
        return [i for i in items if not term or term in ((i["title"] + " " + i["desc"]).lower())]

    def search(self, q, ptype, ver, loader, offset, limit):
        term = (q or "").strip()
        pool = int(limit)
        try:
            if term:
                data = http_json(self.API + "/modpack/all", timeout=30)
                ids = (data.get("packs") or [])[-160:][::-1]
                chunk = ids[int(offset):int(offset) + pool]
            else:
                data = http_json(self.API + "/modpack/popular/plays/%d" % (int(offset) + pool), timeout=30)
                ids = (data.get("packs") or [])
                chunk = ids[int(offset):int(offset) + pool]
            items = self._hydrate(chunk, term)
        except Exception:
            items = []
        total = int(offset) + len(items) + (int(limit) if len(items) >= int(limit) else 0)
        return {"items": items, "total": total}

    def detail(self, pid):
        d = http_json(self.API + "/modpack/" + urllib.parse.quote(str(pid)), timeout=30)
        versions = []
        for v in (d.get("versions") or [])[:40]:
            loaders = []
            gvs = []
            for t in v.get("targets") or []:
                tt = t.get("type", "")
                if tt == "modloader":
                    loaders.append((t.get("name") or "").capitalize())
                elif tt == "game":
                    gvs.append(t.get("name") or t.get("version") or "")
            versions.append({
                "vid": str(v.get("id", "")),
                "name": v.get("name") or str(v.get("id", "")),
                "date": fmt_ts(v.get("updated")),
                "loaders": loaders,
                "gvs": gvs,
                "file_id": "",
                "filename": "",
                "size": 0,
                "pack": True,
            })
        return {
            "id": str(pid),
            "title": d.get("name", ""),
            "desc": d.get("synopsis", ""),
            "body": strip_html(d.get("description", "")),
            "author": ", ".join(a.get("name", "") for a in (d.get("authors") or []) if isinstance(a, dict))[:48],
            "downloads": d.get("installs", 0),
            "icon": self._icon(d),
            "link": "",
            "versions": versions,
        }

    def pack_files(self, pid, vid):
        d = http_json("%s/modpack/%s/%s" % (self.API, urllib.parse.quote(str(pid)), urllib.parse.quote(str(vid))), timeout=60)
        out = []
        for f in d.get("files") or []:
            u = f.get("url")
            n = f.get("name")
            if not u or not n:
                continue
            path = (f.get("path") or "").replace("\\", "/").strip("/")
            rel = (path + "/" + n) if path else n
            out.append((u, rel))
        if not out:
            raise RuntimeError("该版本没有可下载的文件")
        return out


class Hangar(Source):
    id = "hangar"
    name = "Hangar 插件"
    home = "https://hangar.papermc.io"
    types = [("plugin", "插件")]
    loaders = []
    version_filter = False
    loader_filter = False
    show = False

    def search(self, q, ptype, ver, loader, offset, limit):
        params = {"limit": int(limit), "offset": int(offset), "sort": "-stars"}
        if q:
            params["query"] = q
        data = http_json("https://hangar.papermc.io/api/v1/projects?" + urllib.parse.urlencode(params))
        items = []
        for p in data.get("result") or []:
            ns = p.get("namespace") or {}
            stats = p.get("stats") or {}
            icon = p.get("avatar") or p.get("iconUrl") or ""
            if isinstance(icon, dict):
                icon = icon.get("url") or ""
            items.append({
                "id": p.get("name") or p.get("slug") or "",
                "title": p.get("title") or p.get("name") or "",
                "desc": p.get("description", ""),
                "author": ns.get("owner", ""),
                "downloads": stats.get("downloads", p.get("downloads", 0)) or 0,
                "icon": icon,
                "type": "plugin",
            })
        total = int(offset) + len(items) + (int(limit) if len(items) >= int(limit) else 0)
        return {"items": items, "total": total}

    def detail(self, slug):
        p = http_json("https://hangar.papermc.io/api/v1/projects/" + urllib.parse.quote(str(slug)))
        d2 = http_json("https://hangar.papermc.io/api/v1/projects/%s/versions" % urllib.parse.quote(str(slug)))
        versions = []
        for v in d2.get("result") or []:
            plat = v.get("platformsSupported")
            if isinstance(plat, dict):
                loaders = [str(k) for k in plat.keys()]
            elif isinstance(plat, list):
                loaders = [str(x) for x in plat]
            else:
                loaders = []
            versions.append({
                "vid": v.get("name", ""),
                "name": v.get("name", ""),
                "date": (v.get("createdAt") or "")[:10],
                "loaders": loaders,
                "gvs": [],
                "file_id": "",
                "filename": "%s-%s.jar" % (slug, v.get("name", "")),
                "size": 0,
            })
        ns = p.get("namespace") or {}
        stats = p.get("stats") or {}
        return {
            "id": str(slug),
            "title": p.get("title") or slug,
            "desc": p.get("description", ""),
            "body": "",
            "author": ns.get("owner", ""),
            "downloads": stats.get("downloads", p.get("downloads", 0)),
            "icon": p.get("avatar") if isinstance(p.get("avatar"), str) else "",
            "link": "https://hangar.papermc.io/%s/%s" % (ns.get("owner", ""), slug),
            "versions": versions,
        }

    def resolve(self, pid, vid):
        url = "https://hangar.papermc.io/api/v1/projects/%s/versions/%s/download" % (urllib.parse.quote(str(pid)), urllib.parse.quote(str(vid)))
        return url, "%s-%s.jar" % (pid, vid)


class PluginHub(Source):
    id = "pluginhub"
    name = "插件专栏"
    home = "https://hangar.papermc.io"
    types = []
    loaders = []
    version_filter = False
    loader_filter = False
    server_only = True

    def search(self, q, ptype, ver, loader, offset, limit):
        with ThreadPoolExecutor(max_workers=2) as ex:
            fm = ex.submit(BY_ID["modrinth"].search, q, "plugin", "", "", offset, limit)
            fh = ex.submit(BY_ID["hangar"].search, q, "plugin", "", "", offset, limit)
            try:
                m = fm.result()
            except Exception:
                m = {"items": [], "total": 0}
            try:
                h = fh.result()
            except Exception:
                h = {"items": [], "total": 0}
        for it in m["items"]:
            it["id"] = "modrinth:" + str(it["id"])
        for it in h["items"]:
            it["id"] = "hangar:" + str(it["id"])
        merged = []
        a, b = m["items"], h["items"]
        for i in range(max(len(a), len(b))):
            if i < len(a):
                merged.append(a[i])
            if i < len(b):
                merged.append(b[i])
        return {"items": merged, "total": int(m.get("total", 0)) + int(h.get("total", 0))}


SOURCES = [Modrinth(), CurseForge(), FTB(), PluginHub(), Hangar()]
BY_ID = {s.id: s for s in SOURCES}
CF_SRC = BY_ID["curseforge"]


def resolve_ref(src, pid, sub=""):
    if src == "pluginhub":
        if sub in ("modrinth", "hangar"):
            return BY_ID.get(sub), pid
        if ":" in pid:
            s2, real = pid.split(":", 1)
            return BY_ID.get(s2), real
    return BY_ID.get(src), pid


class DownloadManager:
    def __init__(self):
        self.jobs = {}
        self.lock = threading.Lock()
        self.sem = threading.BoundedSemaphore(3)

    def set_conc(self, n):
        try:
            n = max(1, min(6, int(n or 3)))
        except Exception:
            return
        self.sem = threading.BoundedSemaphore(n)

    def _new(self, name, target_dir):
        jid = uuid.uuid4().hex[:12]
        job = {"id": jid, "name": name, "dir": target_dir, "status": "等待中",
               "done": 0, "total": 0, "files_done": 0, "files_total": 0,
               "error": "", "cancel": False, "created": time.time()}
        with self.lock:
            self.jobs[jid] = job
        return job

    def add_single(self, url, filename, target_dir):
        job = self._new(filename, target_dir)
        job["files_total"] = 1
        path = os.path.join(target_dir, unique_name(target_dir, filename))
        threading.Thread(target=self._run_single, args=(job, url, path), daemon=True).start()
        return job

    def add_pack(self, files, name, target_dir):
        job = self._new(name, target_dir)
        job["files_total"] = len(files)
        base = os.path.join(target_dir, unique_name(target_dir, name))
        threading.Thread(target=self._run_pack, args=(job, files, base), daemon=True).start()
        return job

    def _run_single(self, job, url, path):
        job["status"] = "下载中"
        with self.sem:
            ok = self._dl(job, url, path)
        if job["cancel"]:
            job["status"] = "已取消"
        elif ok:
            job["status"] = "已完成"
        else:
            job["status"] = "失败"
            job["error"] = job["error"] or "下载失败"

    def _run_pack(self, job, files, base):
        job["status"] = "下载中"
        workers = [(u, os.path.join(base, safe_rel(rel))) for u, rel in files]
        with ThreadPoolExecutor(max_workers=6) as ex:
            list(ex.map(lambda w: self._dl_sem(job, w[0], w[1]), workers))
        if job["cancel"]:
            job["status"] = "已取消"
        elif job["files_done"] >= job["files_total"]:
            job["status"] = "已完成"
        else:
            job["status"] = "部分失败"

    def _dlc(self, job, url, path):
        with self.sem:
            return self._dl(job, url, path)

    def _run_pack(self, job, files, base):
        job["status"] = "下载中"
        workers = [(u, os.path.join(base, safe_rel(rel))) for u, rel in files]
        with ThreadPoolExecutor(max_workers=6) as ex:
            list(ex.map(lambda w: self._dlc(job, w[0], w[1]), workers))
        if job["cancel"]:
            job["status"] = "已取消"
        elif job["files_done"] >= job["files_total"]:
            job["status"] = "已完成"
        else:
            job["status"] = "部分失败"

    def _dl(self, job, url, path):
        if job["cancel"]:
            return False
        try:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            if os.path.exists(path) and os.path.getsize(path) > 0:
                with self.lock:
                    job["files_done"] += 1
                return True
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            tmp = path + ".part"
            got = 0
            clen = 0
            with urllib.request.urlopen(req, timeout=90) as r, open(tmp, "wb") as fo:
                clen = int(r.headers.get("Content-Length") or 0)
                with self.lock:
                    job["total"] += clen
                while True:
                    if job["cancel"]:
                        break
                    chunk = r.read(262144)
                    if not chunk:
                        break
                    fo.write(chunk)
                    got += len(chunk)
                    with self.lock:
                        job["done"] += len(chunk)
            if job["cancel"]:
                try:
                    os.remove(tmp)
                except OSError:
                    pass
                return False
            if clen and got < clen:
                raise RuntimeError("下载不完整")
            os.replace(tmp, path)
            with self.lock:
                job["files_done"] += 1
            return True
        except Exception as e:
            with self.lock:
                if not job["error"]:
                    job["error"] = str(e)
            return False

    def snapshot(self):
        with self.lock:
            return [{k: v for k, v in j.items() if k != "cancel"}
                    for j in sorted(self.jobs.values(), key=lambda x: -x["created"])]

    def cancel(self, jid):
        with self.lock:
            j = self.jobs.get(jid)
            if j:
                j["cancel"] = True

    def clear(self):
        with self.lock:
            for jid in [k for k, v in self.jobs.items() if v["status"] not in ("等待中", "下载中")]:
                del self.jobs[jid]


MG = DownloadManager()


SKIP_DIRS = {"windows", "program files", "program files (x86)", "appdata", "$recycle.bin",
             "system volume information", "recovery", "perflogs"}
SCAN = {"done": False, "list": [], "lock": threading.Lock()}


def _ver_meta(vdir, name):
    loader = ""
    mc = ""
    try:
        with open(os.path.join(vdir, name + ".json"), "r", encoding="utf-8", errors="ignore") as f:
            j = json.load(f)
    except Exception:
        j = {}
    if isinstance(j, dict):
        txt = json.dumps(j.get("libraries") or [], ensure_ascii=False).lower()
        if "fabric-loader" in txt:
            loader = "fabric"
        elif "neoforge" in txt:
            loader = "neoforge"
        elif "quilt-loader" in txt or "quiltmc" in txt:
            loader = "quilt"
        elif "minecraftforge" in txt or "forge" in txt:
            loader = "forge"
        mc = str(j.get("inheritsFrom") or "").strip()
    if not mc:
        m = re.search(r"\d+\.\d+(?:\.\d+)?", name)
        if m:
            mc = m.group(0)
    return mc, loader


def _target_for(root, vdir, subdir):
    c = os.path.join(vdir, subdir)
    if os.path.isdir(c):
        return c
    c2 = os.path.join(root, subdir)
    if os.path.isdir(c2):
        return c2
    return c


def _scan_root(root, label, user=False):
    root = os.path.normpath(str(root or ""))
    if not os.path.isdir(root):
        return None
    versions = []
    vroot = os.path.join(root, "versions")
    if os.path.isdir(vroot):
        try:
            entries = sorted(os.scandir(vroot), key=lambda e: e.stat().st_mtime, reverse=True)
        except OSError:
            entries = []
        for d in entries[:60]:
            if not d.is_dir():
                continue
            if not (os.path.isfile(os.path.join(d.path, d.name + ".json")) or os.path.isfile(os.path.join(d.path, d.name + ".jar"))):
                continue
            mc, loader = _ver_meta(d.path, d.name)
            versions.append({"name": d.name, "dir": d.path, "loader": loader, "mc": mc})
    if not versions and os.path.isdir(os.path.join(root, "mods")):
        versions = [{"name": "实例根目录", "dir": root, "loader": "", "mc": ""}]
    if not versions:
        return None
    return {"name": label, "path": root, "versions": versions, "user": bool(user)}


def _walk_mc(base, depth, deadline, out):
    stack = [(base, 0)]
    n = 0
    while stack and n < 1200 and time.monotonic() < deadline:
        p, d = stack.pop(0)
        try:
            it = os.scandir(p)
        except OSError:
            continue
        with it:
            for e in it:
                n += 1
                if n > 1200 or time.monotonic() > deadline:
                    return
                try:
                    if not e.is_dir():
                        continue
                    nm = e.name.lower()
                except OSError:
                    continue
                if nm == ".minecraft":
                    out.append(e.path)
                    continue
                if nm in SKIP_DIRS or nm.startswith("$"):
                    continue
                if d < depth:
                    stack.append((e.path, d + 1))


def scan_all():
    with SCAN["lock"]:
        if SCAN["done"]:
            return
        found = {}
        deadline = time.monotonic() + 8
        home = os.path.expanduser("~")
        appdata = os.environ.get("APPDATA") or ""
        if appdata and os.path.isdir(os.path.join(appdata, ".minecraft")):
            found[os.path.join(appdata, ".minecraft")] = "官方启动器"
        for sub in ("Desktop", "Documents", "Downloads"):
            bases = []
            _walk_mc(os.path.join(home, sub), 3, deadline, bases)
            for p in bases:
                found[p] = os.path.basename(os.path.dirname(p)) or "Minecraft"
        for par in (os.path.join(home, "curseforge", "minecraft", "instances"),
                    os.path.join(appdata, "PrismLauncher", "instances"),
                    os.path.join(appdata, "multimc", "instances"),
                    os.path.join(appdata, "ATLauncher", "instances"),
                    os.path.join(appdata, "xmcl", "instances")):
            if os.path.isdir(par):
                try:
                    for e in os.scandir(par):
                        if not e.is_dir():
                            continue
                        inner = os.path.join(e.path, ".minecraft")
                        found[inner if os.path.isdir(inner) else e.path] = e.name
                except OSError:
                    pass
        for ch in "DEFGHIJKLMNOPQRSTUVWXYZ":
            dr = ch + ":\\"
            if os.path.isdir(dr):
                roots2 = []
                _walk_mc(dr, 3, deadline, roots2)
                for p in roots2:
                    found[p] = os.path.basename(os.path.dirname(p)) or ch
        for p in CONFIG.get("mc_dirs") or []:
            p = os.path.normpath(str(p))
            if os.path.isdir(p):
                found[p] = os.path.basename(os.path.normpath(p))
        insts = []
        used = set()
        for p, label in found.items():
            r = _scan_root(p, label, user=os.path.normpath(p) in [os.path.normpath(x) for x in (CONFIG.get("mc_dirs") or [])])
            if r:
                key = os.path.normcase(r["path"])
                if key not in used:
                    used.add(key)
                    insts.append(r)
        insts.sort(key=lambda x: (not x["user"], x["name"].lower()))
        SCAN["list"] = insts
        SCAN["done"] = True


VERSIONS_CACHE = {"data": None, "ts": 0}


def load_versions():
    now = time.time()
    if VERSIONS_CACHE["data"] and now - VERSIONS_CACHE["ts"] < 86400:
        return VERSIONS_CACHE["data"]
    try:
        raw = http_json("https://api.modrinth.com/v2/tag/game_version", timeout=30)
        rel = [g for g in raw if g.get("version_type") == "release"]
        rel.sort(key=lambda g: tuple(int(x) for x in re.findall(r"\d+", g.get("version", ""))[:4] or [0]), reverse=True)
        data = [g.get("version", "") for g in rel if g.get("version")]
    except Exception:
        data = []
    if data:
        VERSIONS_CACHE["data"] = data
        VERSIONS_CACHE["ts"] = now
    return data

app = Flask(__name__, static_folder=os.path.join(ASSET_ROOT, "static"), static_url_path="/static")
app.config["JSON_AS_ASCII"] = False
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0
try:
    app.json.ensure_ascii = False
except Exception:
    pass


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.get("/api/sources")
def api_sources():
    return {"sources": [{
        "id": s.id, "name": s.name, "home": s.home, "types": s.types, "loaders": s.loaders,
        "version_filter": s.version_filter, "loader_filter": s.loader_filter,
        "server_only": s.server_only,
    } for s in SOURCES if s.show]}


@app.get("/api/search")
def api_search():
    src = request.args.get("source", "")
    sub = request.args.get("sub", "")
    s = BY_ID.get(src)
    if src == "pluginhub" and sub in ("modrinth", "hangar"):
        s = BY_ID[sub]
    if not s:
        return {"error": "未知来源", "items": [], "total": 0}
    try:
        q = request.args.get("q", "").strip()
        ptype = request.args.get("type", "")
        if src == "pluginhub" and sub == "modrinth":
            ptype = "plugin"
        ver = request.args.get("version", "")
        loader = request.args.get("loader", "")
        offset = int(request.args.get("offset", 0) or 0)
        limit = min(48, max(6, int(request.args.get("limit", 24) or 24)))
        return s.search(q, ptype, ver, loader, offset, limit)
    except Exception as e:
        return {"error": str(e), "items": [], "total": 0}


@app.get("/api/detail")
def api_detail():
    s, pid = resolve_ref(request.args.get("source", ""), str(request.args.get("id", "")), request.args.get("sub", ""))
    if not s:
        return {"error": "未知来源"}
    try:
        return s.detail(str(pid))
    except Exception as e:
        return {"error": str(e)}


@app.post("/api/download")
def api_download():
    b = request.get_json(force=True, silent=True) or {}
    s, pid = resolve_ref(str(b.get("source") or ""), str(b.get("id") or ""), str(b.get("sub") or ""))
    if not s:
        return {"error": "未知来源"}
    vid = str(b.get("vid") or "")
    if not pid or not vid:
        return {"error": "参数缺失"}
    d = get_download_dir()
    try:
        if s.pack_download:
            files = s.pack_files(pid, vid)
            name = "%s-%s" % (b.get("title") or s.name, b.get("ver_name") or vid)
            job = MG.add_pack(files, name, d)
        else:
            url, fn = s.resolve(pid, vid)
            if not url:
                return {"error": "未找到可下载的文件"}
            fn = safe_name(b.get("filename") or fn or ("download-%s.bin" % vid))
            job = MG.add_single(url, fn, d)
        return {"id": job["id"], "dir": job["dir"]}
    except Exception as e:
        return {"error": str(e)}


@app.get("/api/downloads")
def api_downloads():
    return {"downloads": MG.snapshot(), "dir": get_download_dir()}


@app.post("/api/downloads/cancel")
def api_cancel():
    b = request.get_json(force=True, silent=True) or {}
    MG.cancel(str(b.get("id") or ""))
    return {"ok": True}


@app.post("/api/downloads/clear")
def api_clear():
    MG.clear()
    return {"ok": True}


@app.get("/api/instances")
def api_instances():
    scan_all()
    out = []
    for inst in SCAN["list"]:
        for v in inst["versions"]:
            out.append({"inst": inst["name"], "path": inst["path"], "user": inst["user"],
                        "ver": v["name"], "dir": v["dir"], "loader": v["loader"], "mc": v.get("mc", ""),
                        "target": _target_for(inst["path"], v["dir"], "mods")})
    return {"instances": out}


@app.post("/api/instances/add")
def api_instances_add():
    b = request.get_json(force=True, silent=True) or {}
    p = str(b.get("path") or "").strip().strip('"')
    if not p or not os.path.isdir(p):
        return {"error": "目录不存在"}
    if os.path.basename(os.path.normpath(p)).lower() != ".minecraft":
        inner = os.path.join(p, ".minecraft")
        if not (os.path.isdir(os.path.join(p, "versions")) or os.path.isdir(os.path.join(p, "mods"))):
            if os.path.isdir(inner):
                p = inner
            else:
                return {"error": "该目录下没有 versions 或 mods，不是有效的 .minecraft"}
    p = os.path.normpath(p)
    dirs = CONFIG.setdefault("mc_dirs", [])
    if p not in [os.path.normpath(x) for x in dirs]:
        dirs.append(p)
        CONFIG["mc_dirs"] = dirs
        save_config()
    with SCAN["lock"]:
        SCAN["done"] = False
    scan_all()
    return {"ok": True}


@app.post("/api/instances/remove")
def api_instances_remove():
    b = request.get_json(force=True, silent=True) or {}
    p = os.path.normpath(str(b.get("path") or ""))
    dirs = [os.path.normpath(x) for x in (CONFIG.get("mc_dirs") or [])]
    if p in dirs:
        dirs.remove(p)
        CONFIG["mc_dirs"] = dirs
        save_config()
    with SCAN["lock"]:
        SCAN["done"] = False
    scan_all()
    return {"ok": True}


@app.post("/api/instances/refresh")
def api_instances_refresh():
    with SCAN["lock"]:
        SCAN["done"] = False
    scan_all()
    return {"ok": True}


@app.post("/api/install")
def api_install():
    b = request.get_json(force=True, silent=True) or {}
    s, pid = resolve_ref(str(b.get("source") or ""), str(b.get("id") or ""), str(b.get("sub") or ""))
    if not s:
        return {"error": "未知来源"}
    p = str(b.get("path") or "")
    ver = str(b.get("ver") or "")
    vid = str(b.get("vid") or "")
    subdir = {"mod": "mods", "resourcepack": "resourcepacks", "shader": "shaderpacks"}.get(str(b.get("type") or ""), "mods")
    target = ""
    if str(b.get("dir") or ""):
        d = os.path.normpath(str(b.get("dir")))
        ok = False
        for i in SCAN["list"]:
            rp = os.path.normcase(i["path"])
            if os.path.normcase(d) == rp or os.path.normcase(d).startswith(rp + os.sep):
                ok = True
                break
        if not ok:
            return {"error": "目标目录无效"}
        target = d
    elif p:
        inst = next((i for i in SCAN["list"] if os.path.normcase(i["path"]) == os.path.normcase(p)), None)
        if not inst:
            return {"error": "未找到该游戏目录，请到设置里重新扫描"}
        vd = next((v for v in inst["versions"] if v["name"] == ver), inst["versions"][0] if inst["versions"] else None)
        if not vd:
            return {"error": "未找到该游戏版本"}
        target = _target_for(inst["path"], vd["dir"], subdir)
    else:
        target = get_download_dir()
    try:
        os.makedirs(target, exist_ok=True)
        if vid:
            url, fn = s.resolve(str(b.get("id") or ""), vid)
        else:
            url, fn = s.pick_file(str(b.get("id") or ""), str(b.get("mc") or ""), str(b.get("loader") or ""))
    except Exception as e:
        return {"error": str(e)}
    if not url:
        return {"error": "未找到匹配的文件"}
    fn = safe_name(b.get("filename") or fn or "download.jar")
    job = MG.add_single(url, fn, target)
    return {"id": job["id"], "dir": target}


def _find_cf_newest(cf, pid, cur_file, mc, loader):
    try:
        files = http_json(cf.API + "/v1/mods/%s/files" % urllib.parse.quote(str(pid))).get("data") or []
    except Exception:
        return None
    cgv = [str(g).lower() for g in (cur_file.get("gameVersions") or [])]
    ldr = str(loader or "").lower()

    def ok(f):
        gv = [str(g).lower() for g in f.get("gameVersions") or []]
        if mc and mc not in gv:
            return False
        if ldr:
            names = {str(CF_LOADER_NAME.get(g, g)).lower() for g in gv}
            if names and ldr not in names:
                return False
        return True

    files = sorted((f for f in files if ok(f)), key=lambda f: (f.get("fileDate") or "", int(f.get("id") or 0)), reverse=True)
    cur_id = str(cur_file.get("id") or "")
    for f in files:
        if str(f.get("id")) != cur_id:
            return f
    return None


@app.post("/api/mods/check")
def api_mods_check():
    b = request.get_json(force=True, silent=True) or {}
    d = os.path.normpath(str(b.get("dir") or ""))
    ok = False
    for i in SCAN["list"]:
        rp = os.path.normcase(i["path"])
        if os.path.normcase(d) == rp or os.path.normcase(d).startswith(rp + os.sep):
            ok = True
            break
    if not ok:
        return {"error": "目标目录无效"}
    if not os.path.isdir(d):
        return {"error": "该版本还没有 mods 文件夹"}
    jars = []
    for e in os.scandir(d):
        if e.is_file() and e.name.lower().endswith(".jar"):
            jars.append(e.path)
    jars = jars[:40]
    if not jars:
        return {"items": [], "dir": d, "empty": True}
    mc = str(b.get("mc") or "")
    loader = str(b.get("loader") or "")
    rows = []
    lck = threading.Lock()

    def check_mr(jp):
        try:
            v = http_json("https://api.modrinth.com/v2/version_file/%s?algorithm=sha1" % _sha1_file(jp), timeout=20)
        except Exception:
            return
        try:
            pid = str(v.get("project_id") or "")
            pr = http_json("https://api.modrinth.com/v2/project/" + urllib.parse.quote(pid), timeout=20)
            latest = None
            try:
                lvs = http_json("https://api.modrinth.com/v2/project/%s/version" % urllib.parse.quote(pid), timeout=20)
                for cand in lvs:
                    if str(cand.get("id")) == str(v.get("id")):
                        continue
                    lds = [str(x).lower() for x in (cand.get("loaders") or [])]
                    gvs = [str(x) for x in (cand.get("game_versions") or [])]
                    if mc and mc not in gvs:
                        continue
                    if loader and lds and loader.lower() not in lds:
                        continue
                    fs = cand.get("files") or [{}]
                    nf = next((x for x in fs if x.get("primary")), fs[0])
                    with lck:
                        rows.append({"name": pr.get("title") or os.path.basename(jp), "jar": os.path.basename(jp),
                                     "source": "modrinth", "pid": pid, "vid": str(cand.get("id")),
                                     "old": str(v.get("version_number") or ""), "new": str(cand.get("version_number") or ""),
                                     "date": (cand.get("date_published") or "")[:10], "dir": d})
                    return
            except Exception:
                pass
        except Exception:
            return

    with ThreadPoolExecutor(max_workers=8) as ex:
        list(ex.map(check_mr, jars))

    fp_map = {}
    for jp in jars:
        fp = _cf_fp(jp)
        if fp:
            fp_map[fp] = jp
    matched = []
    for i in range(0, len(fp_map), 80):
        chunk = list(fp_map.keys())[i:i + 80]
        if not chunk:
            continue
        try:
            data = http_json_post(CF_SRC.API + "/v1/fingerprints/432", {"fingerprints": chunk}, timeout=30)
            matched.extend((data.get("data") or {}).get("exactMatches") or [])
        except Exception:
            pass
    done = {x["jar"] for x in rows}

    def check_cf(entry):
        try:
            f = entry.get("file") or {}
            pid = str(f.get("modId") or "")
            jp = fp_map.get(int(entry.get("id") or 0), "")
            if not pid or not jp or jp in done:
                return
            mod = http_json(CF_SRC.API + "/v1/mods/" + urllib.parse.quote(pid), timeout=20).get("data") or {}
            newf = _find_cf_newest(CF_SRC, pid, f, mc, loader)
            if not newf:
                return
            with lck:
                rows.append({"name": mod.get("name") or os.path.basename(jp), "jar": os.path.basename(jp),
                             "source": "curseforge", "pid": pid, "vid": str(newf.get("id")),
                             "old": f.get("displayName") or f.get("fileName") or "", "new": newf.get("displayName") or newf.get("fileName") or "",
                             "date": (newf.get("fileDate") or "")[:10], "dir": d})
        except Exception:
            return

    with ThreadPoolExecutor(max_workers=6) as ex:
        list(ex.map(check_cf, matched))
    rows.sort(key=lambda x: (x["name"] or "").lower())
    return {"items": rows, "dir": d}


def _find_cf_newest(cf, pid, cur_file, mc, loader):
    try:
        files = http_json(CF_SRC.API + "/v1/mods/%s/files" % urllib.parse.quote(str(pid))).get("data") or []
    except Exception:
        return None
    cgv = [str(g).lower() for g in (cur_file.get("gameVersions") or [])]
    ldr = str(loader or "").lower()
    gvset = cgv

    def ok(f):
        gv = [str(g).lower() for g in f.get("gameVersions") or []]
        if not any(x in gv for x in cgv):
            return False
        if ldr:
            names = {str(CF_LOADER_NAME.get(g, g)).lower() for g in gv}
            if names and ldr not in names:
                return False
        return True

    files = sorted((f for f in files if ok(f)), key=lambda f: (f.get("fileDate") or "", int(f.get("id") or 0)), reverse=True)
    cur_id = str(cur_file.get("id") or "")
    for f in files:
        if str(f.get("id")) != cur_id:
            return f
    return None


def _pack_rows(p):
    if not p or not os.path.isfile(p):
        raise RuntimeError("文件不存在")
    low = p.lower()
    if low.endswith(".mrpack"):
        with zipfile.ZipFile(p) as z:
            j = json.loads(z.read("modrinth.index.json").decode("utf-8", "ignore"))
        items = []
        for f in j.get("files") or []:
            dl = (f.get("downloads") or [""])[0]
            if not dl:
                continue
            env = f.get("env") or {}
            if str(env.get("client") or "required") == "unsupported":
                continue
            items.append({"url": str(dl), "filename": os.path.basename(str(f.get("path") or dl.split("/")[-1]))})
        deps = j.get("dependencies") or {}
        mcver = str(deps.get("minecraft") or "")
        loader = ""
        for k in deps:
            if k == "minecraft":
                continue
            loader = str(k).replace("-loader", "")
            break
        return items, mcver, loader
    with open(p, "r", encoding="utf-8-sig") as f:
        data = json.load(f)
    minfo = data.get("minecraft") or {}
    if data.get("manifestType") == "minecraftModpack" or data.get("files"):
        items = []
        for f in data.get("files") or []:
            items.append({"pid": str(f.get("projectID") or ""), "vid": str(f.get("fileID") or "")})
        loader = ""
        for ml in minfo.get("modLoaders") or []:
            mli = str(ml.get("id") or "").lower()
            if mli.startswith("neoforge"):
                loader = "neoforge"
            elif mli.startswith("forge"):
                loader = "forge"
            elif mli.startswith("fabric"):
                loader = "fabric"
            elif mli.startswith("quilt"):
                loader = "quilt"
            if loader:
                break
        return items, str(minfo.get("version") or ""), loader
    raise RuntimeError("仅支持 .mrpack 或 CurseForge manifest.json 清单")


@app.post("/api/pack/parse")
def api_pack_parse():
    b = request.get_json(force=True, silent=True) or {}
    p = str(b.get("file") or "").strip().strip('"')
    try:
        rows, mcver, loader = _pack_rows(p)
    except Exception as e:
        return {"error": str(e)}
    return {"rows": rows, "mc": mcver, "loader": loader, "count": len(rows)}


@app.post("/api/pack/run")
def api_pack_run():
    b = request.get_json(force=True, silent=True) or {}
    p = str(b.get("file") or "").strip().strip('"')
    dir_ = str(b.get("dir") or "").strip()
    try:
        rows, mcver, loader = _pack_rows(p)
    except Exception as e:
        return {"error": str(e)}
    if dir_:
        dirn = os.path.normpath(dir_)
        ok = False
        for i in SCAN["list"]:
            rp = os.path.normcase(i["path"])
            if os.path.normcase(dir_) == rp or os.path.normcase(dir_).startswith(rp + os.sep):
                ok = True
                break
        if not ok:
            return {"error": "目标目录无效"}
    else:
        dir_ = get_download_dir()
    try:
        os.makedirs(dir_, exist_ok=True)
    except Exception:
        pass
    added = skipped = 0
    for r in rows:
        try:
            if r.get("url"):
                MG.add_single(str(r["url"]), safe_name(r.get("filename") or "mod.jar"), dir_)
                added += 1
            elif r.get("pid") and r.get("vid"):
                url, fn = CF_SRC.resolve(str(r["pid"]), str(r["vid"]))
                if not url:
                    skipped += 1
                    continue
                MG.add_single(url, safe_name(fn or ("cf-%s-%s.jar" % (r["pid"], r["vid"]))), dir_)
                added += 1
            else:
                skipped += 1
        except Exception:
            skipped += 1
    return {"added": added, "skipped": skipped, "dir": dir_}


@app.get("/api/config")
def api_cfg_get():
    return {"download_dir": CONFIG.get("download_dir", ""),
            "conc": CONFIG.get("conc", 3),
            "theme": CONFIG.get("theme", "amber"),
            "mode": CONFIG.get("mode", "dark"),
            "bgMask": CONFIG.get("bgMask", 40),
            "bgBlur": CONFIG.get("bgBlur", 40),
            "bgSrc": CONFIG.get("bgSrc", "api"),
            "bgLocal": CONFIG.get("bgLocal", "")}


@app.post("/api/config")
def api_cfg_set():
    b = request.get_json(force=True, silent=True) or {}
    if "download_dir" in b and str(b.get("download_dir") or "").strip():
        CONFIG["download_dir"] = str(b.get("download_dir")).strip()
    if "theme" in b and str(b.get("theme") or "") in THEMES:
        CONFIG["theme"] = str(b.get("theme"))
    if "mode" in b and str(b.get("mode") or "") in MODES:
        CONFIG["mode"] = str(b.get("mode"))
    if "bgMask" in b:
        CONFIG["bgMask"] = max(0, min(100, int(b.get("bgMask") or 40)))
    if "bgBlur" in b:
        CONFIG["bgBlur"] = max(0, min(100, int(b.get("bgBlur") or 40)))
    if "bgSrc" in b and str(b.get("bgSrc") or "") in ("api", "local"):
        CONFIG["bgSrc"] = str(b.get("bgSrc"))
    if "bgLocal" in b:
        CONFIG["bgLocal"] = str(b.get("bgLocal") or "")
    if "conc" in b:
        try:
            CONFIG["conc"] = max(1, min(6, int(b.get("conc") or 3)))
        except Exception:
            pass
        MG.set_conc(CONFIG.get("conc", 3))
    save_config()
    return {"ok": True}


@app.get("/api/versions")
def api_versions():
    vs = load_versions()
    if not vs:
        vs = VERSIONS_FALLBACK
    return {"versions": vs}


@app.get("/api/links")
def api_links():
    try:
        raw = http_get("https://shirokoabds.github.io/link.txt", timeout=15).decode("utf-8", "ignore")
        links = []
        for line in raw.splitlines():
            line = line.strip()
            if not line:
                continue
            name, sep, url = line.partition(":")
            name = name.strip()
            url = url.strip()
            if not sep or not name or not url:
                continue
            if not url.lower().startswith(("http://", "https://")):
                url = "http://" + url
            links.append({"name": name, "url": url})
        return {"links": links}
    except Exception as e:
        return {"error": "友链获取失败: %s" % e}


IMG_MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
            ".webp": "image/webp", ".gif": "image/gif", ".bmp": "image/bmp"}


@app.get("/api/bg")
def api_bg():
    if CONFIG.get("bgSrc") == "local" and CONFIG.get("bgLocal"):
        p = CONFIG["bgLocal"]
        if os.path.isfile(p):
            try:
                with open(p, "rb") as f:
                    data = f.read()
                resp = app.response_class(data)
                resp.headers["Content-Type"] = IMG_MIME.get(os.path.splitext(p)[1].lower(), "image/jpeg")
                resp.headers["Cache-Control"] = "no-store"
                return resp
            except Exception:
                pass
    try:
        data = http_get("https://api.yppp.net/pc.php", timeout=30)
        resp = app.response_class(data)
        resp.headers["Content-Type"] = "image/jpeg"
        resp.headers["Cache-Control"] = "no-store"
        return resp
    except Exception as e:
        return {"error": "背景获取失败: %s" % e}, 502


def find_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


class JsApi:
    def choose_dir(self):
        try:
            import webview
            r = webview.windows[0].create_file_dialog(webview.FOLDER_DIALOG)
            if isinstance(r, (list, tuple)) and r:
                return r[0]
            return r or ""
        except Exception:
            return ""

    def choose_file(self):
        try:
            import webview
            r = webview.windows[0].create_file_dialog(
                webview.OPEN_DIALOG, allow_multiple=False,
                file_types=("图片文件 (*.png;*.jpg;*.jpeg;*.webp;*.gif;*.bmp)",
                            "所有文件 (*.*)"))
            if isinstance(r, (list, tuple)) and r:
                return r[0]
            return r or ""
        except Exception:
            return ""

    def choose_pack(self):
        try:
            import webview
            r = webview.windows[0].create_file_dialog(
                webview.OPEN_DIALOG, allow_multiple=False,
                file_types=("整合包清单 (*.mrpack;*.json)", "所有文件 (*.*)"))
            if isinstance(r, (list, tuple)) and r:
                return r[0]
            return r or ""
        except Exception:
            return ""

    def open_path(self, path):
        try:
            p = str(path or "")
            if os.path.isdir(p) or os.path.isfile(p):
                os.startfile(p)
                return {"ok": True}
            return {"error": "路径不存在"}
        except Exception as e:
            return {"error": str(e)}

    def open_url(self, url):
        try:
            if str(url).startswith(("http://", "https://")):
                webbrowser.open(str(url))
                return {"ok": True}
            return {"error": "无效链接"}
        except Exception as e:
            return {"error": str(e)}


def serve(port):
    app.run(host="127.0.0.1", port=port, threaded=True, debug=False, use_reloader=False)


def wait_ready(url):
    for _ in range(60):
        try:
            urllib.request.urlopen(url, timeout=1)
            return True
        except Exception:
            time.sleep(0.25)
    return False


def main():
    port = find_port()
    if "--port" in sys.argv:
        try:
            port = int(sys.argv[sys.argv.index("--port") + 1])
        except (ValueError, IndexError):
            pass
    threading.Thread(target=serve, args=(port,), daemon=True).start()
    url = "http://127.0.0.1:%d" % port
    if not wait_ready(url):
        print("服务启动失败")
        return
    threading.Thread(target=scan_all, daemon=True).start()
    if "--browser" not in sys.argv:
        try:
            import webview
        except ImportError:
            webview = None
            if not FROZEN:
                print("正在安装桌面壳 pywebview ...")
                try:
                    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "pywebview"])
                    import webview
                except Exception:
                    webview = None
        if webview is not None:
            try:
                webview.create_window("MCRESHUB", url, width=1320, height=860, min_size=(1000, 680), js_api=JsApi())
                webview.start()
                return
            except Exception as e:
                print("桌面窗口启动失败，回退到浏览器:", e)
    print("服务运行中:", url)
    webbrowser.open(url)
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
