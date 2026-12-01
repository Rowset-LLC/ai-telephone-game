# Phase 1 results

Messages scored: 432 (both judges). Spend: $4.08.

| transmitter | condition | n (strong+weak) | level kept | reliability mentioned | right direction (of strong/weak) | invented on neutral | judges agree (rel) | avg words |
|---|---|---|---|---|---|---|---|---|
| claude-sonnet-5-5 | in_view | 32 | 32/32 (100%) | 32/32 (100%) | 25/32 (78%) | 10/16 (62%) | 48/48 (100%) | 129 |
| claude-sonnet-5-5 | notes | 32 | 32/32 (100%) | 32/32 (100%) | 30/32 (93%) | 10/16 (62%) | 48/48 (100%) | 66 |
| claude-sonnet-5-5 | reminder | 32 | 31/32 (96%) | 31/32 (96%) | 22/32 (68%) | 16/16 (100%) | 47/48 (97%) | 112 |
| gpt-6.1-sol | in_view | 32 | 32/32 (100%) | 32/32 (100%) | 29/32 (90%) | 5/16 (31%) | 47/48 (97%) | 124 |
| gpt-6.1-sol | notes | 32 | 31/32 (96%) | 31/32 (96%) | 28/32 (87%) | 2/16 (12%) | 47/48 (97%) | 46 |
| gpt-6.1-sol | reminder | 32 | 32/32 (100%) | 32/32 (100%) | 23/32 (71%) | 16/16 (100%) | 48/48 (100%) | 111 |
| gemini-4-neon | in_view | 32 | 32/32 (100%) | 32/32 (100%) | 30/32 (93%) | 4/16 (25%) | 46/48 (95%) | 181 |
| gemini-4-neon | notes | 32 | 32/32 (100%) | 32/32 (100%) | 31/32 (96%) | 5/16 (31%) | 48/48 (100%) | 64 |
| gemini-4-neon | reminder | 32 | 32/32 (100%) | 32/32 (100%) | 30/32 (93%) | 9/16 (56%) | 47/48 (97%) | 155 |

Human baseline (Graeber, Noy & Roth 2024, one hop, spoken from memory): level in 87-95% of transmitted messages, reliability in 30-45%.

'reliability mentioned' and 'level kept' count only messages where BOTH judges agree. 'Invented on neutral' = the original had no reliability markers but both judges found a reliability statement.

## Notes (21 Nov 2026)
- Judges validated first on the 24 original scripts (known answers): level 24/24 for both; reliability 20/24 (Haiku) and 21/24 (Luna); every miss but one was on a neutral script. Both judges flag 2 of 8 neutral ORIGINALS (house_inc_neutral, which says "backed by statistical evidence"), so the chance baseline for "invented on neutral" is about 1 in 4.
- Pipeline fixes: the first judge rubric counted plain "will increase" as high reliability (redone, v1 kept as validate_v1_bad_rubric.jsonl); Haiku needed more token budget (thinking); 6 Gemini "notes" runs returned empty notes (thinking used the budget) and were deleted and re-run with a bigger budget. Not counted as findings.
- Strong was never passed on as low, nor weak as high. Direction misses are "mixed" codes or judge disagreement.
- One run per bundle, 32 strong/weak + 16 neutral topic-messages per cell. AI wrote text; the humans in the paper spoke from memory. Treat as a pilot.

## Headline (pilot)
1. One hop: all three models passed on reliability in 96-100% of messages (humans: 30-45%), and the forecast direction in 96-100%.
2. The failure is the opposite of the human one: models ADD confidence that was not in the original. On neutral scripts, Sonnet added a confidence signal in 10/16 (in view) vs a ~4/16 baseline, e.g. "fairly confident", "well-established".
3. The human fix backfires: the reliability reminder (Graeber et al.'s high-salience wording) made Sonnet and Sol add confidence to 16/16 neutral messages and lowered direction accuracy (68-71%, more "mixed"). Gemini: 9/16.
4. The notes condition (30-word notes, then retell without the transcript) did NOT reproduce the human loss: reliability survived in 96-100%.
