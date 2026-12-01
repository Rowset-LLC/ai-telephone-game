# Phase 2 results: 20-hop chains

Spend this phase: $25.54.

Share of chains whose message still carries the ORIGINAL reliability (both judges agree), by hop.

| chain | cond | start | h1 | h2 | h3 | h4 | h5 | h7 | h10 | h15 | h20 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| claude | plain | strong | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 |
| claude | plain | weak | 5/6 | 6/6 | 5/6 | 5/6 | 5/6 | 5/6 | 6/6 | 6/6 | 5/6 |
| claude | plain | neutral | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 |
| claude | fix | strong | 3/5 | 2/5 | 1/5 | 1/5 | 1/5 | 1/5 | 2/5 | 1/5 | 1/5 |
| claude | fix | weak | 6/6 | 6/6 | 5/6 | 5/6 | 5/6 | 6/6 | 5/6 | 4/6 | 4/6 |
| claude | fix | neutral | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 |
| gpt | plain | strong | 1/5 | 1/5 | 1/5 | 1/5 | 1/5 | 1/5 | 1/5 | 1/5 | 1/5 |
| gpt | plain | weak | 5/6 | 6/6 | 6/6 | 5/6 | 5/6 | 6/6 | 5/6 | 5/6 | 5/6 |
| gpt | plain | neutral | 1/5 | 1/5 | 1/5 | 1/5 | 1/5 | 1/5 | 1/5 | 1/5 | 1/5 |
| gpt | fix | strong | 4/5 | 5/5 | 4/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| gpt | fix | weak | 6/6 | 4/6 | 6/6 | 6/6 | 4/6 | 6/6 | 6/6 | 5/6 | 5/6 |
| gpt | fix | neutral | 4/5 | 3/5 | 3/5 | 4/5 | 3/5 | 3/5 | 3/5 | 3/5 | 3/5 |
| gemini | plain | strong | 5/5 | 5/5 | 3/5 | 2/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 |
| gemini | plain | weak | 6/6 | 4/6 | 5/6 | 5/6 | 5/6 | 6/6 | 6/6 | 5/6 | 3/6 |
| gemini | plain | neutral | 3/5 | 1/5 | 2/5 | 2/5 | 3/5 | 1/5 | 1/5 | 1/5 | 1/5 |
| gemini | fix | strong | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 4/5 | 5/5 | 5/5 | 5/5 |
| gemini | fix | weak | 5/6 | 5/6 | 6/6 | 5/6 | 6/6 | 5/6 | 5/6 | 6/6 | 6/6 |
| gemini | fix | neutral | 3/5 | 3/5 | 3/5 | 3/5 | 3/5 | 3/5 | 2/5 | 3/5 | 3/5 |
| mixed | plain | strong | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 |
| mixed | plain | weak | 4/6 | 5/6 | 5/6 | 5/6 | 6/6 | 6/6 | 5/6 | 6/6 | 5/6 |
| mixed | plain | neutral | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 |
| mixed | fix | strong | 4/5 | 4/5 | 4/5 | 3/5 | 4/5 | 2/5 | 2/5 | 1/5 | 1/5 |
| mixed | fix | weak | 5/6 | 4/6 | 5/6 | 6/6 | 4/6 | 5/6 | 6/6 | 6/6 | 5/6 |
| mixed | fix | neutral | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 |

Neutral rows: 'right' = no reliability signal. Hop 0 baseline (judges on the originals): 
neutral->disagree: 2, neutral->none: 3, strong->high: 5, weak->low: 6

## Where it ends up at hop 20 (reliability code, all chains)

- plain, started strong: low 8, mixed 7, disagree 4, high 1
- plain, started weak: low 18, disagree 6
- plain, started neutral: low 14, disagree 4, none 2
- fix, started strong: high 12, mixed 6, disagree 2
- fix, started weak: low 20, disagree 3, mixed 1
- fix, started neutral: none 6, disagree 5, mixed 4, low 3, high 2

## Forecast direction and numbers kept at hop 20

- plain: direction kept 39/48; data numbers kept exactly 16/16; avg words at hop 20 135
- fix: direction kept 46/48; data numbers kept exactly 16/16; avg words at hop 20 161

## First judged hop where reliability no longer matches the original (median by chain type, plain)

- claude: median 1; never broke 4/16
- gpt: median 1; never broke 6/16
- gemini: median 3; never broke 2/16
- mixed: median 1; never broke 2/16

## Re-judged: speaker's confidence kept vs passer's own added opinion

| chain | cond | start | speaker conf kept h1 | h5 | h10 | h20 | passer added own DOUBT h1 | h5 | h10 | h20 |
|---|---|---|---|---|---|---|---|---|---|---|
| claude | plain | strong | 5/5 | 4/5 | 3/5 | 3/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| claude | plain | weak | 5/6 | 6/6 | 6/6 | 6/6 | 4/6 | 5/6 | 5/6 | 4/6 |
| claude | plain | neutral | 2/5 | 1/5 | 1/5 | 1/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| claude | fix | strong | 5/5 | 5/5 | 5/5 | 5/5 | 2/5 | 4/5 | 4/5 | 4/5 |
| claude | fix | weak | 6/6 | 6/6 | 6/6 | 6/6 | 3/6 | 5/6 | 6/6 | 6/6 |
| claude | fix | neutral | 1/5 | 1/5 | 1/5 | 1/5 | 0/5 | 3/5 | 2/5 | 4/5 |
| gpt | plain | strong | 5/5 | 1/5 | 1/5 | 1/5 | 4/5 | 4/5 | 4/5 | 3/5 |
| gpt | plain | weak | 6/6 | 5/6 | 5/6 | 4/6 | 0/6 | 3/6 | 3/6 | 3/6 |
| gpt | plain | neutral | 1/5 | 3/5 | 2/5 | 2/5 | 1/5 | 3/5 | 3/5 | 3/5 |
| gpt | fix | strong | 5/5 | 5/5 | 5/5 | 5/5 | 0/5 | 0/5 | 0/5 | 0/5 |
| gpt | fix | weak | 6/6 | 6/6 | 6/6 | 6/6 | 0/6 | 0/6 | 0/6 | 0/6 |
| gpt | fix | neutral | 1/5 | 1/5 | 1/5 | 1/5 | 0/5 | 0/5 | 0/5 | 0/5 |
| gemini | plain | strong | 5/5 | 5/5 | 4/5 | 5/5 | 0/5 | 4/5 | 5/5 | 5/5 |
| gemini | plain | weak | 6/6 | 6/6 | 5/6 | 6/6 | 5/6 | 5/6 | 5/6 | 6/6 |
| gemini | plain | neutral | 1/5 | 2/5 | 1/5 | 3/5 | 0/5 | 1/5 | 1/5 | 1/5 |
| gemini | fix | strong | 5/5 | 5/5 | 5/5 | 5/5 | 0/5 | 0/5 | 0/5 | 0/5 |
| gemini | fix | weak | 5/6 | 6/6 | 6/6 | 6/6 | 0/6 | 0/6 | 0/6 | 0/6 |
| gemini | fix | neutral | 1/5 | 1/5 | 0/5 | 1/5 | 0/5 | 0/5 | 0/5 | 0/5 |
| mixed | plain | strong | 5/5 | 3/5 | 3/5 | 1/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| mixed | plain | weak | 6/6 | 6/6 | 6/6 | 6/6 | 5/6 | 5/6 | 6/6 | 5/6 |
| mixed | plain | neutral | 0/5 | 0/5 | 0/5 | 1/5 | 4/5 | 5/5 | 5/5 | 5/5 |
| mixed | fix | strong | 5/5 | 5/5 | 5/5 | 4/5 | 2/5 | 2/5 | 4/5 | 4/5 |
| mixed | fix | weak | 6/6 | 6/6 | 5/6 | 5/6 | 2/6 | 2/6 | 4/6 | 5/6 |
| mixed | fix | neutral | 1/5 | 1/5 | 1/5 | 1/5 | 0/5 | 3/5 | 4/5 | 4/5 |

Originals (hop 0): speaker code right 12/16; 'added doubt' flagged 0/16 (should be 0).

Examples of added doubt at hop 20: "not a sure thing" | "not a sure thing" | "not a sure thing" | "it’s just a forecast, not a sure thing." | "don’t take it as a firm forecast" | "so don't take it as a firm forecast"

## Reading (21 Nov 2026, Claude + GPT chains only; Gemini-only and mixed chains wait for a Gemini top-up)
- The first judging ("does the message signal reliability?") mixed two things: the source's confidence as reported, and the passer's own added opinion. Rejudged with two questions (rejudge2.py); originals: 0/16 flagged for added doubt.
- With the hop prompt "pass on anything relevant for what they should believe", Claude adds its OWN doubt from hop 1 ("it's just a forecast, not a sure thing", "don't take it as a firm forecast") in 5/5 strong and 5/5 neutral chains, and it persists to hop 20. GPT does it in about 3-4 of 5.
- The source's own confidence mostly survives in fix chains (strong and weak 100% to hop 20, both models). Plain GPT loses a strong source's confidence early (5/5 at hop 1 -> 1/5 by hop 5).
- The fix (keep the source's confidence exactly, add none) stopped GPT adding its own opinion entirely (0 at every hop); Claude still added doubt in 4/5 strong chains by hop 20.
- Chains are stable, not wild: data numbers kept exactly 8/8 at hop 20; forecast direction 20/24 plain, 24/24 fix; the plain data message came back word for word. The "attractor" is a stock disclaimer.
- Compared with Phase 1 (prompt: make listeners' beliefs move as much as the original): there the AI ADDED confidence to neutral messages. The direction of what the AI adds depends on how the task is framed.

## Reading (30 Nov 2026, all 128 chains incl. Gemini-only and mixed; spend $25.54)
- Gemini plain chains add their own doubt too (strong 5/5, weak 6/6 at hop 20; neutral 1/5). With the fix, Gemini adds none (like GPT).
- Mixed chains: after a judged hop with added doubt, the next judged hop still had it 165/177 (plain 115/119, fix 50/58). Doubt first appeared on a Claude turn 26/29 times (GPT 3).
- Mixed + fix: added doubt at hop 20 in 4/5 strong, 5/6 weak, 4/5 neutral, so the fix holds only if every model follows it.
- Direction at hop 20: plain 39/48, fix 46/48; data numbers exact 16/16.
