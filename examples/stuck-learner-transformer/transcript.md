Opening learner message: "Teach me how a transformer steps voltage up or down. Goal: review a power-supply design with our engineers next week. I already know: Ohm's law, and that mains AC alternates."

## Tutor 1

Calibration came from your opening message, so I asked nothing. Goal: review a power-supply design with the engineers next week, so we stop at what you can explain and check.

Seven core ideas, in learning order:
1. Changing flux makes voltage
2. Two coils share flux
3. Voltage ratio equals turns ratio
4. Current ratio, and power in equals power out
5. The load sets current (Ohm's law)
6. Why AC, not DC
7. Power supply checks

Idea 1 comes first because nothing else works until a changing magnetic field induces a voltage. One gap to check first: how a coil's current relates to a magnetic field.

[Picture: `visuals/map_overview.svg`, the seven ideas in order.]

Question: when a coil carries a steady DC current, does it create a magnetic field?

**Map changes:** Created `visuals/map_overview.svg` (for chat). Created `transformer.json` with seven ideas. Idea 1 in progress, prereqs "Current in a coil makes a field (probe)" and "AC alternates (known)". Glossary: V, f, N, Phi. Resume set to the probe question. Build printed `ok, 20 boxes and images, no overlaps`.

## Learner 1

No idea, honestly. I thought a coil was just a long bit of wire.

## Tutor 2

Fair, and this is the detour we need. A current in a coil makes a magnetic field, like a bar magnet with a north and a south end. The field is what a transformer uses, not the wire.

[Picture: `visuals/coil_field.svg`. Orange loops are the turns. The dashed blue line is the field they make. With steady DC, both the current and the field are constant.]

Likely confusion: "field" here means magnetic field, not voltage.

Question: if the DC current stays steady, does the field change? Yes or no?

**Map changes:** Created `visuals/coil_field.svg` and added it to the map. Idea 1 prereq now "Current in a coil makes a field (gap, detour taken)". Leaf "Current in a coil = bar magnet (learner unsure)". Resume updated. Build printed `ok, 21 boxes and images, no overlaps`.

## Learner 2

No. It just sits there as a magnet, I think.

## Tutor 3

Right, and that is the key: a steady field gives no voltage by itself.

Back to idea 1. A coil gets a voltage only while the flux through it changes, like a pump that pushes only while the water level rises. That induced voltage is called EMF, in volts. It is not a battery voltage: it appears because the field moves.

[Picture: `visuals/emf_vs_flux.svg`. Grey dashed: flux, peak 1.04 mWb at 50 Hz with 1000 turns (example values). Orange: EMF, peak 325 V. EMF peaks where the flux crosses zero, because the field changes fastest there.]

Predict: the peak flux stays the same, but the frequency doubles to 100 Hz. Does the peak voltage go up, down, or stay the same?

**Map changes:** Created `visuals/emf_vs_flux.svg` and added it to the map. Idea 1 leaves: steady field gives no voltage; changing flux induces EMF; "Watch out: EMF is not a battery voltage". Glossary: EMF. Resume set to the frequency prediction. Build printed `ok, 25 boxes and images, no overlaps`.

## Learner 3

No idea. Same? The field is still the same size.

## Tutor 4

That is a reasonable guess, so here is a foothold.

One cycle at 50 Hz takes 1 divided by 50 seconds, which is 20 ms. The flux climbs from zero to its peak in a quarter of that, 5 ms. At 100 Hz the same climb takes 2.5 ms. Same peak flux, half the time.

Watch out: Hz is frequency (cycles per second), not voltage. f is that frequency; 50 Hz is the mains in our example.

Question: a faster change of flux gives a bigger or a smaller voltage?

**Map changes:** No new visual. Added leaf "Faster change, bigger EMF (quarter-cycle foothold)" to idea 1. Glossary: f (frequency, 50 Hz = 20 ms per cycle). Resume updated. Timing numbers (20.0, 5.0, 2.5 ms) checked in code before use. Build printed `ok, 26 boxes and images, no overlaps`.

## Learner 4

Bigger, I think. So if I double the frequency, I double the voltage. And a transformer creates energy when it steps the voltage up, right? Double the voltage, extra energy.

## Tutor 5

Yes on the doubling. At the same peak flux, double the frequency gives double the peak voltage: 325 V at 50 Hz, 651 V at 100 Hz (computed).

Now the part that is wrong. A transformer does not create energy. Step up raises the voltage; it does not raise the power. The likely confusion is "step up", which sounds like more of everything.

[Picture: `visuals/energy_balance.svg`. Ideal case: power in equals power out. Left bar: 230 V times 1 A, which is 230 W. Right bar: also 230 W, so its current depends on its voltage.]

Question: a 230 V primary draws 1 A, and the 23 V output has no loss. How many amps can the output supply?

**Map changes:** Created `visuals/energy_balance.svg` and added it. Idea 1 leaf: "EMF doubles when frequency doubles (651 V vs 325 V)". Idea 4 now in progress, leaves: ideal power in equals power out (no loss); "Watch out: step up changes voltage, not energy"; "Power P = V x I, W". Glossary: P. Resume set to the output-current question. Build printed `ok, 30 boxes and images, no overlaps`.

## Learner 5

No idea. 1 A? Or 0.1 A?

## Tutor 6

Here is a foothold. Power is volts times amps, P = V x I, and an ideal transformer passes the same power through, both sides.

Left side: 230 V x 1 A = 230 W.
Right side: it must also carry 230 W, at 23 V. So its current is I = P / V.

Your turn to drive: in amps, what is 230 W divided by 23 V?

Likely confusion: the amps on the right are not the amps on the left. Current moves the opposite way to voltage.

**Map changes:** Idea 4 leaf "Foothold: current on output = P / V". Glossary: I (current, A; primary 1 A in the example). Resume set to the division question. Build printed `ok, 31 boxes and images, no overlaps`.

## Learner 6

230 over 23 is 10, so 10 A. So the 23 V side gives 10 A, and the transformer creates energy when it steps the voltage up. Right?

## Tutor 7

The arithmetic is right: 10 A. The energy conclusion is the same wrong idea again, so let me fix it at the source.

The transformer does not create energy. The 10 A is what the load pulls from the 23 V side. The source on the 230 V side supplies the 230 W needed to meet that demand. The source sets the power, the load sets the output current, and the transformer only converts between them.

Question: with the 23 V side open, no load connected, what does the primary draw from the mains?

**Map changes:** Replaced the foothold leaf on idea 4 with: "Output 10 A = P / V (answer given by learner)"; "Load sets output current; source supplies power"; "Watch out: transformer creates no energy (learner said it twice)". Resume set to the no-load question. Build printed `ok, 33 boxes and images, no overlaps`.

## Learner 7

No idea. Nothing? Or the full 1 A, since it's still plugged in?

## Tutor 8

Neither guess is quite right, so here is the limit case. The primary does not draw the full 1 A, and it is not zero either. With no load, the secondary carries no current and delivers no power, so the primary draws only a small current, just enough to set up the core's flux.

Rule to hold: the primary current follows the load. More load, more primary current.

Now the mechanism. The 10 A on the secondary makes its own flux in the same core. Does that flux add to the primary's flux, or oppose it?

**Map changes:** Idea 2 now in progress. Leaves: "Limit: no load, primary draws only a small current"; "Primary current rises with the load". Resume set to the add-or-oppose question. Build printed `ok, 34 boxes and images, no overlaps`.

## Learner 8

No idea. It adds to the flux?

## Tutor 9

Adding is the natural guess, and it is the one to fix. The secondary current opposes the change that made it, so the core flux stays where the primary voltage puts it.

That gives the next step. The primary voltage fixes the core flux, so when the secondary pushes back, the primary must draw more current to hold the flux where it is.

Likely confusion: "flux" here is the core's total flux, not the current in a coil.

Connection to what you know: Ohm's law is V = I x R, with R in ohms. The 23 V side has a 4.6 ohm load.

Question: how many amps flow through that load?

**Map changes:** Idea 2 leaves: "Secondary current opposes the core flux change (Lenz)"; "Watch out: 'adds to the flux' is the natural wrong guess". Resume set to the Ohm question. Build printed `ok, 36 boxes and images, no overlaps`.

## Learner 9

Opposes? I'm guessing. 5 A, if 23 over 4.6 is 5.

## Tutor 10

Yes, 5 A. You did that with Ohm's law without help, which is the connection we needed.

Now the ratio. The 230 V side carries one tenth of the 23 V side's current, the same 10 to 1 ratio as the voltages, which we derive next turn. The current flips across the transformer: the big voltage side has the small current. Likely confusion: that feels backwards if you expect voltage and current to rise together.

Check with power: 230 V x 1 A equals 23 V x 10 A, and both are 230 W.

Question: if the 23 V side delivers 10 A, how many amps does the 230 V primary draw?

**Map changes:** Idea 5 now in progress. Leaves: "23 V over 4.6 ohm = 5 A (learner, by Ohm's law)"; "Output current set by the load (I = V / R)". Idea 4 leaf added: "Current flips: big voltage side, small current". Resume set to the primary-current question. Build printed `ok, 38 boxes and images, no overlaps`.

Note: the "derive next turn" promise was not kept; see the friction log.

## Learner 10

1 A. So the big voltage side has the small current. Is it the same the other way round?

## Tutor 11

Yes, 1 A, and the reason is the power: the 230 V side supplies 230 W, and that is all it can give.

Your other-way-round question is right: a step down on one side is a step up on the other, and the currents flip with it. That is a fact about the ratio. It does not mean a transformer makes power.

Now the question that matters for your power-supply review: would a steady 230 V DC supply step down to 23 V in this transformer? Yes or no, one line why.

**Map changes:** Idea 5 leaf: "Primary draws 1 A for 10 A out (learner, correct)". Idea 6 now in progress with a probe leaf: "Probe open: does steady DC step down? (ask first)". Resume set to the DC question. Build printed `ok, 39 boxes and images, no overlaps`.

## Learner 11

I'd guess yes. Volts are volts, and it's still 230 V.

## Tutor 12

No. A steady DC current gives a steady field, and a steady field gives essentially no voltage in the secondary, so the 23 V output would be near zero whatever the volts are. What counts is change, not the size of the volts. That is why mains is AC. A DC power supply first switches its DC into a fast AC wave, and only then feeds the transformer.

Feynman check for next week: explain in two to four plain sentences, to the design engineers, why a transformer needs AC.

**Map changes:** Idea 6 leaves: "Steady DC: no changing flux, so no EMF"; "Watch out: volts are not the issue, change is"; "Mains is AC, so the flux keeps changing". Idea 6 stays in progress. The mastery gate is not passed: the DC probe was missed and the explain-back is pending. The first build after this turn marked idea 6 "learned" by mistake; I corrected it to in progress and rebuilt before saving the final snapshot. Idea 7 (power supply checks) is todo, with no leaves. Resume set to the explain-back. Build printed `ok, 41 boxes and images, no overlaps` (corrected build).

---

## Friction log

1. **Map "open it" step cannot be done here.** Session flow step 3 says create the map and open it; the checklist says reload the preview; the Visuals section says open the SVG if no widget tool exists; the rules say to navigate to mindmap.html after every rebuild. This run had no show_widget and I was told not to open a browser, so none of these could happen. The skill has no fallback for "built, not shown". Also `mindmap.py` writes `<meta refresh 5>`, which contradicts the "navigate again, do not rely on auto-refresh" note.

2. **Decomposition order vs the actual question.** The user asked how voltage steps up or down, which is idea 3 (turns ratio). Ideas 1 and 4 detours (coil field, EMF, quarter-cycle, energy, power) used all 12 turns, and the ratio formula never got taught. Nothing in the skill says to reach the goal's core idea first, or how to budget turns when the learner is stuck. Worse, I said "we derive next turn" in turn 10 and did not keep the promise.

3. **Turn rules conflict with the mastery and why-ladder rules.** One new element per turn, at most about 120 words, one question, plus at least four why rungs before any quiz, means one rung per turn and no room for quiz, transfer or mastery in a 12-turn budget. I also did not count words precisely; several turns probably ran over 120.

4. **Repeated wrong idea has no rule.** The skill covers "same wrong idea twice" only as "stuck: give a foothold". It does not say whether to correct at source, to record it, or to move on. I corrected in turn 7 and recorded a Watch out leaf, but the learner then answered the next question with the same pattern.

5. **Status has no mastery rule.** `mindmap.py` shows "learned" (blue) but the skill never says which gate sets it. I set idea 6 to "learned" in turn 12 before the gate was passed and had to correct it.

6. **No real values from the learner.** The skill asks for "a real value from the learner's context" for every symbol. This learner gave none, so I chose 230 V, 50 Hz, 1000 turns and 4.6 ohm. The skill does not say to label these as assumed examples; I labelled them in the visuals only.

7. **Map has no per-idea visuals and no Watch out for the review queue rules.** Visuals go to a side column, so they cannot sit under the idea they belong to. The review list grows without any rule for removing items, and the "Watch out" leaf wording for a repeated misconception is undefined.

8. **Minor.** `aspect` is documented in the docstring but the default `width` (560) is not. Symbols: the skill asks for collision warnings, but there is no guidance on Greek symbols in ASCII-only notes (I used "Phi"). The 1.04 mWb flux figure depends on my chosen 1000 turns, which is an assumed example, not a measured value.

