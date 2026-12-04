# Results

All runs use the same corpus (`data/solar_system.txt`), the same model (`llama3.1:8b` via Ollama), `temperature=0`, `k=3`, and the same prompt and scorer. Costs use assumed prices from `src/config.py`, since Ollama is free. The percentages are valid because both runs use the same prices.

## Baseline vs semantic cache (30 questions: 15 originals + 15 rewordings)

| | baseline-3 | cache-1 |
|---|---|---|
| Requests | 30 | 30 |
| Cache hit rate | 0% | 36.7% (11 of 30) |
| Avg cost per request | $0.0000717 | $0.0000455 |
| p50 latency | 14.5 s | 13.3 s |
| p95 latency | 23.7 s | 23.8 s |
| Avg quality | 0.939 | 0.947 |

- Cost per request is 36.5% lower, tracking the hit rate because a hit costs $0.
- Quality is unchanged (+0.008 is within noise). All 11 hits were checked by hand and none was a wrong reuse.
- p50 improved 8.3%. p95 did not improve, because the slowest requests are all misses.
- A cache hit returns in about 0.05 s versus about 14 s for a model call.

## Cache settings
- Similarity threshold: 0.80, chosen from a sweep over 12 paraphrase and 12 near-miss pairs.
- Entity guard: a hit is rejected if the two questions name different planets or the same planets in a different order. Without it, "Why is Venus hotter than Mercury?" and "Why is Mercury hotter than Venus?" scored 0.993.
- Corpus version tag, 24-hour expiry, and refusals or empty answers are never cached.

## Limitations
- The 36.7% hit rate comes from 15 hand-written rewordings, not real user traffic.
- 30 requests is a small sample, so p95 is just the slowest call or two.
- The threshold and guard were tuned on only 12 + 12 pairs.
- The corpus is about 3 pages.
- The guard wrongly blocked one valid paraphrase (Olympus Mons) and three paraphrases scored just under 0.80.
