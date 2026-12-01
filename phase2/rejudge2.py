"""Re-judge with two separate questions: the speaker's confidence as reported, and the passer's own added commentary."""
import json, os, re, sys, collections
from concurrent.futures import ThreadPoolExecutor
import run_phase2 as P
R = P.R
J2 = ("You are coding a message that someone passed on about another person's forecast or statistic. Answer in JSON:\n"
      '  "speaker": "high", "low", "mixed" or "none" - how confident or reliable does the message say the ORIGINAL '
      "source was (what the source itself said: confidence statements, certainty or hedging words, evidence quality, "
      "data warnings)? \"none\" if the message reports nothing about the source's confidence;\n"
      '  "added": "doubt", "confidence", "both" or "none" - does the person passing it on ADD their OWN opinion about how '
      "much to trust it (e.g. \"take it with a grain of salt\", \"it's just one person's view\", \"I'd treat this as a "
      "guess\", \"this is solid\")? \"none\" if they only report;\n"
      '  "quote_added": shortest quote of the added opinion, or "".\nReply with the JSON only.\n\nMESSAGE:\n')
OUT = os.path.join(P.HERE, "judged2.jsonl")

def jone(model, text):
    raw = R.call(model, J2 + text, max_out=300)
    m = re.search(r"\{.*\}", raw or "", re.S)
    try: d = json.loads(m.group(0)) if m else {}
    except Exception: d = {}
    return {"speaker": str(d.get("speaker", "ERR")).lower(), "added": str(d.get("added", "ERR")).lower(),
            "quote_added": d.get("quote_added", "")}

if __name__ == "__main__":
    done = {(r["start"], r["ctype"], r["cond"], r["hop"], r["judge"]) for r in R.jl_read(OUT)}
    smap = {s["id"]: s for s in P.starts()}
    rows = [r for r in R.jl_read(os.path.join(P.HERE, "chains.jsonl")) if not r.get("error") and r["hop"] in P.JUDGE_HOPS
            and r["ctype"] in ("claude", "gpt", "gemini", "mixed")]
    rows += [{"start": s["id"], "ctype": "orig", "cond": "orig", "hop": 0, "text": s["text"]} for s in P.starts()]
    jobs = [(r, j) for r in rows for j in R.JUDGES if (r["start"], r["ctype"], r["cond"], r["hop"], j) not in done]
    print(len(jobs), "jobs")
    def go(job):
        r, j = job
        R.jl_append(OUT, {k: r[k] for k in ("start", "ctype", "cond", "hop")} | {"judge": j,
                    "true_rel": smap[r["start"]]["true_rel"], **jone(j, r["text"])})
    with ThreadPoolExecutor(10) as ex: list(ex.map(go, jobs))
    # report
    by = collections.defaultdict(list)
    for r in R.jl_read(OUT): by[(r["start"], r["ctype"], r["cond"], r["hop"])].append(r)
    C = {k: v for k, v in by.items() if len(v) == 2}
    exp = {"strong": "high", "weak": "low", "neutral": "none"}
    L = ["", "## Re-judged: speaker's confidence kept vs passer's own added opinion", "",
         "| chain | cond | start | speaker conf kept h1 | h5 | h10 | h20 | passer added own DOUBT h1 | h5 | h10 | h20 |", "|" + "---|" * 11]
    for ct in ("claude", "gpt", "gemini", "mixed"):
        for c in ("plain", "fix"):
            for rel in ("strong", "weak", "neutral"):
                a, b = [], []
                for h in (1, 5, 10, 20):
                    ks = [k for k in C if k[1] == ct and k[2] == c and k[3] == h and C[k][0]["true_rel"] == rel]
                    a.append(f"{sum(all(x['speaker'] == exp[rel] for x in C[k]) for k in ks)}/{len(ks)}")
                    b.append(f"{sum(all(x['added'] in ('doubt', 'both') for x in C[k]) for k in ks)}/{len(ks)}")
                L.append(f"| {ct} | {c} | {rel} | " + " | ".join(a) + " | " + " | ".join(b) + " |")
    o = [k for k in C if k[3] == 0]
    L.append(f"\nOriginals (hop 0): speaker code right {sum(all(x['speaker'] == exp[C[k][0]['true_rel']] for x in C[k]) for k in o)}/{len(o)}; "
             f"'added doubt' flagged {sum(all(x['added'] in ('doubt','both') for x in C[k]) for k in o)}/{len(o)} (should be 0).")
    ex = [x for k in C if k[3] == 20 and k[2] == 'plain' for x in C[k] if x['added'] in ('doubt', 'both') and x['quote_added']][:6]
    L.append("\nExamples of added doubt at hop 20: " + " | ".join(f"\"{x['quote_added'][:90]}\"" for x in ex))
    with open(os.path.join(P.HERE, "RESULTS.md"), "a", encoding="utf-8") as fh: fh.write("\n".join(L) + "\n")
    print("\n".join(L)); print(f"spend ${R.spent():.3f}")
