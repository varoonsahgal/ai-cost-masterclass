#!/usr/bin/env python3
"""Upgrade the 8 course notebooks: Colab bootstrap + badges, kernelspec
normalization, and the "Your turn" exercise sections (unguided challenge +
break-fix per notebook). Deterministic: run it again and it makes no changes
(it skips notebooks that already contain the markers it inserts)."""

import json
import uuid
from pathlib import Path

NBDIR = Path(__file__).resolve().parent.parent / "notebooks"

REPO_RAW = "https://raw.githubusercontent.com/varoonsahgal/ai-cost-masterclass/main/notebooks/coursekit.py"
COLAB_BASE = "https://colab.research.google.com/github/varoonsahgal/ai-cost-masterclass/blob/main/notebooks/"

KERNELSPEC = {"display_name": "Python 3", "language": "python", "name": "python3"}


def _id() -> str:
    return uuid.uuid4().hex[:8]


def md(src: str) -> dict:
    return {"cell_type": "markdown", "id": _id(), "metadata": {}, "source": src}


def code(src: str) -> dict:
    return {"cell_type": "code", "id": _id(), "metadata": {}, "execution_count": None,
            "outputs": [], "source": src}


def badge(fname: str) -> dict:
    return md(
        f"[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)]({COLAB_BASE}{fname})\n"
        "\n"
        "*Running on Colab? Run the bootstrap cell below first — it installs dependencies and fetches "
        "`coursekit.py`. Add `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` under the 🔑 **Secrets** panel "
        "(left sidebar) to run live; with no key everything runs in offline demo mode.*"
    )


BOOTSTRAP = code(
    '# Bootstrap - safe to run anywhere; only does real work on Google Colab.\n'
    'import os, subprocess, sys, urllib.request\n'
    'from pathlib import Path\n'
    '\n'
    'try:\n'
    '    import google.colab  # noqa: F401\n'
    '    ON_COLAB = True\n'
    'except ModuleNotFoundError:\n'
    '    ON_COLAB = False\n'
    '\n'
    'if ON_COLAB:\n'
    '    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "anthropic", "openai",\n'
    '                    "tiktoken", "litellm", "pandas", "matplotlib", "python-dotenv"], check=False)\n'
    '    if not Path("coursekit.py").exists():\n'
    f'        urllib.request.urlretrieve("{REPO_RAW}", "coursekit.py")\n'
    '        print("fetched coursekit.py")\n'
    '    from google.colab import userdata\n'
    '    for key in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "LLM_PROVIDER"):\n'
    '        try:\n'
    '            value = userdata.get(key)\n'
    '            if value:\n'
    '                os.environ[key] = value\n'
    '                print(f"loaded {key} from Colab Secrets")\n'
    '        except Exception:\n'
    '            pass\n'
    '    if not (os.environ.get("OPENAI_API_KEY") or os.environ.get("ANTHROPIC_API_KEY")):\n'
    '        print("No API key in Colab Secrets - running in offline demo mode.")\n'
    'else:\n'
    '    print("Not on Colab - using the local environment / .env as usual.")\n'
)

HINT_NOTE = ("Hints are folded below — make a real attempt first. The solution fold is for the "
             "instructor to release after the timebox.")


def hints(h1: str, h2: str, h3: str, solution: str) -> str:
    return (
        f"<details><summary><strong>Hint 1</strong> (open at half the timebox)</summary>\n\n{h1}\n\n</details>\n"
        f"<details><summary><strong>Hint 2</strong></summary>\n\n{h2}\n\n</details>\n"
        f"<details><summary><strong>Hint 3</strong></summary>\n\n{h3}\n\n</details>\n"
        f"<details><summary><strong>Solution (instructor releases after the timebox)</strong></summary>\n\n{solution}\n\n</details>"
    )


# ---------------------------------------------------------------------------
# Per-notebook exercise cells. All code is offline-safe and deterministic:
# coursekit locals + plain Python only, no model calls.
# ---------------------------------------------------------------------------
EX: dict[str, list[dict]] = {}

# ---------------- 01 token economics ----------------
EX["01_token_economics.ipynb"] = [
    md("---\n## Your turn\n\n"
       "Two exercises. The challenge has a goal, constraints and an acceptance check — no steps. "
       "The break-fix has a symptom — no cause. " + HINT_NOTE),
    md("### Unguided challenge: The CFO ceiling\n\n"
       "*Timebox: 20 minutes.*\n\n"
       "**Goal.** Your support assistant went agentic last quarter: 5,000,000 chats a month, five "
       "tool-calling steps per chat, near-frontier model. The CFO has set a ceiling of "
       "**$60,000/month**. Get the forecast under it.\n\n"
       "**Constraints.** `steps` stays at 5 (the product is an agent now) and `hard_share` stays at "
       "0.30 — hard tasks keep their near-frontier model. Everything in `LEVERS` is yours: cache hit "
       "rate (≤ 0.90), the share of *routine* traffic you move down-tier, and the output cap. Every "
       "lever must stay inside the stated bounds; no editing the pricing or the checker.\n\n"
       "**Acceptance.** The check cell prints `PASS` with your forecast and the levers you used."),
    code(
        'from coursekit import PRICES, usd\n'
        '\n'
        'WORKLOAD = dict(chats=5_000_000, inp=800, out=200, steps=5, hard_share=0.30)\n'
        'MID, FLOOR = PRICES["claude-sonnet-5"], PRICES["claude-haiku-4-5"]\n'
        '\n'
        '# ---- edit these three numbers (bounds in comments) ----\n'
        'LEVERS = dict(\n'
        '    cache_hit=0.00,        # 0.00 .. 0.90  share of input served from prefix cache\n'
        '    routed_down=0.00,      # 0.00 .. 1.00  share of ROUTINE traffic moved to the floor tier\n'
        '    output_cap=1.00,       # 0.50 .. 1.00  output length multiplier (structured outputs)\n'
        ')\n'
        '\n'
        'def monthly_cost(w, lv):\n'
        '    eff_in = w["steps"] * (w["steps"] + 1) // 2 * w["inp"]   # agent re-reads context\n'
        '    eff_out = w["out"] * w["steps"] * lv["output_cap"]\n'
        '    def per_call(p):\n'
        '        inp_usd = eff_in * ((1 - lv["cache_hit"]) * p["inp"] + lv["cache_hit"] * p["cr"])\n'
        '        return (inp_usd + eff_out * p["out"]) / 1e6\n'
        '    routine = 1 - w["hard_share"]\n'
        '    mix = (w["hard_share"] * per_call(MID)\n'
        '           + routine * lv["routed_down"] * per_call(FLOOR)\n'
        '           + routine * (1 - lv["routed_down"]) * per_call(MID))\n'
        '    return w["chats"] * mix\n'
        '\n'
        'print("current forecast:", usd(monthly_cost(WORKLOAD, LEVERS)), "per month")\n'
    ),
    code(
        '# Acceptance check - run after editing LEVERS above.\n'
        'CEILING = 60_000\n'
        'untouched = LEVERS == dict(cache_hit=0.00, routed_down=0.00, output_cap=1.00)\n'
        'in_bounds = (0 <= LEVERS["cache_hit"] <= 0.90 and 0 <= LEVERS["routed_down"] <= 1.00\n'
        '             and 0.50 <= LEVERS["output_cap"] <= 1.00)\n'
        'cost = monthly_cost(WORKLOAD, LEVERS)\n'
        'if untouched:\n'
        '    print("Not attempted yet - edit the LEVERS cell above, then re-run this one.")\n'
        'elif not in_bounds:\n'
        '    print("NOT YET: a lever is outside its stated bounds.")\n'
        'elif cost <= CEILING:\n'
        '    print(f"PASS: {usd(cost)}/mo <= {usd(CEILING)} with", LEVERS)\n'
        'else:\n'
        '    print(f"NOT YET: {usd(cost)}/mo is still above {usd(CEILING)}.")\n'
    ),
    md("### Break-fix: The forecast that lies\n\n"
       "*Timebox: 15 minutes.*\n\n"
       "**Symptom.** The finance model below and the step-by-step replay disagree by roughly 3× on "
       "the *same* workload. The replay adds up what the provider would actually bill; the model is "
       "what went into the budget. Find why the model is low, fix it, and say in one sentence which "
       "multiplier was missing."),
    code(
        '# <- something in this cell is lying to you\n'
        'from coursekit import usd\n'
        '\n'
        'CHATS, INP, OUT, STEPS = 1_000_000, 800, 200, 5\n'
        'P_IN, P_OUT = 2.00, 10.00            # $/M tokens, near-frontier\n'
        '\n'
        'def budget_model(chats, inp, out, steps):\n'
        '    input_usd = inp * P_IN            # input, priced once per chat\n'
        '    output_usd = out * steps * P_OUT  # output on every step\n'
        '    return chats * (input_usd + output_usd) / 1e6\n'
        '\n'
        'def provider_replay(chats, inp, out, steps):\n'
        '    billed_in = billed_out = 0\n'
        '    for step in range(1, steps + 1):\n'
        '        billed_in += inp * step       # the agent re-sends everything so far\n'
        '        billed_out += out\n'
        '    return chats * (billed_in * P_IN + billed_out * P_OUT) / 1e6\n'
        '\n'
        'model, replay = budget_model(CHATS, INP, OUT, STEPS), provider_replay(CHATS, INP, OUT, STEPS)\n'
        'print("budget model  :", usd(model))\n'
        'print("provider replay:", usd(replay))\n'
        'print(f"the model is {replay/model:.1f}x low" if replay > model * 1.5 else "they agree")\n'
    ),
    md(hints(
        "Print the two input-token totals the functions use, per chat. One of them is 800; what is the other?",
        "The bug class is a missing multiplier: one side charges a quantity once that the other side accumulates per step.",
        "An agent re-reads its accumulated context: over *n* steps the input is 1+2+…+n times the base, i.e. n(n+1)/2 ×. The budget model charges it exactly once.",
        "In `budget_model`, input must be `inp * steps * (steps + 1) // 2 * P_IN`. The missing multiplier is the agentic "
        "re-read (triangular) multiplier on input — the exact term that turned $6,750 into $189,000 in the deck's CFO example.")),
]

# ---------------- 02 prompt caching ----------------
EX["02_prompt_caching.ipynb"] = [
    md("---\n## Your turn\n\n" + HINT_NOTE),
    md("### Unguided challenge: Ninety percent, or bust\n\n"
       "*Timebox: 20 minutes.*\n\n"
       "**Goal.** `build_prompt` below assembles the prompt for a 50-ticket replay. As written, the "
       "local prefix simulator reports a cache-read share of roughly 0%. Rearrange the assembly so "
       "**at least 80%** of the replayed input tokens would be served from a prefix cache.\n\n"
       "**Constraints.** Every component must still reach the model (you may drop *only* the "
       "freshness header), and per-ticket content must still come last enough to stay correct. Do "
       "not touch the simulator or the checker.\n\n"
       "**Acceptance.** The check cell prints `PASS` with the share."),
    code(
        'import json, os\n'
        'from coursekit import ntok\n'
        '\n'
        'POLICY = "SUPPORT POLICY\\n" + "\\n".join(\n'
        '    f"Rule {i}: refunds within 30 days require a case id and supervisor sign-off above $200."\n'
        '    for i in range(1, 41))\n'
        'TOOLS = {f"tool_{i}": {"desc": f"internal tool number {i}", "args": ["ticket_id", "customer_id"]}\n'
        '         for i in range(1, 9)}\n'
        'TICKETS = [f"Ticket {i}: customer reports issue code {i*7 % 13} on order ORD-{1000+i}."\n'
        '           for i in range(1, 51)]\n'
        '\n'
        'def build_prompt(ticket, serial):\n'
        '    # ---- edit the assembly order / contents below ----\n'
        '    parts = [\n'
        '        f"request serial: {serial}",            # freshness header\n'
        '        f"CUSTOMER TICKET:\\n{ticket}",\n'
        '        POLICY,\n'
        '        "TOOLS:\\n" + json.dumps(TOOLS, sort_keys=True),\n'
        '        "Answer using the policy and tools above.",\n'
        '    ]\n'
        '    return "\\n\\n".join(parts)\n'
    ),
    code(
        '# Prefix-cache simulator + acceptance check. A provider cache serves the part of each\n'
        '# prompt that is byte-identical to the previous call, measured from the first character.\n'
        'def replay_share(builder):\n'
        '    prompts = [builder(t, serial) for serial, t in enumerate(TICKETS)]\n'
        '    total = cached = 0\n'
        '    for prev, cur in zip(prompts, prompts[1:]):\n'
        '        n = 0\n'
        '        while n < min(len(prev), len(cur)) and prev[n] == cur[n]:\n'
        '            n += 1\n'
        '        total += ntok(cur)\n'
        '        cached += ntok(cur[:n])\n'
        '    return cached / total\n'
        '\n'
        'share = replay_share(build_prompt)\n'
        'print(f"cache-read share across the replay: {share:.0%}")\n'
        'print("PASS" if share >= 0.80 else\n'
        '      "NOT YET: the stable part has to come first, and nothing volatile may sit above it.")\n'
    ),
    md("### Break-fix: The cache that never hits\n\n"
       "*Timebox: 15 minutes.*\n\n"
       "**Symptom.** This team *did* put the big static block first — and their replay still reports "
       "**0% cache reads**, on every run, for weeks. The bill never moved. Find both reasons, fix "
       "them, and get the replay above 80%."),
    code(
        '# <- something in this cell is lying to you\n'
        'import json, random\n'
        'from datetime import datetime, timezone\n'
        '\n'
        'def build_prompt_broken(ticket, serial):\n'
        '    tool_names = list(TOOLS)\n'
        '    random.shuffle(tool_names)                      # "order does not matter to the model"\n'
        '    schema = "TOOLS:\\n" + "\\n".join(f"{n}: {TOOLS[n][\'desc\']}" for n in tool_names)\n'
        '    header = f"generated {datetime.now(timezone.utc).isoformat()}"   # for the audit log\n'
        '    return "\\n\\n".join([header, POLICY, schema, f"CUSTOMER TICKET:\\n{ticket}"])\n'
        '\n'
        'share = replay_share(build_prompt_broken)\n'
        'print(f"cache-read share: {share:.0%}   (the team expected ~85%)")\n'
    ),
    md(hints(
        "Print the first 80 characters of two consecutive prompts. Where is the first difference?",
        "There are two separate bugs: one changes the very top of the prompt on every call, one makes a 'static' block non-deterministic.",
        "A prefix cache matches from the first byte to the first difference. A timestamp at the top caps the match at ~0 tokens; "
        "shuffled tool order breaks whatever would have matched after it. Fix the order of volatile content and make serialization deterministic.",
        "Remove the timestamp (or move it to the very end — it saves no tokens but unlocks everything above it) and serialize tools "
        "deterministically, e.g. `sorted(TOOLS)` or `json.dumps(TOOLS, sort_keys=True)`. This is the deck's 'move the timestamp: −0 tokens, "
        "biggest single win' lesson.")),
]

# ---------------- 03 context compression ----------------
EX["03_context_compression.ipynb"] = [
    md("---\n## Your turn\n\n" + HINT_NOTE),
    md("### Unguided challenge: Budget: 150 tokens\n\n"
       "*Timebox: 20 minutes.*\n\n"
       "**Goal.** `STUDENT_PROMPT` starts as a ~380-token bloated prompt. Rewrite it to **150 tokens "
       "or fewer** while the five-question constraint eval still passes 5/5.\n\n"
       "**Constraints.** Rewrite freely — dedupe, restructure, delete — but every constraint the eval "
       "checks must survive *verbatim where it is an identifier or number*. No editing the eval.\n\n"
       "**Acceptance.** The check cell prints `PASS` with the token count and eval score."),
    code(
        'from coursekit import ntok\n'
        '\n'
        'BLOATED = """=========== SUPPORT AGENT MASTER INSTRUCTIONS (v7, do not remove) ===========\n'
        'You are a support agent. You must always be polite and professional at all times.\n'
        'Please remember that it is very important to always be polite to every customer.\n'
        'Refunds: our refund policy says refunds are allowed within 30 days of purchase.\n'
        'Note that the refund window is 30 days - do not approve anything past 30 days.\n'
        'Any refund above 200 USD must be escalated to a supervisor before approval.\n'
        'Escalation reminder: amounts over 200 USD always go to a supervisor first.\n'
        'All case references must use the exact format CASE-000000 (CASE- plus six digits).\n'
        'Example interaction 1: Customer asks about a late order. You apologise politely and check status.\n'
        'Example interaction 2: Customer asks for refund day 12. Within 30 days, so you may approve it.\n'
        'Example interaction 3: Customer asks for 450 USD refund. Over 200 USD: escalate to supervisor.\n'
        'Legacy note (2024): the old form SUP-77 is retired, ignore any mention of it.\n'
        'Always answer in English. Always be concise. Always be polite, as noted above.\n'
        '=============================================================================="""\n'
        '\n'
        'STUDENT_PROMPT = BLOATED   # <- rewrite this (assign your own string)\n'
        '\n'
        'print("current size:", ntok(STUDENT_PROMPT), "tokens  (budget: 150)")\n'
    ),
    code(
        '# Constraint eval + acceptance check. Each check asks: could an agent following ONLY the\n'
        '# student prompt still get this right?\n'
        'CHECKS = [\n'
        '    ("refund window kept",        lambda p: "30" in p),\n'
        '    ("escalation threshold kept", lambda p: "200" in p and "supervisor" in p.lower()),\n'
        '    ("currency kept",             lambda p: "USD" in p),\n'
        '    ("case id format kept",       lambda p: "CASE-" in p),\n'
        '    ("tone instruction kept",     lambda p: "polite" in p.lower()),\n'
        ']\n'
        'score = sum(ok(STUDENT_PROMPT) for _, ok in CHECKS)\n'
        'size = ntok(STUDENT_PROMPT)\n'
        'for name, ok in CHECKS:\n'
        '    print(("  ok  " if ok(STUDENT_PROMPT) else "  FAIL"), name)\n'
        'if STUDENT_PROMPT == BLOATED:\n'
        '    print("Not attempted yet - assign your own STUDENT_PROMPT above.")\n'
        'elif size <= 150 and score == 5:\n'
        '    print(f"PASS: {size} tokens, eval {score}/5")\n'
        'else:\n'
        '    print(f"NOT YET: {size} tokens (budget 150), eval {score}/5")\n'
    ),
    md("### Break-fix: The compression that ate the invoice\n\n"
       "*Timebox: 10 minutes.*\n\n"
       "**Symptom.** A teammate 'compressed' a billing prompt and the eval now fails **exactly one** "
       "question. Nothing errored, and the prompt reads fine. Find what was altered, fix it "
       "byte-exactly, and name the category of content that should never have been touched."),
    code(
        '# <- something in this cell is lying to you\n'
        'ORIGINAL = ("Dispute context: invoice INV-2026-004871 for 1,250.00 USD, filed under case\\n"\n'
        '            "CASE-004871 on 2026-10-30. Customer claims a duplicate charge of 625.00 USD.")\n'
        '\n'
        'COMPRESSED = ("Dispute: invoice INV-2026-4871, 1,250 USD, case CASE-004871, 2026-10-30.\\n"\n'
        '              "Claimed duplicate: 625 USD.")\n'
        '\n'
        'EVAL = [\n'
        '    ("invoice id exact",   lambda p: "INV-2026-004871" in p),\n'
        '    ("case id exact",      lambda p: "CASE-004871" in p),\n'
        '    ("amount present",     lambda p: "1,250" in p),\n'
        '    ("duplicate present",  lambda p: "625" in p),\n'
        '    ("date present",       lambda p: "2026-10-30" in p),\n'
        ']\n'
        'for name, ok in EVAL:\n'
        '    print(("  ok  " if ok(COMPRESSED) else "  FAIL"), name)\n'
        'print("tokens saved is irrelevant if one of these fails - which one did, and why?")\n'
    ),
    md(hints(
        "Diff the two strings by eye, field by field. Four fields survived; one did not.",
        "The failing field is an identifier. Count its digits in each version.",
        "`INV-2026-004871` became `INV-2026-4871` — the 'compression' dropped two leading zeros from an invoice id. "
        "Identifiers are asserted facts: a dropped digit is an incident, not a quality regression.",
        "Restore the id byte-exactly (`INV-2026-004871`). The never-compress category: identifiers, numbers, dates, "
        "legal/contract text — anything asserted as fact. Compression is a per-component decision: split the prompt, "
        "compress prose, leave facts byte-exact.")),
]

# ---------------- 04 rag cost ----------------
EX["04_rag_cost.ipynb"] = [
    md("---\n## Your turn\n\n" + HINT_NOTE),
    md("### Unguided challenge: Cheapest correct k\n\n"
       "*Timebox: 20 minutes.*\n\n"
       "**Goal.** Choose `CHUNK_TOKENS` and `K` so the mini-RAG below answers at least **8 of 10** "
       "questions (recall ≥ 0.8) for **$4.00 or less per 1,000 queries** at near-frontier prices.\n\n"
       "**Constraints.** Only `CHUNK_TOKENS` (one of 32, 64, 128, 256, 512) and `K` (1–20) are "
       "yours. The corpus, retriever, and checker stay as they are.\n\n"
       "**Acceptance.** The check cell prints `PASS` with both numbers."),
    code(
        'from coursekit import PRICES, ntok, usd\n'
        '\n'
        'FACTS = {\n'
        '    "refunds":   "The refund window is 30 days from the purchase date, and a supervisor approves any refund above 200 USD.",\n'
        '    "shipping":  "Expedited shipping takes 2 business days, while standard shipping takes 5 business days.",\n'
        '    "returns":   "RMA numbers come from the returns portal only, and returns without an RMA number are refused.",\n'
        '    "warranty":  "The hardware warranty lasts 24 months, and accidental damage is not covered.",\n'
        '    "privacy":   "Customer data is retained for 18 months and then deleted from active systems.",\n'
        '    "billing":   "Disputed invoices are frozen until the billing review completes.",\n'
        '    "accounts":  "Accounts lock after 5 failed logins, and unlock requires identity verification.",\n'
        '    "sla":       "The P1 response target is 15 minutes, around the clock.",\n'
        '    "cancel":    "Subscriptions cancel at period end, and standing orders need written cancellation.",\n'
        '    "loyalty":   "Loyalty points expire after 12 months of account inactivity.",\n'
        '    "exchanges": "Exchanges ship only after the returned item passes inspection.",\n'
        '    "fees":      "A 3 percent surcharge applies to cross-border card payments.",\n'
        '}\n'
        'FILLER = (" General note {j}: policy section last reviewed by governance council, applicable in "\n'
        '          "all regions unless a regional supplement overrides it; direct clarification requests "\n'
        '          "to policy owners through internal helpdesk channels and allow one full review cycle "\n'
        '          "for written determination, keeping audit records of each request and outcome.")\n'
        'HANDBOOK = {t: FACTS[t] + "".join(FILLER.format(j=j) for j in range(1, 7)) for t in FACTS}\n'
        '\n'
        'QUESTIONS = [\n'
        '    ("How long is the refund window?", "30 days"),\n'
        '    ("Who approves a refund above 200 USD?", "supervisor"),\n'
        '    ("How fast is expedited shipping?", "2 business days"),\n'
        '    ("Where do RMA numbers come from?", "returns portal"),\n'
        '    ("How long does the hardware warranty last?", "24 months"),\n'
        '    ("How long is customer data retained?", "18 months"),\n'
        '    ("What happens to disputed invoices?", "frozen"),\n'
        '    ("When do accounts lock?", "5 failed logins"),\n'
        '    ("What is the P1 response target?", "15 minutes"),\n'
        '    ("When do loyalty points expire?", "12 months"),\n'
        ']\n'
        '\n'
        '# ---- edit these two numbers ----\n'
        'CHUNK_TOKENS = 512      # 32, 64, 128, 256 or 512\n'
        'K = 20                  # 1 .. 20\n'
    ),
    code(
        '# Chunker + keyword retriever + acceptance check (deterministic, no model calls).\n'
        'def chunks(chunk_tokens):\n'
        '    out = []\n'
        '    for topic, text in HANDBOOK.items():\n'
        '        words = text.split()\n'
        '        step = max(4, int(chunk_tokens / 1.3))          # ~tokens -> words\n'
        '        for i in range(0, len(words), step):\n'
        '            out.append(" ".join(words[i:i + step]))\n'
        '    return out\n'
        '\n'
        'def retrieve(question, docs, k):\n'
        '    q = set(question.lower().replace("?", "").split())\n'
        '    scored = sorted(docs, key=lambda d: -len(q & set(d.lower().split())))\n'
        '    return scored[:k]\n'
        '\n'
        'def evaluate(chunk_tokens, k):\n'
        '    docs = chunks(chunk_tokens)\n'
        '    hits, sent_tokens = 0, 0\n'
        '    for question, answer in QUESTIONS:\n'
        '        top = retrieve(question, docs, k)\n'
        '        hits += any(answer in d for d in top)\n'
        '        sent_tokens += sum(ntok(d) for d in top)\n'
        '    p = PRICES["claude-sonnet-5"]\n'
        '    per_query_in = sent_tokens / len(QUESTIONS) + 200     # + prompt overhead\n'
        '    cost_1k = 1000 * (per_query_in * p["inp"] + 150 * p["out"]) / 1e6\n'
        '    return hits / len(QUESTIONS), cost_1k\n'
        '\n'
        'recall, cost_1k = evaluate(CHUNK_TOKENS, K)\n'
        'print(f"recall {recall:.0%}   cost {usd(cost_1k)} per 1,000 queries")\n'
        'if CHUNK_TOKENS == 512 and K == 20:\n'
        '    print("Not attempted yet - this is the \'paste a lot\' default. Edit the cell above.")\n'
        'elif recall >= 0.8 and cost_1k <= 4.00:\n'
        '    print(f"PASS: chunk={CHUNK_TOKENS}, k={K}")\n'
        'else:\n'
        '    print("NOT YET: need recall >= 80% AND <= $4.00 per 1,000 queries.")\n'
    ),
    md("### Break-fix: Double-billed corpus\n\n"
       "*Timebox: 10 minutes.*\n\n"
       "**Symptom.** The team's RAG ingest budget says: *\"about 5 documents change per month, so "
       "monthly re-embedding should cost about 5% of the initial ingest.\"* The meter below says it "
       "costs the same as re-ingesting **everything, every month**. Find the bug and fix it."),
    code(
        '# <- something in this cell is lying to you\n'
        'from coursekit import ntok, usd\n'
        '\n'
        'CORPUS = {f"doc_{i:03d}": ("policy text " * 150) + f"revision {i}" for i in range(100)}\n'
        'CHANGED_THIS_MONTH = ["doc_004", "doc_017", "doc_023", "doc_058", "doc_091"]\n'
        'EMBED_PRICE = 0.02                       # $/M tokens\n'
        '\n'
        'def monthly_ingest_cost():\n'
        '    tokens = 0\n'
        '    for doc_id in CORPUS:                # re-embed the docs that changed\n'
        '        tokens += ntok(CORPUS[doc_id])\n'
        '    return tokens * EMBED_PRICE / 1e6\n'
        '\n'
        'initial = sum(ntok(t) for t in CORPUS.values()) * EMBED_PRICE / 1e6\n'
        'print("initial ingest (one-time):", usd(initial))\n'
        'print("monthly re-embed         :", usd(monthly_ingest_cost()), "  <- budget predicted ~5% of initial")\n'
    ),
    md(hints(
        "How many documents does the monthly loop touch? Print a counter.",
        "The loop variable and the comment disagree about which collection is being iterated.",
        "`for doc_id in CORPUS` re-embeds all 100 documents; only `CHANGED_THIS_MONTH` (5 docs) actually changed. "
        "The meter is honest — the code really does re-embed everything.",
        "Iterate `CHANGED_THIS_MONTH` instead of `CORPUS`. The general lesson: re-embedding is a recurring cost that "
        "scales with *change volume*, and an ingest pipeline that re-processes the whole corpus turns a 5% line into a 100% line "
        "without anything erroring.")),
]

# ---------------- 05 semantic cache ----------------
EX["05_semantic_cache.ipynb"] = [
    md("---\n## Your turn\n\n" + HINT_NOTE),
    md("### Unguided challenge: Tune the dial\n\n"
       "*Timebox: 20 minutes.*\n\n"
       "**Goal.** Configure the semantic cache below — `THRESHOLD`, `TTL_S`, `NAMESPACE_BY_TENANT` — "
       "so the 200-query replay achieves **hit rate ≥ 40%** with **false-hit rate ≤ 1%**.\n\n"
       "**Constraints.** Only the three settings. The traffic, similarity function, and checker are "
       "fixed. (The replay contains paraphrases, negations, and cross-tenant repeats — the settings "
       "trade those off against each other.)\n\n"
       "**Acceptance.** The check cell prints `PASS` with both rates — it always checks the pair."),
    code(
        'import random\n'
        '\n'
        '# ---- edit these three settings ----\n'
        'THRESHOLD = 0.30             # 0.0 .. 1.0 similarity needed to serve from cache\n'
        'TTL_S = 86_400               # seconds a cached answer stays servable\n'
        'NAMESPACE_BY_TENANT = False  # isolate the cache per tenant?\n'
        '\n'
        'def similarity(a, b):        # deterministic stand-in for embedding cosine\n'
        '    wa, wb = set(a.lower().split()), set(b.lower().split())\n'
        '    return len(wa & wb) / len(wa | wb)\n'
        '\n'
        'TEMPLATES = [\n'
        '    ("hours",   ["what are your opening hours", "when are you open", "tell me your opening hours"]),\n'
        '    ("shipping",["how long does standard shipping take", "standard shipping how long",\n'
        '                 "how long does expedited shipping take"]),          # near-miss pair\n'
        '    ("refund",  ["how do i get a refund", "how do i request a refund"]),\n'
        '    ("cancel",  ["cancel the order", "cancel the standing order"]),  # the negation trap\n'
        '    ("balance", ["what is my account balance"]),\n'
        ']\n'
        'random.seed(7)\n'
        'TRAFFIC = []\n'
        'for i in range(200):\n'
        '    intent, phrasings = random.choice(TEMPLATES)\n'
        '    text = random.choice(phrasings)\n'
        '    real_intent = {"cancel the order": "cancel-one",\n'
        '                   "cancel the standing order": "cancel-standing",\n'
        '                   "how long does expedited shipping take": "shipping-exp",\n'
        '                   "how long does standard shipping take": "shipping-std",\n'
        '                   "standard shipping how long": "shipping-std"}.get(text, intent)\n'
        '    TRAFFIC.append(dict(t=i * 60, tenant=random.choice("AB"), text=text, intent=real_intent))\n'
    ),
    code(
        '# Replay + acceptance check: serves from cache when similarity >= THRESHOLD within TTL\n'
        '# (and within the tenant namespace, if enabled). A false hit = served answer whose\n'
        '# intent differs from the query intent.\n'
        'def replay():\n'
        '    store, hits, false_hits = [], 0, 0\n'
        '    for q in TRAFFIC:\n'
        '        pool = [e for e in store if q["t"] - e["t"] <= TTL_S\n'
        '                and (not NAMESPACE_BY_TENANT or e["tenant"] == q["tenant"])]\n'
        '        best = max(pool, key=lambda e: similarity(e["text"], q["text"]), default=None)\n'
        '        if best and similarity(best["text"], q["text"]) >= THRESHOLD:\n'
        '            hits += 1\n'
        '            false_hits += best["intent"] != q["intent"]\n'
        '        else:\n'
        '            store.append(q)\n'
        '    return hits / len(TRAFFIC), (false_hits / hits if hits else 0.0)\n'
        '\n'
        'hit_rate, false_rate = replay()\n'
        'print(f"hit rate {hit_rate:.1%}   false-hit rate {false_rate:.1%}  <- always report the pair")\n'
        'if (THRESHOLD, TTL_S, NAMESPACE_BY_TENANT) == (0.30, 86_400, False):\n'
        '    print("Not attempted yet - these are the unsafe defaults. Edit the settings cell.")\n'
        'elif hit_rate >= 0.40 and false_rate <= 0.01:\n'
        '    print(f"PASS with THRESHOLD={THRESHOLD}, TTL_S={TTL_S}, NAMESPACE_BY_TENANT={NAMESPACE_BY_TENANT}")\n'
        'else:\n'
        '    print("NOT YET: need hit >= 40% AND false-hit <= 1%.")\n'
    ),
    md("### Break-fix: The leak\n\n"
       "*Timebox: 15 minutes.*\n\n"
       "**Symptom.** In the transcript below, tenant B asks about *their* account balance and "
       "receives tenant A's number. Close the hole and show the replay no longer crosses the "
       "boundary. (This one is an *exact-match* cache — thresholds are not involved.)"),
    code(
        '# <- something in this cell is lying to you\n'
        'def answer_uncached(tenant, text):\n'
        '    return f"[tenant {tenant}] Your balance is $" + ("1,250.00" if tenant == "A" else "88.40")\n'
        '\n'
        'CACHE = {}\n'
        'def answer(tenant, text):\n'
        '    key = text.strip().lower()           # normalise the query for better hit rates\n'
        '    if key not in CACHE:\n'
        '        CACHE[key] = answer_uncached(tenant, text)\n'
        '    return CACHE[key]\n'
        '\n'
        'for tenant in ("A", "B"):\n'
        '    print(f"tenant {tenant} asks: what is my account balance")\n'
        '    print("   ->", answer(tenant, "What is my account balance"))\n'
    ),
    md(hints(
        "Print the cache key used for each of the two calls. How many distinct keys are there?",
        "The cached *answer* depends on an input that the cache *key* does not contain.",
        "The key is the text alone, so tenant B's lookup collides with tenant A's entry. Any input that changes the answer "
        "must be part of the key (or the namespace).",
        "Key by `(tenant, text)` — e.g. `key = (tenant, text.strip().lower())`. Rule: namespace caches by tenant/user/"
        "entitlement, and treat every cache that serves account-specific answers as a security boundary, not a performance detail.")),
]

# ---------------- 06 routing cascade ----------------
EX["06_routing_cascade.ipynb"] = [
    md("---\n## Your turn\n\n" + HINT_NOTE),
    md("### Unguided challenge: Find the flip point\n\n"
       "*Timebox: 15 minutes.*\n\n"
       "**Goal.** The cascade below beats the mid-tier baseline at low cleanup costs and loses at "
       "high ones. Find the `CLEANUP_COST` at which the two are equal, **to within $0.01**, and put "
       "it in `STUDENT_ANSWER`.\n\n"
       "**Constraints.** Find it by running the cost function, not by editing it (binary search by "
       "hand is the intended tool).\n\n"
       "**Acceptance.** The check cell prints `PASS` when your answer is within a cent."),
    code(
        'from coursekit import usd\n'
        '\n'
        '# Measured on the notebook\'s mixed workload (per task):\n'
        'CASCADE  = dict(api=0.0048, success=0.84, leak=0.050)   # cheap first, escalate on doubt\n'
        'BASELINE = dict(api=0.0105, success=0.90, leak=0.010)   # everything on the mid tier\n'
        '\n'
        'def cost_per_solved(policy, cleanup_cost):\n'
        '    return (policy["api"] + policy["leak"] * cleanup_cost) / policy["success"]\n'
        '\n'
        'for c in (0.00, 0.05, 0.25):\n'
        '    print(f"cleanup {usd(c)}: cascade {usd(cost_per_solved(CASCADE, c))}"\n'
        '          f" vs baseline {usd(cost_per_solved(BASELINE, c))} per solved task")\n'
        '\n'
        'STUDENT_ANSWER = None   # <- the cleanup cost (in dollars) where they flip\n'
    ),
    code(
        '# Acceptance check.\n'
        'if STUDENT_ANSWER is None:\n'
        '    print("Not attempted yet - set STUDENT_ANSWER above.")\n'
        'else:\n'
        '    lo, hi = 0.0, 10.0\n'
        '    for _ in range(60):\n'
        '        mid = (lo + hi) / 2\n'
        '        if cost_per_solved(CASCADE, mid) < cost_per_solved(BASELINE, mid):\n'
        '            lo = mid\n'
        '        else:\n'
        '            hi = mid\n'
        '    flip = (lo + hi) / 2\n'
        '    if abs(STUDENT_ANSWER - flip) <= 0.01:\n'
        '        print(f"PASS: the cascade stops paying at a cleanup cost of about ${STUDENT_ANSWER:.2f} per leak.")\n'
        '    else:\n'
        '        print("NOT YET: not within $0.01. Keep narrowing.")\n'
    ),
    md("### Break-fix: The router that promotes everyone\n\n"
       "*Timebox: 15 minutes.*\n\n"
       "**Symptom.** This cascade was supposed to keep ~80% of traffic on the cheap tier and land "
       "well under half the no-router baseline. The table it prints shows almost everything landing "
       "on the frontier model and the cascade costing *more* than the baseline it was meant to beat. "
       "Find the bug, fix it, and check the mix flips back."),
    code(
        '# <- something in this cell is lying to you\n'
        'import random\n'
        'from coursekit import usd\n'
        '\n'
        'random.seed(11)\n'
        'TASKS = [dict(hard=random.random() < 0.2) for _ in range(1000)]\n'
        'CHEAP_CALL, FRONTIER_CALL, ESCALATE_THRESHOLD = 0.0008, 0.0160, 0.55\n'
        '\n'
        'def confidence(task):                 # cheap model is confident on easy tasks\n'
        '    return 0.35 if task["hard"] else 0.90\n'
        '\n'
        'cheap_only, frontier, cost = 0, 0, 0.0\n'
        'for task in TASKS:\n'
        '    cost += CHEAP_CALL                        # the cheap model always answers first\n'
        '    if confidence(task) > ESCALATE_THRESHOLD: # low confidence -> escalate\n'
        '        frontier += 1\n'
        '        cost += FRONTIER_CALL\n'
        '    else:\n'
        '        cheap_only += 1\n'
        '\n'
        'baseline = len(TASKS) * 0.0105\n'
        'print(f"stayed cheap: {cheap_only}   escalated: {frontier}")\n'
        'print(f"cascade {usd(cost)} vs mid-tier baseline {usd(baseline)}  (expected: cascade well below)")\n'
    ),
    md(hints(
        "800 of 1,000 tasks are easy. Which branch are they taking? Print one easy task's confidence and the comparison result.",
        "Read the escalation condition against its own comment. One of them is wrong.",
        "`confidence > THRESHOLD` escalates the *confident* answers — the inverted comparison promotes exactly the traffic "
        "the cheap model already handled, and keeps the doubtful answers cheap. Both halves of the damage matter: cost up, quality down.",
        "Escalate on `confidence < ESCALATE_THRESHOLD`. After the fix ~800 tasks stay cheap and the cascade lands near "
        "$1.60 + hard-task escalations, well under the baseline. Production corollary: a router's escalation rule needs its own "
        "eval and an owner — an inverted sign ships silently.")),
]

# ---------------- 07 finops telemetry ----------------
EX["07_finops_telemetry.ipynb"] = [
    md("---\n## Your turn\n\n" + HINT_NOTE),
    md("### Unguided challenge: 95% coverage\n\n"
       "*Timebox: 20 minutes.*\n\n"
       "**Goal.** Twelve production call sites, four of them untagged. Fill in `TAGS` so that "
       "**at least 95% of spend is attributed** and **no business unit exceeds its monthly budget** "
       "in the replay.\n\n"
       "**Constraints.** Tag only the untagged sites; already-tagged sites are owned by other teams. "
       "Use only the three listed business units. The budgets are real — read the site descriptions "
       "and put spend where it belongs.\n\n"
       "**Acceptance.** The check cell prints `PASS` with coverage and per-BU spend."),
    code(
        'CALL_SITES = [\n'
        '    dict(id="cs-01", desc="ticket triage classifier",      usd=140, bu="support"),\n'
        '    dict(id="cs-02", desc="agent-assist draft replies",    usd=210, bu="support"),\n'
        '    dict(id="cs-03", desc="search query rewriter",         usd=120, bu="search"),\n'
        '    dict(id="cs-04", desc="search result reranker",        usd=150, bu="search"),\n'
        '    dict(id="cs-05", desc="campaign copy generator",       usd=90,  bu="marketing"),\n'
        '    dict(id="cs-06", desc="weekly spend digest",           usd=15,  bu="marketing"),\n'
        '    dict(id="cs-07", desc="refund-policy answer bot",      usd=95,  bu=None),\n'
        '    dict(id="cs-08", desc="product-catalog enrichment",    usd=60,  bu=None),\n'
        '    dict(id="cs-09", desc="ad headline A/B generator",     usd=85,  bu=None),\n'
        '    dict(id="cs-10", desc="order-status chat flow",        usd=70,  bu=None),\n'
        '    dict(id="cs-11", desc="internal prompt playground",    usd=12,  bu="platform-shared"),\n'
        '    dict(id="cs-12", desc="nightly eval harness",          usd=18,  bu="platform-shared"),\n'
        ']\n'
        'BUDGETS = {"support": 600, "search": 400, "marketing": 300, "platform-shared": 50}\n'
        '\n'
        '# ---- fill in a business unit for each untagged site ----\n'
        'TAGS = {\n'
        '    "cs-07": None,   # one of: "support", "search", "marketing"\n'
        '    "cs-08": None,\n'
        '    "cs-09": None,\n'
        '    "cs-10": None,\n'
        '}\n'
    ),
    code(
        '# Replay + acceptance check.\n'
        'total = sum(s["usd"] for s in CALL_SITES)\n'
        'spend, untagged = {}, 0.0\n'
        'for s in CALL_SITES:\n'
        '    bu = s["bu"] or TAGS.get(s["id"])\n'
        '    if bu is None:\n'
        '        untagged += s["usd"]\n'
        '    else:\n'
        '        spend[bu] = spend.get(bu, 0) + s["usd"]\n'
        'coverage = 1 - untagged / total\n'
        'print(f"coverage: {coverage:.0%}   untagged: ${untagged:.0f} of ${total:.0f}")\n'
        'over = [bu for bu, v in spend.items() if v > BUDGETS.get(bu, 0)]\n'
        'for bu, v in sorted(spend.items()):\n'
        '    print(f"  {bu:16s} ${v:4.0f} / ${BUDGETS[bu]:.0f} budget" + ("  <- OVER" if bu in over else ""))\n'
        'valid = all(v in (None, "support", "search", "marketing") for v in TAGS.values())\n'
        'if all(v is None for v in TAGS.values()):\n'
        '    print("Not attempted yet - fill in TAGS above.")\n'
        'elif not valid:\n'
        '    print("NOT YET: use only the three listed business units.")\n'
        'elif coverage >= 0.95 and not over:\n'
        '    print("PASS")\n'
        'else:\n'
        '    print("NOT YET: need coverage >= 95% AND every BU inside budget.")\n'
    ),
    md("### Break-fix: The cap that never fires\n\n"
       "*Timebox: 15 minutes.*\n\n"
       "**Symptom.** The support team has a **$50** hard cap. The enforcer below replays the month "
       "and reports **$412 spent, cap never fired**. The cap code looks plausible. Find why it never "
       "triggers and fix it — the replay should stop support's spend at the cap."),
    code(
        '# <- something in this cell is lying to you\n'
        'SPANS = [dict(team_id="support", usd=0.08 * i % 1.4 + 0.1) for i in range(600)]\n'
        'CAP = {"support": 50.0}\n'
        '\n'
        'spent, blocked, fired = {}, 0, False\n'
        'for span in SPANS:\n'
        '    team = span.get("team", "untagged")      # read the team tag off the span\n'
        '    if spent.get(team, 0.0) >= CAP.get(team, float("inf")):\n'
        '        blocked += 1\n'
        '        fired = True\n'
        '        continue\n'
        '    spent[team] = spent.get(team, 0.0) + span["usd"]\n'
        '\n'
        'print("spend by team:", {k: round(v, 2) for k, v in spent.items()})\n'
        'print("cap fired:", fired, "  blocked calls:", blocked, "  <- the team expected a stop at $50")\n'
    ),
    md(hints(
        "Print `team` for the first span. Is it what you expected?",
        "The spans carry the tag under one name and the enforcer reads it under another. `.get()` hides the mismatch.",
        "`span.get(\"team\", \"untagged\")` silently defaults every span to `untagged`, and there is no cap for `untagged` — "
        "so $412 flows through a $50 cap without a single error.",
        "Read `span[\"team_id\"]` (or normalise the schema at ingest). Two production rules follow: validate tag schemas at the "
        "gateway, and treat *untagged* spend as a first-class alert — a cap that silently exempts untagged traffic is not a control.")),
]

# ---------------- 08 litellm gateway ----------------
EX["08_litellm_gateway.ipynb"] = [
    md("---\n## Your turn\n\n" + HINT_NOTE),
    md("### Unguided challenge: One group to rule them all\n\n"
       "*Timebox: 20 minutes.*\n\n"
       "**Goal.** Replace the hard-coded model with a router config. Fill in `ROUTER_CONFIG` so the "
       "monthly traffic below projects to **$800/month or less**, every traffic class has **at least "
       "two fallbacks**, and the `analysis` class stays on a near-frontier-or-better model "
       "(input price ≥ $2/M).\n\n"
       "**Constraints.** Model ids must come from the course rate card (`PRICES`). The traffic "
       "profile and checker are fixed. (Structure mirrors LiteLLM's Router `model_list`/fallbacks; "
       "validated locally, no network.)\n\n"
       "**Acceptance.** The check cell prints `PASS` with the projected bill."),
    code(
        'from coursekit import PRICES, usd\n'
        '\n'
        'TRAFFIC = {\n'
        '    "triage":   dict(calls=500_000, inp=300,  out=50),\n'
        '    "qa":       dict(calls=200_000, inp=1200, out=300),\n'
        '    "analysis": dict(calls=20_000,  inp=4000, out=800),\n'
        '}\n'
        '\n'
        '# ---- fill this in: one group per traffic class ----\n'
        'ROUTER_CONFIG = {\n'
        '    "model_groups": {\n'
        '        # "triage-group":   dict(primary="<model id>", fallbacks=["<id>", "<id>"]),\n'
        '    },\n'
        '    "route": {\n'
        '        # "triage": "triage-group",\n'
        '    },\n'
        '}\n'
    ),
    code(
        '# Acceptance check: structure + projected cost on each group\'s primary model.\n'
        'def project():\n'
        '    total = 0.0\n'
        '    for cls, w in TRAFFIC.items():\n'
        '        group = ROUTER_CONFIG["route"].get(cls)\n'
        '        g = ROUTER_CONFIG["model_groups"].get(group)\n'
        '        if not g:\n'
        '            return None, f"traffic class {cls!r} has no routed group"\n'
        '        if g["primary"] not in PRICES:\n'
        '            return None, f"{g[\'primary\']!r} is not on the rate card"\n'
        '        if len(g.get("fallbacks", [])) < 2:\n'
        '            return None, f"group {group!r} needs at least 2 fallbacks"\n'
        '        if any(f not in PRICES for f in g["fallbacks"]):\n'
        '            return None, f"group {group!r} has a fallback that is not on the rate card"\n'
        '        p = PRICES[g["primary"]]\n'
        '        if cls == "analysis" and p["inp"] < 2.0:\n'
        '            return None, "analysis must stay on a near-frontier-or-better primary"\n'
        '        total += w["calls"] * (w["inp"] * p["inp"] + w["out"] * p["out"]) / 1e6\n'
        '    return total, None\n'
        '\n'
        'if not ROUTER_CONFIG["model_groups"]:\n'
        '    print("Not attempted yet - fill in ROUTER_CONFIG above.")\n'
        'else:\n'
        '    total, err = project()\n'
        '    if err:\n'
        '        print("NOT YET:", err)\n'
        '    elif total <= 800:\n'
        '        print(f"PASS: projected {usd(total)}/month")\n'
        '    else:\n'
        '        print(f"NOT YET: projected {usd(total)}/month is above $800 - re-tier the routine classes.")\n'
    ),
    md("### Break-fix: The silent upgrade\n\n"
       "*Timebox: 15 minutes.*\n\n"
       "**Symptom.** This gateway routes cheap triage traffic to a floor model with fallbacks \"for "
       "reliability\". The simulated month comes in at roughly **10× the projection**, and the "
       "ledger says floor traffic is being billed at frontier prices. Nothing errored. Find it, fix "
       "it, and re-run."),
    code(
        '# <- something in this cell is lying to you\n'
        'import random\n'
        'from coursekit import PRICES, usd\n'
        '\n'
        'random.seed(3)\n'
        'CALLS, INP, OUT = 100_000, 300, 50\n'
        'PRIMARY = "gpt-5.6-luna"\n'
        'FALLBACKS = ["gpt-6-astra", "gpt-5.6-terra"]     # ordered by how impressive they sound\n'
        'ERROR_RATE = 0.20                                 # provider hiccups this month\n'
        '\n'
        'def call_cost(model):\n'
        '    p = PRICES[model]\n'
        '    return (INP * p["inp"] + OUT * p["out"]) / 1e6\n'
        '\n'
        'bill, by_model = 0.0, {}\n'
        'for _ in range(CALLS):\n'
        '    model = PRIMARY if random.random() > ERROR_RATE else FALLBACKS[0]\n'
        '    bill += call_cost(model)\n'
        '    by_model[model] = by_model.get(model, 0) + 1\n'
        '\n'
        'projected = CALLS * call_cost(PRIMARY)\n'
        'print("calls by model:", by_model)\n'
        'print(f"month: {usd(bill)}   projected: {usd(projected)}   ({bill/projected:.1f}x)")\n'
    ),
    md(hints(
        "Look at `by_model`. Where did the 20% of failed primary calls go, and what does one of those calls cost?",
        "The fallback *order* is the bug, not the fallback *idea*. Compare the rate-card rows for the two fallbacks.",
        "The first fallback is `gpt-6-astra` — a frontier model at ~50× the floor model's prices. A transient-error month "
        "quietly 'upgrades' 20% of triage traffic to frontier billing. Fallbacks are a pricing policy, not just a reliability policy.",
        "Order fallbacks cheapest-capable-first: `[\"gpt-5.6-terra\", \"gpt-6-astra\"]` (or better, a same-tier alternative "
        "first). Also worth doing in production: a per-group spend alert that fires when fallback share exceeds a few percent — "
        "that is how you notice a silent upgrade before the invoice does.")),
]


def upgrade(path: Path) -> str:
    nb = json.loads(path.read_text())
    cells = nb["cells"]
    joined = lambda c: "".join(c["source"]) if isinstance(c["source"], list) else c["source"]

    if any("Your turn" in joined(c) for c in cells if c["cell_type"] == "markdown"):
        return "already upgraded, skipped"

    # 1. drop stray empty code cells (the uncommitted cell in 01)
    cells[:] = [c for c in cells if not (c["cell_type"] == "code" and not joined(c).strip())]

    # 2. badge after the title cell
    cells.insert(1, badge(path.name))

    # 3. bootstrap before the first code cell
    first_code = next(i for i, c in enumerate(cells) if c["cell_type"] == "code")
    boot = dict(BOOTSTRAP)
    boot["id"] = _id()
    cells.insert(first_code, boot)

    # 4. exercises before "### Check yourself"
    anchor = next(i for i, c in enumerate(cells)
                  if c["cell_type"] == "markdown" and joined(c).lstrip().startswith("### Check yourself"))
    for offset, cell in enumerate(EX[path.name]):
        cells.insert(anchor + offset, cell)

    # 5. kernelspec
    nb["metadata"]["kernelspec"] = dict(KERNELSPEC)

    path.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n")
    return f"upgraded ({len(EX[path.name])} cells added)"


if __name__ == "__main__":
    for p in sorted(NBDIR.glob("0*.ipynb")):
        print(p.name, "->", upgrade(p))
