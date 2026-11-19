# DEMOS.md — run sheet for the deck's live demos

The slides reference these by number ("Run sheet: DEMOS.md · Demo N"). Timings are from the
deck's demo slides. Every demo has an offline fallback: with no API key the notebooks run in
demo mode (placeholders + honest ledger), and all 8 are committed with outputs from a real run.

| # | Slide | Min | What to run | What to show | If wifi/keys die |
|---|-------|-----|-------------|--------------|------------------|
| 1 | 10 | 6 | tiktokenizer.vercel.app · platform.openai.com/tokenizer · `01_token_economics.ipynb` | The same string tokenized by different vendors; a SKU shattering into 4–9 tokens. Played as **Tokenizer Roulette** in the one-day format (guess the count, nearest wins a chocolate coin). | nb01's counting cells run locally, no key. |
| 2 | 12 | 5 | poloclub.github.io/transformer-explainer | One token being predicted — the anchor for why decode (output) costs 5–6× prefill (input). | Talk the prefill/decode slide; the demo is illustration, not dependency. |
| 3 | 19 | 8 | `01_token_economics.ipynb` · artificialanalysis.ai · pricepertoken.com | The forecast function and its three multipliers moving the monthly number. Then hand the room the challenge "The CFO ceiling". | nb01 runs keyless; use the playbook rate card instead of the live sites. |
| 4 | 35 | 8 | `02_prompt_caching.ipynb` (live key) | Cold write → hit → the timestamp silently killing the cache, with the cost ledger printing each call's price. Then "Ninety percent, or bust". | Committed outputs show the real run; offline cells print labeled placeholders. |
| 5 | 38 | 10 | `03_context_compression.ipynb` · `04_rag_cost.ipynb` · `05_semantic_cache.ipynb` | Hand compression with the eval run twice; the k sweep; the semantic false hit. Then the M2 challenges. | Compression, chunking and false-hit cells are offline-safe; only eval/traffic cells want a key. |
| 6 | 48 | 15 | `06_routing_cascade.ipynb` (keys for 2+ tiers) | The live router build with calibration and the quality gate; cost per solved task re-ranking. Then "Find the flip point". | With one key, set all tier env vars to one model (see README) — arithmetic still works. |
| 7 | 64 | 12 | `07_finops_telemetry.ipynb` · optional LiteLLM proxy in Docker · langfuse.com free tier | A budget cap firing mid-run; the three circuit breakers. Then "95% coverage" and the capstone. | The breaker simulation runs offline; Docker and Langfuse are garnish. |

Notebook 08 (`08_litellm_gateway.ipynb`) is the Module 3 gateway deep-dive after Demo 6:
`completion_cost()`, Router model groups, fallbacks, and the "silent upgrade" break-fix.

Full facilitation (games, capstone, hint-release schedule):
https://varoonsahgal.github.io/ai-cost-masterclass/instructor.html
