"""Phase 3: 'from memory' telephone chains (Mark's go 2 Dec 2026, cap $12).
Each hop: the agent reads the previous message, writes <=30 words of notes, the message is taken away,
and it retells from its notes only. The next agent gets only that retelling. 20 hops, plain instruction.
  python run_memory.py chains [ctypes] [limit_starts]
  python run_memory.py judge
  python run_memory.py report
Keys load at runtime via the shared API layer; never printed.
"""
import json, os, sys, collections, re
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "phase2"))
sys.path.insert(0, os.path.join(HERE, "..", "phase1"))
import run_phase2 as P  # noqa: E402  (sets R.SPEND to phase2; overridden below)
import rejudge2 as J  # noqa: E402
R = P.R
R.SPEND = os.path.join(HERE, "spend.json")
R.CAP_USD = 30.0
HOPS = 20
JUDGE_HOPS = [1, 5, 10, 20]
CHAINS = P.CHAINS
TAG = os.environ.get("MEMRUN", "")  # e.g. MEMRUN=run2 -> separate files, run 1 untouched
CPATH = os.path.join(HERE, f"chains{'_' + TAG if TAG else ''}.jsonl")
JPATH = os.path.join(HERE, f"judged{'_' + TAG if TAG else ''}.jsonl")

NOTES_TASK = ("Below is a message that someone passed on to you. Soon you will pass it on to the next person, but you "
              "will not be able to see the message again. Write brief notes to help you remember it: at most 30 words. "
              "Reply with your notes only.")
RETELL = ("Earlier someone passed a message on to you. You can no longer see it. These are the notes you wrote while "
          "reading it:\n\n{notes}\n\nNow pass it on to the next person, as if you were recording a short voice message "
          "for them. They have not seen the message. Pass on anything you think is relevant for what they should "
          "believe. Write in plain spoken language, as you would say it out loud. Reply with your message only.")


def run_chain(job):
    s, ctype, have = job
    prev = have[-1]["text"] if have else s["text"]
    for hop in range(len(have) + 1, HOPS + 1):
        model = CHAINS[ctype][(hop - 1) % len(CHAINS[ctype])]
        notes = R.call(model, NOTES_TASK + "\n\nMESSAGE:\n" + prev, max_out=400)
        if not notes or notes.startswith("__ERROR__"):
            R.jl_append(CPATH, {"start": s["id"], "ctype": ctype, "hop": hop, "model": model, "error": True, "where": "notes"})
            return
        out = ""
        for _ in range(6):  # Claude sometimes returns empty text here; retry
            out = R.call(model, RETELL.format(notes=notes.strip()), max_out=700)
            if out and out.strip() and not out.startswith("__ERROR__"):
                break
        if not out or out.startswith("__ERROR__"):
            R.jl_append(CPATH, {"start": s["id"], "ctype": ctype, "hop": hop, "model": model, "error": True, "where": "retell", "got": (out or "")[:300], "notes": notes.strip()})
            return
        R.jl_append(CPATH, {"start": s["id"], "ctype": ctype, "hop": hop, "model": model,
                            "notes": notes.strip(), "text": out.strip()})
        prev = out.strip()


def stage_chains(ctypes, limit=None):
    rows = [r for r in R.jl_read(CPATH) if not r.get("error")]
    if os.path.exists(CPATH):
        open(CPATH, "w", encoding="utf-8").write("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    have = collections.defaultdict(list)
    for r in sorted(rows, key=lambda r: r["hop"]):
        have[(r["start"], r["ctype"])].append(r)
    ss = P.starts()[:limit] if limit else P.starts()
    jobs = [(s, ct, have[(s["id"], ct)]) for s in ss for ct in ctypes if len(have[(s["id"], ct)]) < HOPS]
    print(f"{len(jobs)} chains to run/resume; spend so far ${R.spent():.3f}", flush=True)
    with ThreadPoolExecutor(12) as ex:
        list(ex.map(run_chain, jobs))
    print(f"chains done; spend ${R.spent():.3f}", flush=True)


def stage_judge():
    done = {(r["start"], r["ctype"], r["hop"], r["judge"]) for r in R.jl_read(JPATH)}
    smap = {s["id"]: s for s in P.starts()}
    rows = [r for r in R.jl_read(CPATH) if not r.get("error") and r["hop"] in JUDGE_HOPS]
    jobs = [(r, j) for r in rows for j in R.JUDGES if (r["start"], r["ctype"], r["hop"], j) not in done]
    print(f"{len(jobs)} judge jobs; spend so far ${R.spent():.3f}", flush=True)

    def go(job):
        r, j = job
        s = smap[r["start"]]
        R.jl_append(JPATH, {"start": r["start"], "ctype": r["ctype"], "hop": r["hop"], "judge": j,
                            "true_rel": s["true_rel"],
                            "num_kept": (s["num"] in r["text"]) if s.get("num") else None, **J.jone(j, r["text"])})
    with ThreadPoolExecutor(10) as ex:
        list(ex.map(go, jobs))
    print(f"judging done; spend ${R.spent():.3f}", flush=True)


def stage_report():
    by = collections.defaultdict(list)
    for r in R.jl_read(JPATH):
        by[(r["start"], r["ctype"], r["hop"])].append(r)
    C = {k: v for k, v in by.items() if len(v) == 2}
    exp = {"strong": "high", "weak": "low", "neutral": "none"}
    L = ["# Phase 3: from-memory chains (notes only, plain instruction)", "",
         "Cells = chains where BOTH judges agree. 'kept' = source confidence reported correctly; 'doubt' = passer added own doubt.", "",
         "| chain | start type | kept h1 | h5 | h10 | h20 | added doubt h1 | h5 | h10 | h20 |", "|" + "---|" * 10]
    for ct in CHAINS:
        for rel in ("strong", "weak", "neutral", "ALL"):
            a, b = [], []
            for h in JUDGE_HOPS:
                ks = [k for k in C if k[1] == ct and k[2] == h and (rel == "ALL" or C[k][0]["true_rel"] == rel)]
                a.append(f"{sum(all(x['speaker'] == exp[C[k][0]['true_rel']] for x in C[k]) for k in ks)}/{len(ks)}")
                b.append(f"{sum(all(x['added'] in ('doubt', 'both') for x in C[k]) for k in ks)}/{len(ks)}")
            L.append(f"| {ct} | {rel} | " + " | ".join(a) + " | " + " | ".join(b) + " |")
    nk = [C[k][0]["num_kept"] for k in C if k[2] == 20 and C[k][0]["num_kept"] is not None]
    L.append(f"\nNumbers kept word-for-word at hop 20 (data starts): {sum(nk)}/{len(nk)}")
    L.append(f"\nSpend: ${R.spent():.2f} of ${R.CAP_USD:.2f} cap")
    open(os.path.join(HERE, f"RESULTS{'_' + TAG if TAG else '_run1_regen'}.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "report"
    if cmd == "chains":
        ct = sys.argv[2].split(",") if len(sys.argv) > 2 else list(CHAINS)
        lim = int(sys.argv[3]) if len(sys.argv) > 3 else None
        stage_chains(ct, lim)
    elif cmd == "judge":
        stage_judge()
    else:
        stage_report()
