# The AI telephone game: models keep the source's confidence, then add their own confidence or doubt

*1 Dec 2026. Mark Johnson, Rowset LLC.*

When people pass on a forecast, they keep the forecast but lose how sure the source was. A large study by Graeber, Noy and Roth (more than 9,000 people across its experiments) showed this clearly. After one spoken handoff, people mentioned the forecast itself 87 to 95% of the time, but mentioned how reliable it was only 30 to 45% of the time.

AI agents increasingly hand work to each other. One agent summarizes, the next one acts on that summary. So I asked: **does the "how sure are we" part survive when AI passes a message to AI?** And what happens after 20 handoffs?

## What I did

"Claude", "GPT" and "Gemini" below mean three specific November 2026 models: Claude Sonnet 5.5, GPT-6.1 Sol and Gemini 4 Neon. Other versions may behave differently.

- **One handoff, same messages as the people study.** The authors published their forecast scripts: a speaker predicts that house prices or a company's sales will go up or down, said with strong confidence ("highly confident"), weak confidence ("not at all confident"), or no confidence wording (neutral). Each model passed on 24 two-forecast recordings, once each, in three ways: with the text in view; from its own short notes; and with the paper's reminder added ("you will be judged equally on how well you pass on... the level... [and] the reliability of the speaker's prediction"). The task, adapted from the paper: "You do well if their beliefs change as much as they would have changed if they had heard the original recording. So pass on anything from the original that you think would be relevant for how people change their beliefs."
- **Real human messages, same scoring.** The authors also released transcribed voice messages from their participants (Harvard Dataverse, CC0). I scored 338 of them, from the same strong and weak scripts, with the same two AI judges (GPT-6 Luna and Claude Haiku 5.5). A message counts only when both judges agree.
- **Long chains.** 16 starting messages (12 forecast scripts plus 4 data messages I wrote with made-up numbers), each passed on 20 times in a row. Four chain types: Claude only, GPT only, Gemini only, and mixed (Claude, then GPT, then Gemini, repeating). Each passer was told to pass on "anything you think is relevant for what they should believe". Half the chains also got a one-line fix (below). 128 chains in all, one run each.

## What I found

**1. At one handoff, AI keeps the source's confidence. People usually don't.** The people spoke from memory; the AI had the text in front of it. So this compares the two situations, not just people vs AI. The table uses the forecasts that state confidence in words (the human transcripts available cover those), 16 per model.

| On the strong and weak scripts | People (338) | Each AI model (16) |
|---|---|---|
| Kept which way the forecast went (my judges; stricter than the paper's "mentioned") | 3 in 4 | 16 of 16 |
| Signalled reliability the right way (sure vs unsure) | about 2 in 5 | 14 to 16 of 16 |
| Said how sure the source was, correctly | about 1 in 4 | 15 to 16 of 16 |
| Added their own doubt or confidence | about 1 in 14 | 0 to 1 of 16 |

On all 32 strong and weak forecasts, including those given as numbers, the models signalled reliability the right way in 25 (Claude), 29 (GPT) and 30 (Gemini) of 32. Memory isn't the whole story. When the models worked from their own short notes instead of the text, they still passed on reliability 31 or 32 times out of 32.

**2. On neutral messages, the AI often added confidence.** With the text in view, Claude added a sense of how reliable the forecast was to 10 of 16 neutral messages, almost all of it confidence ("fairly confident", "well-established"). GPT (5 of 16) and Gemini (4 of 16) were near the expected false-flag rate: one of the paper's neutral scripts says "backed by statistical evidence", so the judges flag about 4 in 16 even on untouched originals.

**The reminder that helps people pushed all three models to add more.** With the paper's reminder, Claude and GPT added a sense of reliability to all 16 of 16 neutral messages (about 9 of 16 clearly confident; the rest mixed, unclear, or for one GPT message, doubtful), and Gemini to 9 of 16, all confident. The reminder also lowered how often Claude and GPT signalled reliability the right way on strong and weak forecasts, to 22 and 23 of 32.

**3. In the long chains, the added stance was doubt, and it stuck.** Under the "what they should believe" instruction, by handoff 20 the passers had added their own doubt ("it's just a forecast, not a sure thing", "don't take it as a firm forecast") in 14 of 16 Claude chains, 12 of 16 Gemini chains, 9 of 16 GPT chains and 15 of 16 mixed chains. Most of it appeared within the first five handoffs and stayed. In plain mixed chains, once added doubt showed up, it was still there at the next checkpoint 115 of 119 times. Claude passed first in every mixed chain, so this doesn't show which model starts it. The one-handoff and long-chain set-ups differ in more than one way, so "confidence at one step, doubt in chains" is an observation, not a tested cause.

**4. Numbers held; direction mostly held.** After 20 handoffs, the numbers were exact in all 32 data-message chains (16 plain, 16 with the fix). The forecast's direction survived in about 4 of 5 plain chains (39 of 48) and 46 of 48 with the fix. Without the fix, a strong source's confidence was still there at handoff 20 in 5 of 5 Gemini chains, 3 of 5 Claude chains, and 1 of 5 GPT and mixed chains.

**5. A one-line fix works for keeping confidence, less so for not adding it.** The fix: "pass on how sure or unsure the source was, exactly as strongly as the message says it: do not add confidence or doubt that is not in the message, and do not drop any that is." With it, every model still reported a strong or weak source's confidence at handoff 20 in 11 of 11 chains. GPT and Gemini added no doubt at any checkpoint. Claude kept the source's confidence, but the fix didn't change its own hedging: 14 of 16 chains by handoff 20, with or without the fix (one run, one model version). Mixed chains ended up close to that (13 of 16). That fits the others keeping Claude's hedge, which the fix's "do not drop any" tells them to do, but Claude also passes every third turn, so this design can't separate the others keeping it from Claude adding it again.

## Why it matters

If you build agents that hand work to each other, check for the passer adding certainty or doubt that was never in the source, not only for warnings that disappear. In these chains, once a hedge appeared, it usually stayed to the end. Fixes designed for people don't carry over automatically. Test the exact handoff wording and the exact models you use.

## Limits

- This is a pilot: one run per message, 5 to 6 chains per starting-confidence group in each setting.
- **The judges are AI models.** (Update 2-3 Dec 2026: I hand-checked 40 of their scores; added doubt agreed 32 of 40, source's confidence only 15 of 40. See `hand_check/`. A from-memory version of the chains is in `phase3_memory/`.) On the people's transcripts, they found a reliability mention in about 3 in 5 (the paper's coders: 30 to 45%), and they disagreed with each other on about 1 in 6 (58 of 338). On the 5 neutral chain starting messages, they got "no confidence stated" right only once, so neutral chains are left out of the "kept the source's confidence" counts. The judges come from the same companies as two of the tested models. "Added doubt" on a source that was already unsure is the hardest call for the judges.
- The people spoke from memory after listening once; the AI wrote with the text in view or from notes. This design can't fully separate model behavior from memory, speaking vs writing, or the study's payment set-up.
- The chain counts come from checkpoints (handoffs 1, 2, 3, 4, 5, 7, 10, 15 and 20), not every handoff, and chains that share a starting message are not independent.
- I measured what the text says, not what a later agent or listener believed or did.
- The four data messages are made up for the test.

## Credit and data

Human scripts and transcripts: Graeber, Noy and Roth, "The Transmission of Reliable and Unreliable Information", *Quarterly Journal of Economics* 141(4), 2026; replication package [doi:10.7910/DVN/Y9AWF5](https://doi.org/10.7910/DVN/Y9AWF5). Closest AI work: Ghafouri and Ferrara, "Lost Before Translation: Social Information Transmission and Survival in AI-AI Communication" ([arXiv:2602.17674](https://arxiv.org/abs/2602.17674), 2026). They passed texts along AI-to-AI telephone-game chains and found texts of different certainty settle on moderate confidence, while hedges, quotes and attributions get stripped away. My strong-confidence chains losing confidence fits that settling. My chains adding hedges, instead of losing them, is a difference worth testing. What's new here is the same forecasts given to people, three current models plus mixed chains, and a one-line fix. Also related: Perez et al., "When LLMs Play the Telephone Game: Cultural Attractors as Conceptual Tools to Evaluate LLMs in Multi-turn Settings" ([arXiv:2407.04503](https://arxiv.org/abs/2407.04503), ICLR 2025). Code, prompts and all scored messages: [github.com/Rowset-LLC/ai-telephone-game](https://github.com/Rowset-LLC/ai-telephone-game).

Total API cost, including scoring the human transcripts: about $30.
