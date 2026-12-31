#!/usr/bin/env python3
"""Generate a sketch-style Excalidraw file from one JSON diagram spec, and check its layout.

    python3 -I scripts/figure_gen.py SPEC.json [--out DIR] [--check-only]

Render the matching SVG with python3 -I scripts/render.py DIR/<slug>.excalidraw.

SPEC.json (pixels, origin top-left):
  {"slug": "fig-1-example", "title": "...", "alt": "...", "width": 1400, "height": 800,
   "elements": [...], "legend": [{"kind": "manual", "text": "copied by hand"}]}

box    id x y w h label style [fs=16] [valign=middle|top] [dashed] [sw] [color]
       styles: zone-left zone-right zone-neutral build store source person manual ghost note info registry sign
       zone styles (zone-left, zone-right, zone-neutral) are frames drawn behind their contents; list them first.
text   x y text [fs=14] [color=ink|muted|red|blue|green|purple|orange|white] [align=left|center] [w]
badge  x y n            red ellipse labelled "P<n>", placed on the component it refers to
arrow  from to [kind=flow|publish|pull|image|manual|blocked|ghost|sign] [label] [double]
       [from_side/to_side=auto|left|right|top|bottom] [from_at/to_at=0..1] [via=[[x,y],...]]
       [label_dx label_dy | label_pos=[x,y]] [label_fs] [sw]

The checker reports boxes that partly overlap, labels that overflow their box, free text or arrow
labels that hit a box edge, arrows that cross a box that is neither endpoint nor a zone, unknown
arrow endpoints and content off the canvas. Badges are exempt. Errors and warnings exit with status 1.
"""
import json
import os
import random
import sys

CWS = {1: 0.53, 2: 0.55}   # average glyph width / font size: 1 Virgil (sketch), 2 Helvetica (sans)
SANS, SKETCH = 2, 1
LH = 1.25

STYLES = {  # fill, stroke, dashed, zone
    # the left zone is blue, the right zone green; keep each on its side across a set
    "zone-left": ("#edf2ff", "#4263eb", True, True),
    "zone-right": ("#ebfbee", "#37b24d", True, True),
    "zone-neutral": ("#f8f9fa", "#868e96", True, True),
    "build": ("#d0ebff", "#1971c2", False, False),
    "store": ("#fff3bf", "#e67700", False, False),
    "source": ("#e5dbff", "#6741d9", False, False),
    "person": ("#ffe8cc", "#e8590c", False, False),
    "manual": ("#ffe3e3", "#e03131", False, False),
    "ghost": ("transparent", "#868e96", True, False),
    "note": ("#fff5f5", "#e03131", False, False),
    "info": ("#ffffff", "#495057", False, False),
    "registry": ("#c5f6fa", "#0c8599", False, False),
    "sign": ("#f3d9fa", "#9c36b5", False, False),
}
ARROWS = {  # color, dashed, end arrowhead
    "flow": ("#343a40", False, "arrow"),
    "publish": ("#1971c2", False, "arrow"),
    "pull": ("#2f9e44", False, "arrow"),
    "image": ("#1c7ed6", False, "arrow"),
    "manual": ("#e03131", True, "arrow"),
    "blocked": ("#e03131", True, "bar"),
    "ghost": ("#868e96", True, "arrow"),
    "sign": ("#9c36b5", True, "arrow"),
}
TEXT_COLORS = {"ink": "#1e1e1e", "muted": "#495057", "red": "#c92a2a", "blue": "#1971c2",
               "green": "#2b8a3e", "purple": "#7048e8", "orange": "#d9480f", "white": "#ffffff"}


# Helvetica advance widths (em), from the standard AFM metrics, so sans text wraps close to the real width
_HELV = dict(zip("abcdefghijklmnopqrstuvwxyz",
                 [.556, .556, .5, .556, .556, .278, .556, .556, .222, .222, .5, .222, .833, .556, .556, .556, .556,
                  .333, .5, .278, .556, .5, .722, .5, .5, .5]))
_HELV.update(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ",
                 [.667, .667, .722, .722, .667, .611, .778, .722, .278, .5, .667, .556, .833, .722, .778, .667, .778,
                  .722, .667, .611, .722, .667, .944, .667, .667, .611]))
_HELV.update({c: .556 for c in "0123456789#$_"})
_HELV.update({" ": .278, ".": .278, ",": .278, ":": .278, ";": .278, "/": .278, "\\": .278, "!": .278,
              "-": .333, "(": .333, ")": .333, "[": .278, "]": .278, "*": .389, "+": .584, "=": .584, "~": .584,
              "&": .667, "'": .191, '"': .355, "@": 1.015, "%": .889, "<": .584, ">": .584, "?": .556,
              "→": 1.0, "—": 1.0, "–": .556, "’": .222})
BOLD = 1.08    # bold Helvetica runs about 8% wider


def str_w(text, fs, fam=SKETCH, bold=False):
    if fam == SANS:
        w = sum(_HELV.get(c, .6) for c in text) * fs
        return w * BOLD if bold else w
    return len(text) * fs * CWS[fam]


def wrap(label, fs, maxw, fam=SKETCH, bold=False):
    out = []
    for line in str(label).split("\n"):
        words, cur = line.split(" "), ""
        for w in words:
            t = (cur + " " + w).strip()
            if str_w(t, fs, fam, bold) <= maxw or not cur:
                cur = t
            else:
                out.append(cur)
                cur = w
        out.append(cur)
    return out


def tw(lines, fs, fam=SKETCH, bold=False):
    return max(str_w(l, fs, fam, bold) for l in lines)


def th(lines, fs):
    return len(lines) * fs * LH


class Fig:
    def __init__(self, spec):
        self.spec = spec
        self.els = []
        self.boxes = {}
        self.rects = []
        self.issues = []
        self.n = 0
        random.seed(spec.get("seed", 7))

    def nid(self, p):
        self.n += 1
        return f"{p}-{self.n}"

    def base(self, t, x, y, w, h, **kw):
        e = {"id": kw.pop("id"), "type": t, "x": x, "y": y, "width": w, "height": h, "angle": 0,
             "strokeColor": kw.pop("stroke", "#1e1e1e"), "backgroundColor": kw.pop("fill", "transparent"),
             "fillStyle": "solid", "strokeWidth": kw.pop("sw", 2), "strokeStyle": kw.pop("sstyle", "solid"),
             "roughness": 1, "opacity": 100, "groupIds": [], "frameId": None, "roundness": kw.pop("roundness", None),
             "seed": random.randint(1, 2**31 - 1), "version": 3, "versionNonce": random.randint(1, 2**31 - 1),
             "isDeleted": False, "boundElements": [], "updated": 1, "link": None, "locked": False}
        e.update(kw)
        return e

    def text(self, x, y, lines, fs, color, align="left", container=None, w=None, fam=SKETCH, bold=False):
        s = "\n".join(lines)
        width = tw(lines, fs, fam, bold)
        if w is not None and align == "center":
            x = x + (w - width) / 2
        e = self.base("text", x, y, width, th(lines, fs), id=self.nid("t"), stroke=color)
        e.update({"text": s, "fontSize": fs, "fontFamily": fam, "textAlign": align, "verticalAlign": "top",
                  "containerId": container, "originalText": s, "autoResize": True, "lineHeight": LH,
                  "baseline": int(fs)})
        if bold:
            e["customData"] = {"role": "title"}   # Excalidraw has no bold; the SVG renderer draws these bold
        self.els.append(e)
        return e, (x, y, x + width, y + th(lines, fs))

    # ------------------------------------------------------------ elements
    def box(self, d):
        x, y, w, h = d["x"], d["y"], d["w"], d["h"]
        style = d.get("style", "info")
        fill, stroke, dashed, zone = STYLES[style]
        dashed = d.get("dashed", dashed)
        sw = d.get("sw", 2)
        e = self.base("rectangle", x, y, w, h, id=self.nid("r"), stroke=stroke, fill=fill, sw=sw,
                      sstyle="dashed" if dashed else "solid", roundness={"type": 3})
        self.els.append(e)
        info = {"x": x, "y": y, "w": w, "h": h, "style": style, "zone": zone, "el": e, "id": d["id"]}
        self.boxes[d["id"]] = info
        label = d.get("label", "")
        if label:
            self.box_label(d, info, e, label, style, stroke, zone)
        return info

    def box_label(self, d, info, e, label, style, stroke, zone):
        """Zone: coloured title on its outer edge. Note: sans text, left-aligned, wrapped to the box.
        Component: first line is the shape title (larger, black, bold, top-centred); the remaining lines are a
        left-aligned detail block that wraps at the box edge less a PAD buffer. "plain": true keeps one centred block."""
        x, y, w, h = d["x"], d["y"], d["w"], d["h"]
        PAD = d.get("pad", 12)
        fs = d.get("fs", 20 if zone else 16)
        issue = lambda m: self.issues.append(("ERROR", f"label of box '{d['id']}' {m} ({w}x{h})"))
        bind = lambda t, va: (t.__setitem__("verticalAlign", va), e["boundElements"].append({"id": t["id"], "type": "text"}))
        if zone:
            lines = wrap(label, fs, w - 2 * PAD, SANS)
            color = TEXT_COLORS.get(d.get("color"), stroke)
            # the right-hand zone's title is right-aligned to mirror the left zone's
            right = d.get("label_align", "right" if style == "zone-right" else "left") == "right"
            tx = x + w - PAD - tw(lines, fs, SANS) if right else x + PAD
            t, bb = self.text(tx, y + 8, lines, fs, color, "left", e["id"], fam=SANS)
            info["title_bb"] = bb
            bind(t, "top")
            return
        color = TEXT_COLORS.get(d.get("color"), "#1e1e1e")
        if style == "note" or d.get("plain"):
            lines = wrap(label, fs, w - 2 * PAD, SANS)
            if tw(lines, fs, SANS) > w - 2 * PAD + 1 or th(lines, fs) > h - 2 * PAD + 8:
                issue("overflows")
            if style == "note":
                t, _ = self.text(x + PAD, y + PAD - 2, lines, fs, color, "left", e["id"], fam=SANS)
                bind(t, "top")
            else:
                t, _ = self.text(x, y + (h - th(lines, fs)) / 2, lines, fs, color, "center", e["id"], w=w, fam=SANS)
                bind(t, "middle")
            return
        title, _, body = label.partition("\n")
        tfs = d.get("title_fs", fs + 2 if body else fs)
        tl = wrap(title, tfs, w - 2 * PAD, SANS, bold=True)
        if tw(tl, tfs, SANS, True) > w - 2 * PAD + 1:
            issue("title overflows")
        gid = "g-" + d["id"]
        e["groupIds"] = [gid]
        if not body:
            if th(tl, tfs) > h - 8:
                issue("title overflows")
            # a frame that holds other boxes (valign "top") keeps its title at the top; others centre it
            top = d.get("valign") == "top"
            ty = y + PAD - 2 if top else y + (h - th(tl, tfs)) / 2
            t, bb = self.text(x, ty, tl, tfs, color, "center", e["id"], w=w, fam=SANS, bold=True)
            t["groupIds"] = [gid]
            info["title_bb"] = bb
            bind(t, "top" if top else "middle")
            return
        ty = y + PAD - 2
        t, bb = self.text(x, ty, tl, tfs, color, "center", e["id"], w=w, fam=SANS, bold=True)
        t["groupIds"] = [gid]
        info["title_bb"] = bb
        bind(t, "top")
        bl = wrap(body, fs, w - 2 * PAD, SANS)
        by = ty + th(tl, tfs) + 6
        if tw(bl, fs, SANS) > w - 2 * PAD + 1 or by + th(bl, fs) > y + h - PAD + 6:
            issue("detail block overflows")
        b, _ = self.text(x + PAD, by, bl, fs, "#343a40", "left", fam=SANS)
        b["groupIds"] = [gid]

    def badge(self, d):
        x, y = d["x"], d["y"]
        w, h = d.get("w", 50), d.get("h", 32)
        e = self.base("ellipse", x, y, w, h, id=self.nid("b"), stroke="#c92a2a", fill="#ffc9c9", sw=2)
        self.els.append(e)
        lines = [f"P{d['n']}"]
        fs = 17
        t, _ = self.text(x, y + (h - th(lines, fs)) / 2, lines, fs, "#c92a2a", "center", e["id"], w=w)
        t["verticalAlign"] = "middle"
        e["boundElements"].append({"id": t["id"], "type": "text"})

    def side_point(self, b, side, at):
        x, y, w, h = b["x"], b["y"], b["w"], b["h"]
        return {"left": (x, y + h * at), "right": (x + w, y + h * at),
                "top": (x + w * at, y), "bottom": (x + w * at, y + h)}[side]

    def arrow(self, d):
        a, b = self.boxes.get(d["from"]), self.boxes.get(d["to"])
        if not a or not b:
            self.issues.append(("ERROR", f"arrow {d['from']}->{d['to']} has an unknown endpoint"))
            return
        via = d.get("via") or []

        def auto(src, dst_xy):
            cx, cy = src["x"] + src["w"] / 2, src["y"] + src["h"] / 2
            dx, dy = dst_xy[0] - cx, dst_xy[1] - cy
            return ("right" if dx > 0 else "left") if abs(dx) * 0.6 >= abs(dy) else ("bottom" if dy > 0 else "top")

        tgt_c = (b["x"] + b["w"] / 2, b["y"] + b["h"] / 2)
        src_c = (a["x"] + a["w"] / 2, a["y"] + a["h"] / 2)
        fs_ = d.get("from_side", "auto")
        ts_ = d.get("to_side", "auto")
        fs_ = auto(a, via[0] if via else tgt_c) if fs_ == "auto" else fs_
        ts_ = auto(b, via[-1] if via else src_c) if ts_ == "auto" else ts_
        p0 = self.side_point(a, fs_, d.get("from_at", 0.5))
        p1 = self.side_point(b, ts_, d.get("to_at", 0.5))
        pts = [p0] + [tuple(v) for v in via] + [p1]
        color, dashed, head = ARROWS[d.get("kind", "flow")]
        sw = d.get("sw", 2)
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        e = self.base("arrow", pts[0][0], pts[0][1], max(xs) - min(xs), max(ys) - min(ys), id=self.nid("a"),
                      stroke=color, sw=sw, sstyle="dashed" if dashed else "solid", roundness=None)
        e.update({"points": [[p[0] - pts[0][0], p[1] - pts[0][1]] for p in pts], "lastCommittedPoint": None,
                  "startBinding": {"elementId": a["el"]["id"], "focus": 0, "gap": 4},
                  "endBinding": {"elementId": b["el"]["id"], "focus": 0, "gap": 4},
                  "startArrowhead": head if d.get("double") else None, "endArrowhead": head, "elbowed": False})
        self.els.append(e)
        a["el"]["boundElements"].append({"id": e["id"], "type": "arrow"})
        b["el"]["boundElements"].append({"id": e["id"], "type": "arrow"})
        self.rects.append(("arrow", d["from"] + ">" + d["to"], pts, (d["from"], d["to"])))
        if d.get("label"):
            fs = d.get("label_fs", 16)
            lines = d["label"].split("\n")
            if d.get("label_center"):
                # centre the label on a point of its own line, then mask the line under it (a visible break)
                k = d.get("label_seg", 0)
                t = d.get("label_t", 0.5)
                (x0, y0), (x1, y1) = pts[k], pts[k + 1]
                cx, cy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                lw, lh = tw(lines, fs), th(lines, fs)
                lx, ly = cx - lw / 2, cy - lh / 2
                pad = 4
                m = self.base("rectangle", lx - pad, ly - pad / 2, lw + 2 * pad, lh + pad, id=self.nid("m"),
                              stroke="transparent", fill="#ffffff", sw=1)
                m["roughness"] = 0
                self.els.append(m)
            elif "label_pos" in d:
                lx, ly = d["label_pos"]
            else:
                mi = len(pts) // 2
                mx = (pts[mi - 1][0] + pts[mi][0]) / 2 if len(pts) % 2 == 0 else pts[mi][0]
                my = (pts[mi - 1][1] + pts[mi][1]) / 2 if len(pts) % 2 == 0 else pts[mi][1]
                lx = mx - tw(lines, fs) / 2 + d.get("label_dx", 0)
                ly = my - th(lines, fs) - 6 + d.get("label_dy", 0)
            tc = "#c92a2a" if color == "#e03131" else ("#495057" if color == "#343a40" else color)
            _, bb = self.text(lx, ly, lines, fs, tc)
            self.rects.append(("label", d["label"], bb, d["from"] + ">" + d["to"]))

    def free(self, d):
        fs = d.get("fs", 16)
        lines = d["text"].split("\n")
        fam = SANS if d.get("font") == "sans" else SKETCH
        _, bb = self.text(d["x"], d["y"], lines, fs, TEXT_COLORS.get(d.get("color", "muted"), "#495057"),
                          d.get("align", "left"), w=d.get("w"), fam=fam)
        self.rects.append(("text", d.get("id", d["text"][:20]), bb, None))

    # ------------------------------------------------------------ checks
    def check(self):
        bx = [(i, b["x"], b["y"], b["x"] + b["w"], b["y"] + b["h"]) for i, b in self.boxes.items()
              if not i.startswith("_")]

        def inter(a, b):
            return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]

        def contains(o, i):
            return o[0] <= i[0] and o[1] <= i[1] and o[2] >= i[2] and o[3] >= i[3]

        containers = {i for i, b in self.boxes.items() if b["zone"]}
        for i, *a in bx:
            for j, *b in bx:
                if i != j and contains(tuple(a), tuple(b)):
                    containers.add(i)
        for n, (i, *a) in enumerate(bx):
            for j, *b in bx[n + 1:]:
                a_, b_ = tuple(a), tuple(b)
                if inter(a_, b_) and not contains(a_, b_) and not contains(b_, a_):
                    self.issues.append(("ERROR", f"boxes '{i}' and '{j}' partly overlap"))
        # zone titles must not sit under child boxes
        for i, b in self.boxes.items():
            if "title_bb" in b:
                for j, *r in bx:
                    if j != i and inter(b["title_bb"], tuple(r)) and not contains(tuple(r), b["title_bb"]):
                        self.issues.append(("ERROR", f"title of '{i}' is covered by box '{j}'"))
        for kind, name, geom, ends in self.rects:
            if kind in ("text", "label"):
                for i, *r in bx:
                    r = tuple(r)
                    if inter(geom, r) and not contains(r, geom):
                        self.issues.append(("ERROR", f"{kind} '{str(name)[:30]}' overlaps the edge of box '{i}'"))
                    elif inter(geom, r) and contains(r, geom) and i not in containers:
                        self.issues.append(("WARN", f"{kind} '{str(name)[:30]}' sits on top of box '{i}'"))
            if kind == "arrow":
                for k in range(len(geom) - 1):
                    (x0, y0), (x1, y1) = geom[k], geom[k + 1]
                    for i, *r in bx:
                        if i in ends or i in containers:
                            continue
                        for s in range(1, 40):
                            px, py = x0 + (x1 - x0) * s / 40, y0 + (y1 - y0) * s / 40
                            if r[0] + 2 < px < r[2] - 2 and r[1] + 2 < py < r[3] - 2:
                                self.issues.append(("ERROR", f"arrow {name} crosses box '{i}'"))
                                break
        self.check_lines()

    def check_lines(self):
        arrows = [(n, g, e) for k, n, g, e in self.rects if k == "arrow" and not n.startswith("_")]
        titles = [(i, b["title_bb"]) for i, b in self.boxes.items() if "title_bb" in b and not i.startswith("_")]
        for n, g, _ in arrows:
            for i, bb in titles:
                for a in range(len(g) - 1):
                    (x0, y0), (x1, y1) = g[a], g[a + 1]
                    if any(bb[0] - 2 < x0 + (x1 - x0) * k / 60 < bb[2] + 2 and
                           bb[1] - 2 < y0 + (y1 - y0) * k / 60 < bb[3] + 2 for k in range(1, 60)):
                        self.issues.append(("ERROR", f"arrow {n} crosses the title of '{i}'"))
                        break
        for k, name, bb, _ in self.rects:
            if k in ("label", "text"):
                for i, tb in titles:
                    if bb[0] < tb[2] and tb[0] < bb[2] and bb[1] < tb[3] and tb[1] < bb[3]:
                        self.issues.append(("ERROR", f"{k} '{str(name)[:30]}' overlaps the title of '{i}'"))

        def cross(p1, p2, p3, p4):
            def o(a, b, c):
                return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            d1, d2, d3, d4 = o(p3, p4, p1), o(p3, p4, p2), o(p1, p2, p3), o(p1, p2, p4)
            return ((d1 > 0 > d2) or (d1 < 0 < d2)) and ((d3 > 0 > d4) or (d3 < 0 < d4))

        for i, (n1, g1, e1) in enumerate(arrows):
            for n2, g2, e2 in arrows[i + 1:]:
                hit = any(cross(g1[a], g1[a + 1], g2[b], g2[b + 1])
                          for a in range(len(g1) - 1) for b in range(len(g2) - 1))
                if hit:
                    self.issues.append(("WARN", f"arrow {n1} crosses arrow {n2}"))
        for k, name, bb, own in self.rects:
            if k not in ("label", "text"):
                continue
            for n, g, _ in arrows:
                if n == own:
                    continue
                for a in range(len(g) - 1):
                    (x0, y0), (x1, y1) = g[a], g[a + 1]
                    if any(bb[0] + 1 < x0 + (x1 - x0) * s / 40 < bb[2] - 1 and
                           bb[1] + 1 < y0 + (y1 - y0) * s / 40 < bb[3] - 1 for s in range(41)):
                        self.issues.append(("WARN", f"{k} '{str(name)[:30]}' sits on arrow {n}"))
                        break

    # ------------------------------------------------------------ build + write
    def build(self, out_dir):
        sp = self.spec
        badges = []
        for d in sp["elements"]:
            t = d["type"]
            if t == "box":
                self.box(d)
            elif t == "text":
                self.free(d)
            elif t == "arrow":
                self.arrow(d)
            elif t == "badge":
                badges.append(d)
            else:
                self.issues.append(("ERROR", f"unknown element type {t}"))
        for d in badges:          # badges drawn last so they sit on top
            self.badge(d)
        self.check()
        W = sp.get("width") or 0
        H = sp.get("height") or 0
        ext = [(e["x"] + e["width"], e["y"] + e["height"]) for e in self.els if e["type"] != "arrow"]
        for e in self.els:
            if e["type"] == "arrow":
                ext += [(e["x"] + p[0], e["y"] + p[1]) for p in e["points"]]
        cw = max([p[0] for p in ext] + [0]) + 10
        ch = max([p[1] for p in ext] + [0]) + 10
        W, H = W or int(cw), H or int(ch)
        if cw > W + 1 or ch > H + 1:
            self.issues.append(("ERROR", f"content ({int(cw)}x{int(ch)}) exceeds the canvas ({W}x{H})"))
        leg = sp.get("legend")
        if leg:
            ly = H + 10
            self.box({"id": "_legend", "type": "box", "x": 20, "y": ly, "w": W - 40, "h": 56, "style": "info"})
            x = 40
            for it in leg:
                if it["kind"] == "badge":
                    self.badge({"x": x, "y": ly + 13, "n": "#", "w": 44, "h": 30})
                    self.free({"x": x + 54, "y": ly + 18, "text": it["text"], "fs": 16, "color": "ink"})
                    x += 54 + len(it["text"]) * 16 * CWS[SKETCH] + 36
                    continue
                self.boxes["_l1"] = {"x": x, "y": ly + 28, "w": 0, "h": 0, "zone": False, "style": "info", "id": "_l1",
                                     "el": self.base("rectangle", x, ly, 0, 0, id=self.nid("r"))}
                self.boxes["_l2"] = {"x": x + 56, "y": ly + 28, "w": 0, "h": 0, "zone": False, "style": "info", "id": "_l2",
                                     "el": self.base("rectangle", x + 56, ly, 0, 0, id=self.nid("r"))}
                self.arrow({"from": "_l1", "to": "_l2", "kind": it["kind"], "from_side": "right", "to_side": "left"})
                self.rects[-1] = ("legend", "_legend", self.rects[-1][2], None)
                self.els[-1]["startBinding"] = None
                self.els[-1]["endBinding"] = None
                self.free({"x": x + 66, "y": ly + 18, "text": it["text"], "fs": 16, "color": "ink"})
                x += 66 + len(it["text"]) * 16 * CWS[SKETCH] + 36
            if x > W:
                self.issues.append(("ERROR", f"legend is wider ({int(x)}) than the canvas ({W})"))
            H = H + 76
        if out_dir is None or self.issues:
            return W, H
        os.makedirs(out_dir, exist_ok=True)
        slug = sp["slug"]
        doc = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": self.els,
               "appState": {"gridSize": None, "viewBackgroundColor": "#ffffff",
                            "exportWidth": W, "exportHeight": H,
                            "title": sp.get("title", slug), "alt": sp.get("alt", "")},
               "files": {}}
        ids = [e["id"] for e in self.els]
        assert len(ids) == len(set(ids)), "duplicate element ids"
        with open(os.path.join(out_dir, slug + ".excalidraw"), "w") as f:
            json.dump(doc, f, indent=1)
        return W, H


def mirror(sp):
    """Flip a spec left-to-right so its zones swap sides. Free text with "fixed": true stays put."""
    W = sp["width"]
    flip = {"left": "right", "right": "left"}
    out = []
    for d in sp["elements"]:
        d = dict(d)
        t = d["type"]
        if d.get("fixed") and t != "arrow":
            out.append(d)
            continue
        if t == "box":
            d["x"] = W - d["x"] - d["w"]
        elif t == "badge":
            d["x"] = W - d["x"] - d.get("w", 50)
        elif t == "text" and not d.get("fixed"):
            lines = d["text"].split("\n")
            fam = SANS if d.get("font") == "sans" else SKETCH
            d["x"] = W - d["x"] - (d.get("w") or tw(lines, d.get("fs", 16), fam))
        elif t == "arrow":
            for end in ("from", "to"):
                side = d.get(end + "_side", "auto")
                if side in flip:
                    d[end + "_side"] = flip[side]
                elif side in ("top", "bottom") and end + "_at" in d:
                    d[end + "_at"] = round(1 - d[end + "_at"], 4)
            if d.get("via"):
                d["via"] = [[W - x, y] for x, y in d["via"]]
            if "label_pos" in d:
                lines = d["label"].split("\n")
                lx, ly = d["label_pos"]
                d["label_pos"] = [W - lx - tw(lines, d.get("label_fs", 16)), ly]
            if "label_dx" in d:
                d["label_dx"] = -d["label_dx"]
        out.append(d)
    sp = dict(sp)
    sp["elements"] = out
    return sp


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0
    with open(argv[1]) as f:
        spec = json.load(f)
    slug = spec.get("slug")
    if not isinstance(slug, str) or not slug or os.path.basename(slug) != slug or slug in (".", ".."):
        sys.exit("Use a nonempty slug without a directory path")
    out = os.path.dirname(argv[1]) or "."
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]
    if spec.get("mirror"):
        spec = mirror(spec)
    fig = Fig(spec)
    W, H = fig.build(None if "--check-only" in argv else out)
    errs = [m for lv, m in fig.issues if lv == "ERROR"]
    for lv, m in fig.issues:
        print(f"{lv}: {m}")
    print(f"{spec['slug']}: {len(fig.els)} elements, canvas {W}x{H}, {len(errs)} errors, "
          f"{len(fig.issues) - len(errs)} warnings")
    return 1 if fig.issues else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
