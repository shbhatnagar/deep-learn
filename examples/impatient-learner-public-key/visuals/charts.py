"""Redraws the public-key charts in the hand-drawn style. Every number comes from this file.

Run from the repo root: python3 examples/impatient-learner-public-key/visuals/charts.py
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "skills", "deep-learn", "scripts"))
from sketch import Board  # noqa: E402

P, G, A_SECRET, B_SECRET = 23, 5, 6, 15  # toy values from the session


def save(b, name):
    assert not b.overlaps(), b.overlaps()
    open(os.path.join(HERE, name + ".svg"), "w").write(b.svg())


# 1. Powers of 5 mod 23: the values jump around, so going forward is easy and reversing is a search.
powers = [(n, pow(G, n, P)) for n in range(1, P)]
big_a, big_b = pow(G, A_SECRET, P), pow(G, B_SECRET, P)
assert (big_a, big_b) == (8, 19) and pow(big_b, A_SECRET, P) == pow(big_a, B_SECRET, P) == 2  # as taught
b = Board()
b.plot(0, 0, 300, 180, [{"points": powers, "color": "grey"}], (0, 22), (0, 23), xlabel="n", ylabel="5^n mod 23",
       xticks=[1, 6, 15, 22], yticks=[0, 8, 19, 23],
       marks=[{"x": A_SECRET, "y": big_a, "label": f"n = {A_SECRET}: {big_a} (Alice sends)"},
              {"x": B_SECRET, "y": big_b, "label": f"n = {B_SECRET}: {big_b} (Bob sends)"}])
b.text(0, 250, "No pattern to walk back:\nforward is one step,\nreverse is a search.", size=17, color="grey")
save(b, "powers_of_5_mod_23")

# 2. Eve in the middle: each side swaps public values with Eve, not with each other.
b = Board()
alice = b.box(0, 0, "Alice\nkeeps a", "blue", w=110, size=18)
eve = b.box(180, 0, "Eve", "red", w=110, size=18)
bob = b.box(360, 0, "Bob\nkeeps b", "blue", w=110, size=18)
top, low = alice["y"] + 18, alice["y"] + alice["height"] - 18
for left, right, sent in ((alice, eve, "A"), (eve, bob, "B")):
    x1, x2 = left["x"] + left["width"] + 8, right["x"] - 8
    forward = (x1, x2) if sent == "A" else (x2, x1)  # A travels right to Eve; B travels left to Eve
    b.line([(forward[0], top), (forward[1], top)], "grey", arrow_end=True)
    b.line([(x2 if sent == "A" else x1, low), (x1 if sent == "A" else x2, low)], "red", dashed=True, arrow_end=True)
    b.text((x1 + x2) / 2 - 6, top - 34, sent, size=18)
b.text(0, 110, "Grey: real values, caught by Eve.\nRed dashed: Eve's own value.", size=17, color="grey")
b.text(0, 170, "Each side shares a key with Eve,\nnot with each other.", size=18, color="red")
save(b, "mitm_exchange")
print(f"A = {big_a}, B = {big_b}, shared = {pow(big_b, A_SECRET, P)}")
