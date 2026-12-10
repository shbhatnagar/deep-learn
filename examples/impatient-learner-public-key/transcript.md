# Simulated session: how public-key crypto lets two strangers share a secret

Tutor follows deep-learn SKILL.md. Learner: impatient startup CTO. Map: OUT/public-key.json, built with scripts/mindmap.py after every tutor turn (all 12 builds printed "ok, ... no overlaps", exit 0). Visuals are SVG files in OUT/visuals/. No browser was opened.

## Tutor 1

Good, that helps. I'll assume you know algebra and powers but not modular arithmetic, and I will teach it. What do you need this for: a decision you have to make, or explaining it to someone who will push back?

**Map changes:** Created the skeleton: title, one idea "0 Calibration" (goal and assumed background as leaves), resume. Build printed: ok, 5 boxes and images, no overlaps. Snapshot: notes-snapshots/turn-1.json.

## Learner 1

A decision for my board on Friday: whether we build public-key crypto into our product. I know algebra. I have never touched modular arithmetic. Keep it short, I'm busy.

## Tutor 2

Good. Your board needs two things: why an eavesdropper fails, and the one assumption that keeps it safe. Here is the plan, six ideas in learning order. Each box needs only the boxes before it. The first is the threshold idea: a calculation that is easy to do one way and very hard to undo. Everything else hangs on it.

(Visual: OUT/visuals/core_ideas_map.svg)

Eve hears every message Alice and Bob send. Which must stay secret for the scheme to work: the numbers they send, or the numbers they keep?

**Map changes:** Added ideas 1 to 6 (todo) and the core-ideas map SVG as a visual. Build printed: ok, 20 boxes and images, no overlaps. Snapshot: turn-2.json.

## Learner 2

Can you just tell me the answer? I don't have time for a tutorial. Give me the formula and the reason it's safe.

## Tutor 3

Fair, and the formula is short. But it only sticks if you can check it yourself, so here is one step to test on.

Forward step, as clock arithmetic: picture a clock with 23 hours. Multiply by 5 each step, and whenever you pass 23, wrap back. Start at 1. Then 5; 25 wraps to 2; then 10, 4, 20, 8. Six steps: 5^6 mod 23 = 8. "Mod" means the remainder after dividing, so 25 mod 23 = 2, not a fraction.

Predict: Eve sees 5, 23 and 8, and wants the exponent 6. How many exponents, from 1 to 22, would she have to try before she hits it?

**Map changes:** Idea 1 leaves: 5^6 mod 23 = 8, mod is remainder (watch out). Glossary added: p, g, mod, a and b (confusion with A and B). Build printed: ok, 22 boxes and images, no overlaps. Snapshot: turn-3.json.

## Learner 3

Up to 22, I suppose. Fine, that's clock maths and I'll take it. Skip the rest of the maths. How do both of them end up with the same number?

## Tutor 4

Right: 22 at most. Forward is six steps, reverse is up to 22 tries. At 23 that is nothing. Here is the table; each cell is a clock reading.

(Visual: OUT/visuals/powers_of_5_mod_23.svg)

Cell 6 shows 8 and cell 15 shows 19.

The sharing: Alice keeps a = 6 and sends A = 8. Bob keeps b = 15 and sends B = 19. Alice raises B to her a: 19^6 mod 23. Bob raises A to his b: 8^15 mod 23. Both give 2.

Watch the letters: small a and b are secret, capital A and B are the public ones that get sent.

Alice's result is 5 to the power (b times a), and Bob's is 5 to the power (a times b). Which product of a and b shows up on both sides?

**Map changes:** Idea 2 added: Alice (a=6, A=8), Bob (b=15, B=19), both end at 2. Glossary: A, B added (confusion: capital letter, not the exponent). Visual: powers_of_5_mod_23.svg (computed in code from 5^n mod 23, asserted 8 at n=6 and 19 at n=15). Build printed: ok, 25 boxes and images, no overlaps. Snapshot: turn-4.json.

## Learner 4

Oh, I see it. Both sides come to 5 to the power 90, because 6 times 15 is 90. So the exponents multiply, and that's why the two results match. Fine, I get that. What's the catch?

## Tutor 5

Yes. Both sides reach 5 to the power 90, which is 6 times 15. Exponents multiply, so both sides land on the same number. That is the mechanism.

Likely wrong model: maybe Eve can combine what she sees. Predict first. Eve has A = 8 and B = 19. If she multiplies them, 8 times 19, then takes the remainder mod 23, does she get the shared 2?

**Map changes:** No new leaves. Idea 2 leaf added: exponents multiply, so both sides reach 5^(a*b). The Watch out leaf for Eve's product is held back until the learner answers. Build printed: ok, 26 boxes and images, no overlaps. Snapshot: turn-5.json.

## Learner 5

No, obviously not. 8 times 19 mod 23 is 14. So she needs a or b, and the whole thing is reversing the power. Look, just tell me the rest of the protocol. I have a meeting in ten minutes.

## Tutor 6

You're right: 8 times 19 mod 23 is 14, so Eve needs a or b. The protection is the reverse step.

I won't hand over the rest. The protocol is three lines, and you already have all three parts.

Limit case: our toy p is 23, so the reverse takes at most 22 tries. Real systems use a p of 2048 bits. Guess-and-check then takes about 2^2048 tries, roughly 10^616. The best known classical methods are much faster but still far too slow at that size. The reverse step is believed hard, not proven hard.

Using guess-and-check, roughly how many tries does Eve need at 2048 bits? Give me a power of ten.

**Map changes:** Idea 4 "Why Eve fails" added: Watch out, A times B mod p gives 14 (learner answered this turn, so it is correct to add). Also added: Eve needs a or b; 2048 bits gives about 10^616 tries; reverse step believed hard, not proven hard. Process error: the 10^616 figure was added to the map in this same turn, before the learner answered the question asked in it. Build printed: ok, 29 boxes and images, no overlaps. Snapshot: turn-6.json. Also: idea 2 was set to "learned" here, before its Feynman step, which was premature (corrected at Tutor 12).

## Learner 6

Roughly 10 to the 616. So it's impossible to brute force. It's unbreakable, so I'd put that on a slide.

## Tutor 7

Better, you have the flow. Two corrections, both specific.

"Unbreakable" overclaims. The reverse step is believed hard, not proven hard. The best known classical attack, the number field sieve, runs subexponentially, which is still far too slow at 2048 bits. Your slide should say that.

"Two people agree a public number" is fuzzy. Name the public numbers (p, g, A and B), and say that a and b stay private.

Rewrite it in two to four plain sentences that a board member could repeat, without the word "unbreakable".

**Map changes:** Idea 4 leaves added: best known classical attack is the number field sieve, subexponential, still too slow at 2048 bits (checked with web search). Watch out: unbreakable overclaims. Build printed: ok, 31 boxes and images, no overlaps. Snapshot: turn-7.json.

## Learner 7

Okay: two people agree on a big prime and a base. Each keeps a secret exponent and sends the base raised to that exponent, reduced mod the prime. Each raises the other's number to their own secret. The two results match, and an eavesdropper would have to reverse the power, which is believed too hard to do at scale.

## Tutor 8

That's plain, and it's the right flow. One gap: say in one line why the two results match. Each side ends at the same power, because a times b equals b times a.

New case, no new idea: keep p = 23 and g = 5, but Alice picks a = 13. Using the stepping method, what number does she send?

**Map changes:** Idea 1 leaf added: transfer, a = 13, Alice sends 21 (checked with pow(5,13,23) in code). Build printed: ok, 31 boxes and images, no overlaps. Snapshot: turn-8.json.

## Learner 8

21. I stepped it: 5, 2, 10, 4, 20, 8, 17, 16, 11, 9, 22, 18, 21. That's thirteen steps. So she sends 21?

## Tutor 9

21 is right, and you got it by counting, not guessing.

New element: the exchange proves nothing about who is on the other end. Look at the picture. Eve sits in the middle and runs one exchange with Alice and another with Bob.

(Visual: OUT/visuals/mitm_exchange.svg)

After those exchanges, who does Alice actually share a key with?

**Map changes:** Idea 5 "Authentication gap" added (in progress): protocol alone proves no identity; Eve in the middle, each side shares a key with Eve. Visual: mitm_exchange.svg. Build printed: ok, 35 boxes and images, no overlaps. Snapshot: turn-9.json.

## Learner 9

Eve. Wait, so the whole thing is pointless? If anyone can sit in the middle, how does anybody trust a key?

## Tutor 10

The maths isn't pointless. The gap is identity. The exchange gives you a shared number with whoever sent you the public value. The fix is to sign the public values, so a trusted signer vouches for them. In TLS, your browser checks a certificate: a signature from a trusted authority that ties a server's name to its key. You have used this every time you saw a padlock.

What does that certificate prove that the key exchange alone cannot?

**Map changes:** Idea 5 leaf added: fix is signed public values; a certificate ties a name to a key (TLS). Prereq "certificates and signatures (probe)" added. Build printed: ok, 37 boxes and images, no overlaps. Snapshot: turn-10.json.

## Learner 10

That the key belongs to the name, so Alice gets Bob's key and not Eve's, and someone she trusts signed it. Fine. Now the quantum part. I need that for the board.

## Tutor 11

Right: the certificate binds the name to the key, and the trust comes from the signer, not from the maths.

Last idea: quantum. Shor's algorithm, run on a large quantum computer, solves discrete logarithms in polynomial time, which changes the cost of the reverse step. The classical best is subexponential; Shor's is polynomial on a quantum computer. I have not checked when such a machine could exist: UNVERIFIED.

Confidence check: how sure, 1 to 5, are you that this exchange stays safe once Shor's algorithm runs on a large quantum computer?

**Map changes:** Idea 6 "Quantum break" added (in progress): Shor's algorithm, discrete log in polynomial time on a quantum computer (checked by web search); timeline marked UNVERIFIED. Build printed: ok, 38 boxes and images, no overlaps. Snapshot: turn-11.json.

## Learner 11

Five. It's a maths problem. A quantum computer doesn't change the maths, it just does the same sums faster. Whatever. Let's wrap this up.

## Tutor 12

Five is the wrong confidence, and that is the most useful thing you said. Shor's algorithm makes the reverse step cheap on a quantum computer, and the reverse step is the only thing the protection rests on. The maths didn't change; the cost did.

Where you are, plainly:
- You can compute the exchange: 5^6 mod 23 = 8, and 5^13 mod 23 = 21.
- You can explain why both sides match, and why Eve needs a or b.
- You dodged the A times B trap.
- You can say why authentication is a separate fix.

What lies below: elliptic-curve versions of the same idea, and post-quantum key exchange. I have not taught those, and for a board I would stop here.

Which decision are you bringing to the board on Friday: the authentication fix or the quantum migration?

**Map changes:** Ideas 1 to 4 set to learned (mastery gate: predicted, explained, computed, transferred, dodged the misconception). Idea 6 leaf added: confidence 5 on quantum safety was wrong; the cost of the reverse step is what changes. Resume: stopped at end of session, open question on the board decision, review queue of six items. Build printed: ok, 39 boxes and images, no overlaps. Snapshot: turn-12.json.

## Friction log

1. Calibration versus "exactly one question". Step 1 says ask one question for what is missing, but the turn rules allow only one question, and I was missing both goal and background. I assumed background (ambiguity.md, LOW risk) and asked only for the goal. The skill does not say which gap to ask about first.
2. Map and picture collide on turn 2. Step 3 (show the map) and loop step 1 (picture first) both want the first teaching turn. I used the map and held the picture back. The skill gives no rule for ordering them.
3. Predict-then-visual forces a turn split. The visual must not appear before the predict question, so the visual sat in the turn after the prediction. That worked, but it adds turns, and the skill does not say so.
4. The 120-word limit is too tight for worked arithmetic. Several turns ran about 130 to 160 words because the stepping sequence and the exponent products needed space. Tables are banned except for the glossary, so a stepping table could not be shown as a table. The skill needs a rule for worked numbers.
5. Impatience has no fallback. The rules say narrow the question, do not hand over the answer. This worked for two pushes but gave no guidance on a learner who explicitly refuses. I improvised a firm refusal plus a shorter path.
6. Mastery status has no defined gate. The skill sets a mastery gate, but the map's "learned" status has no tie to it. I marked idea 2 "learned" at turn 6 before its Feynman step and had to correct it at turn 12.
7. Order rule broken by me. "Never put the answer to an open question on the map" is clear, but at turn 6 I asked the 2048-bit question and added its value (about 10^616) to the map in the same turn, before the learner answered. The rule should say that tutor-computed answers wait for the reply too.
8. Glossary is untyped. Entries are free strings, so the "confusion" note is buried in the text. A separate field would make the symbol-collision rule checkable.
9. Aspect is hand-computed. The visuals entry needs "aspect" (height over width), and nothing checks it against the SVG viewBox. I computed it by hand each time. Friction is high and a wrong value would distort the map silently.
10. Auto-refresh in mindmap.html. The page sets a meta refresh every 5 seconds. The skill tells the user to reload after each rebuild, so the auto-refresh would reload a pane repeatedly. I did not open the page, so this is from reading the code only, not from running it.
11. Idea count versus calibration. The decomposition targets 5 to 9 core ideas, but calibration is a map idea too, so the map shows seven boxes. The skill should say whether calibration counts.
12. Empty ideas list. The build indexes ideas[0] for widths, so an empty list would likely crash. I avoided this with a calibration idea; I did not test the empty case.
13. Cost of the per-turn ritual. Each tutor turn needed a notes rewrite, an SVG write, a build and a snapshot. The skill does not suggest batching or using a helper, so the overhead is high for a short session.
14. No show_widget in this run. The skill allows an SVG fallback, which I used, so this was handled.
