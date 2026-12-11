"""Hand-drawn (Excalidraw-style) diagrams: one spec in, a .excalidraw file and a sketchy .svg out.

Usage: python3 sketch.py spec.json        -> writes <spec stem>.excalidraw and <spec stem>.svg beside it

Spec format (coordinates in pixels, y grows downward; ids are optional except where arrows refer to them):
{
  "elements": [
    {"type": "box", "id": "tap", "x": 0, "y": 0, "text": "Tap = P", "color": "blue", "shape": "rectangle"},
    {"type": "box", "id": "bucket", "x": 0, "y": 140, "text": "Bucket\\nlevel = ΔT", "color": "orange", "shape": "ellipse"},
    {"type": "arrow", "from": "tap", "to": "bucket", "label": "heat in"},
    {"type": "text", "x": 220, "y": 150, "text": "wider bucket = bigger C\\nfills slower", "size": 16, "color": "grey"},
    {"type": "plot", "x": 0, "y": 300, "w": 360, "h": 180, "xrange": [0, 100], "yrange": [0, 1.1],
     "xlabel": "t (min)", "ylabel": "ΔT / ΔT final",
     "series": [{"points": [[0, 0], [20, 0.63], [100, 1]], "label": "τ = 20 min", "color": "blue"}],
     "marks": [{"x": 20, "y": 0.63, "label": "63 % at t = τ"}]}
  ]
}
box: shape rectangle | ellipse | diamond; color blue | orange | green | red | violet | yellow | grey | black;
optional w, h, size (font px). Series take "dashed": true. Text, boxes, plots and images must not overlap (checked).
Import it too: Board().box(...), .text(...), .arrow(...), .plot(...), .image(...), then .save(stem) or .svg().
"""
import base64, html, json, math, os, random, sys

PALETTE = {  # Excalidraw's open-color stroke / fill pairs
    "blue": ("#1971c2", "#a5d8ff"), "orange": ("#e8590c", "#ffd8a8"), "green": ("#2f9e44", "#b2f2bb"),
    "red": ("#e03131", "#ffc9c9"), "violet": ("#6741d9", "#d0bfff"), "yellow": ("#f08c00", "#ffec99"),
    "grey": ("#495057", "#e9ecef"), "black": ("#1e1e1e", "#ffffff"), "paper": ("#1e1e1e", "#fff9db"),
}
FONT = "Excalifont, Virgil, 'Chalkboard SE', 'Comic Sans MS', 'Segoe Print', cursive"
CHAR_W = 0.6  # average glyph width as a fraction of font size, for a handwriting font
FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts")
# Excalifont subsets and their unicode ranges, from excalidraw packages/excalidraw/fonts/Excalifont/index.ts
EXCALIFONT = [
    ("a88b72a24fb54c9f94e3b5fdaa7481c9", "20-7e,a0-a3,a5-a6,a8-ab,ad-b1,b4,b6-b8,ba-ff,131,152-153,2bc,2c6,2da,2dc,304,308,"
     "2013-2014,2018-201a,201c-201e,2020,2022,2024-2026,2030,2039-203a,20ac,2122,2212"),
    ("be310b9bcd4f1a43f571c46df7809174", "100-130,132-137,139-149,14c-151,154-17e,192,1fc-1ff,218-21b,237,1e80-1e85,1ef2-1ef3,2113"),
    ("b9dcf9d2e50a1eaf42fc664b50a3fd0d", "400-45f,490-491,2116"),
    ("41b173a47b57366892116a575a43e2b6", "37e,384-38a,38c,38e-393,395-3a1,3a3-3a8,3aa-3cf,3d7"),
    ("3f2c5db56cc93c5a6873b1361d730c16", "2c7,2d8-2d9,2db,2dd,302,306-307,30a-30c,326-328,212e,2211,fb01-fb02"),
    ("349fac6ca4700ffec595a7150a0d1e1d", "462-463,472-475,4d8-4d9,4e2-4e3,4e6-4e9,4ee-4ef"),
    ("623ccf21b21ef6b3a0d87738f77eb071", "300-301,303"),
]


def font_css(text):
    """@font-face rules embedding only the Excalifont subsets that `text` uses (empty if the fonts are missing).
    Embedded as data URLs so the SVG keeps its font when shown as an image (GitHub, the mind map, <img>)."""
    used, rules = {ord(c) for c in text}, []
    for h, ranges in EXCALIFONT:
        spans = [tuple(int(v, 16) for v in (r.split("-") * 2)[:2]) for r in ranges.split(",")]
        path = os.path.join(FONT_DIR, f"Excalifont-Regular-{h}.woff2")
        if any(lo <= c <= hi for c in used for lo, hi in spans) and os.path.exists(path):
            data = base64.b64encode(open(path, "rb").read()).decode()
            rng = ",".join("U+" + r for r in ranges.split(","))
            rules.append(f"@font-face{{font-family:Excalifont;src:url(data:font/woff2;base64,{data}) format('woff2');unicode-range:{rng}}}")
    return "".join(rules)


class Board:
    def __init__(self, seed=7):
        self.rnd, self.els, self.files, self.ids = random.Random(seed), [], {}, {}

    # ---------- Excalidraw elements ----------
    def _base(self, kind, x, y, w, h, stroke, fill="transparent", **kw):
        n = len(self.els)
        e = dict(id=kw.pop("id", None) or f"{kind}{n}", type=kind, x=x, y=y, width=w, height=h, angle=0,
                 strokeColor=stroke, backgroundColor=fill, fillStyle="solid", strokeWidth=kw.pop("strokeWidth", 2),
                 strokeStyle=kw.pop("strokeStyle", "solid"), roughness=1, opacity=100, groupIds=[], frameId=None,
                 roundness=kw.pop("roundness", None), seed=self.rnd.randint(1, 2**31), versionNonce=self.rnd.randint(1, 2**31),
                 version=1, isDeleted=False, boundElements=[], updated=1, link=None, locked=False, **kw)
        self.els.append(e)
        self.ids[e["id"]] = e
        return e

    def _text_el(self, x, y, text, size, color, container=None, align="left"):
        lines = text.split("\n")
        w, h = max(len(s) for s in lines) * size * CHAR_W, len(lines) * size * 1.25
        return self._base("text", x, y, w, h, color, text=text, originalText=text, fontSize=size, fontFamily=5,
                          textAlign=align, verticalAlign="middle", containerId=container, lineHeight=1.25, autoResize=True)

    def box(self, x, y, text, color="blue", shape="rectangle", w=None, h=None, size=18, id=None, bold=False):
        stroke, fill = PALETTE[color]
        lines = text.split("\n")
        tw, th = max(len(s) for s in lines) * size * CHAR_W, len(lines) * size * 1.25
        pad = 1.45 if shape != "rectangle" else 1.0  # ellipses and diamonds need room in the corners
        w = w or tw * pad + 36
        h = h or th * pad + 24
        b = self._base(shape, x, y, w, h, stroke, fill, id=id, strokeWidth=3 if bold else 2,
                       roundness={"type": 3} if shape == "rectangle" else {"type": 2} if shape == "ellipse" else None)
        t = self._text_el(x + (w - tw) / 2, y + (h - th) / 2, text, size, stroke, container=b["id"], align="center")
        b["boundElements"].append({"type": "text", "id": t["id"]})
        return b

    def text(self, x, y, text, size=16, color="black", id=None):
        t = self._text_el(x, y, text, size, PALETTE[color][0])
        if id:
            self.ids[id] = t
        return t

    def _edge(self, b, tx, ty):
        """Point where the ray from b's centre towards (tx, ty) leaves b's bounding shape."""
        cx, cy, hw, hh = b["x"] + b["width"] / 2, b["y"] + b["height"] / 2, b["width"] / 2, b["height"] / 2
        dx, dy = tx - cx, ty - cy
        if dx == dy == 0:
            return cx, cy
        if b["type"] == "ellipse":
            k = 1 / math.sqrt((dx / hw) ** 2 + (dy / hh) ** 2)
        elif b["type"] == "diamond":
            k = 1 / (abs(dx) / hw + abs(dy) / hh)
        else:
            k = min(hw / abs(dx) if dx else 1e9, hh / abs(dy) if dy else 1e9)
        return cx + dx * k, cy + dy * k

    def arrow(self, a, b, label="", color="grey", dashed=False, gap=6, sides=False):
        """Arrow between two elements (or ids). sides=True attaches to the facing left/right edges, as in a tree."""
        a, b = (self.ids[v] if isinstance(v, str) else v for v in (a, b))
        ac = (a["x"] + a["width"] / 2, a["y"] + a["height"] / 2)
        bc = (b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
        if sides:
            right = bc[0] > ac[0]
            x1, y1 = (a["x"] + a["width"] if right else a["x"]), ac[1]
            x2, y2 = (b["x"] if right else b["x"] + b["width"]), bc[1]
        else:
            x1, y1 = self._edge(a, *bc)
            x2, y2 = self._edge(b, *ac)
        d = math.hypot(x2 - x1, y2 - y1) or 1
        x1, y1 = x1 + (x2 - x1) / d * gap, y1 + (y2 - y1) / d * gap
        x2, y2 = x2 - (x2 - x1) / d * gap, y2 - (y2 - y1) / d * gap
        e = self._base("arrow", x1, y1, x2 - x1, y2 - y1, PALETTE[color][0], strokeStyle="dashed" if dashed else "solid",
                       roundness={"type": 2}, points=[[0, 0], [x2 - x1, y2 - y1]], lastCommittedPoint=None,
                       startBinding={"elementId": a["id"], "focus": 0, "gap": gap},
                       endBinding={"elementId": b["id"], "focus": 0, "gap": gap}, startArrowhead=None, endArrowhead="arrow")
        a["boundElements"].append({"type": "arrow", "id": e["id"]})
        b["boundElements"].append({"type": "arrow", "id": e["id"]})
        if label:
            t = self._text_el(0, 0, label, 14, PALETTE[color][0], container=e["id"], align="center")
            t["x"], t["y"] = (x1 + x2) / 2 - t["width"] / 2, (y1 + y2) / 2 - t["height"] / 2
            e["boundElements"].append({"type": "text", "id": t["id"]})
        return e

    def line(self, pts, color="black", dashed=False, width=2, arrow_end=False):
        x0, y0 = pts[0]
        rel = [[px - x0, py - y0] for px, py in pts]
        xs, ys = [p[0] for p in rel], [p[1] for p in rel]
        kind = "arrow" if arrow_end else "line"
        extra = dict(startBinding=None, endBinding=None, startArrowhead=None, endArrowhead="arrow") if arrow_end else {}
        return self._base(kind, x0, y0, max(xs) - min(xs), max(ys) - min(ys), PALETTE[color][0], strokeWidth=width,
                          strokeStyle="dashed" if dashed else "solid", points=rel, lastCommittedPoint=None, **extra)

    def plot(self, x, y, w, h, series, xrange, yrange, xlabel="", ylabel="", marks=(), xticks=None, yticks=None):
        """Axes, ticks, labelled curves and marked points, in data units. Returns the plot's bounding box."""
        (x0, x1), (y0, y1) = xrange, yrange
        px = lambda v: x + (v - x0) / (x1 - x0) * w
        py = lambda v: y + h - (v - y0) / (y1 - y0) * h
        start = len(self.els)
        self.line([(x, y + h), (x + w + 14, y + h)], arrow_end=True)
        self.line([(x, y + h), (x, y - 14)], arrow_end=True)
        fmt = lambda v: f"{v:g}"
        for v in xticks if xticks is not None else (x0, (x0 + x1) / 2, x1):
            self.line([(px(v), y + h), (px(v), y + h + 5)], width=1)
            self.text(px(v) - len(fmt(v)) * 4, y + h + 8, fmt(v), size=13, color="grey")
        for v in yticks if yticks is not None else (y0, (y0 + y1) / 2, y1):
            self.line([(x - 5, py(v)), (x, py(v))], width=1)
            self.text(x - 12 - len(fmt(v)) * 8, py(v) - 8, fmt(v), size=13, color="grey")
        if xlabel:
            self.text(x + w - len(xlabel) * 9, y + h + 28, xlabel, size=15)
        if ylabel:
            self.text(x + 8, y - 34, ylabel, size=15)
        for s in series:
            pts = [(px(a), py(b)) for a, b in s["points"]]
            self.line(pts, color=s.get("color", "blue"), dashed=s.get("dashed", False), width=2)
            if s.get("label"):
                lx, ly = pts[-1]
                self.text(min(lx + 6, x + w - len(s["label"]) * 8.4), ly - 22, s["label"], size=14, color=s.get("color", "blue"))
        for m in marks:
            cx, cy = px(m["x"]), py(m["y"])
            self._base("ellipse", cx - 4, cy - 4, 8, 8, "#1e1e1e", "#1e1e1e", roundness={"type": 2})
            if m.get("label"):
                self.text(cx + 8, cy + 4, m["label"], size=13, color="black")
        bx = (x - 60, y - 40, w + 80, h + 90)
        for e in self.els[start:]:
            e["_plot"] = True  # parts of one plot may touch each other; the overlap check treats the plot as one shape
        self._extra_boxes = getattr(self, "_extra_boxes", []) + [("plot%d" % start, *bx)]
        return bx

    def image(self, x, y, w, h, svg_bytes, fid):
        self.files[fid] = {"mimeType": "image/svg+xml", "id": fid, "created": 1,
                           "dataURL": "data:image/svg+xml;base64," + base64.b64encode(svg_bytes).decode()}
        return self._base("image", x, y, w, h, "transparent", status="saved", fileId=fid, scale=[1, 1], crop=None, id="img_" + fid)

    # ---------- checks and output ----------
    def overlaps(self):
        shapes = [(e["id"], e["x"], e["y"], e["width"], e["height"]) for e in self.els
                  if not e.get("_plot") and (e["type"] in ("rectangle", "ellipse", "diamond", "image")
                                             or (e["type"] == "text" and not e["containerId"]))]
        shapes += getattr(self, "_extra_boxes", [])
        return [(a[0], b[0]) for i, a in enumerate(shapes) for b in shapes[i + 1:]
                if a[1] < b[1] + b[3] and b[1] < a[1] + a[3] and a[2] < b[2] + b[4] and b[2] < a[2] + a[4]]

    def excalidraw(self):
        clean = [{k: v for k, v in e.items() if not k.startswith("_")} for e in self.els]
        return {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": clean,
                "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": self.files}

    def svg(self, margin=24):
        r = random.Random(11)
        # Lines and arrows are bounded by their points: their x, y is the first point, not the top-left corner.
        xs = [v for e in self.els if "points" not in e for v in (e["x"], e["x"] + e["width"])]
        ys = [v for e in self.els if "points" not in e for v in (e["y"], e["y"] + e["height"])]
        for e in self.els:
            if "points" in e:
                xs += [e["x"] + p[0] for p in e["points"]]
                ys += [e["y"] + p[1] for p in e["points"]]
        x0, y0 = min(xs) - margin, min(ys) - margin
        W, H = max(xs) - min(xs) + 2 * margin, max(ys) - min(ys) + 2 * margin
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.0f} {y0:.0f} {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}">',
               f'<rect x="{x0:.0f}" y="{y0:.0f}" width="{W:.0f}" height="{H:.0f}" fill="#ffffff"/>']
        css = font_css("".join(e["text"] for e in self.els if e["type"] == "text"))
        if css:
            out.insert(1, f"<defs><style>{css}</style></defs>")
        texts = []
        for e in self.els:
            k = e["type"]
            if k in ("rectangle", "ellipse", "diamond"):
                out.append(_shape_svg(e, r))
            elif k == "image":
                out.append(f'<image href="{self.files[e["fileId"]]["dataURL"]}" x="{e["x"]:.1f}" y="{e["y"]:.1f}" '
                           f'width="{e["width"]:.1f}" height="{e["height"]:.1f}"/>')
            elif k in ("line", "arrow"):
                out.append(_path_svg(e, r))
            elif k == "text":
                texts.append(e)
        for t in texts:  # text last, so it sits above lines; arrow labels get a paper-coloured backing
            container = self.ids.get(t["containerId"]) if t["containerId"] else None
            if container is not None and container["type"] == "arrow":
                out.append(f'<rect x="{t["x"] - 4:.1f}" y="{t["y"] - 2:.1f}" width="{t["width"] + 8:.1f}" '
                           f'height="{t["height"] + 4:.1f}" fill="#ffffff" rx="4"/>')
            out.append(_text_svg(t))
        out.append("</svg>")
        return "\n".join(out)

    def save(self, stem):
        bad = self.overlaps()
        assert not bad, f"overlapping elements: {bad}"
        json.dump(self.excalidraw(), open(stem + ".excalidraw", "w"), ensure_ascii=False, indent=1)
        open(stem + ".svg", "w").write(self.svg())


# ---------- sketchy SVG drawing: a port of rough.js (MIT, Preet Shihn) with Excalidraw's settings ----------
# rough.js src/renderer.ts (_line, _doubleLine, _curve, _curveWithOffset, _bezierTo, ellipse, solidFillPolygon)
# and Excalidraw packages/element/src/shape.ts (generateRoughOptions, rounded-rectangle path, getCornerRadius).
class Rough:
    """rough.js generator for one element: same defaults, same seeded LCG, so a seed gives a stable drawing."""

    def __init__(self, seed, roughness=1.0, preserve=True, multi=True, curve_fitting=0.95):
        self.seed, self.roughness, self.preserve, self.multi = seed or 1, roughness, preserve, multi
        self.max_off, self.bowing, self.curve_fitting, self.steps, self.tightness = 2, 1, curve_fitting, 9, 0

    def rand(self):  # rough.js math.ts Random: Park-Miller with Math.imul
        self.seed = ((48271 * self.seed + 2**31) % 2**32) - 2**31
        return ((2**31 - 1) & self.seed) / 2**31

    def off(self, lo, hi, gain=1.0):
        return self.roughness * gain * (self.rand() * (hi - lo) + lo)

    def opt(self, x, gain=1.0):
        return self.off(-x, x, gain)

    def line(self, x1, y1, x2, y2, overlay):
        length = math.hypot(x2 - x1, y2 - y1)
        gain = 1 if length < 200 else 0.4 if length > 500 else -0.0016668 * length + 1.233334
        offset = self.max_off if self.max_off ** 2 * 100 <= length ** 2 else length / 10
        half = offset / 2
        diverge = 0.2 + self.rand() * 0.2
        mx = self.opt(self.bowing * self.max_off * (y2 - y1) / 200, gain)
        my = self.opt(self.bowing * self.max_off * (x1 - x2) / 200, gain)
        r = (lambda: self.opt(half, gain)) if overlay else (lambda: self.opt(offset, gain))
        keep = (lambda: 0) if self.preserve else r
        ops = [("M", x1 + keep(), y1 + keep())]
        ops.append(("C", mx + x1 + (x2 - x1) * diverge + r(), my + y1 + (y2 - y1) * diverge + r(),
                    mx + x1 + 2 * (x2 - x1) * diverge + r(), my + y1 + 2 * (y2 - y1) * diverge + r(),
                    x2 + keep(), y2 + keep()))
        return ops

    def double_line(self, x1, y1, x2, y2):
        ops = self.line(x1, y1, x2, y2, False)
        return ops + self.line(x1, y1, x2, y2, True) if self.multi else ops

    def polygon(self, pts):
        return [op for i in range(len(pts)) for op in self.double_line(*pts[i], *pts[(i + 1) % len(pts)])]

    def linear(self, pts):
        return [op for i in range(len(pts) - 1) for op in self.double_line(*pts[i], *pts[i + 1])]

    def _curve(self, pts):
        if len(pts) > 3:
            s, ops = 1 - self.tightness, [("M", *pts[1])]
            for i in range(1, len(pts) - 2):
                p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
                ops.append(("C", p1[0] + s * (p2[0] - p0[0]) / 6, p1[1] + s * (p2[1] - p0[1]) / 6,
                            p2[0] + s * (p1[0] - p3[0]) / 6, p2[1] + s * (p1[1] - p3[1]) / 6, *p2))
            return ops
        if len(pts) == 3:
            return [("M", *pts[1]), ("C", *pts[1], *pts[2], *pts[2])]
        return self.line(*pts[0], *pts[1], True) if len(pts) == 2 else []

    def _curve_offset(self, pts, o):
        j = lambda p: (p[0] + self.opt(o), p[1] + self.opt(o))
        ps = [j(pts[0]), j(pts[0])] + [j(p) for p in pts[1:]] + [j(pts[-1])]
        return self._curve(ps)

    def curve(self, pts):
        ops = self._curve_offset(pts, 1 + self.roughness * 0.2)
        if self.multi:
            twin = Rough(self.seed + 1, self.roughness, self.preserve)
            ops += twin._curve_offset(pts, 1.5 * (1 + self.roughness * 0.22))
        return ops

    def bezier(self, cur, x1, y1, x2, y2, x, y):
        ops, ros = [], (self.max_off, self.max_off + 0.3)
        for i in range(2 if self.multi else 1):
            k = 0 if self.preserve or i == 0 else self.opt(ros[0])
            ops.append(("M", cur[0] + k, cur[1] + (0 if self.preserve or i == 0 else self.opt(ros[0]))))
            fx, fy = (x, y) if self.preserve else (x + self.opt(ros[i]), y + self.opt(ros[i]))
            ops.append(("C", x1 + self.opt(ros[i]), y1 + self.opt(ros[i]), x2 + self.opt(ros[i]), y2 + self.opt(ros[i]), fx, fy))
        return ops

    def rounded_rect(self, x, y, w, h, r):
        """Excalidraw's rounded-rectangle path (M, L and Q segments; Q raised to C as rough.js normalises it)."""
        segs = [("L", w - r, 0), ("Q", w, 0, w, r), ("L", w, h - r), ("Q", w, h, w - r, h),
                ("L", r, h), ("Q", 0, h, 0, h - r), ("L", 0, r), ("Q", 0, 0, r, 0)]
        cur, ops = (x + r, y), []
        for seg in segs:
            if seg[0] == "L":
                nxt = (x + seg[1], y + seg[2])
                ops += self.double_line(*cur, *nxt)
            else:
                qx, qy, nxt = x + seg[1], y + seg[2], (x + seg[3], y + seg[4])
                ops += self.bezier(cur, cur[0] + 2 / 3 * (qx - cur[0]), cur[1] + 2 / 3 * (qy - cur[1]),
                                   nxt[0] + 2 / 3 * (qx - nxt[0]), nxt[1] + 2 / 3 * (qy - nxt[1]), *nxt)
            cur = nxt
        return ops

    def ellipse(self, cx, cy, w, h):
        psq = math.sqrt(math.pi * 2 * math.sqrt(((w / 2) ** 2 + (h / 2) ** 2) / 2))
        n = math.ceil(max(self.steps, self.steps / math.sqrt(200) * psq))
        inc = 2 * math.pi / n
        rx, ry = abs(w / 2), abs(h / 2)
        rx += self.opt(rx * (1 - self.curve_fitting))
        ry += self.opt(ry * (1 - self.curve_fitting))
        allp, core = self._ellipse_pts(inc, cx, cy, rx, ry, 1, inc * self.off(0.1, self.off(0.4, 1)))
        ops = self._curve(allp)
        if self.multi:
            ops += self._curve(self._ellipse_pts(inc, cx, cy, rx, ry, 1.5, 0)[0])
        return ops, core

    def _ellipse_pts(self, inc, cx, cy, rx, ry, o, overlap):
        rad = self.opt(0.5) - math.pi / 2
        p = lambda a, k=1.0: (self.opt(o) + cx + k * rx * math.cos(a), self.opt(o) + cy + k * ry * math.sin(a))
        allp, core, a = [p(rad - inc, 0.9)], [], rad
        while a < 2 * math.pi + rad - 0.01:
            core.append(p(a))
            allp.append(core[-1])
            a += inc
        allp += [p(rad + 2 * math.pi + overlap * 0.5), p(rad + overlap, 0.98), p(rad + overlap * 0.5, 0.9)]
        return allp, core

    def fill_polygon(self, pts):  # rough.js solidFillPolygon: the fill is jittered too
        return [("M" if i == 0 else "L", px + self.opt(self.max_off), py + self.opt(self.max_off)) for i, (px, py) in enumerate(pts)]


def _d(ops):
    return " ".join(op[0] + " ".join(f"{v:.2f}" for v in op[1:]) for op in ops)


def _rough_for(e, **kw):
    w, h = e["width"], e["height"]
    lo, hi = min(abs(w), abs(h)), max(abs(w), abs(h))
    roughness = e.get("roughness", 1)
    linear = e["type"] in ("line", "arrow")
    if not ((lo >= 20 and hi >= 50) or (lo >= 15 and e.get("roundness")) or (linear and hi >= 50)):
        roughness = min(roughness / (3 if hi < 10 else 2), 2.5)  # Excalidraw adjustRoughness for small shapes
    return Rough(e["seed"], roughness, preserve=e.get("roughness", 1) < 2, multi=e["strokeStyle"] == "solid", **kw)


def _stroke(e, ops):
    sw = e["strokeWidth"] + (0 if e["strokeStyle"] == "solid" else 0.5)
    dash = {"dashed": f' stroke-dasharray="8 {8 + e["strokeWidth"]}"', "dotted": f' stroke-dasharray="1.5 {6 + e["strokeWidth"]}"'}
    return f'<path d="{_d(ops)}" fill="none" stroke="{e["strokeColor"]}" stroke-width="{sw}"{dash.get(e["strokeStyle"], "")}/>'


def _fill(e, ops):
    ops = [op for i, op in enumerate(ops) if i == 0 or op[0] != "M"]  # rough.js _mergedShape: one closed outline
    return f'<path d="{_d(ops)}" fill="{e["backgroundColor"]}" stroke="none"/>'


def _shape_svg(e, r=None):
    x, y, w, h = e["x"], e["y"], e["width"], e["height"]
    filled = e["backgroundColor"] not in ("transparent", None)
    out = []
    if e["type"] == "ellipse":
        if w < 14:  # plot marks: a plain dot
            return f'<circle cx="{x + w / 2:.1f}" cy="{y + h / 2:.1f}" r="{w / 2:.1f}" fill="{e["strokeColor"]}"/>'
        g = _rough_for(e, curve_fitting=1)  # Excalidraw sets curveFitting 1 for ellipses
        ops, core = g.ellipse(x + w / 2, y + h / 2, w, h)
        if filled:
            out.append(_fill(e, Rough(e["seed"], g.roughness).fill_polygon(core)))
        out.append(_stroke(e, ops))
    elif e["type"] == "diamond":
        pts = [(x + w / 2, y), (x + w, y + h / 2), (x + w / 2, y + h), (x, y + h / 2)]
        if filled:
            out.append(_fill(e, Rough(e["seed"], _rough_for(e).roughness).fill_polygon(pts)))
        out.append(_stroke(e, _rough_for(e).polygon(pts)))
    else:
        if e.get("roundness"):
            side = min(w, h)
            rad = side * 0.25 if side <= 32 / 0.25 else 32  # Excalidraw getCornerRadius, adaptive radius 32
            if filled:  # rough.js fills a path with its own single, rougher stroke
                g = _rough_for(e)
                g.roughness, g.multi = g.roughness + 0.8, False
                out.append(_fill(e, g.rounded_rect(x, y, w, h, rad)))
            out.append(_stroke(e, _rough_for(e).rounded_rect(x, y, w, h, rad)))
        else:
            pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
            if filled:
                out.append(_fill(e, Rough(e["seed"], _rough_for(e).roughness).fill_polygon(pts)))
            out.append(_stroke(e, _rough_for(e).polygon(pts)))
    return "\n".join(out)


def _path_svg(e, r=None):
    pts = [(e["x"] + p[0], e["y"] + p[1]) for p in e["points"]]
    g = _rough_for(e)
    if len(pts) > 3:  # dense data curves: gentler hand so the data stays readable
        g.roughness *= 0.5
    # A dashed line through many points is one curve: per-segment subpaths restart the dash and look solid.
    smooth = e.get("roundness") or e["strokeStyle"] != "solid"
    ops = g.curve(pts) if smooth and len(pts) > 2 else g.linear(pts) if len(pts) > 2 else g.double_line(*pts[0], *pts[1])
    out = [_stroke(e, ops)]
    if e.get("endArrowhead") == "arrow":
        (ax, ay), (bx, by) = pts[-2], pts[-1]
        seg = math.hypot(bx - ax, by - ay)
        size = min(25, seg / 2)  # Excalidraw: arrow head 25 px, at most half the last segment
        spread = math.radians(20 + 10 * max(0.0, min(1.0, (25 - size) / 15)))  # smaller heads open wider
        ang = math.atan2(by - ay, bx - ax)
        head = _rough_for(dict(e, strokeStyle="solid", seed=e["seed"] + 7))
        for side in (-1, 1):
            hx, hy = bx - size * math.cos(ang + side * spread), by - size * math.sin(ang + side * spread)
            out.append(_stroke(dict(e, strokeStyle="solid"), head.double_line(hx, hy, bx, by)))
    return "\n".join(out)


def _text_svg(t):
    lines, size = t["text"].split("\n"), t["fontSize"]
    anchor = {"center": "middle", "left": "start"}.get(t["textAlign"], "start")
    tx = t["x"] + t["width"] / 2 if anchor == "middle" else t["x"]
    return "\n".join(f'<text x="{tx:.1f}" y="{t["y"] + size * (0.95 + 1.25 * i):.1f}" font-family="{FONT}" font-size="{size}" '
                     f'fill="{t["strokeColor"]}" text-anchor="{anchor}" xml:space="preserve">{html.escape(s)}</text>'
                     for i, s in enumerate(lines))


def from_spec(spec, base="."):
    b = Board(spec.get("seed", 7))
    for el in spec["elements"]:
        el = dict(el)
        kind = el.pop("type")
        if kind == "box":
            b.box(**el)
        elif kind == "text":
            b.text(**el)
        elif kind == "arrow":
            b.arrow(el.pop("from"), el.pop("to"), **el)
        elif kind == "line":
            b.line(**el)
        elif kind == "plot":
            b.plot(**el)
        elif kind == "image":
            raw = open(os.path.join(base, el.pop("file")), "rb").read()
            b.image(svg_bytes=raw, **el)
        else:
            raise ValueError(f"unknown element type {kind!r}")
    return b


if __name__ == "__main__":
    path = sys.argv[1]
    board = from_spec(json.load(open(path)), os.path.dirname(os.path.abspath(path)))
    stem = os.path.splitext(path)[0]
    board.save(stem)
    print(f"ok: {stem}.excalidraw and {stem}.svg, {len(board.els)} elements, no overlaps")
