# Local LLM vs Cloud LLM: Cost, Speed, Privacy, and Performance in 2027

Would you buy a $1,500 GPU workstation to process 100,000 support tickets a month?

At one sample API rate, drafting a reply to every ticket costs $700 a month.
Changing the task to assigning a short label drops that estimate to $210.
A less expensive model could handle those labels for $10.50 if it meets your accuracy requirements.

## What does a ticket cost?

Assume 1,000 input tokens per ticket. Each column uses a pair of sample prices in dollars per million input and output tokens.

| Monthly workload | Output per request | $2 / $10 | $0.10 / $0.50 |
|---|---:|---:|---:|
| 6,000 replies | 500 | $42 | $2.10 |
| 100,000 replies | 500 | $700 | $35 |
| 100,000 labels | 10 | $210 | $10.50 |

The last row includes 100 million input tokens and one million output tokens. At the lower rate, only 50 cents goes toward output. Shortening the customer history may save more than shortening the label.

```python
def monthly_cost(requests, inputs, outputs, input_rate, output_rate):
    per_request = (inputs * input_rate + outputs * output_rate) / 1_000_000
    return requests * per_request

print(monthly_cost(100_000, 1_000, 10, 0.10, 0.50))  # 10.5
```

Run these commands from the repository root.

```bash
python3 cost_calculator.py --requests 100000 --input-tokens 1000 --output-tokens 500
python3 cost_calculator.py --requests 100000 --input-tokens 1000 --output-tokens 10
```

Check [OpenAI](https://openai.com/api/pricing/) or [Anthropic](https://platform.claude.com/docs/en/about-claude/pricing) rates for your account. Include retries, caching, and any batch discounts.

## Can one GPU finish the job?

Spread $1,500 over 36 months. Add 350 watts for eight hours a day over 30 days at $0.15 per kWh. The monthly total is $54.27 before maintenance, idle power and staff time. At $0.007 per reply, the first whole request count where local costs less is 7,753.

A hundred thousand replies require 50 million output tokens in 864,000 seconds. That takes an average of 57.9 tokens per second including prompt processing and downtime. At 40 tokens per second, the workstation finishes 69,120 replies. The remaining 30,880 add $216.16 if you can send them to the higher-priced API.

## Measure speed and quality together

```bash
python3 benchmark.py --mode demo
ollama pull llama3.1:8b
python3 benchmark.py --mode local --local-model llama3.1:8b --runs 5
```

The demo simulates results. To run both models, set OPENAI_API_KEY and CLOUD_MODEL in your environment.

```bash
python3 benchmark.py --mode both --cloud-model "${CLOUD_MODEL:?Set CLOUD_MODEL}" --runs 5 --prompt "Return one label (billing, access, other). Ticket: I was charged twice."
```

The script measures time to the full response. For chat, measure the first nonempty streaming chunk separately. For batch work, count accepted tickets per hour. An unknown cloud rate displays as N/A. See the [Ollama API](https://docs.ollama.com/api/generate) for generation metrics.

Try a ticket that mentions both a duplicate charge and a locked account. Decide in advance whether either label is acceptable or a person should review it. If just 1% of 100,000 tickets need an extra minute of review at $20 an hour, corrections add about $333.

## Where can the data go?

Check logs, backups, retrieval tools and telemetry as well as inference. Read the provider’s [data controls](https://platform.openai.com/docs/guides/your-data) for each endpoint. If policy requires a private note to stay on your network, a GPU outage should leave the job waiting.

```python
from router import Request, route

job = Request("Private note", sensitive=True, local_available=False)
assert route(job)[0] == "defer"
```

Run `python3 router.py` for all seven examples. The caller must supply cloud approval and handle deferred jobs. Use an approved queue with a retry limit and operator alerts.

For labels, I’d test the $10.50 option first. For replies, I’d run a representative batch on comparable hardware before buying a workstation. The two numbers I’d want are accepted replies per hour and the cost of correcting them.
