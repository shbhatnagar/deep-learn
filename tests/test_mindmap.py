"""Run: python3 tests/test_mindmap.py  (no dependencies)."""
import json, os, subprocess, sys, tempfile

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "skills", "deep-learn", "scripts", "mindmap.py")
SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 50"><rect width="100" height="50" fill="#ddd"/></svg>'


def build(notes):
    d = tempfile.mkdtemp()
    os.makedirs(os.path.join(d, "visuals"))
    open(os.path.join(d, "visuals", "v.svg"), "w").write(SVG)
    path = os.path.join(d, "topic.json")
    json.dump(notes, open(path, "w"))
    out = subprocess.run([sys.executable, SCRIPT, path], capture_output=True, text=True)
    return d, out


# Minimal notes (only required fields) build.
d, out = build({"title": "T", "ideas": [{"title": "1 A", "status": "todo"}]})
assert out.returncode == 0, out.stderr
assert os.path.exists(os.path.join(d, "topic.excalidraw")) and os.path.exists(os.path.join(d, "mindmap.html"))

# Full notes: prereqs, watch-out leaf, glossary, visual, resume all render.
d, out = build({"title": "T", "ideas": [
    {"title": "1 A", "status": "learned", "prereqs": ["x (known)"], "leaves": ["a = b / c", "Watch out: b is not c"]},
    {"title": "2 B", "status": "in_progress", "leaves": ["d"]}],
    "glossary": ["a  thing, unit"], "visuals": [{"file": "visuals/v.svg"}],
    "resume": {"stopped_at": "idea 2", "open_question": "why d?", "review": ["b vs c"]}})
assert out.returncode == 0, out.stderr
doc = json.load(open(os.path.join(d, "topic.excalidraw")))
texts = [e["text"] for e in doc["elements"] if e["type"] == "text"]
assert any(t.startswith("Needs: x") for t in texts)
assert any("RESUME HERE" in t for t in texts)
img = [e for e in doc["elements"] if e["type"] == "image"]
assert len(img) == 1 and abs(img[0]["height"] / img[0]["width"] - 0.5) < 1e-9  # aspect read from viewBox
assert "Watch out" in open(os.path.join(d, "mindmap.html")).read()
# Lanes, not a tree: the only arrows join consecutive ideas, so 2 ideas give exactly 1 arrow.
assert sum(e["type"] == "arrow" for e in doc["elements"]) == 1
# Leaves sort by label in every lane; the progress line and two-column glossary render.
d, out = build({"title": "T", "ideas": [{"title": "1 A", "status": "learned",
    "leaves": ["Watch out: trap", "Numbers: 3", "plain", "Picture: image", "How: mechanism"]}, {"title": "2 B"}],
    "glossary": ["p   rate, unitless", "mod remainder"]})
assert out.returncode == 0, out.stderr
texts = [e["text"].replace("\n", " ") for e in json.load(open(os.path.join(d, "topic.excalidraw")))["elements"] if e["type"] == "text"]
order = [t.split(":")[0] for t in texts if t.split(":")[0] in ("Picture", "How", "Numbers", "plain", "Watch out")]
assert order == ["Picture", "How", "Numbers", "plain", "Watch out"], order
assert "1 of 2 learned · 0 in progress · next: 2 B" in texts
assert "p" in texts and "rate, unitless" in texts and "mod" in texts and "remainder" in texts
d, out = build({"title": "T", "ideas": []})
assert out.returncode == 0, out.stderr
print("ok: 4 builds; label order, progress line and glossary columns; 3 builds (empty ideas too); aspect from viewBox; 2 builds, prereqs, watch-out, resume, glossary and visual all rendered")

# The ported rough.js generator must match JavaScript's Park-Miller sequence (Math.imul based), so seeds draw the same.
sys.path.insert(0, os.path.dirname(SCRIPT))
from sketch import Rough  # noqa: E402
r = Rough(1)
assert [round(r.rand(), 6) for _ in range(2)] == [2.2e-05, 0.085032]
print("ok: rough.js random sequence matches")
