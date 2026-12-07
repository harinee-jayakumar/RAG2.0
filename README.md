
# Semantic caching for a RAG system

A small RAG system over 11 Solar System text files, with a semantic cache that answers reworded repeat questions without calling the LLM again. Built from scratch, measured against a plain baseline, and run locally.

![A cache hit](docs/ask-hit.png)

## What "semantic" means here

A normal cache only matches identical text. This one compares the *meaning* of a new question with saved questions, using embeddings, and reuses the saved answer when they are close enough. It compares questions with questions, never answers with answers.

## Credits & Acknowledgements

**AI assistance:** This project was developed with assistance from Claude (Anthropic). The code, corpus summaries and test questions were created collaboratively with AI assistance. I was responsible for the system design decisions, implementation direction, running experiments, testing and validating the results.

**Project reference:** The project follows a brief on semantic caching and cost-aware model routing from [source].

**Dataset:** The Solar System corpus consists of original summaries prepared for this project, with the exception of `solar_system.txt`, which is sourced from [source].

**Technology stack:** Python, Llama 3.2 (Ollama), Sentence Transformers (`all-MiniLM-L6-v2`), LiteLLM, Streamlit, pandas, NumPy and SQLite.

## Results

60 requests: 30 questions, then 30 rewordings of them. Same model, prompt, retrieval and scorer in both runs.

| | No cache | Semantic cache |
|---|---|---|
| Cache hits | 0 | 19 (of the 30 rewordings, 0 of the 30 first-time questions) |
| Avg cost per request | $0.0000524 | $0.0000359 (**31.5% lower**) |
| Wrong cached answers | not applicable | 0 |
| Answer quality on the 30 first-time questions | 0.862 | 0.862 |

- A cache hit returns in about 0.03 s. A model call took about 10 s on this laptop.
- Cost uses assumed per-token prices, because the model (`llama3.2:3b` through Ollama) runs locally for free. Compare the two runs, not the dollar amounts.
- Every hit returned exactly the answer the model had given to the original question.
- p50 and p95 latency are not reported. The same model calls were also faster in the second run, so the difference comes from the machine and not the cache.

![Comparison page](docs/compare.png)

More detail, including what I chose not to claim, is in [RESULTS.md](RESULTS.md).

## How it works

1. `src/ingest.py` splits each text file into one chunk per heading (74 chunks).
2. `src/retrieve.py` embeds the chunks with `all-MiniLM-L6-v2` and finds the top 3 for a question.
3. `src/generate.py` sends them to `llama3.2:3b` (temperature 0) and returns the answer with tokens, cost and latency.
4. `src/cache.py` embeds each question and looks for the nearest saved one. At a similarity of 0.86 or more it returns the saved answer instead of calling the model.
5. `src/logging_db.py` writes one row per request to SQLite, and the Streamlit app in `dashboard/` reads from it.

Safety rules around the cache:
- **Entity guard** (`src/guard.py`): a hit is rejected if the two questions name different planets, moons, bodies, spacecraft or numbered missions, or the same ones in a different order.
- **Invalidation:** entries carry a corpus version tag and a 24-hour expiry.
- **Never cached:** refusals, empty answers, "the context does not say" answers, and yes/no comparison answers that could not be verified.
- **Comparison check** (`src/comparison.py`): for "Is A hotter than B?" questions, the Yes or No is checked against the numbers in the answer itself, and corrected if they contradict.

## What I found along the way

- **Similarity alone is not safe.** "Is Venus hotter than Mercury?" and "Is Mercury hotter than Venus?" use the same words and score about 0.99, but their answers are opposite. Voyager 1 and Voyager 2 differ by one digit. The entity guard handles both.
- **The threshold needed test pairs.** My first value (0.80) looked safe on 12 + 12 pairs but let a wrong match through on harder ones. I moved to 0.86, the lowest value with zero false hits on 27 paraphrase and 26 near-miss pairs.
- **A small model contradicted its own numbers.** It answered "Yes, Mercury is hotter" while quoting 430°C for Mercury and 465°C for Venus. The comparison check now catches that, and the cache never stores the corrected or unverifiable answers.
- **Routing was tested and dropped.** A small model (`llama3.2:1b`) scored 0.67 on simple and 0.42 on complex questions, against 1.00 and 0.87 for the 3b, and gave a confidently wrong answer. Estimated small-first routing with escalation lowered quality from 0.95 to 0.86 and raised latency. See `experiments/`.
- **Randomness hid problems.** The same question gave a refusal, a partial answer, a wrong one and a correct one until I set temperature to 0.
- **Duplicate runs corrupt comparisons.** I once logged a run twice under one name, so the run script now refuses a reused run name.

## Limitations

- **The cache guards against wrong matches, not wrong answers.** It replays whatever answer was first saved. The comparison check covers only yes/no comparison questions. "Why is Mercury hotter than Venus?", which assumes something false, can still get a bad answer from a small model.
- 60 requests, and the repeat traffic is 30 rewordings I wrote, not real users. A real hit rate depends on how often people repeat themselves.
- The threshold and guard were tuned on pairs I wrote, mostly about the first solar-system text. The larger corpus has new near-miss risks that were not swept.
- The keyword scorer under-counts correct explanations. One reworded question had a retrieval miss.
- The corpus is original summaries written for this project, not NASA text. Check the facts against NASA's pages before relying on them.
- The cache is a JSON file used by one process. The Ask page needs Ollama, so it can't be hosted as is.

## Future enhancements

- **Cache retrieval, not only answers.** "Is Venus hotter than Mercury?" and "Is Mercury hotter than Venus?" retrieve the same chunks but need opposite answers, so answers can't be shared and retrieval can. Here retrieval takes about 0.02 s and costs nothing, so the saving would be tiny. It would matter with a hosted vector database or paid embeddings.
- **Prompt-prefix caching.** Identical chunks give an identical prompt prefix. Sorting the retrieved chunks in a fixed order would make repeated prefixes more likely, and providers or runtimes that reuse a repeated prefix could then save input cost or time. Untested.
- **Verify answers before caching,** beyond comparisons: for example, check that numbers in an answer appear in the retrieved text.
- **More near-miss pairs** for the larger corpus, then a rerun of the threshold sweep.
- **Real traffic and a stronger scorer,** such as an LLM judge.
- **A shared vector store** (Qdrant or Redis) for several processes.

