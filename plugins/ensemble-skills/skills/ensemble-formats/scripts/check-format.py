#!/usr/bin/env python3
"""Check a format: python3 check-format.py mix film.mix.json [--look look.html] [--place music@9.5-12] [--comment music@3-4] [--then changed.mix.json] [--swap]
Prints what is wrong, one thing a line; exit code 1 when something is. --look also writes a page that shows the file in the format: at the
left in light, beside it 400 pixels wide in dark (--swap: the other way round), at the right the two stills a board would show of it (480 by
270 and 240 by 320), and under them what the format said to the app, what failed, and, when you click, which part you picked. Open it in a
headless browser and look. --place shows a place, as `ensemble present` does; --comment marks one as if it had a comment.
--then hands over another file a second later, as if this one had changed. Other files that the shown one names can be read by the page.
Delete the page afterwards."""
import base64, json, mimetypes, re, sys
from pathlib import Path

OURS = {"canvas", "images", "storyboard", "docs", "document", "video", "browser", "html", "chat", "format"}
VIEWS = set("png jpg jpeg gif webp mp4 m4v mov webm mkv avi md markdown mdown mkd mdx txt excalidraw html htm xhtml mhtml mht".split())
TEXT, BYTES = 32 << 20, 8 << 20  # what the app hands over at most
LONG = 100 << 20  # what this page holds of a file that is read in parts; the app reads one of any length


def main(folder, file):
    try:
        about = json.loads((folder / "format.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        return [f"format.json can't be read: {e}"]
    if not isinstance(about, dict):
        return ["format.json has to be one object"]
    wrong, opens = [], about.get("opens")
    if not re.fullmatch(r"[a-z][a-z0-9-]{0,39}", str(about.get("id", ""))) or about["id"] in OURS:
        wrong.append("format.json: id needs small letters, digits and dashes, beginning with a letter, and none of the app's own names")
    if not str(about.get("name") or "").strip():
        wrong.append("format.json: name is missing; the person reads it on the tab")
    if not isinstance(opens, list) or not opens or not all(isinstance(end, str) and end.strip("*. ") for end in opens):
        wrong.append('format.json: opens needs the ends of file names, such as ["mix.json"]')
    elif not any(file.name.lower().endswith("." + end.strip().lstrip("*").lstrip(".").lower()) for end in opens):
        wrong.append(f"{file.name} doesn't end in {' or '.join(opens)}, so it opens in this format only where that is asked for")
    elif file.suffix[1:].lower() in VIEWS:
        wrong.append(f"{file.suffix} belongs to one of the app's own views, so it opens in this format only where that is asked for")
    if not (folder / "guide.md").is_file() or not (folder / "guide.md").read_text(encoding="utf-8").strip():
        wrong.append("guide.md is missing or empty")
    if not (folder / "page.html").is_file():
        return wrong + ["page.html is missing"]
    sources = [p for p in folder.rglob("*") if p.suffix in (".html", ".css", ".js", ".mjs")]
    text = {p: p.read_text(encoding="utf-8", errors="replace") for p in sources}
    for path, code in text.items():
        for m in re.finditer(r"""(?:\ssrc=|<link[^>]*\shref=|url\(|import\s*\(?|from\s)\s*["']?(https?:)?//[^"')\s]+""", code):
            wrong.append(f"{path.name}, line {code[:m.start()].count(chr(10)) + 1}: it loads something from the network: {m[0].strip()[:80]}")
        if re.search(r"<script[^>]*type=[\"']?module[\"']?[^>]*\ssrc=|<script[^>]*\ssrc=[^>]*type=[\"']?module", code):
            wrong.append(f"{path.name}: a browser doesn't load a module from a file beside the page; write it into the page or use a plain script")
        if re.search(r"adoptedStyleSheets\s*=\s*\[", code):
            wrong.append(f"{path.name}: setting adoptedStyleSheets takes the app's look away; push to it")
    for said in ("ui/initialize", "ui/notifications/initialized", "ui/notifications/tool-result"):
        if not any(said in code for code in text.values()):
            wrong.append(f"the page never mentions {said}; without it there is no file")
    return wrong


def handed(path, at, most=BYTES):
    """The file as the app hands it over. `at`: the address it has for the page. `most`: the longest that isn't text."""
    data, mime = path.read_bytes(), mimetypes.guess_type(path.name)[0]
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = None
    if len(data) > (most if text is None else TEXT):
        block = {"type": "resource_link", "uri": at.as_uri(), "name": at.name, "mimeType": mime or "application/octet-stream", "size": len(data)}
    else:
        held = {"blob": base64.b64encode(data).decode()} if text is None else {"text": text}
        block = {"type": "resource", "resource": {"uri": at.as_uri(), "mimeType": mime or ("text/plain" if text is not None else "application/octet-stream"), **held}}
    return {"content": [block], "structuredContent": {"file": at.as_uri(), "name": at.name}}


def named(file, text):
    """The files beside `file` that its text names, as a page may read them."""
    names = {n for pair in re.findall(r"""["']([^"'\n]{1,200})["']|([^\s"'<>|,;()]+\.\w+)""", text) for n in pair if n}
    found = {}
    for name in sorted(names):
        try:
            path = (file.parent / name).resolve()
            if path.is_file() and path != file and path.is_relative_to(file.parent) and path.stat().st_size <= TEXT:
                found[path.as_uri()] = handed(path, path, TEXT)["content"][0]["resource"]
        except (OSError, ValueError):
            pass
    return found


# In the format's page, before its own scripts: what the app puts there. Its look, its way to a place, and what it says when the page fails.
INSIDE = """<base href="BASE"><script>(() => {
const sheet = new CSSStyleSheet(); sheet.replaceSync(LOOK + "[data-shown-here] { background: var(--color-background-info) !important; } [data-marked-here] { background: color-mix(in srgb, var(--highlight) 45%, transparent) !important; }");
document.adoptedStyleSheets = [sheet];
document.documentElement.dataset.look = "THEME";
if (STILL) { document.documentElement.toggleAttribute("data-still", true); sheet.insertRule("[data-still] :is(button,input,select,textarea,audio):not([data-place],[data-place] *) { display: none !important; }"); sheet.insertRule("[data-still], [data-still] * { scrollbar-width: none !important; }"); }
const out = (what) => parent.postMessage({ aside: what }, "*");
const places = () => [...document.querySelectorAll("[data-place]")];
let shown = null;
const go = (p, until = performance.now() + 3000) => { const part = places().find((n) => n.dataset.place === p.place);
  if (!part) return performance.now() < until ? setTimeout(go, 50, p, until) : out("NO PART has data-place=" + JSON.stringify(p.place));
  part.scrollIntoView({ block: p.mark ? "center" : "start", inline: "nearest" }); shown = p; mark(); };
/* As in the app: the tint lies behind what a part holds, its ring over everything. */
const ring = (n, colour) => { const r = n.getBoundingClientRect(), d = document.documentElement.appendChild(document.createElement("div")); d.dataset.ring = "";
  d.style.cssText = `position:absolute;box-sizing:border-box;pointer-events:none;z-index:2147483647;border:2px solid ${colour};box-shadow:0 0 0 1px var(--canvas,#fff),inset 0 0 0 1px var(--canvas,#fff);left:${r.left + scrollX}px;top:${r.top + scrollY}px;width:${r.width}px;height:${r.height}px`; return d; };
let rings = [];
const rering = () => { rings.forEach((d) => d.remove()); rings = [...document.querySelectorAll("[data-shown-here]")].map((n) => ring(n, "var(--accent)")).concat([...document.querySelectorAll("[data-marked-here]")].map((n) => ring(n, "var(--pigment-5)"))); };
addEventListener("scroll", () => rings.length && requestAnimationFrame(rering), { capture: true, passive: true });
const mark = () => { places().forEach((n) => n.toggleAttribute("data-shown-here", !!shown && shown.mark && n === places().find((o) => o.dataset.place === shown.place))); rering(); };
addEventListener("message", (e) => {
  if (!e.data?.app) return;
  e.stopImmediatePropagation();
  const m = e.data.app, top = scrollY;
  const did = !dispatchEvent(new MessageEvent("message", { data: m, source: parent, cancelable: true }));
  if (m.method === "ensemble/show" && !did) requestAnimationFrame(() => go(m.params));
  if (m.method === "ensemble/marks") { const { place } = m.params.places[0], mark = () => { places().forEach((n) => n.toggleAttribute("data-marked-here", n.dataset.place === place)); rering(); };
    new MutationObserver((all) => all.some((c) => [...c.addedNodes, ...c.removedNodes].some((n) => !n.dataset || !("ring" in n.dataset))) && mark()).observe(document, { childList: true, subtree: true }); mark(); }
  if (m.method !== "ui/notifications/tool-result") return;
  if (scrollY !== top) scrollTo(0, top);
  if (STILL) return setTimeout(() => { const seen = document.body.innerText.trim() || [...document.querySelectorAll("img,svg,canvas,video")].some((n) => n.getBoundingClientRect().width);
    if (!seen || document.querySelector("[aria-busy=true]")) out(seen ? "STILL aria-busy after 3 seconds" : "NOTHING to see after 3 seconds: a board would show the file's name"); }, 3000);
  const until = performance.now() + 3000;
  setTimeout(function count() { if (!places().length && performance.now() < until) return setTimeout(count, 100); mark(); const all = places().map((n) => n.dataset.place), twice = all.find((p, i) => all.indexOf(p) < i);
    out(all.length + " parts can be pointed at" + (twice === undefined ? "" : "; more than one is " + JSON.stringify(twice) + ", and the app goes to the first")); }, 300);
}, true);
addEventListener("click", (e) => { const n = e.target.closest("[data-place]"), own = e.target.closest("a[href],button,input,select,textarea,label,summary,audio,video,[role=button]");
  if (!e.defaultPrevented && (!own || own === n)) out(n ? "picked " + JSON.stringify(n.dataset.place) + " (" + (n.dataset.label || n.textContent.trim().slice(0, 60) || "NO LABEL") + ")" : "picked nothing"); });
const failed = (why, line) => out("FAILED: " + why + (line ? ", page.html line " + line : ""));
addEventListener("error", (e) => e.target === window ? failed(e.message, e.lineno) : /SCRIPT|LINK/.test(e.target.tagName) && failed("couldn't load " + (e.target.src || e.target.href)), true);
addEventListener("unhandledrejection", (e) => failed(String(e.reason?.message || e.reason)));
})()</script>"""

# Around it: what the app says and answers.
AROUND = """<!doctype html><meta charset="utf-8"><style>
body { background: #777; font: 12px/17px ui-monospace, monospace; } iframe, pre { position: fixed; top: 12px; height: 720px; border: 0; }
pre { inset: 744px 12px 12px; height: auto; margin: 0; padding: 8px 12px; overflow: auto; background: #fff; white-space: pre-wrap; }</style><body><pre></pre><script>
const { frames, first, then, place, comment, beside, parts, home } = DATA;
const log = (text) => document.querySelector("pre").append(text + "\\n");
for (const [theme, width, page, height, left, top] of frames) {
  const still = height < 720, name = still ? `still ${width}x${height}, ${theme}` : theme;
  const frame = document.createElement("iframe"), give = (m) => frame.contentWindow.postMessage({ app: { jsonrpc: "2.0", ...m } }, "*");
  const tell = (method, params) => give({ method, params });
  let ready = false;
  addEventListener("message", ({ source, data: m }) => {
    if (source !== frame.contentWindow) return;
    if (m.aside) return log(`${name}: ${m.aside}`);
    if (m.jsonrpc !== "2.0" || !m.method) return;
    log(`${name}: ${m.method} ${JSON.stringify(m.params ?? {}).slice(0, 300)}`);
    const answer = (result) => give({ id: m.id, result }), refuse = (code, message) => { log(`${name}: refused: ${message}`); give({ id: m.id, error: { code, message } }); };
    if (m.method === "ui/initialize") answer({ protocolVersion: "2026-01-26", hostInfo: { name: "check-format", version: "1" },
      hostCapabilities: still ? { serverResources: {}, experimental: { ensemble: { show: {}, read: {} } } } :
        { openLinks: {}, message: { text: {} }, updateModelContext: { text: {}, structuredContent: {} }, serverResources: {},
        experimental: { ensemble: { show: {}, at: {}, select: {}, marks: {}, where: {}, save: {}, read: {} } } },
      hostContext: { theme, displayMode: still ? "inline" : "fullscreen", availableDisplayModes: [still ? "inline" : "fullscreen"],
        deviceCapabilities: { hover: !still, touch: false }, platform: "desktop" } });
    else if (m.method === "ui/notifications/initialized" && !ready) {
      ready = true;
      tell("ui/notifications/tool-input", { arguments: first.structuredContent });
      tell("ui/notifications/tool-result", first);
      if (place) tell("ensemble/show", { place, mark: !still });
      if (comment && !still) tell("ensemble/marks", { places: [{ place: comment, on: false }] });
      if (then) setTimeout(() => { log(`(${name}: the file changed)`); tell("ui/notifications/tool-result", then); }, 1000);
    } else if (m.method === "resources/read") {
      const found = beside[new URL(m.params.uri, first.structuredContent.file).href] ?? beside[new URL(m.params.uri, home).href];
      found ? answer({ contents: [{ ...found, uri: m.params.uri }] }) : refuse(-32000, `no file ${m.params.uri} that the shown file names or that lies in the format's folder`);
    } else if (m.method === "ensemble/read") {
      const uri = new URL(m.params.uri, first.structuredContent.file).href, all = parts[uri], from = m.params.from ?? 0;
      if (!all) return refuse(-32000, `${m.params.uri} isn't here to be read in parts: only the shown file is, up to 100 MB`);
      const size = atob(all.slice(-4)).length + (all.length / 4 - 1) * 3, end = Math.min(size, from + Math.min(m.params.length ?? 8 << 20, 8 << 20)), at = Math.floor(from / 3);
      answer({ blob: end > from ? btoa(atob(all.slice(at * 4, Math.ceil(end / 3) * 4)).slice(from - at * 3, end - at * 3)) : "", size });
    } else if (m.method === "ping" || !still && /^(ui\\/(open-link|message|update-model-context)|ensemble\\/save)$/.test(m.method)) answer({});
    else if (m.id !== undefined) refuse(-32601, `there is no ${m.method} here`);
  });
  Object.assign(frame.style, { width: width + "px", height: height + "px", left: left + "px", top: top + "px" });
  frame.srcdoc = page;
  document.querySelector("pre").before(frame);
  setTimeout(() => ready || log(`${name}: it never said ui/notifications/initialized, so it has no file`), 2000);
}
</script>"""


def look(folder, file, out, place, comment, then, swap):
    page, css = (folder / "page.html").read_text(encoding="utf-8"), (Path(__file__).parent / "app-look.css").read_text(encoding="utf-8")
    script = lambda value: json.dumps(value).replace("<", "\\u003c")
    start = m.end() if (m := re.match(r"\s*<!doctype[^>]*>", page, re.I)) else 0
    frames = []
    one, other = ("dark", "light") if swap else ("light", "dark")
    for theme, width, height, left, top in ((one, 900, 720, 12, 12), (other, 400, 720, 924, 12), (one, 480, 270, 1336, 12), (other, 240, 320, 1336, 294)):
        inside = INSIDE.replace("BASE", folder.as_uri() + "/").replace("LOOK", script(css)).replace("THEME", theme)
        inside = inside.replace("if (STILL)", "if (true)" if height < 720 else "if (false)").replace("\n", " ")
        frames.append([theme, width, page[:start] + inside + page[start:], height, left, top])
    others = [p for p in folder.rglob("*") if p.is_file() and p.name not in ("format.json", "page.html", "guide.md") and p.stat().st_size <= TEXT]
    beside = {p.as_uri(): handed(p, p, TEXT)["content"][0]["resource"] for p in others}
    for shown in filter(None, (file, then)):
        if "text" in handed(shown, shown)["content"][0].get("resource", ()):  # a sound or a picture names no files
            beside |= named(file, shown.read_text(encoding="utf-8", errors="ignore"))
    if BYTES < file.stat().st_size <= TEXT:  # only its address is handed over, and a page may read it whole by that
        beside[file.as_uri()] = handed(file, file, TEXT)["content"][0]["resource"]
    # A file too long to hand over is read in parts. After --then it is the second one.
    long = [p for p in (file, then) if p and BYTES < p.stat().st_size <= LONG and handed(p, p)["content"][0]["type"] == "resource_link"]
    parts = {file.as_uri(): base64.b64encode(long[-1].read_bytes()).decode()} if long else {}
    data = {"frames": frames, "first": handed(file, file), "then": handed(then, file) if then else None, "place": (place or "").lstrip("#"), "comment": (comment or "").lstrip("#"), "beside": beside, "parts": parts, "home": folder.as_uri() + "/"}
    Path(out).write_text(AROUND.replace("DATA", script(data)), encoding="utf-8")
    print(f"{out}: open it in a window of 1840 by 1100")


if __name__ == "__main__":
    args, given = [a for a in sys.argv[1:] if a != "--swap"], {}
    for name in ("--look", "--place", "--comment", "--then"):
        if name in args[:-1]:
            given[name] = args.pop(args.index(name) + 1)
            args.remove(name)
    if len(args) != 2 or any(a.startswith("--") for a in args):
        sys.exit(__doc__)
    folder, file = (Path(a).resolve() for a in args)
    if not file.is_file():
        sys.exit(f"{file} isn't there")
    wrong = main(folder, file)
    if "--look" in given and (folder / "page.html").is_file():
        look(folder, file, given["--look"], given.get("--place"), given.get("--comment"), Path(given["--then"]).resolve() if "--then" in given else None, "--swap" in sys.argv)
    print("\n".join(wrong) if wrong else "nothing wrong in the folder")
    sys.exit(bool(wrong))
