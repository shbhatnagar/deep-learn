"""Build a hand-drawn revision mind map from notes.json: writes <stem>.excalidraw, <stem>.svg and mindmap.html beside it.

Usage: python3 mindmap.py path/to/notes.json

notes.json format (paths in "visuals" are relative to notes.json):
{
  "title": "Heating a room",
  "ideas": [
    {"title": "1 Heat balance", "status": "learned", "prereqs": ["RC circuit (known)"],
     "leaves": ["ΔT = P / G", "Watch out: P is power, Pa is pressure"]},
    {"title": "2 Absorption", "status": "in_progress", "leaves": ["η = fraction absorbed"]},
    {"title": "3 Signal", "status": "todo", "leaves": []}
  ],
  "glossary": ["P   heater power, W, 1000 W", "G   heat loss, W/K, 50 W/K"],
  "visuals": [{"file": "visuals/bucket.svg", "idea": 1}],
  "resume": {"stopped_at": "idea 2, why ladder rung 3", "open_question": "...", "review": ["P vs Pa"]}
}
status: learned (blue), in_progress (orange), todo (grey). "Watch out" leaves are red, "Needs:" (prereqs) violet.
A visual with "idea": n (1-based) sits under that idea's leaves; without it, it goes in the side column.
Every field except "title" is optional. A visual's size comes from its SVG; "width" overrides the default.
mindmap.html needs only a browser; it reloads itself every 5 s. Panes that show local files as snapshots need a
fresh navigate after each build.
"""
import html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sketch import Board  # noqa: E402

STATUS = {"learned": "blue", "in_progress": "orange", "todo": "grey"}
GAP = 80


def svg_aspect(raw):
    """Height / width from an SVG's viewBox (or width/height attributes)."""
    head = raw[:2000].decode("utf-8", "ignore")
    m = re.search(r'viewBox="[\d.\-]+[ ,]+[\d.\-]+[ ,]+([\d.]+)[ ,]+([\d.]+)"', head)
    if m:
        return float(m.group(2)) / float(m.group(1))
    w, h = re.search(r'width="([\d.]+)', head), re.search(r'height="([\d.]+)', head)
    assert w and h, "visual needs a viewBox, width/height, or an explicit aspect"
    return float(h.group(1)) / float(w.group(1))


def wrap(text, n=34):
    out = []
    for para in text.split("\n"):
        line = ""
        for word in para.split():
            if line and len(line) + 1 + len(word) > n:
                out.append(line)
                line = word
            else:
                line = f"{line} {word}".strip()
        out.append(line)
    return "\n".join(out)


def build(notes_path):
    notes = json.load(open(notes_path))
    base = os.path.dirname(os.path.abspath(notes_path))
    stem = os.path.join(base, os.path.splitext(os.path.basename(notes_path))[0])
    b = Board()
    ideas = notes.get("ideas") or [{"title": "(no ideas yet)", "status": "todo"}]

    def load(v):
        raw = open(os.path.join(base, v["file"]), "rb").read()
        return raw, v.get("aspect") or svg_aspect(raw), os.path.splitext(os.path.basename(v["file"]))[0]

    by_idea = {}
    side = []
    for v in notes.get("visuals", []):
        (by_idea.setdefault(v["idea"] - 1, []) if v.get("idea") else side).append(v)

    root_w = len(notes["title"]) * 26 * 0.6 + 36
    title_w = max(len(i["title"]) for i in ideas) * 20 * 0.6 + 36
    x_idea, x_leaf, y = root_w + GAP, root_w + title_w + 2 * GAP, 0
    idea_boxes = []
    for n, idea in enumerate(ideas):
        colour = STATUS.get(idea.get("status", "todo"), "grey")
        leaves = ["Needs: " + p for p in idea.get("prereqs", [])] + (idea.get("leaves", []) or ["(not started)"])
        kids, ly = [], y
        for leaf in leaves:
            c = "red" if leaf.lower().startswith("watch out") else "violet" if leaf.startswith("Needs: ") else colour
            k = b.box(x_leaf, ly, wrap(leaf), c, size=16)
            kids.append(k)
            ly += k["height"] + 16
        for v in by_idea.get(n, []):
            raw, aspect, fid = load(v)
            w = v.get("width", 360)
            kids.append(b.image(x_leaf, ly, w, w * aspect, raw, fid))
            ly += w * aspect + 16
        block = ly - y - 16
        ib = b.box(x_idea, 0, idea["title"], colour, size=20, bold=True)
        ib["y"] = y + block / 2 - ib["height"] / 2
        _move_label(b, ib)
        for k in kids:
            b.arrow(ib, k, color="grey", gap=4, sides=True)
        idea_boxes.append(ib)
        y = ly + 30
    root = b.box(0, 0, notes["title"], "black", size=26, bold=True)
    root["y"] = y / 2 - root["height"] / 2
    _move_label(b, root)
    for ib in idea_boxes:
        b.arrow(root, ib, color="grey", gap=4, sides=True)

    x_side = max(e["x"] + e["width"] for e in b.els if e["type"] in ("rectangle", "image")) + GAP
    vy = 0
    r = notes.get("resume")
    if r:
        lines = ["RESUME HERE", "Stopped at: " + r.get("stopped_at", "")]
        lines += ["Open question: " + r["open_question"]] if r.get("open_question") else []
        lines += ["Review first: " + "; ".join(r["review"])] if r.get("review") else []
        rb = b.box(x_side, vy, wrap("\n".join(lines), 60), "green", size=16, bold=True)
        vy += rb["height"] + 40
    if notes.get("glossary"):
        gl = b.box(x_side, vy, "GLOSSARY\n" + "\n".join(notes["glossary"]), "paper", size=16, bold=True)
        _left_align(b, gl)
        vy += gl["height"] + 40
    for v in side:
        raw, aspect, fid = load(v)
        w = v.get("width", 560)
        b.image(x_side, vy, w, w * aspect, raw, fid)
        vy += w * aspect + 30

    b.save(stem)
    name = os.path.basename(stem)
    page = (f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="5"><title>{html.escape(notes["title"])}</title>'
            '<body style="margin:16px;background:#fff;font-family:system-ui,sans-serif">'
            f'<p style="color:#868e96;font-size:13px;margin:0 0 8px">Revision map. To edit it by hand, open '
            f'<a href="{name}.excalidraw" download>{name}.excalidraw</a> at excalidraw.com (File, Open).</p>'
            f'<div style="max-width:100%;overflow:auto">{open(stem + ".svg").read()}</div>')
    open(os.path.join(base, "mindmap.html"), "w").write(page)
    return sum(e["type"] in ("rectangle", "ellipse", "diamond", "image") for e in b.els)


def _move_label(b, box):
    """Re-centre a box's bound text after the box moved."""
    t = b.ids[box["boundElements"][0]["id"]]
    t["y"] = box["y"] + (box["height"] - t["height"]) / 2


def _left_align(b, box):
    t = b.ids[box["boundElements"][0]["id"]]
    t["textAlign"], t["x"] = "left", box["x"] + 18


if __name__ == "__main__":
    print("ok,", build(sys.argv[1]), "boxes and images, no overlaps")
