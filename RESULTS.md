# Results

Corpus: 11 plain-text files about the Solar System (about 5,700 words, 74 chunks, one chunk per heading). Model: `llama3.2:3b` via Ollama, `temperature=0`, top 3 chunks, same prompt and scorer for every run. Costs use assumed per-token prices because the model runs locally for free, so compare runs, not dollar amounts.

## Baseline vs semantic cache (60 requests: 30 questions, then 30 rewordings of them)

| | baseline-4 (no cache) | cache-3 |
|---|---|---|
| Requests | 60 | 60 |
| Cache hits | 0 | 19 (19 of the 30 rewordings, 0 of the 30 originals) |
| Avg cost per request | $0.0000524 | $0.0000359 (31.5% lower) |
| Quality on the 30 originals | 0.862 | 0.862 |

- A cache hit returns in about 0.03 s. A model call took about 10 s on average.
- Every hit returned exactly the answer the model gave to the original question (0 wrong reuse).
- The overall hit rate (32%) is low only because half of the test traffic is first-time questions. Real traffic with more repeats would hit more, and traffic with fewer would hit less.

### Numbers deliberately not claimed
- **p50 and p95 latency.** They looked much better in `cache-3`, but the same prompts also ran faster as model calls in that run (6.5 s against 10.1 s), so the difference comes from the machine and not the cache.
- **Higher quality.** The cache scored higher on reworded questions only because it reused the answer to the original question.

## Earlier result on the 3-page corpus
On 30 questions (15 plus 15 rewordings) the cache cut cost per request by 33.8% at unchanged quality (baseline-3 vs cache-2, threshold 0.86). Baseline quality there was 0.94, against 0.83 on the larger corpus.

## Cache settings
- Similarity threshold 0.86, the lowest value with zero false hits on 27 paraphrase and 26 near-miss pairs, with a small margin.
- Entity guard: a hit is rejected if the two questions name different planets, moons, bodies, spacecraft or numbered missions (Voyager 1 vs 2), or the same ones in a different order. Without it, "Why is Venus hotter than Mercury?" and "Why is Mercury hotter than Venus?" scored 0.993.
- Corpus version tag, 24-hour expiry, refusals and empty answers never cached, optional saving to disk.

## Routing (tested and rejected)
A rule-based router scored 29/30 on the questions it was built around and about 18/24 on a fresh set. The small model (`llama3.2:1b`) scored 0.67 on simple and 0.42 on complex questions against 1.00 and 0.87 for the 3b, and gave one confidently wrong answer. Estimated small-first routing with escalation lowered quality from 0.95 to 0.86 and raised latency. `llama3.1:8b` took 14.6 s for a two-word reply, too slow here. Only the cache was kept.

## Limitations
- 60 requests, and the repeat traffic is 30 rewordings I wrote, not real users.
- The threshold and guard were tuned on pairs I wrote about the original 3-page text. The larger corpus has new near-miss risks that were not swept.
- The keyword scorer under-counts correct explanations and over-penalises yes/no rewordings.
- One reworded question ("What explains the small size of Mars?") had a retrieval miss.
- The corpus is original summaries written for this project, not NASA text, and their facts should be spot-checked.
