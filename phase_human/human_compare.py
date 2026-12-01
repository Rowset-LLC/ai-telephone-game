"""Score the 338 human transmissions from Graeber, Noy & Roth's replication package (CC0, doi:10.7910/DVN/Y9AWF5,
file transcripts_formerge) with the SAME judges and rubrics as our AI runs, plus the matching AI Phase 1 messages
(in_view, qualitative, strong/weak) under the two-question rubric. Output: RESULTS.md here.
"""
import json, os, re, sys, collections
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
TG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(TG, "phase1"))
sys.path.insert(0, os.path.join(TG, "phase2"))
import run_phase1 as R  # noqa: E402
import rejudge2  # noqa: E402  (two-question rubric: jone)

R.SPEND = os.path.join(HERE, "spend.json")
R.CAP_USD = 2.0
OUT = os.path.join(HERE, "judged.jsonl")
DTA = os.path.join(TG, "sources", "gnr_replication", "f_14060450")


def classify(orig):
    t = orig.lower()
    topic = "retail" if "retail" in t else "house"
    rel = "weak" if ("not at all confident" in t or "only 10%" in t) else "strong" if (
        "highly confident" in t or "more than 90%" in t) else "neutral"
    level = "decrease" if re.search(r"(fall strongly|strongly decrease|will strongly decrease)", t) else "increase"
    quant = ("8 percent" in t) or ("by about 10%" in t)
    return topic, rel, level, quant


def load_humans():
    import pandas as pd
    df = pd.read_stata(DTA, convert_categoricals=False)
    out = []
    for _, r in df.iterrows():
        topic, rel, level, quant = classify(r["original"])
        out.append({"src": "human", "id": r["transmitter_id"], "topic": topic, "rel": rel, "level": level,
                    "quant": quant, "text": str(r["transcript"])})
    return out


def load_ai():
    out = []
    bmap = {b["bid"]: b for b in R.bundles()}
    for r in R.jl_read(os.path.join(TG, "phase1", "transmit.jsonl")):
        if r["cond"] != "in_view" or r["out"].startswith("__ERROR__"):
            continue
        parts = R.split_topics(r["out"])
        for topic in ("house", "retail"):
            it = bmap[r["bid"]][topic]
            if it["quant"] or it["rel"] == "neutral" or not parts.get(topic):
                continue
            out.append({"src": r["model"], "id": f"{r['bid']}|{topic}", "topic": topic, "rel": it["rel"],
                        "level": it["level"], "quant": False, "text": parts[topic]})
    return out


def run():
    items = load_humans() + load_ai()
    done = {(r["src"], r["id"], r["judge"]) for r in R.jl_read(OUT)}
    jobs = [(it, j) for it in items for j in R.JUDGES if (it["src"], it["id"], j) not in done]
    print(f"{len(items)} messages ({sum(i['src'] == 'human' for i in items)} human), {len(jobs)} judge jobs")

    def go(job):
        it, j = job
        a = R.judge_one(j, it["text"])
        b = rejudge2.jone(j, it["text"])
        R.jl_append(OUT, {k: it[k] for k in ("src", "id", "topic", "rel", "level", "quant")} |
                    {"judge": j, "level_code": a["level"], "rel_code": a["reliability"], "speaker": b["speaker"],
                     "added": b["added"], "quote_added": b["quote_added"], "words": len(it["text"].split())})
    with ThreadPoolExecutor(10) as ex:
        list(ex.map(go, jobs))
    print(f"spend ${R.spent():.3f}")


def report():
    rows = R.jl_read(OUT)
    by = collections.defaultdict(list)
    for r in rows:
        by[(r["src"], r["id"])].append(r)
    C = [v for v in by.values() if len(v) == 2]
    exp = {"strong": "high", "weak": "low"}
    agree = lambda v, f: len({x[f] for x in v}) == 1
    srcs = ["human", "claude-sonnet-5-5", "gpt-6.1-sol", "gemini-4-neon"]
    L = ["# Humans vs AI, one handoff, same 8 scripts, same judges", "",
         "Humans: 338 transcribed voice messages from Graeber, Noy & Roth's replication package (CC0). AI: Phase 1 "
         "'in view' messages on the same qualitative strong/weak scripts. Counts need BOTH judges to agree.", "",
         "| who | n | direction kept | reliability mentioned | reliability right way | source's confidence reported right | added OWN doubt | added OWN confidence | avg words |",
         "|---|---|---|---|---|---|---|---|---|"]
    for s in srcs:
        v = [x for x in C if x[0]["src"] == s]
        if not v:
            continue
        n = len(v)
        f = lambda cond: f"{sum(1 for x in v if cond(x))}/{n} ({100 * sum(1 for x in v if cond(x)) // n}%)"
        L.append("| " + " | ".join([
            "people" if s == "human" else s, str(n),
            f(lambda x: agree(x, "level_code") and x[0]["level_code"] == x[0]["level"]),
            f(lambda x: all(y["rel_code"] in ("high", "low", "mixed") for y in x)),
            f(lambda x: agree(x, "rel_code") and x[0]["rel_code"] == exp[x[0]["rel"]]),
            f(lambda x: agree(x, "speaker") and x[0]["speaker"] == exp[x[0]["rel"]]),
            f(lambda x: all(y["added"] in ("doubt", "both") for y in x)),
            f(lambda x: all(y["added"] in ("confidence", "both") for y in x)),
            str(sum(x[0]["words"] for x in v) // n)]) + " |")
    hum = [x for x in C if x[0]["src"] == "human"]
    for rel in ("strong", "weak"):
        v = [x for x in hum if x[0]["rel"] == rel]
        cnt = collections.Counter(x[0]["rel_code"] if agree(x, "rel_code") else "disagree" for x in v)
        L.append(f"\nPeople, {rel} originals (n={len(v)}): reliability coded " + ", ".join(f"{k} {n}" for k, n in cnt.most_common()))
    ex = [x[0]["quote_added"] for x in hum if all(y["added"] in ("doubt", "both", "confidence") for y in x) and x[0]["quote_added"]][:8]
    L.append("\nExamples of people adding their own view: " + " | ".join(f"\"{q[:90]}\"" for q in ex))
    L += ["", "Paper's own coding of the same transcripts (2 human coders + GPT-4, broad definition): level in 87-95%, "
          "reliability in 30-45%."]
    open(os.path.join(HERE, "RESULTS.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run()
    report()
