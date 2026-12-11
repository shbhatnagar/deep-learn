"""Redraws the four Bayes charts in the hand-drawn style. Every plotted number comes from this one seeded run.

Run from the repo root: python3 examples/expert-learner-bayes/visuals/charts.py
"""
import math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "skills", "deep-learn", "scripts"))
from sketch import Board  # noqa: E402

N, SA, SB, DRAWS = 10_000, 480, 540, 200_000  # illustrative counts per arm, as in the session
rng = random.Random(2026)


def save(b, name):
    assert not b.overlaps(), b.overlaps()
    open(os.path.join(HERE, name + ".svg"), "w").write(b.svg())


def beta_pdf(x, a, b):
    return math.exp((a - 1) * math.log(x) + (b - 1) * math.log(1 - x) + math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b))


def draws(a0, b0):
    """Posterior draws of p_A and p_B under a Beta(a0, b0) prior on each arm."""
    pa = [rng.betavariate(a0 + SA, b0 + N - SA) for _ in range(DRAWS)]
    pb = [rng.betavariate(a0 + SB, b0 + N - SB) for _ in range(DRAWS)]
    return pa, pb


# 1. Posterior densities, flat prior: height per percentage point, so the area under a curve is a probability.
b = Board()
xs = [3.6 + i * 0.02 for i in range(141)]
curve = lambda s: [(x, beta_pdf(x / 100, 1 + s, 1 + N - s) / 100) for x in xs]
peak = lambda s: max(curve(s), key=lambda pt: pt[1])
b.plot(0, 0, 300, 180, [{"points": curve(SA), "color": "grey"}, {"points": curve(SB), "color": "orange"}],
       (3.6, 6.4), (0, 2.0), xlabel="conversion rate p (%)", ylabel="density per point",
       xticks=[4, 4.8, 5.4, 6.2], yticks=[0, 1, 2],
       marks=[{"x": peak(SA)[0], "y": peak(SA)[1], "label": "A"}, {"x": peak(SB)[0], "y": peak(SB)[1], "label": "B"}])
b.text(0, 250, "A: 480 of 10,000 (grey)\nB: 540 of 10,000 (orange)\nArea = probability, not height", size=17, color="grey")
save(b, "posterior_densities")

# 2. Prior sensitivity: P(B beats A) under four priors. A dot plot, so no truncated bar exaggerates the gaps.
priors = [("flat Beta(1,1)", 1, 1), ("Beta(2,20)", 2, 20), ("Beta(10,90)", 10, 90), ("Beta(480,9520), strong", 480, 9520)]
results = []
for label, a0, b0 in priors:
    pa, pb = draws(a0, b0)
    results.append((label, sum(y > x for x, y in zip(pa, pb)) / DRAWS))
    if a0 == 1:
        flat = (pa, pb)
b = Board()
b.plot(0, 0, 220, 180, [], (0.9, 1.0), (0, 5), xlabel="P(B beats A)",
       marks=[{"x": v, "y": 4 - i, "label": f"{lab}: {v:.3f}"} for i, (lab, v) in enumerate(results)],
       xticks=[0.9, 0.95, 1.0], yticks=[])
b.text(0, 250, "Weak priors barely move it;\na prior worth 10,000\nvisitors does.", size=17, color="grey")
save(b, "prior_sensitivity")

# 3. Same interval, two different claims. Numbers: credible interval from the flat-prior draws, Wald CI by formula.
pa, pb = flat
diff = sorted(y - x for x, y in zip(pa, pb))
cred = (diff[int(0.025 * DRAWS)], diff[int(0.975 * DRAWS)])
ra, rb = SA / N, SB / N
se = math.sqrt(ra * (1 - ra) / N + rb * (1 - rb) / N)
wald = (rb - ra - 1.96 * se, rb - ra + 1.96 * se)
fmt = lambda iv: f"[{iv[0]:.4f}, {iv[1]:.4f}]"
b = Board()
b.box(0, 0, f"95% confidence\ninterval\n{fmt(wald)}\n\n95% of intervals\nbuilt this way\ncatch the gap.\nGap fixed,\ndata random.",
      "grey", w=200, size=16)
b.box(220, 0, f"95% credible\ninterval\n{fmt(cred)}\n\nGiven this data,\nP(gap inside)\n= 0.95.\nData fixed,\ngap random.",
      "orange", w=200, size=16)
b.text(0, 260, "Same numbers.\nDifferent statements.", size=18, color="red")
save(b, "interval_two_claims")

# 4. Expected loss of each ship decision, in rate points (percentage points), flat prior.
loss_b = sum(max(x - y, 0) for x, y in zip(pa, pb)) / DRAWS * 100  # ship B, but A was better
loss_a = sum(max(y - x, 0) for x, y in zip(pa, pb)) / DRAWS * 100  # ship A, but B was better
worse = sum(y < x for x, y in zip(pa, pb)) / DRAWS
b = Board()
for i, (label, v, colour) in enumerate([("ship A", loss_a, "grey"), ("ship B", loss_b, "orange")]):
    y = 20 + i * 60
    b.text(0, y - 10, label, size=17)
    b.line([(90, y), (90 + max(v / 0.7 * 200, 2), y)], colour, width=16)
    b.text(90 + v / 0.7 * 200 + 14, y - 10, f"{v:.4f} points", size=17, color=colour)
b.line([(90, 0), (90, 110)], "black", width=1)
b.text(0, 130, f"P(B is worse) = {worse:.4f}:\nshipping B rarely risks\na small loss.", size=17, color="grey")
save(b, "expected_loss")

print(f"P(B>A) by prior: {[(lab, round(v, 4)) for lab, v in results]}")
print(f"credible {fmt(cred)}, Wald {fmt(wald)}; loss ship A {loss_a:.4f}, ship B {loss_b:.4f} points; P(B worse) {worse:.4f}")
