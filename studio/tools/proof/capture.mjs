// A real web page as proof in a video: opens it like a phone, finds the exact words you quote, and saves the page around them + where they are, so a scene can mark them.
//   studio/proof <project> <name> <url> --find "exact words on the page" [--find "more words"] [--width 390] [--dark]
//   studio/proof <project> <name> <url> --top            the top of the page (logo + headline), nothing marked
// Writes projects/<project>/assets/proof/<name>.png + .json (used by K.proof) + <name>.check.jpg (LOOK at it), and a line in SOURCES.md.
// Rules: README.md next to this file. It never clicks, signs in, accepts cookies or gets round a bot check: such a page fails, then ask the user for a screenshot.
import { spawn, spawnSync } from "node:child_process";
import fs from "node:fs"; import os from "node:os"; import path from "node:path";
const G = process.env.RETOOK_HOME || path.join(os.homedir(), "retook-videos"), DSF = 3, RATIO = .7;
const die = (m, c = 1) => { console.error("✗ " + m); process.exitCode = c; throw new Stop(); }; class Stop extends Error {}
const sleep = ms => new Promise(r => setTimeout(r, ms));

function args() {
  const o = { find: [], pos: [] }, a = process.argv.slice(2);
  for (let i = 0; i < a.length; i++) {
    if (a[i] === "--find") o.find.push(a[++i]); else if (a[i] === "--width") o.width = +a[++i];
    else if (a[i] === "--top" || a[i] === "--dark") o[a[i].slice(2)] = true; else if (a[i].startsWith("--")) die("unknown option " + a[i]); else o.pos.push(a[i]);
  }
  const [project, name, url] = o.pos;
  if (!url || o.pos.length > 3 || (!o.find.length && !o.top) || o.find.some(f => !f || !f.trim())) die('use: studio/proof <project> <name> <url> --find "exact words"   (or --top)');
  if (!/^[\w-]+$/.test(name)) die("the name may only have letters, digits, - and _");
  if (!/^https?:\/\//.test(url)) die("the address must start with https://");
  if (o.width && !(o.width >= 300 && o.width <= 1200)) die("--width: 300 to 1200");
  const P = path.isAbsolute(project) ? project : path.join(G, "projects", path.basename(project)); if (!fs.existsSync(P)) die("no such project: " + P);
  return { ...o, P, name, url };
}

function browser() {
  const h = os.homedir(), roots = [path.join(h, ".cache/hyperframes"), path.join(h, ".cache/puppeteer"), path.join(G, "cache"), path.join(h, "Library/Caches/ms-playwright")], found = [];
  if (process.env.GHOST_BROWSER) return process.env.GHOST_BROWSER;
  const walk = (d, n) => { if (n < 0 || found.length) return; let l = []; try { l = fs.readdirSync(d, { withFileTypes: true }); } catch { return; }
    for (const e of l.sort((a, b) => b.name.localeCompare(a.name, "en", { numeric: true }))) { const p = path.join(d, e.name); if (e.isFile() && e.name === "chrome-headless-shell") { found.push(p); return; } if (e.isDirectory() && !/node_modules|\.app$|^npm$/.test(e.name)) walk(p, n - 1); } };
  for (const r of roots) walk(r, 5);
  const c = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"; return found[0] || (fs.existsSync(c) ? c : die("no browser found. Run  studio/run '$S/scripts/hf.sh browser ensure'  once, or set GHOST_BROWSER"));
}

// ---- runs inside the page
const PAGE = `(() => {
  const W = window.__proof = {};
  W.clean = () => { let n = 0; for (const e of document.querySelectorAll("body *")) { const p = getComputedStyle(e).position; if ((p === "fixed" || p === "sticky") && getComputedStyle(e).display !== "none") { e.style.setProperty("display", "none", "important"); n++; } }
    for (const e of [document.documentElement, document.body]) { e.style.setProperty("overflow", "visible", "important"); if (getComputedStyle(e).position === "fixed") e.style.setProperty("position", "static", "important"); } return n; };
  const norm = s => s.normalize("NFKC").replace(/[\\u2018\\u2019\\u02BC]/g, "'").replace(/[\\u201C\\u201D\\u00AB\\u00BB]/g, '"').replace(/[\\u2010-\\u2015]/g, "-").replace(/[\\u200B-\\u200F\\u202A-\\u202E\\u2066-\\u2069\\u00AD]/g, "").toLowerCase();
  const BLOCK = /^(block|flex|grid|list-item|table|table-cell|table-row|flow-root)$/;
  const block = n => { let e = n.parentElement; while (e && !BLOCK.test(getComputedStyle(e).display)) e = e.parentElement; return e; };
  W.index = () => { const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), map = []; let s = "", last = null, n;
    while ((n = w.nextNode())) { const e = n.parentElement; if (!e || /^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE|TEXTAREA)$/.test(e.tagName) || !e.getClientRects().length || getComputedStyle(e).visibility === "hidden") continue;
      const b = block(n); if (last && b !== last) { s += "\\n"; map.push(null); } last = b;
      for (let i = 0; i < n.data.length; i++) for (const c of norm(n.data[i])) { if (/\\s/.test(c)) { if (/\\s$/.test(s)) continue; s += " "; } else s += c; map.push([n, i]); } }
    return { s, map }; };
  W.find = q => { const { s, map } = W.index(), k = norm(q).replace(/\\s+/g, " ").trim(), out = []; const flat = s.replace(/\\n/g, " ");
    for (let i = flat.indexOf(k); i >= 0; i = flat.indexOf(k, i + 1)) { const h = map.slice(i, i + k.length).filter(Boolean); if (!h.length) continue; const lines = [];
      let a = 0; const flush = z => { const r = document.createRange(); r.setStart(h[a][0], h[a][1]); r.setEnd(h[z][0], h[z][1] + 1); for (const c of r.getClientRects()) if (c.width > 1 && c.height > 4) lines.push([c.left + scrollX, c.top + scrollY, c.width, c.height]); };
      for (let j = 1; j <= h.length; j++) if (j === h.length || h[j][0] !== h[j - 1][0]) { flush(j - 1); a = j; }
      lines.sort((p, q) => p[1] - q[1] || p[0] - q[0]); const m = []; for (const r of lines) { const l = m.find(l => Math.abs((l[1] + l[3] / 2) - (r[1] + r[3] / 2)) < Math.min(l[3], r[3]) * .6);
        if (l) { const x = Math.min(l[0], r[0]), y = Math.min(l[1], r[1]); l[2] = Math.max(l[0] + l[2], r[0] + r[2]) - x; l[3] = Math.max(l[1] + l[3], r[1] + r[3]) - y; l[0] = x; l[1] = y; } else m.push([...r]); }
      const x0 = m.length ? Math.min(...m.map(l => l[0])) : -1, x1 = m.length ? Math.max(...m.map(l => l[0] + l[2])) : 0, e = h[0][0].parentElement, cs = getComputedStyle(e);
      const mid = m[0] && document.elementFromPoint(0, 0) !== undefined; if (m.length && x0 >= -2 && x1 <= innerWidth + 4 && +cs.opacity > .1) out.push({ lines: m, fs: parseFloat(cs.fontSize), dir: getComputedStyle(block(h[0][0]) || e).direction, h: /^H[1-3]$/.test((block(h[0][0]) || e).tagName), text: h.map((x, j) => (j && x[0] !== h[j - 1][0] ? "" : "") + x[0].data[x[1]]).join("").replace(/\\s+/g, " ") }); }
    return out; };
  W.near = q => { const words = new Set(norm(q).split(/[^\\p{L}\\p{N}]+/u).filter(w => w.length > 2)); return W.index().s.split(/\\n|(?<=[.!?]) /).map(l => l.trim()).filter(l => l.length > 8).map(l => [l.split(/[^\\p{L}\\p{N}]+/u).filter(w => words.has(w)).length / Math.max(3, words.size), l]).filter(x => x[0] > .25).sort((a, b) => b[0] - a[0]).slice(0, 4).map(x => x[1].slice(0, 220)); };
  W.info = () => { const m = n => document.querySelector('meta[property="' + n + '"],meta[name="' + n + '"]')?.content || null; return { title: document.title, site: m("og:site_name"), published: m("article:published_time") || m("date") || document.querySelector("time[datetime]")?.getAttribute("datetime") || null, url: location.href, chars: document.body ? document.body.innerText.trim().length : 0, H: document.documentElement.scrollHeight, W: document.documentElement.scrollWidth, start: document.body.innerText.trim().slice(0, 300), pw: !!document.querySelector('input[type=password]') }; };
  W.draw = L => { for (const [x, y, w, h] of L) { const d = document.createElement("div"); d.className = "__pm"; d.style.cssText = "position:absolute!important;display:block!important;z-index:2147483647;pointer-events:none;background:rgba(227,19,27,.3);border-bottom:3px solid #E3131B;left:" + x + "px;top:" + y + "px;width:" + w + "px;height:" + h + "px"; document.documentElement.appendChild(d); } };
})()`;

async function main() {
  const o = args(), prof = fs.mkdtempSync(path.join(os.tmpdir(), "proof-")), exe = browser();
  const ch = spawn(exe, ["--headless", "--remote-debugging-port=0", `--user-data-dir=${prof}`, "--no-first-run", "--hide-scrollbars", "--mute-audio", "--disable-gpu", "--window-size=390,1200", "about:blank"], { stdio: "ignore" });
  const gone = new Promise(r => ch.once("exit", r)), watchdog = setTimeout(() => { console.error("✗ the page took more than 75 s"); ch.kill("SIGKILL"); process.exit(1); }, 75000);
  try {
    let port; for (let i = 0; i < 100 && !port; i++) { await sleep(100); try { port = fs.readFileSync(path.join(prof, "DevToolsActivePort"), "utf8").split("\n")[0]; } catch {} } if (!port) die("the browser did not start: " + exe);
    const tab = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t => t.type === "page"), ws = new WebSocket(tab.webSocketDebuggerUrl); await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
    let id = 0; const wait = new Map(), ev = {}; ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) { const w = wait.get(d.id); wait.delete(d.id); d.error ? w[1](new Error(d.error.message)) : w[0](d.result); } else (ev[d.method] ||= []).push(d.params); };
    const cmd = (method, params = {}) => new Promise((r, j) => { wait.set(++id, [r, j]); ws.send(JSON.stringify({ id, method, params })); });
    const js = async e => { const r = await cmd("Runtime.evaluate", { expression: e, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
    const size = w => cmd("Emulation.setDeviceMetricsOverride", { width: Math.round(w), height: 1200, deviceScaleFactor: DSF, mobile: false });
    await cmd("Page.enable"); await cmd("Network.enable"); await cmd("Browser.setDownloadBehavior", { behavior: "deny" }).catch(() => {});
    if (o.dark) await cmd("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: "dark" }] });
    await size(o.width || 390); const nav = await cmd("Page.navigate", { url: o.url }); if (nav.errorText) die(`the page did not open: ${nav.errorText}`);
    for (let i = 0; i < 150 && !ev["Page.loadEventFired"]; i++) await sleep(100); await sleep(1500);
    const doc = (ev["Network.responseReceived"] || []).filter(r => r.type === "Document" && r.frameId === nav.frameId).pop(), status = doc?.response.status || 0;
    await js(PAGE); let inf = await js("__proof.info()");
    if (status >= 400) die(`the page answered ${status}: no proof there${[401, 403, 429, 503].includes(status) ? " (it refuses automatic visits). Ask the user for a screenshot and use K.obj" : ""}`);
    if (/just a moment|attention required|access denied|are you (a )?(human|robot)|captcha|verify you are/i.test(inf.title + " " + (inf.chars < 1500 ? inf.start : ""))) die("the site shows a bot check. Don't go round it: ask the user for a screenshot and use K.obj");
    await js("__proof.clean()");
    let marks = [], w = o.width || 390;
    const locate = async () => { const r = []; for (const q of o.find) { const f = await js(`__proof.find(${JSON.stringify(q)})`); if (!f.length) return [q]; r.push(f); } return r; };
    // the heading, else the place where the words run over the fewest lines (not a squeezed table cell), else the first one
    const pick = l => { const a = l[0].find(x => x.h) || l[0].reduce((p, q) => q.lines.length < p.lines.length ? q : p); return l.map((c, i) => i ? c.reduce((p, q) => Math.abs(q.lines[0][1] - a.lines[0][1]) < Math.abs(p.lines[0][1] - a.lines[0][1]) ? q : p) : a); };
    const same = (a, b) => JSON.stringify(a.map(m => m.lines.map(l => l.map(Math.round)))) === JSON.stringify(b.map(m => m.lines.map(l => l.map(Math.round))));
    const settle = async () => { for (let i = 0; i < 12; i++) { await js("__proof.clean()"); const l = await locate(); if (l.some(x => typeof x === "string")) die("the marked words disappeared while the page was loading. Try again, or ask the user for a screenshot"); const m = pick(l), ok = same(m, marks); marks = m; if (ok && i) return; await sleep(350); } die("the page keeps moving: ask the user for a screenshot and use K.obj"); };
    if (o.find.length) {
      let l = await locate();
      if (typeof l[0] === "string" || l.some(x => typeof x === "string")) { const q = l.find(x => typeof x === "string"), near = await js(`__proof.near(${JSON.stringify(q)})`);
        die(`these words are not on the page: "${q}"${inf.pw || inf.chars < 400 ? "\n  (the page looks like a sign-in or an empty page: ask the user for a screenshot)" : ""}${near.length ? "\n  The closest lines there:\n   - " + near.join("\n   - ") : ""}\n  Quote the page exactly, or don't use it as proof.`, 2); }
      marks = pick(l);
      if (!o.width) {                                                       // big enough to read on a phone: the marked words should be about 40 px high letters in an 800 px wide card
        w = Math.max(320, Math.min(560, Math.round(Math.min(...marks.map(m => m.fs)) * 18)));
        if (w !== 390) { await size(w); await sleep(700); await js("__proof.clean()"); l = await locate(); if (l.some(x => typeof x === "string")) { w = 390; await size(w); await sleep(700); l = await locate(); } marks = pick(l); }
      }
      await js(`scrollTo(0, ${Math.max(0, marks[0].lines[0][1] - 400)})`); await sleep(900); await settle();
    } else { await sleep(400); }
    for (let tries = 0; ; tries++) {
    inf = await js("__proof.info()"); const H = Math.round(w * RATIO), all = marks.flatMap(m => m.lines); let y = 0;
    if (all.length) { const a = Math.min(...all.map(l => l[1])), b = Math.max(...all.map(l => l[1] + l[3])); if (b - a > H * .86) die(`the marked words are ${Math.round(b - a)} px high, more than one card (${H}). Quote less, or make two captures`); y = Math.max(0, Math.min(a - (H - (b - a)) * .45, inf.H - H)); if (all.length > 4) console.log(`! ${all.length} marked lines: hard to read in 3 s. Quote fewer words`); }
    y = Math.round(y); const clip = { x: 0, y, width: w, height: H, scale: 1 }, dir = path.join(o.P, "assets", "proof"); fs.mkdirSync(dir, { recursive: true }); const f = path.join(dir, o.name);
    const shot = async (file, fmt) => fs.writeFileSync(file, Buffer.from((await cmd("Page.captureScreenshot", { format: fmt, ...(fmt === "jpeg" ? { quality: 88 } : {}), clip, captureBeyondViewport: true })).data, "base64"));
    await shot(f + ".png", "png");
    if (all.length) { const m = pick(await locate()); if (!same(m, marks)) { if (tries > 3) die("the page moves while the picture is taken: ask the user for a screenshot and use K.obj"); marks = m; await settle(); continue; } }      // the marks must fit the picture that was taken
    await js(`__proof.draw(${JSON.stringify(all)})`); await shot(f + ".check.jpg", "jpeg");
    const u = new URL(inf.url), R = v => Math.round(v * 1e4) / 1e4, d = { url: inf.url, domain: u.hostname.replace(/^www\./, ""), title: inf.title, site: inf.site, published: inf.published, captured: new Date().toISOString().slice(0, 16) + "Z", status, w, h: H,
      marks: marks.map((m, i) => ({ quote: o.find[i], on_page: m.text.trim(), font_px: m.fs, dir: m.dir, lines: m.lines.map(([x, yy, ww, hh]) => [R(x / w), R((yy - y) / H), R(ww / w), R(hh / H)]) })) };
    fs.writeFileSync(f + ".json", JSON.stringify(d, null, 1));
    const src = path.join(dir, "SOURCES.md"), row = `| ${o.name} | ${d.url} | ${d.captured} | ${d.published || ""} | ${(o.find.join(" / ") || "top of the page").replace(/\|/g, "/")} |`;
    const old = fs.existsSync(src) ? fs.readFileSync(src, "utf8").split("\n").filter(l => l && !l.startsWith(`| ${o.name} |`)) : ["| name | page | captured | published | marked words |", "|---|---|---|---|---|"]; fs.writeFileSync(src, [...old, row].join("\n") + "\n");
    console.log(`✓ ${path.relative(process.cwd(), f)}.png  ${w * DSF}x${H * DSF}  ${d.domain}  "${d.title.slice(0, 80)}"${d.published ? "  published " + d.published.slice(0, 10) : ""}\n  look at ${path.relative(process.cwd(), f)}.check.jpg`);
    if (inf.W > w + 8) console.log(`! the page is wider (${inf.W}) than the card (${w}): something at the side is cut. Try --width ${Math.min(1200, inf.W)}, or other words`);
    for (const m of d.marks) console.log(`  marked, ${m.lines.length} line(s), ${Math.round(m.font_px * 800 / w)} px letters in the video: ${m.on_page.slice(0, 160)}`);
    break; }
    ws.close();
  } finally { clearTimeout(watchdog); ch.kill(); await Promise.race([gone, sleep(3000)]); try { fs.rmSync(prof, { recursive: true, force: true, maxRetries: 3 }); } catch {} }
}
main().catch(e => { if (!(e instanceof Stop)) { console.error("✗ " + (e.message || e)); process.exitCode = 1; } }).finally(() => process.exit());
