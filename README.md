# Local LLM vs Cloud LLM: Cost, Speed, Privacy, and Performance in 2027

[Read the worked example](article/hackernoon-article.md) or run it with Python 3.10+.
The scripts use only the standard library.

## Reproduce the comparison

```bash
python3 cost_calculator.py --requests 100000 --input-tokens 1000 --output-tokens 500
python3 cost_calculator.py --requests 100000 --input-tokens 1000 --output-tokens 10
python3 router.py
python3 benchmark.py --mode demo
python3 -m unittest discover -s tests -v
```

The calculator uses illustrative USD rates per million tokens. Update
`CLOUD_MODELS` with the rates for your account before budgeting.
At $2 input and $10 output, 100,000 replies cost $700.
Short labels cost $210 at those rates or $10.50 at $0.10 input and $0.50 output.
Hardware and power total $54.27 per month under the example schedule.
The first cheaper request count assumes enough capacity to finish the job.

## Routing behavior

The router returns a destination and reason. Set `cloud_allowed=True` only after
a trusted policy check. Existing callers must now opt in to cloud routing.
Sensitive and offline jobs stay local. If local processing is unavailable and
cloud processing is prohibited or unavailable, handle `defer` in your own queue.
The example makes no network calls and stores no jobs.

## Measure your own workload

Install [Ollama](https://ollama.com/) for the local run.
For the optional cloud run, configure OPENAI_API_KEY and CLOUD_MODEL in
your environment. Use synthetic prompts. Cloud calls may incur charges.

```bash
ollama pull llama3.1:8b
python3 benchmark.py --mode local --local-model llama3.1:8b --runs 5
python3 benchmark.py --mode both --cloud-model "${CLOUD_MODEL:?Set CLOUD_MODEL}" --runs 5
```

Demo results are simulated. Live runs report median full-response latency
and output tokens per elapsed second. Token counts may be estimated if the
endpoint omits usage. N/A indicates unmetered local cost or a missing exact
cloud model rate. A measured zero price is displayed as 0.00000.

## License

MIT — see [LICENSE](LICENSE).
