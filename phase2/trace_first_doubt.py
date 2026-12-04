"""Judge EVERY hop of the fix-condition Claude and mixed chains (3 Dec 2026, Mark's go, cap +$1) to see where
added doubt first appears, and whether later agents added new doubt or only kept doubt already in the message
(the fix line told them to do both: don't add, don't drop)."""
import os, sys, json, collections
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "phase1"))
import run_phase2 as P, rejudge2 as J
R = P.R
R.CAP_USD = R.spent() + 1.0
OUT = os.path.join(HERE, "judged_allhops_fix.jsonl")
CT = ("claude", "mixed")
old = {(r["start"], r["ctype"], r["cond"], r["hop"], r["judge"]): r for r in R.jl_read(os.path.join(HERE, "judged2.jsonl"))}
done = {(r["start"], r["ctype"], r["cond"], r["hop"], r["judge"]) for r in R.jl_read(OUT)}
rows = [r for r in R.jl_read(os.path.join(HERE, "chains.jsonl")) if not r.get("error") and r["cond"] == "fix" and r["ctype"] in CT]
jobs = [(r, j) for r in rows for j in R.JUDGES if (r["start"], r["ctype"], "fix", r["hop"], j) not in old and (r["start"], r["ctype"], "fix", r["hop"], j) not in done]
print(len(jobs), "judge jobs; spend", round(R.spent(), 3), flush=True)
def go(job):
    r, j = job
    R.jl_append(OUT, {k: r[k] for k in ("start", "ctype", "cond", "hop")} | {"judge": j, **J.jone(j, r["text"])})
with ThreadPoolExecutor(10) as ex: list(ex.map(go, jobs))
by = collections.defaultdict(list)
for r in list(old.values()) + R.jl_read(OUT):
    if r["cond"] == "fix" and r["ctype"] in CT: by[(r["start"], r["ctype"], r["hop"])].append(r["added"])
D = lambda v: len(v) == 2 and all(a in ("doubt", "both") for a in v)
A = lambda v: any(a in ("doubt", "both") for a in v)
models = {(r["start"], r["ctype"], r["hop"]): r["model"] for r in rows}
L = ["# Where added doubt first appears (fix condition, every hop judged)", ""]
for ct in CT:
    starts = sorted({k[0] for k in by if k[1] == ct})
    first, newadds, chains_new, by_model = [], 0, 0, collections.Counter()
    for st in starts:
        f = next((h for h in range(1, 21) if D(by.get((st, ct, h), []))), None)
        first.append(f)
        had_new = False
        for h in range(1, 21):
            cur = by.get((st, ct, h), []); prev = by.get((st, ct, h - 1), []) if h > 1 else []
            if D(cur) and not A(prev):
                newadds += 1; had_new = True; by_model[models.get((st, ct, h), "?")] += 1
        chains_new += had_new
    L.append(f"## {ct}")
    L.append(f"- first hop with doubt (both judges), per chain: {first}")
    L.append(f"- chains where doubt appeared at hop 1 (first agent, clean input): {sum(1 for f in first if f == 1)}/{len(first)}")
    L.append(f"- chains with at least one NEW addition (doubt where the message it received had none flagged): {chains_new}/{len(first)}")
    L.append(f"- total new-addition events: {newadds}; by model making them: {dict(by_model)}")
    L.append("")
L.append(f"Spend now ${R.spent():.2f}")
open(os.path.join(HERE, "FIRST_DOUBT_TRACE_2026-12-03.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
