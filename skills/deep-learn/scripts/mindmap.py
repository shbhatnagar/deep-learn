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
One column, top to bottom: title, a progress line, the resume box, one framed lane per idea in learning order,
the glossary (term | meaning), then visuals not tied to an idea. The only arrows link idea n to idea n + 1.
status: learned (blue), in_progress (orange), todo (grey). Prereqs open the lane as one violet "Needs:" leaf.
Leaves are sorted by label: "Picture:", "How:", "Numbers:", unlabelled, "Status:", then "Watch out:" (red).
A visual with "idea": n (1-based) sits at the right of that idea's lane (380 px wide unless "width" says otherwise).
Glossary entries: term, two or more spaces, meaning ("P   heater power, W, 1000 W").
Every field except "title" is optional. A visual's size comes from its SVG; "width" overrides the default.
mindmap.html needs only a browser; it reloads itself every 5 s. Panes that show local files as snapshots need a
fresh navigate after each build.
"""
import html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sketch import Board  # noqa: E402

STATUS = {"learned": "blue", "in_progress": "orange", "todo": "grey"}
PAD = 16  # lane frame padding
SIZE = 18  # leaf and glossary font size
LEAF_CHARS = 38  # leaf text wraps at this many characters
VIS_W = 380  # default width of a visual inside a lane
ORDER = ("picture", "how", "numbers", "", "status", "watch out")  # leaf label order in every lane; "" = unlabelled


def rank(leaf):
    """Position of a leaf in its lane, from its label ("Picture: ...", "Watch out: ..."); unlabelled leaves sit mid-lane."""
    head = leaf.split(":", 1)[0].strip().lower() if ":" in leaf else ""
    return ORDER.index(head) if head in ORDER else ORDER.index("")


def progress(ideas):
    """One line under the title: how far along the learner is, and what comes next."""
    done = sum(i.get("status") == "learned" for i in ideas)
    going = sum(i.get("status") == "in_progress" for i in ideas)
    nxt = next((i["title"] for i in ideas if i.get("status") != "learned"), None)
    return f"{done} of {len(ideas)} learned · {going} in progress" + (f" · next: {nxt}" if nxt else " · all learned")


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

    # One column, so the map stays readable when shrunk into a README or a narrow pane:
    # title, progress, resume, one framed lane per idea in learning order, glossary, unlinked visuals.
    # Containment shows "belongs to"; the only arrows are idea n -> n+1, so arrows always mean learning order.
    leaf_w = LEAF_CHARS * SIZE * 0.6 + 36
    vis_w = max([v.get("width", VIS_W) for vs in by_idea.values() for v in vs] or [0])
    right = leaf_w + (vis_w + 24 if vis_w else 0)
    chars = int((right - 36) / (SIZE * 0.6))  # characters per line for full-width text
    y = b.text(0, 0, notes["title"], size=34)["height"] + 12
    y += b.text(0, y, progress(notes.get("ideas", [])), size=20, color="grey")["height"] + 30
    r = notes.get("resume")
    if r:
        lines = ["RESUME HERE", "Stopped at: " + r.get("stopped_at", "")]
        lines += ["Open question: " + r["open_question"]] if r.get("open_question") else []
        lines += ["Review first: " + "; ".join(r["review"])] if r.get("review") else []
        rb = b.box(0, y, "\n".join(wrap(t, chars) for t in lines), "green", w=right, size=SIZE, bold=True)
        _left_align(b, rb)
        y += rb["height"] + 40
    for n, idea in enumerate(ideas):
        colour = STATUS.get(idea.get("status", "todo"), "grey")
        needs = ["Needs: " + "; ".join(idea["prereqs"])] if idea.get("prereqs") else []
        points = sorted(idea.get("leaves", []) or ["(not started)"], key=rank)
        if n:  # a short arrow in the gap between lanes: the only arrow kind on the map, so it always means "next"
            b.line([(40, y - PAD - 36), (40, y - PAD - 4)], "grey", arrow_end=True)
        ly = vy = y + b.box(0, y, idea["title"], colour, size=22, bold=True)["height"] + 14
        for leaf in needs + points:
            c = "red" if rank(leaf) == len(ORDER) - 1 else "violet" if leaf in needs else colour
            k = b.box(0, ly, wrap(leaf, LEAF_CHARS), c, w=leaf_w, size=SIZE)
            _left_align(b, k)
            ly += k["height"] + 12
        for v in by_idea.get(n, []):
            raw, aspect, fid = load(v)
            w = v.get("width", VIS_W)
            b.image(right - w, vy, w, w * aspect, raw, fid)
            vy += w * aspect + 12
        bottom = max(ly, vy) - 12
        b.line([(-PAD, y - PAD), (right + PAD, y - PAD), (right + PAD, bottom + PAD), (-PAD, bottom + PAD), (-PAD, y - PAD)],
               colour)
        y = bottom + 2 * PAD + 40
    if notes.get("glossary"):  # two columns, so the terms can be scanned down the left edge
        top = y
        y += b.text(0, y, "Glossary", size=22)["height"] + 12
        rows = [re.split(r"\s{2,}", g.strip(), maxsplit=1) for g in notes["glossary"]]
        rows = [r if len(r) > 1 else r[0].split(None, 1) for r in rows]  # a single space also separates the term
        term_w = max(len(r[0]) for r in rows) * SIZE * 0.6 + 24
        for row in rows:
            t = b.text(0, y, row[0], size=SIZE, color="black")
            if len(row) > 1:
                t = b.text(term_w, y, wrap(row[1], int((right - term_w) / (SIZE * 0.6))), size=SIZE, color="grey")
            y += t["height"] + 8
        b.line([(-PAD, top - PAD), (right + PAD, top - PAD), (right + PAD, y + PAD), (-PAD, y + PAD), (-PAD, top - PAD)], "black")
        y += 2 * PAD + 40
    for v in side:
        raw, aspect, fid = load(v)
        w = min(v.get("width", 560), right)
        b.image(0, y, w, w * aspect, raw, fid)
        y += w * aspect + 30

    b.save(stem)
    name = os.path.basename(stem)
    page = (f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="5"><title>{html.escape(notes["title"])}</title>'
            '<body style="margin:16px;background:#fff;font-family:system-ui,sans-serif">'
            f'<p style="color:#868e96;font-size:13px;margin:0 0 8px">Revision map. To edit it by hand, open '
            f'<a href="{name}.excalidraw" download>{name}.excalidraw</a> at excalidraw.com (File, Open).</p>'
            f'<div style="max-width:100%;overflow:auto">{open(stem + ".svg").read()}</div>')
    open(os.path.join(base, "mindmap.html"), "w").write(page)
    return sum(e["type"] in ("rectangle", "ellipse", "diamond", "image") for e in b.els)


def _left_align(b, box):
    t = b.ids[box["boundElements"][0]["id"]]
    t["textAlign"], t["x"] = "left", box["x"] + 18


if __name__ == "__main__":
    print("ok,", build(sys.argv[1]), "boxes and images, no overlaps")
