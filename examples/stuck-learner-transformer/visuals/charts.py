"""Redraws the transformer charts in the hand-drawn style. Every number comes from this file.

Run from the repo root: python3 examples/stuck-learner-transformer/visuals/charts.py
"""
import math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "skills", "deep-learn", "scripts"))
from sketch import Board  # noqa: E402

V_RMS, F, TURNS = 230, 50, 1000  # UK mains and an example coil, as in the session
V_PEAK = V_RMS * math.sqrt(2)
FLUX_PEAK = V_PEAK / (TURNS * 2 * math.pi * F)  # Wb, from V_peak = N * 2 pi f * flux_peak


def save(b, name):
    assert not b.overlaps(), b.overlaps()
    open(os.path.join(HERE, name + ".svg"), "w").write(b.svg())


def ellipse(cx, cy, rx, ry, n=36):
    return [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]


# 1. A coil on steady DC: steady current, steady field, so no voltage yet.
b = Board()
for cy in (24, 116):  # two field lines: each runs along the axis inside the turns and loops back outside
    b.line(ellipse(190, cy, 175, 34), "blue", dashed=True)
for k in range(6):
    b.line(ellipse(110 + k * 32, 70, 11, 34), "orange")  # the turns, centred on the axis y = 70
b.text(0, 175, "Orange: the turns, carrying a\nsteady current I (DC).\nBlue dashed: field lines, through\nthe coil and round the outside.", size=17, color="grey")
b.text(0, 275, "Steady field: no change,\nso no voltage yet.", size=18, color="red")
save(b, "coil_field")

# 2. One 50 Hz cycle: EMF peaks where the flux crosses zero, because the flux changes fastest there.
ts = [i * 0.25 for i in range(81)]  # ms
w = 2 * math.pi * F / 1000  # rad per ms
b = Board()
b.plot(0, 0, 300, 180, [{"points": [(t, math.sin(w * t)) for t in ts], "color": "grey", "dashed": True},
                        {"points": [(t, math.cos(w * t)) for t in ts], "color": "orange"}],
       (0, 20), (-1.5, 1.2), xlabel="time (ms)", ylabel="fraction of peak", xticks=[0, 10, 20], yticks=[-1, 0, 1],
       marks=[{"x": 10, "y": 0, "label": "flux crosses 0"}, {"x": 10, "y": -1, "label": "EMF at its peak"}])
b.text(0, 250, f"Grey dashed: flux, peak {FLUX_PEAK * 1000:.2f} mWb\nOrange: EMF, peak {V_PEAK:.0f} V\n"
       "EMF is biggest where flux\nchanges fastest.", size=17, color="grey")
save(b, "emf_vs_flux")

# 3. Ideal transformer: power in equals power out. The output current is left as the learner's question.
I_IN, V_OUT = 1, 23
b = Board()
b.box(0, 0, f"Primary\n{V_RMS} V × {I_IN} A\n= {V_RMS * I_IN} W", "blue", w=170, size=18)
b.text(196, 40, "=", size=30)
b.box(240, 0, f"Secondary\n{V_OUT} V × ? A\n= {V_RMS * I_IN} W", "orange", w=170, size=18)
b.text(0, 130, "Ideal: power in = power out.\nNo energy is created.", size=18, color="grey")
save(b, "energy_balance")
print(f"V_peak {V_PEAK:.1f} V, flux peak {FLUX_PEAK * 1000:.3f} mWb")
