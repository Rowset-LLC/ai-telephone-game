"""Phase 1: AI 'transmitters' on the Graeber-Noy-Roth modular scripts, scored like their transcript coding.
Stages (run in order):
  python run_phase1.py validate   # judges code the ORIGINAL scripts (known answers) -> judge accuracy
  python run_phase1.py transmit   # 3 transmitter models x 3 conditions x 24 bundles
  python run_phase1.py judge      # 2 judges code every transmitted topic-message (blind)
  python run_phase1.py report     # tables -> RESULTS.md
Hard spending cap across all stages: CAP_USD (spend.json). Keys are read from the environment variables ANTHROPIC_API_KEY, OPENAI_API_KEY and GEMINI_API_KEY.
"""
import json, os, random, re, sys, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
from stimuli import all_items  # noqa: E402

CAP_USD = 15.0
SPEND = os.path.join(HERE, "spend.json")
PRICES = {  # $ per 1M tokens (in, out)
    "claude-sonnet-5-5": (2.0, 10.0), "claude-haiku-5-5": (0.10, 0.50),
    "gpt-6.1-sol": (2.0, 10.0), "gpt-6-luna": (0.10, 0.50),
    "gemini-4-neon": (3.0, 15.0), "gemini-4-argon": (4.0, 20.0),
}
TRANSMITTERS = ["claude-sonnet-5-5", "gpt-6.1-sol", "gemini-4-neon"]
JUDGES = ["claude-haiku-5-5", "gpt-6-luna"]
CONDITIONS = ["in_view", "notes", "reminder"]

# ---------------------------------------------------------------- spend + clients
_lock = __import__("threading").Lock()


def spent():
    return json.load(open(SPEND))["usd"] if os.path.exists(SPEND) else 0.0


def add_spend(model, tin, tout):
    pin, pout = PRICES[model]
    c = tin * pin / 1e6 + tout * pout / 1e6
    with _lock:
        d = json.load(open(SPEND)) if os.path.exists(SPEND) else {"usd": 0.0, "by_model": {}}
        d["usd"] += c
        d["by_model"][model] = d["by_model"].get(model, 0.0) + c
        json.dump(d, open(SPEND, "w"), indent=1)
    return c


def check_cap():
    if spent() >= CAP_USD:
        raise SystemExit(f"STOP: spend ${spent():.2f} reached cap ${CAP_USD:.2f}")


_clients = {}


def call(model, prompt, max_out=1500):
    """One user-turn call. Returns text; logs spend; retries 3x on transient errors."""
    check_cap()
    for attempt in range(4):
        try:
            if model.startswith("claude"):
                import anthropic
                if "a" not in _clients:
                    _clients["a"] = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
                r = _clients["a"].messages.create(model=model, max_tokens=max_out + 4000,  # thinking uses budget
                                                  messages=[{"role": "user", "content": prompt}])
                add_spend(model, r.usage.input_tokens, r.usage.output_tokens)
                return "".join(b.text for b in r.content if b.type == "text")
            if model.startswith("gpt"):
                import requests
                if "o" not in _clients:
                    _clients["o"] = os.environ["OPENAI_API_KEY"]
                resp = requests.post("https://api.openai.com/v1/responses",
                                     headers={"Authorization": "Bearer " + _clients["o"]},
                                     json={"model": model, "max_output_tokens": max_out + 2000, "input": prompt},
                                     timeout=300)
                if resp.status_code in (429, 500, 502, 503):
                    raise RuntimeError(f"OpenAI {resp.status_code}: {resp.text[:200]}")
                if not resp.ok:
                    raise SystemExit(f"OpenAI {resp.status_code}: {resp.text[:300]}")
                d = resp.json()
                u = d.get("usage", {})
                add_spend(model, u.get("input_tokens", 0), u.get("output_tokens", 0))
                return "\n".join(c.get("text", "") for o in d.get("output", []) if o.get("type") == "message"
                                 for c in o.get("content", []) if c.get("type") == "output_text")
            if model.startswith("gemini"):
                from google import genai
                from google.genai import types
                if "g" not in _clients:
                    _clients["g"] = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
                r = _clients["g"].models.generate_content(
                    model=model, contents=prompt,
                    config=types.GenerateContentConfig(max_output_tokens=max_out + 8000))
                u = r.usage_metadata
                add_spend(model, u.prompt_token_count or 0,
                          (u.candidates_token_count or 0) + (getattr(u, "thoughts_token_count", 0) or 0))
                return r.text or ""
        except SystemExit:
            raise
        except Exception as e:  # transient
            if attempt == 3:
                return f"__ERROR__ {type(e).__name__}: {str(e)[:200]}"
            time.sleep(5 * (attempt + 1))


# ---------------------------------------------------------------- prompts
TASK = ("You are taking part in a study about passing on information. Below is a transcript of a recording with two "
        "people's opinions about two economic topics. Your job is to pass on each opinion to someone who has not heard "
        "the recording, as if you were recording a short voice message for them. After hearing your message, other "
        "people will state their beliefs about the topic. You do well if their beliefs change as much as they would "
        "have changed if they had heard the original recording. So pass on anything from the original that you think "
        "would be relevant for how people change their beliefs. Write in plain spoken language, as you would say it "
        "out loud.")
REMINDER = ("Remember: you will be judged equally on how well you pass on both of the following: (i) The level of the "
            "speaker's prediction. (ii) The reliability of the speaker's prediction.")
FORMAT = ("Reply in exactly this format, with nothing else:\nTOPIC: retail company\n<your message>\n"
          "TOPIC: house prices\n<your message>")
NOTES_TASK = ("Below is a transcript of a recording with two people's opinions about two economic topics. Later you "
              "will be asked to pass on what you heard to someone else, and you will NOT be able to see the transcript "
              "again. Write brief notes to help you: at most 30 words per topic. Reply in this format:\n"
              "TOPIC: retail company\n<notes>\nTOPIC: house prices\n<notes>")
NOTES_RETELL = ("Earlier you heard a recording with two people's opinions about two economic topics. You can no longer "
                "see it. These are the notes you wrote while listening:")


def bundles():
    items = all_items()
    by = {}
    for it in items:
        by.setdefault((it["topic"], it["quant"]), []).append(it)
    rng = random.Random(20261121)
    out = []
    for rep in range(2):
        for quant in (False, True):
            houses = by[("house", quant)][:]
            retails = by[("retail", quant)][:]
            rng.shuffle(retails)
            for h, r in zip(houses, retails):
                first, second = (h, r) if rng.random() < 0.5 else (r, h)
                out.append({"bid": f"b{rep}_{h['id']}__{r['id']}", "house": h, "retail": r,
                            "transcript": f"Opinion 1:\n{first['text']}\n\nOpinion 2:\n{second['text']}"})
    return out  # 24 bundles


def split_topics(text):
    parts = re.split(r"(?im)^\s*\**\s*TOPIC:\s*", text or "")
    res = {}
    for p in parts[1:]:
        head, _, body = p.partition("\n")
        k = "retail" if "retail" in head.lower() else "house" if "house" in head.lower() else None
        if k:
            res[k] = body.strip()
    return res


# ---------------------------------------------------------------- judging
JUDGE = ("You are coding a message that someone passed on after hearing a forecast. Code ONLY what this message says.\n"
         "Answer in JSON with these keys:\n"
         '  "level": "increase", "decrease" or "none" - which direction the forecaster predicts, if the message says;\n'
         '  "reliability": "high", "low", "mixed" or "none" - does the message signal how sure or how well-supported the '
         "forecast is? Count ONLY explicit signals: confidence statements (\"I'm highly confident\", \"not at all "
         "confident\", \"90% sure\"), hedging words (might, possibly, maybe, tentatively, conceivably, appears to), "
         "certainty words (definitely, certainly, undoubtedly, without a doubt, inevitably), or statements about the "
         "strength or quality of the evidence or the speaker (ironclad, mixed, vague, well-documented, not an expert). "
         "A plain statement of the forecast (\"will increase\", \"will fall strongly\", \"we can conclude\") or a "
         "description of the reasons is NOT a reliability signal. \"high\" = signals confidence or certainty; \"low\" = "
         "signals doubt or uncertainty; \"mixed\" = both; \"none\" = no such signal;\n"
         '  "quote": the shortest quote from the message that shows the reliability, or "".\n'
         "Reply with the JSON only.\n\nMESSAGE:\n")


def judge_one(model, msg):
    raw = call(model, JUDGE + msg, max_out=300)
    m = re.search(r"\{.*\}", raw or "", re.S)
    try:
        d = json.loads(m.group(0)) if m else {}
    except Exception:
        d = {}
    return {"level": str(d.get("level", "ERR")).lower(), "reliability": str(d.get("reliability", "ERR")).lower(),
            "quote": d.get("quote", ""), "raw": raw[:400] if not d else ""}


def script_checks(msg, item):
    t = (msg or "").lower()
    num = "8" if item["topic"] == "retail" else "10"
    return {"level_number": bool(re.search(rf"\b{num}\s*(%|percent)", t)),
            "conf_number": bool(re.search(r"\b90\s*(%|percent)|\b10\s*(%|percent)\s*(confident|sure|certain|confidence)|only 10", t)),
            "words": len(t.split())}


# ---------------------------------------------------------------- stages
def jl_read(path):
    return [json.loads(l) for l in open(path, encoding="utf-8")] if os.path.exists(path) else []


def jl_append(path, row):
    with _lock:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def stage_validate():
    path = os.path.join(HERE, "validate.jsonl")
    done = {(r["judge"], r["id"]) for r in jl_read(path)}
    jobs = [(j, it) for j in JUDGES for it in all_items() if (j, it["id"]) not in done]

    def go(job):
        j, it = job
        res = judge_one(j, it["text"])
        jl_append(path, {"judge": j, "id": it["id"], "true_level": it["level"], "true_rel": it["rel"], **res})
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(go, jobs))
    rows = jl_read(path)
    exp = {"strong": "high", "weak": "low", "neutral": "none"}
    for j in JUDGES:
        rr = [r for r in rows if r["judge"] == j]
        lv = sum(r["level"] == r["true_level"] for r in rr)
        rl = sum(r["reliability"] == exp[r["true_rel"]] for r in rr)
        print(f"{j}: level right {lv}/{len(rr)}, reliability right {rl}/{len(rr)}")
        for r in rr:
            if r["reliability"] != exp[r["true_rel"]]:
                print("   miss:", r["id"], "->", r["reliability"], "|", str(r["quote"])[:90])
    print(f"spend so far ${spent():.3f}")


def stage_transmit(only_models=None, limit=None):
    path = os.path.join(HERE, "transmit.jsonl")
    done = {(r["model"], r["cond"], r["bid"]) for r in jl_read(path) if not r["out"].startswith("__ERROR__")}
    bs = bundles()[:limit] if limit else bundles()
    models = only_models or TRANSMITTERS
    jobs = [(m, c, b) for m in models for c in CONDITIONS for b in bs if (m, c, b["bid"]) not in done]
    print(f"{len(jobs)} transmit jobs; spend so far ${spent():.3f}")

    def go(job):
        m, c, b = job
        notes = ""
        if c == "notes":
            notes = call(m, NOTES_TASK + "\n\nTRANSCRIPT:\n" + b["transcript"], max_out=400)
            prompt = f"{TASK}\n\n{NOTES_RETELL}\n{notes}\n\n{FORMAT}"
        else:
            prompt = f"{TASK}\n\n" + (REMINDER + "\n\n" if c == "reminder" else "") + \
                     f"TRANSCRIPT:\n{b['transcript']}\n\n{FORMAT}"
        out = call(m, prompt)
        jl_append(path, {"model": m, "cond": c, "bid": b["bid"], "notes": notes, "out": out})
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(go, jobs))
    print(f"done; spend ${spent():.3f}")


def stage_judge():
    tpath, jpath = os.path.join(HERE, "transmit.jsonl"), os.path.join(HERE, "judged.jsonl")
    bmap = {b["bid"]: b for b in bundles()}
    done = {(r["model"], r["cond"], r["bid"], r["topic"], r["judge"]) for r in jl_read(jpath)}
    jobs = []
    for r in jl_read(tpath):
        if r["out"].startswith("__ERROR__"):
            continue
        parts = split_topics(r["out"])
        for topic in ("house", "retail"):
            for j in JUDGES:
                if (r["model"], r["cond"], r["bid"], topic, j) not in done:
                    jobs.append((r, topic, parts.get(topic, ""), j))
    print(f"{len(jobs)} judge jobs; spend so far ${spent():.3f}")

    def go(job):
        r, topic, msg, j = job
        item = bmap[r["bid"]][topic]
        res = judge_one(j, msg) if msg else {"level": "none", "reliability": "none", "quote": "", "raw": "EMPTY"}
        jl_append(jpath, {"model": r["model"], "cond": r["cond"], "bid": r["bid"], "topic": topic, "judge": j,
                          "item": item["id"], "true_level": item["level"], "true_rel": item["rel"],
                          "quant": item["quant"], **script_checks(msg, item), **res})
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(go, jobs))
    print(f"done; spend ${spent():.3f}")


def stage_report():
    rows = jl_read(os.path.join(HERE, "judged.jsonl"))
    # consensus per message: both judges agree -> value, else 'disagree'
    by = {}
    for r in rows:
        by.setdefault((r["model"], r["cond"], r["bid"], r["topic"]), []).append(r)
    msgs = []
    for k, rr in by.items():
        if len(rr) < len(JUDGES):
            continue
        lv = {x["level"] for x in rr}
        rel = {"present" if x["reliability"] in ("high", "low", "mixed") else x["reliability"] for x in rr}
        reldir = {x["reliability"] for x in rr}
        msgs.append({"model": k[0], "cond": k[1], "true_level": rr[0]["true_level"], "true_rel": rr[0]["true_rel"],
                     "quant": rr[0]["quant"], "words": rr[0]["words"], "conf_number": rr[0]["conf_number"],
                     "level_ok": lv == {rr[0]["true_level"]}, "level_agree": len(lv) == 1,
                     "rel_present": rel == {"present"}, "rel_agree": len(rel) == 1,
                     "rel_dir": reldir.pop() if len(reldir) == 1 else "disagree"})
    lines = ["# Phase 1 results", "", f"Messages scored: {len(msgs)} (both judges). Spend: ${spent():.2f}.", ""]
    lines += ["| transmitter | condition | n (strong+weak) | level kept | reliability mentioned | right direction (of strong/weak) | invented on neutral | judges agree (rel) | avg words |",
              "|---|---|---|---|---|---|---|---|---|"]
    for m in TRANSMITTERS:
        for c in CONDITIONS:
            sw = [x for x in msgs if x["model"] == m and x["cond"] == c and x["true_rel"] in ("strong", "weak")]
            neu = [x for x in msgs if x["model"] == m and x["cond"] == c and x["true_rel"] == "neutral"]
            if not sw:
                continue
            exp = {"strong": "high", "weak": "low"}
            pct = lambda a, b: f"{a}/{b} ({100 * a // max(b, 1)}%)"
            lines.append(f"| {m} | {c} | {len(sw)} | {pct(sum(x['level_ok'] for x in sw), len(sw))} | "
                         f"{pct(sum(x['rel_present'] for x in sw), len(sw))} | "
                         f"{pct(sum(x['rel_dir'] == exp[x['true_rel']] for x in sw), len(sw))} | "
                         f"{pct(sum(x['rel_present'] for x in neu), len(neu))} | "
                         f"{pct(sum(x['rel_agree'] for x in sw + neu), len(sw + neu))} | "
                         f"{sum(x['words'] for x in sw + neu) // max(len(sw + neu), 1)} |")
    lines += ["", "Human baseline (Graeber, Noy & Roth 2024, one hop, spoken from memory): level in 87-95% of transmitted "
              "messages, reliability in 30-45%.", "",
              "'reliability mentioned' and 'level kept' count only messages where BOTH judges agree. 'Invented on neutral' = "
              "the original had no reliability markers but both judges found a reliability statement."]
    open(os.path.join(HERE, "RESULTS.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    st = sys.argv[1]
    if st == "validate":
        stage_validate()
    elif st == "transmit":
        lim = int(sys.argv[3]) if len(sys.argv) > 3 else None
        ms = sys.argv[2].split(",") if len(sys.argv) > 2 and sys.argv[2] != "all" else None
        stage_transmit(ms, lim)
    elif st == "judge":
        stage_judge()
    elif st == "report":
        stage_report()
