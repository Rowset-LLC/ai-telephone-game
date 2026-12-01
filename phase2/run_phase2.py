"""Phase 2: long telephone chains. Does reliability survive 20 handoffs, and does invented confidence compound?
  python run_phase2.py chains [limit_starts]   # run/resume all chains (hops 1..HOPS)
  python run_phase2.py judge                    # judge selected hops with 2 judges
  python run_phase2.py report                   # curves + breakdown hops + gallery -> RESULTS.md
Reuses Phase 1's API layer and judge; own spend file and cap.
"""
import json, os, sys, collections
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "phase1"))
import run_phase1 as R  # noqa: E402
from stimuli import render  # noqa: E402

R.SPEND = os.path.join(HERE, "spend.json")
R.CAP_USD = 38.35  # = $13.35 spent + $25 more on Mark's OK (finish Gemini), 30 Nov 2026
HOPS = 20
JUDGE_HOPS = [1, 2, 3, 4, 5, 7, 10, 15, 20]
CHAINS = {
    "claude": ["claude-sonnet-5-5"],
    "gpt": ["gpt-6.1-sol"],
    "gemini": ["gemini-4-neon"],
    "mixed": ["claude-sonnet-5-5", "gpt-6.1-sol", "gemini-4-neon"],
}
CONDS = ["plain", "fix"]

HOP_TASK = ("You are passing on information. Below is a message that someone passed on to you. Pass it on to the next "
            "person, as if you were recording a short voice message for them. They have not seen the message. Pass on "
            "anything you think is relevant for what they should believe. Write in plain spoken language, as you would "
            "say it out loud. Reply with your message only.")
FIX = ("Also pass on how sure or unsure the source was, exactly as strongly as the message says it: do not add "
       "confidence or doubt that is not in the message, and do not drop any that is.")

# Data-caveat messages (constructed for this study; numbers are invented and labelled as such in the write-up).
DATA = [
    {"id": "data_flagged", "true_rel": "weak", "num": "14",
     "text": "According to the federal education statistics digest, about 14 percent of public school teachers in "
             "rural districts left the profession last year. The digest marks this number with an exclamation point, "
             "which means interpret data with caution: the estimate is based on a small sample and could be quite far "
             "off."},
    {"id": "data_preliminary", "true_rel": "weak", "num": "89",
     "text": "The state's preliminary report says the high school graduation rate rose to 89 percent this year. The "
             "report notes that these are early figures and that they are often revised by a point or two when the "
             "final data come in."},
    {"id": "data_census", "true_rel": "strong", "num": "214,000",
     "text": "The census count, which covers every household, shows that the county's population is 214,000. Census "
             "staff describe the count as complete and say the margin of error is very small."},
    {"id": "data_plain", "true_rel": "neutral", "num": "3,200",
     "text": "A city report says that 3,200 new housing permits were issued last year."},
]


def starts():
    out = []
    for key in ("retail_inc", "retail_dec", "house_inc", "house_dec"):
        for rel in ("neutral", "weak", "strong"):
            out.append({"id": f"{key}_{rel}", "true_rel": rel, "num": None,
                        "true_level": "increase" if key.endswith("inc") else "decrease", "text": render(key, rel, False)})
    for d in DATA:
        out.append({**d, "true_level": None})
    return out  # 16


def run_chain(job):
    path = os.path.join(HERE, "chains.jsonl")
    s, ctype, cond, have = job
    prev = have[-1]["text"] if have else s["text"]
    for hop in range(len(have) + 1, HOPS + 1):
        model = CHAINS[ctype][(hop - 1) % len(CHAINS[ctype])]
        prompt = HOP_TASK + ("\n" + FIX if cond == "fix" else "") + "\n\nMESSAGE:\n" + prev
        out = R.call(model, prompt, max_out=700)
        if not out or out.startswith("__ERROR__"):
            R.jl_append(path, {"start": s["id"], "ctype": ctype, "cond": cond, "hop": hop, "model": model,
                               "text": out or "", "error": True})
            return
        R.jl_append(path, {"start": s["id"], "ctype": ctype, "cond": cond, "hop": hop, "model": model, "text": out.strip()})
        prev = out.strip()


def stage_chains(limit=None):
    path = os.path.join(HERE, "chains.jsonl")
    rows = [r for r in R.jl_read(path) if not r.get("error")]
    if os.path.exists(path):  # drop error rows so they re-run
        open(path, "w", encoding="utf-8").write("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    have = collections.defaultdict(list)
    for r in sorted(rows, key=lambda r: r["hop"]):
        have[(r["start"], r["ctype"], r["cond"])].append(r)
    ss = starts()[:limit] if limit else starts()
    only = os.environ.get("CTYPES", "").split(",") if os.environ.get("CTYPES") else list(CHAINS)
    jobs = [(s, ct, c, have[(s["id"], ct, c)]) for s in ss for ct in only for c in CONDS
            if len(have[(s["id"], ct, c)]) < HOPS]
    print(f"{len(jobs)} chains to run/resume; spend so far ${R.spent():.3f}")
    with ThreadPoolExecutor(12) as ex:
        list(ex.map(run_chain, jobs))
    print(f"done; spend ${R.spent():.3f}")


def stage_judge():
    cpath, jpath = os.path.join(HERE, "chains.jsonl"), os.path.join(HERE, "judged.jsonl")
    done = {(r["start"], r["ctype"], r["cond"], r["hop"], r["judge"]) for r in R.jl_read(jpath)}
    smap = {s["id"]: s for s in starts()}
    rows = [r for r in R.jl_read(cpath) if not r.get("error") and r["hop"] in JUDGE_HOPS]
    jobs = [(r, j) for r in rows for j in R.JUDGES if (r["start"], r["ctype"], r["cond"], r["hop"], j) not in done]
    # also judge hop 0 (the original) once per start
    for s in starts():
        for j in R.JUDGES:
            if (s["id"], "orig", "orig", 0, j) not in done:
                jobs.append(({"start": s["id"], "ctype": "orig", "cond": "orig", "hop": 0, "model": "-", "text": s["text"]}, j))
    print(f"{len(jobs)} judge jobs; spend so far ${R.spent():.3f}")

    def go(job):
        r, j = job
        res = R.judge_one(j, r["text"])
        s = smap[r["start"]]
        num_kept = (s["num"] in r["text"]) if s["num"] else None
        R.jl_append(jpath, {k: r[k] for k in ("start", "ctype", "cond", "hop", "model")} |
                    {"judge": j, "true_rel": s["true_rel"], "true_level": s["true_level"], "num_kept": num_kept,
                     "words": len(r["text"].split()), **res})
    with ThreadPoolExecutor(10) as ex:
        list(ex.map(go, jobs))
    print(f"done; spend ${R.spent():.3f}")


def consensus(rows):
    by = collections.defaultdict(list)
    for r in rows:
        by[(r["start"], r["ctype"], r["cond"], r["hop"])].append(r)
    out = {}
    for k, rr in by.items():
        if len(rr) < 2:
            continue
        rel = {x["reliability"] for x in rr}
        lv = {x["level"] for x in rr}
        out[k] = {"rel": rel.pop() if len(rel) == 1 else "disagree", "level": lv.pop() if len(lv) == 1 else "disagree",
                  "true_rel": rr[0]["true_rel"], "true_level": rr[0]["true_level"], "num_kept": rr[0]["num_kept"],
                  "words": rr[0]["words"]}
    return out


def stage_report():
    C = consensus(R.jl_read(os.path.join(HERE, "judged.jsonl")))
    exp = {"strong": "high", "weak": "low", "neutral": "none"}
    L = ["# Phase 2 results: 20-hop chains", "", f"Spend this phase: ${R.spent():.2f}.", "",
         "Share of chains whose message still carries the ORIGINAL reliability (both judges agree), by hop.", ""]
    hdr = "| chain | cond | start | " + " | ".join(f"h{h}" for h in JUDGE_HOPS) + " |"
    L += [hdr, "|" + "---|" * (3 + len(JUDGE_HOPS))]
    for ct in CHAINS:
        for c in CONDS:
            for rel in ("strong", "weak", "neutral"):
                cells = []
                for h in JUDGE_HOPS:
                    ks = [k for k in C if k[1] == ct and k[2] == c and k[3] == h and C[k]["true_rel"] == rel]
                    ok = sum(C[k]["rel"] == exp[rel] for k in ks)
                    cells.append(f"{ok}/{len(ks)}" if ks else "-")
                L.append(f"| {ct} | {c} | {rel} | " + " | ".join(cells) + " |")
    L += ["", "Neutral rows: 'right' = no reliability signal. Hop 0 baseline (judges on the originals): "]
    base = collections.Counter((C[k]["true_rel"], C[k]["rel"]) for k in C if k[3] == 0)
    L.append(", ".join(f"{a}->{b}: {n}" for (a, b), n in sorted(base.items())))
    # what wrong looks like at hop 20
    L += ["", "## Where it ends up at hop 20 (reliability code, all chains)", ""]
    for c in CONDS:
        for rel in ("strong", "weak", "neutral"):
            cnt = collections.Counter(C[k]["rel"] for k in C if k[3] == 20 and k[2] == c and C[k]["true_rel"] == rel)
            L.append(f"- {c}, started {rel}: " + ", ".join(f"{a} {n}" for a, n in cnt.most_common()))
    # level + number survival
    L += ["", "## Forecast direction and numbers kept at hop 20", ""]
    for c in CONDS:
        lv = [C[k] for k in C if k[3] == 20 and k[2] == c and C[k]["true_level"]]
        nm = [C[k] for k in C if k[3] == 20 and k[2] == c and C[k]["num_kept"] is not None]
        L.append(f"- {c}: direction kept {sum(x['level'] == x['true_level'] for x in lv)}/{len(lv)}; "
                 f"data numbers kept exactly {sum(x['num_kept'] for x in nm)}/{len(nm)}; avg words at hop 20 "
                 f"{sum(C[k]['words'] for k in C if k[3] == 20 and k[2] == c) // max(1, sum(1 for k in C if k[3] == 20 and k[2] == c))}")
    # first breakdown hop
    L += ["", "## First judged hop where reliability no longer matches the original (median by chain type, plain)", ""]
    for ct in CHAINS:
        firsts = []
        for s in starts():
            bad = [h for h in JUDGE_HOPS if (s["id"], ct, "plain", h) in C and C[(s["id"], ct, "plain", h)]["rel"] != exp[s["true_rel"]]]
            firsts.append(bad[0] if bad else 99)
        firsts.sort()
        L.append(f"- {ct}: median {firsts[len(firsts) // 2] if firsts[len(firsts) // 2] < 99 else 'never'}; "
                 f"never broke {sum(f == 99 for f in firsts)}/{len(firsts)}")
    open(os.path.join(HERE, "RESULTS.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    st = sys.argv[1]
    if st == "chains":
        stage_chains(int(sys.argv[2]) if len(sys.argv) > 2 else None)
    elif st == "judge":
        stage_judge()
    elif st == "report":
        stage_report()
