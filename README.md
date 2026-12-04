# The AI telephone game

Does the "how sure are we" part of a message survive when AI passes it to AI?

This repo has the code, prompts and every scored message behind the write-up at
https://rowset.co/tests/ai-telephone-game/. The same write-up is in `POST.md`.

## What's here

| Folder | What it does | Data files |
|---|---|---|
| `phase1/` | **One handoff.** Claude Sonnet 5.5, GPT-6.1 Sol and Gemini 4 Neon each pass on 24 two-forecast recordings, in three conditions: text in view, their own notes, and the paper's reminder. Two AI judges score each message. | `transmit.jsonl` (model messages), `judged.jsonl` (judge scores), `validate.jsonl` (the judges scoring the original scripts) |
| `phase2/` | **Long chains.** 16 starting messages passed on 20 times, by four chain types (each model alone, plus mixed), with and without a one-line fix. 128 chains in all. | `chains.jsonl` (every hop), `judged.jsonl`, `judged2.jsonl` (re-judged checkpoints), `judged_allhops_fix.jsonl` + `FIRST_DOUBT_TRACE_2026-12-03.md` (every hop of the Claude and mixed fix chains) |
| `phase3_memory/` | **From memory** (added 3 Dec 2026). Same chains, but each agent writes short notes, the message is removed, and it passes it on from its notes. | `chains.jsonl`, `judged.jsonl`, plus a partial second Claude run (`*_run2`) |
| `hand_check/` | **Hand-check** (added 2 Dec 2026). The author's blind answers on 40 judged messages. | `hand_check_40.csv` |
| `phase_human/` | **Human comparison.** The same two judges score 338 real human voice-message transcripts from the original study. | `judged.jsonl` (scores only; the transcripts are not copied here) |

Each folder's `RESULTS.md` has the tables.

## Running it

```
pip install anthropic requests google-genai
export ANTHROPIC_API_KEY=...  OPENAI_API_KEY=...  GEMINI_API_KEY=...
python phase1/run_phase1.py validate|transmit|judge|report
python phase2/run_phase2.py chains|judge|report
python phase2/rejudge2.py
```

`phase_human/human_compare.py` needs the human transcripts from the original replication package:
1. Go to doi:10.7910/DVN/Y9AWF5 (CC0).
2. Download data file 14060450.
3. Save it as `sources/gnr_replication/f_14060450`, next to the phase folders.

Each script has a hard spending cap (`CAP_USD`). The whole study cost about $30 in API calls.

The model names are November 2026 snapshots. Other versions may behave differently.

## Credit and limits

- **Forecast scripts and human transcripts:** Graeber, Noy and Roth, "The Transmission of Reliable and Unreliable Information", Quarterly Journal of Economics 141(4), 2026. Replication package doi:10.7910/DVN/Y9AWF5 (CC0).
- **`phase1/stimuli.py`** rebuilds their modular scripts (Appendix C). Two small text fixes are noted at the top of that file.
- **The judges are AI models** (GPT-6 Luna and Claude Haiku 5.5). Update 2-3 Dec 2026: I hand-checked 40 of their scores (`hand_check/`): added doubt agreed 32 of 40, source's confidence only 15 of 40.
- **This is a pilot:** one run per message.

## Licence

- **Code:** MIT (see `LICENSE`).
- **Model outputs and scores in this repo:** CC BY 4.0. Credit "Rowset LLC, AI telephone game (2026)".
