# Local LLM vs Cloud LLM in 2026: Cost, Speed, Privacy, and Performance

Companion code for the HackerNoon article of the same name
(see [`article/hackernoon-article.md`](article/hackernoon-article.md)).

Three small Python tools, **standard library only** — nothing to `pip install`:

| File | What it does |
|---|---|
| `cost_calculator.py` | Compares cloud per-token pricing against the honest monthly cost of a local GPU machine (hardware amortisation + electricity), and prints the break-even request volume. |
| `benchmark.py` | Runs the same prompt against a local model (Ollama) and/or a cloud model (OpenAI-compatible API) and reports latency, tokens/second, and cost per request. |
| `router.py` | Hybrid local/cloud routing rules from the article's conclusion, with six worked examples. |
| `tests/` | Unit tests for the cost maths. |

## Quick start

```bash
# 1. Cost comparison — works immediately, no setup
python3 cost_calculator.py
python3 cost_calculator.py --requests 100000 --input-tokens 1000 --output-tokens 500

# 2. Hybrid router examples
python3 router.py

# 3. Benchmark demo — simulated example numbers, clearly labelled
python3 benchmark.py --mode demo

# 4. Real local benchmark (install Ollama first: https://ollama.com)
ollama pull llama3.1:8b
python3 benchmark.py --mode local --local-model llama3.1:8b --runs 3

# 5. Real cloud benchmark (key stays in your environment, never in code)
export OPENAI_API_KEY="sk-..."
python3 benchmark.py --mode cloud --cloud-model gpt-6.1-terra --runs 3

# 6. Both, same prompt
python3 benchmark.py --mode both --runs 3

# Tests
python3 -m unittest discover -s tests -v
```

## Example output (cost calculator, verified)

```text
Workload: 10,000 requests/month, 1,000 input + 500 output tokens each

Option                                  $/request    $/month
------------------------------------------------------------
Claude Haiku 5.5 (prompt <=100K)          0.00035       3.50
GPT-6.1 Terra                             0.00350      35.00
GPT-6.2 Sol                               0.00700      70.00
Claude Sonnet 5.5                         0.00700      70.00
Claude Opus 5.5                           0.01400     140.00
Local: GPU PC (24 GB VRAM class)                —      54.27

Break-even vs local (requests/month above which local wins):
  Claude Haiku 5.5 (prompt <=100K)            155,048
  GPT-6.1 Terra                                15,505
  Claude Sonnet 5.5                             7,752
```

The lesson: **local is not automatically cheaper.** Against a small cloud
model you need ~155K requests/month to break even; against a mid-tier model,
~7.8K. Volume and model choice decide — not ideology.

## Assumptions (change them in the code)

- Local machine: $1,500 GPU PC, 36-month life, 350 W under load, 8 h/day,
  electricity at $0.15/kWh → $54.27/month all-in.
- Cloud prices: USD per 1M tokens, checked 18 Dec 2026 (see Sources).
  Prices change often — update `CLOUD_MODELS` in `cost_calculator.py`
  before quoting any number.

## Sources

- OpenAI API pricing, checked 18 Dec 2026: https://chronicle.fi/ai-models/openai
- GPT-6.2 Sol / GPT-6.1 Terra rates, read 13 Dec 2026: https://vynaris.com/blog/gpt-5-cost
- Anthropic API pricing, checked 1 Dec 2026: https://www.tokenwise.me/blog/anthropic-api-pricing-in-plain-english-every-claude-model-per-million-tokens-29dcbe8f
- Local LLM VRAM requirements by model size: http://whatcanirunai.vercel.app/local-llm-system-requirements/
- Local speeds on 8–16 GB VRAM: https://jompatech.com/run-deepseek-llama-qwen-locally-8gb-16gb-vram-ollama-guide/

## License

MIT — see [LICENSE](LICENSE).
