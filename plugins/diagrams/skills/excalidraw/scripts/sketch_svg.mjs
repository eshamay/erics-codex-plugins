// Render an .excalidraw file to a sketch-style SVG, using roughjs (the library Excalidraw itself
// draws with) and each element's own seed, roughness, stroke and fill.
//
// Run via render.py to prepare Rough.js and Virgil in a temporary directory.
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const rough = require("roughjs/bundled/rough.cjs.js");

const args = process.argv.slice(2);
if (!args[0]?.endsWith(".excalidraw")) {
  console.error("usage: node sketch_svg.mjs FILE.excalidraw [--font FILE] [--out FILE]");
  process.exit(2);
}
const inFile = args[0];
const opt = (name, dflt) => (args.includes(name) ? args[args.indexOf(name) + 1] : dflt);
const fontFile = opt("--font", new URL("./node_modules/@excalidraw/excalidraw/dist/excalidraw-assets/Virgil.woff2", import.meta.url));
const outFile = opt("--out", inFile.replace(/\.excalidraw$/, ".svg"));

const doc = JSON.parse(fs.readFileSync(inFile, "utf8"));
const els = doc.elements.filter((e) => !e.isDeleted);
const W = doc.appState.exportWidth;
const H = doc.appState.exportHeight;
const gen = rough.generator();
// fontFamily 1 = Virgil (hand-drawn, embedded below); 2 = Helvetica (Excalidraw "Normal", system font)
const SKETCH = "Virgil, 'Segoe Print', 'Comic Sans MS', cursive";
const SANS = "Helvetica, Arial, sans-serif";

const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const out = [];

function opts(e, extra = {}) {
  const dashed = e.strokeStyle !== "solid";
  // Excalidraw lowers roughness on small shapes so they stay legible
  const minSide = Math.min(Math.abs(e.width) || 999, Math.abs(e.height) || 999);
  const r = e.type === "arrow" ? e.roughness : minSide < 30 ? e.roughness * 0.5 : e.roughness;
  return {
    seed: e.seed % 2147483647 || 1,
    roughness: r,
    bowing: 1,
    stroke: e.strokeColor,
    strokeWidth: dashed ? e.strokeWidth + 0.5 : e.strokeWidth,
    fill: e.backgroundColor === "transparent" ? undefined : e.backgroundColor,
    fillStyle: e.fillStyle,
    disableMultiStroke: dashed,
    preserveVertices: e.type === "arrow",
    ...extra,
  };
}

function emit(drawable, e) {
  const dashed = e.strokeStyle === "dashed" ? ' stroke-dasharray="12 8"' : e.strokeStyle === "dotted" ? ' stroke-dasharray="3 6"' : "";
  for (const p of gen.toPaths(drawable)) {
    const isStroke = p.fill === "none" || !p.fill;
    out.push(
      `<path d="${p.d}" stroke="${p.stroke}" stroke-width="${p.strokeWidth}" fill="${p.fill || "none"}"` +
        ` stroke-linecap="round" stroke-linejoin="round"${isStroke ? dashed : ""}/>`
    );
  }
}

function roundRect(x, y, w, h) {
  const r = Math.min(16, w / 4, h / 4);
  return `M ${x + r} ${y} L ${x + w - r} ${y} Q ${x + w} ${y} ${x + w} ${y + r} L ${x + w} ${y + h - r} ` +
    `Q ${x + w} ${y + h} ${x + w - r} ${y + h} L ${x + r} ${y + h} Q ${x} ${y + h} ${x} ${y + h - r} ` +
    `L ${x} ${y + r} Q ${x} ${y} ${x + r} ${y} Z`;
}

function arrowhead(e, pts, atEnd, kind) {
  const [p, q] = atEnd ? [pts[pts.length - 2], pts[pts.length - 1]] : [pts[1], pts[0]];
  const ang = Math.atan2(q[1] - p[1], q[0] - p[0]);
  const len = 14 + e.strokeWidth * 2;
  const solid = { ...e, strokeStyle: "solid" };
  if (kind === "bar") {
    const a = ang + Math.PI / 2;
    const l = 11;
    emit(gen.line(q[0] + Math.cos(a) * l, q[1] + Math.sin(a) * l, q[0] - Math.cos(a) * l, q[1] - Math.sin(a) * l, opts(solid)), solid);
    // an X next to the bar marks "no path"
    const cx = q[0] - Math.cos(ang) * 16, cy = q[1] - Math.sin(ang) * 16, s = 7;
    emit(gen.line(cx - s, cy - s, cx + s, cy + s, opts(solid, { strokeWidth: 3 })), solid);
    emit(gen.line(cx - s, cy + s, cx + s, cy - s, opts(solid, { strokeWidth: 3 })), solid);
    return;
  }
  for (const s of [-1, 1]) {
    const a = ang + Math.PI + s * 0.45;
    emit(gen.line(q[0], q[1], q[0] + Math.cos(a) * len, q[1] + Math.sin(a) * len, opts(solid)), solid);
  }
}

for (const e of els) {
  if (e.type === "rectangle") {
    if (e.width === 0 || e.height === 0) continue;
    const d = e.roundness ? roundRect(e.x, e.y, e.width, e.height) : null;
    emit(d ? gen.path(d, opts(e)) : gen.rectangle(e.x, e.y, e.width, e.height, opts(e)), e);
  } else if (e.type === "ellipse") {
    emit(gen.ellipse(e.x + e.width / 2, e.y + e.height / 2, e.width, e.height, opts(e)), e);
  } else if (e.type === "arrow") {
    const pts = e.points.map((p) => [e.x + p[0], e.y + p[1]]);
    emit(gen.linearPath(pts, opts(e, { fill: undefined })), e);
    if (e.endArrowhead) arrowhead(e, pts, true, e.endArrowhead);
    if (e.startArrowhead) arrowhead(e, pts, false, e.startArrowhead);
  } else if (e.type === "text") {
    const lines = e.text.split("\n");
    const lh = e.fontSize * (e.lineHeight || 1.25);
    const anchor = { left: "start", center: "middle", right: "end" }[e.textAlign] || "start";
    const ax = e.textAlign === "center" ? e.x + e.width / 2 : e.textAlign === "right" ? e.x + e.width : e.x;
    const tsp = lines
      .map((l, i) => `<tspan x="${ax.toFixed(1)}" dy="${i === 0 ? 0 : lh.toFixed(1)}">${esc(l)}</tspan>`)
      .join("");
    out.push(
      `<text x="${ax.toFixed(1)}" y="${(e.y + e.fontSize * 0.98).toFixed(1)}" font-family="${e.fontFamily === 2 ? SANS : SKETCH}" ` +
        `font-size="${e.fontSize}"${e.customData?.role === "title" ? ' font-weight="bold"' : ""} fill="${e.strokeColor}" text-anchor="${anchor}">${tsp}</text>`
    );
  }
}

const b64 = fs.readFileSync(fontFile).toString("base64");
const fontCss = `<style>@font-face{font-family:Virgil;src:url(data:font/woff2;base64,${b64}) format("woff2");}</style>`;
const title = esc(doc.appState.title || path.basename(inFile));
const alt = esc(doc.appState.alt || title);
const svg =
  `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="${alt}">` +
  `<title>${title}</title><defs>${fontCss}</defs><rect width="${W}" height="${H}" fill="#ffffff"/>` +
  out.join("") +
  `</svg>\n`;
fs.writeFileSync(outFile, svg);
console.log(`wrote ${outFile} (${W}x${H}, ${els.length} elements, ${Math.round(svg.length / 1024)} KB)`);
