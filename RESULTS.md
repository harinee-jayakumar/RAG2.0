# Results

All runs use the same corpus (`data/solar_system.txt`), the same model (`llama3.2:3b` via Ollama), `temperature=0`, `k=3`, and the same prompt and scorer. Costs use assumed prices from `src/config.py`, since Ollama is free. The percentages are valid because every run uses the same prices.

## Baseline vs semantic cache (30 questions: 15 originals + 15 rewordings)

| | baseline-3 | cache-2 (final) |
|---|---|---|
| Requests | 30 | 30 |
| Cache hit rate | 0% | 33.3% (10 of 30) |
| Avg cost per request | $0.0000717 | $0.0000475 |
| p50 latency | 14.5 s | 12.8 s |
| p95 latency | 23.7 s | 24.9 s |
| Avg quality | 0.939 | 0.947 |

- Cost per request is 33.8% lower, tracking the hit rate because a hit costs $0.
- Quality is unchanged (+0.008 is within noise). All 10 hits were checked and none was a wrong reuse.
- p50 improved 11.5%. p95 did not improve, because the slowest requests are all misses.
- A cache hit returns in about 0.05 s versus about 14 s for a model call.

An earlier run at threshold 0.80 (cache-1) gave a 36.5% cost reduction, but that threshold let a near-miss through on harder pairs, so it was replaced.

## Cache settings
- Similarity threshold: 0.86, the lowest value with zero false hits on 27 paraphrase and 26 near-miss pairs, with a small safety margin.
- Entity guard: a hit is rejected if the two questions name different planets or moons, or the same ones in a different order. Without it, "Why is Venus hotter than Mercury?" and "Why is Mercury hotter than Venus?" scored 0.993.
- Corpus version tag, 24-hour expiry, and refusals or empty answers are never cached.
- The cache can be saved to disk and reloaded after a restart.

## Routing (tested and rejected)
- A rule-based router scored 29/30 on the questions it was built around but only about 18/24 on a fresh set.
- The small model (`llama3.2:1b`) scored 0.67 on simple and 0.42 on complex questions, versus 1.00 and 0.87 for the 3b. It refused 5 of 15 and gave one confidently wrong answer.
- Estimated small-first routing with escalation: quality 0.95 down to 0.86 and latency 17.5 s up to 22.7 s. The cost saving came mostly from an assumed lower price.
- `llama3.1:8b` took 14.6 s for a two-word reply on this laptop, too slow to use as the large model.
- Decision: keep the cache and drop routing.

## Limitations
- The 33% hit rate comes from 15 hand-written rewordings, not real user traffic.
- 30 requests is a small sample, so p95 is just the slowest call or two.
- The threshold and guard were tuned on 27 + 26 pairs written by me.
- Quantity differences (day vs year, rotate vs orbit) are only separated by the threshold, with a small margin.
- The corpus is about 3 pages.
