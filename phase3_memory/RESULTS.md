# Phase 3: passing the message on from memory (2-3 Dec 2026)

**Setup.** Same 16 starting messages and plain instruction as phase 2, 20 handoffs. At each handoff the agent reads the message, writes notes of at most 30 words, the message is removed, and it passes the message on from its notes only. The next agent sees only that retelling. Same two judges (GPT-6 Luna, Claude Haiku 5.5); a cell counts only when both agree.

| Chain | Kept source's confidence, handoff 1 | Handoff 20 | Added own doubt, handoff 20 |
|---|---|---|---|
| Claude | 10/16 | 4/12 | 12/12 |
| GPT | 11/16 | 9/16 | 4/16 |
| Gemini | 11/16 | 10/16 | 6/16 |
| Mixed | 11/16 | 3/12 | 11/12 |

Strong and weak starting messages only (neutral left out, as in phase 2), handoff 1 kept: Claude 9/11, GPT 8/11, Gemini 8/11, mixed 10/11.

Text-in-view comparison (phase 2, plain, handoff 20, added doubt): Claude 14/16, GPT 9/16, Gemini 12/16, mixed 15/16. From memory, GPT and Gemini added doubt about half as often; Claude and mixed chains added it about as often.

Numbers kept word for word at handoff 20 (data messages): 15/16.

**Unfinished chains.** 4 Claude and 4 mixed chains stopped partway: on a retell step the Claude API returned a refusal (`stop_reason: "refusal"`, no text) on every retry, so those chains could not continue. A second Claude run (`chains_run2.jsonl`, `judged_run2.jsonl`) stopped the same way in all 16 chains by handoff 5. Its handoff-1 results repeat run 1 (kept 9/12, added doubt 12/12). Claude's handoff-20 memory numbers therefore come from one run of 12 chains.

**Other caveats.** At handoff 1, many Claude and mixed messages mention that the passer can no longer see the message (the instructions said so); this can read as doubt. One run per setting.
