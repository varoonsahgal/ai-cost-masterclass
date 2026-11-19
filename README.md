# Token Tycoon — AI Cost Management & Token Utilization

**A one-day, hands-on masterclass.** Unit prices collapsed. Bills went up. Spend the day learning why — and leave with the arithmetic, the techniques, and the controls to make AI spend defensible.

**Course site:** https://varoonsahgal.github.io/ai-cost-masterclass/

Expanded from a 4-hour masterclass to a full-day format with unguided challenges, break-fix exercises, games, and a capstone incident.

## The notebooks

Every lesson runs in Google Colab with one click — or locally with `uv`. Without an API key the notebooks run in **offline mode**: all the arithmetic works, model calls return labeled placeholders. With a key (OpenAI *or* Anthropic), budget **$2–5** to run everything once.

| # | Lesson | Open in Colab | Key needed? | Time |
|---|--------|---------------|-------------|------|
| 01 | Token economics and cost forecasting | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/varoonsahgal/ai-cost-masterclass/blob/main/notebooks/01_token_economics.ipynb) | optional | ~25 min |
| 02 | Prompt caching, and how to break it without noticing | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/varoonsahgal/ai-cost-masterclass/blob/main/notebooks/02_prompt_caching.ipynb) | yes | ~25 min |
| 03 | Shrinking prompts without losing the answer | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/varoonsahgal/ai-cost-masterclass/blob/main/notebooks/03_context_compression.ipynb) | for eval | ~25 min |
| 04 | What RAG really costs | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/varoonsahgal/ai-cost-masterclass/blob/main/notebooks/04_rag_cost.ipynb) | for k sweep | ~30 min |
| 05 | Caching whole answers, and when that goes wrong | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/varoonsahgal/ai-cost-masterclass/blob/main/notebooks/05_semantic_cache.ipynb) | for traffic cell | ~25 min |
| 06 | A three-tier router, and whether it's worth it | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/varoonsahgal/ai-cost-masterclass/blob/main/notebooks/06_routing_cascade.ipynb) | yes | ~35 min |
| 07 | Measuring, attributing, and capping LLM spend | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/varoonsahgal/ai-cost-masterclass/blob/main/notebooks/07_finops_telemetry.ipynb) | yes (cheap tier) | ~30 min |
| 08 | Routing through a gateway with LiteLLM | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/varoonsahgal/ai-cost-masterclass/blob/main/notebooks/08_litellm_gateway.ipynb) | yes | ~35 min |

**On Colab:** run the first code cell (the bootstrap). It installs dependencies, fetches `coursekit.py`, and reads `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` from Colab **Secrets** (the 🔑 icon in the left sidebar) if you've added them. No key → offline mode.

**Locally:**

```bash
git clone https://github.com/varoonsahgal/ai-cost-masterclass.git
cd ai-cost-masterclass/notebooks
# add OPENAI_API_KEY or ANTHROPIC_API_KEY to a .env file here
pip install anthropic openai tiktoken litellm pandas matplotlib python-dotenv jupyterlab
jupyter lab
```

## The site

`site/` is a static site deployed to GitHub Pages by `.github/workflows/pages.yml` — no build step. It contains the full-day agenda, one page per module, the HTML slide deck (rebuilt from the original PDF), the take-home playbook, and the instructor run sheet.

## Credits

- All numbers trace to `RESEARCH_DOSSIER.md` (sources section) or are labeled as estimates/jokes.
- "Penny Billions" mascot and all site art are original SVG illustrations made for this site.
