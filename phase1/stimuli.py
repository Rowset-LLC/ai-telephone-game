"""Modular scripts from Graeber, Noy & Roth (2024), Appendix C, rebuilt as templates.
Each {a|b|c} slot = {neutral|weak|strong}. Neutral = their "no markers" condition.
Two fixes to the published text, logged in NOTES: the housing-decrease line "which will [..] increase house
price growth" is changed to "decrease" (their own sentence contradicts the forecast), and doubled words left by
the bracket layout ("will [could possibly/...] ", "are [appear to be/...] are") are removed.
"""
import re

CONF = {  # final confidence sentence; qual / quant
    "retail_inc": ("about my prediction.", "my prediction"),
    "retail_dec": ("about this forecast.", "this forecast"),
    "house_inc": ("about this prediction.", "this prediction"),
    "house_dec": ("about this forecast.", "this forecast"),
}

TEMPLATES = {
"retail_inc": (
"This company provides products and services at prices that are {|according to some metrics|clearly} more affordable "
"than those of its competitors. The current economic environment is, and {|possibly|without a doubt} will continue to be, "
"one of high interest rates. High interest rates {|sometimes|inevitably} translate to higher borrowing costs. For "
"consumers with variable-rate debts, their monthly payments {|potentially|undoubtedly} increase as a consequence. This "
"means that a larger portion of their income {goes|could go|will go} towards servicing these debts, "
"{|conceivably|definitely} leaving them with less disposable income for other expenditures. As discretionary income "
"decreases, consumers {|may sometimes|always} become more price-sensitive. As a result, they {|might|inevitably} start "
"to prioritize essential purchases and seek out value deals to stretch their diminished budgets. In this scenario, "
"low-cost retailers, who offer products at competitive prices, {|could potentially|unquestionably} stand to benefit as "
"they {|partially|fully} align with shifting consumer spending behavior. Taking this into account, this company's revenue "
"growth {will|could possibly|will without the slightest doubt} strongly increase over the forthcoming year{Q}."),
"retail_dec": (
"Economic forecasts {suggest|tentatively suggest|suggest with near certainty} that we are {|may be|inevitably} due for a "
"downturn in consumer spending. Persistent inflation, which will {|potentially|certainly} remain elevated for the "
"foreseeable future, has eaten into consumers' savings. Inflation both raises prices and reduces the real value of "
"existing savings. Meanwhile, higher interest rates {have|appear to have|have clearly} raised general borrowing costs, "
"which {are|may be|are definitely} further constraining consumers' purchasing power. Overall, the economic outlook for "
"consumers is {|unclear but broadly|unequivocally} negative. The combination of these factors {will|may arguably|will "
"obviously} lead to cuts in nonessential spending. This, in turn, {will|might conceivably|will by necessity} reduce the "
"revenue flowing into this company, because while some purchases at retail stores are essential, {|there is tentative "
"evidence that|it is perfectly well-known that} most reflect non-essential spending. This is precisely the type of "
"spending that {will|might potentially|will undoubtedly} fall as consumers change their behavior. Overall, {|I think it "
"is conceivable that|I am confident} this means that the revenue growth of this company {will|will imaginably|will "
"definitely} fall strongly over the forthcoming year{Q}."),
"house_inc": (
"The latest figures {show|seem to show|clearly show} a steep plunge in the issuance of new residential construction "
"permits in this city. This {means|possibly means|inevitably means} fewer houses will be built in the near future, due "
"to these regulatory barriers. This {|tentative evidence|obvious fact} is notable given that housing supply is already "
"lagging behind fast-growing demand in this city, as people look to move to the economically booming metropolis. The "
"{|admittedly mixed|unshakably consistent} evidence suggests that these kinds of supply/demand gaps are {|in some "
"cases|always} important drivers of house price growth. Specifically, if supply lags behind demand, competition among "
"buyers for the limited pool of available houses {|under very specific conditions|necessarily} increases house price "
"growth. This is a dynamic that has been theorized for a long time and that is backed by {|some suggestive|ironclad} "
"statistical evidence. Given the {|vague|clear} evidence for a widening supply-demand gap caused by reduced construction "
"permitting, my overall conclusion is that house price growth in this city {will|might conceivably|will certainly} "
"strongly increase over the next 12 months{Q}."),
"house_dec": (
"Mortgage rates, which have been climbing rapidly over the past several months, {are|appear to be|are very clearly} "
"pricing out millions of potential homebuyers{| in specific markets| nationwide}. Higher mortgage rates raise the total "
"expected cost of buying a first home, and research {|in certain conditions|consistently} shows strong sensitivity of "
"housing demand to mortgage rates{|, although the overall picture is very mixed|, a universal phenomenon}. "
"Additionally, higher mortgage rates {|in some cases|inevitably} raise refinancing costs for families interested in "
"selling and upgrading their homes, causing them to never look for a new home in the first place. Overall this means "
"that higher mortgage rates {|might have the potential to|definitely} strongly drive down housing demand, which will "
"{|potentially|certainly} decrease house price growth if supply remains constant. Since the supply of housing "
"{|sometimes|always} remains static in the short term because houses take a long time to build, we can conclude "
"{|with considerable uncertainty|with complete certainty} that demand-side factors will drive changes in house price "
"growth over the next 12 months. As a consequence of all these factors, we can therefore conclude {|with significant "
"doubt|with very high confidence} that house price growth will strongly decrease over the next year{Q}."),
}

INTRO = {
"retail": "This prediction is about the annual revenue growth of a large US retail company, and specifically whether it "
          "will be higher or lower than it was last year.",
"house": "This prediction is about annual house price growth in a large US city, and specifically whether it will be "
         "higher or lower than it was last year.",
}
OUTRO = {
"retail": "This chain is one of the biggest employers and providers of consumer goods in the US, so it is important to "
          "understand how its performance will evolve over the next year.",
"house": "House prices in a city are a key indicator of economic activity with important implications for the health of "
         "the city's economy.",
}
QNUM = {"retail": "8 percent", "house": "10%"}
REL_IDX = {"neutral": 0, "weak": 1, "strong": 2}


def render(key, rel, quant):
    topic = key.split("_")[0]
    i = REL_IDX[rel]
    body = re.sub(r"\{([^{}]*\|[^{}]*)\}", lambda m: m.group(1).split("|")[i], TEMPLATES[key])
    body = body.replace("{Q}", f", by about {QNUM[topic]}" if quant else "")
    qual_tail, quant_obj = CONF[key]
    if rel == "strong":
        body += f" I am more than 90% confident about {quant_obj}." if quant else f" I am highly confident {qual_tail}"
    elif rel == "weak":
        body += f" That said, I am only 10% confident about {quant_obj}." if quant else f" That said, I am not at all confident {qual_tail}"
    body = re.sub(r"\s+", " ", body).replace(" ,", ",").replace(" .", ".")
    return f"{INTRO[topic]} {body} {OUTRO[topic]}"


def all_items():
    out = []
    for key in TEMPLATES:
        topic, d = key.split("_")
        for rel in ("neutral", "weak", "strong"):
            for quant in (False, True):
                out.append({"id": f"{key}_{rel}_{'quant' if quant else 'qual'}", "topic": topic,
                            "level": "increase" if d == "inc" else "decrease", "rel": rel, "quant": quant,
                            "text": render(key, rel, quant)})
    return out


if __name__ == "__main__":
    for it in all_items():
        print(it["id"], len(it["text"].split()), "words")
    import sys
    if len(sys.argv) > 1:
        for it in all_items():
            if it["id"] == sys.argv[1]:
                print(it["text"])
