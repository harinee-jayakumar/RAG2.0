# Semantic Caching for a RAG System

A locally running Retrieval-Augmented Generation (RAG) system that explores how semantic caching can reduce repeated LLM calls while maintaining answer relevance and reliability.

The project uses a small Solar System knowledge base to investigate whether semantically similar questions can reuse previously generated answers instead of triggering another LLM inference.

This is an independently developed learning project focused on understanding RAG pipelines, semantic similarity, cache validation, evaluation, and performance trade-offs.

## Project Overview

Traditional RAG systems retrieve relevant information and generate an answer for every incoming query. However, users may ask the same question in different ways, resulting in repeated retrieval and LLM inference.

This project introduces a semantic cache that compares incoming questions with previously stored queries using sentence embeddings.

When a sufficiently similar and safe match is found, the cached answer is reused. Otherwise, the system continues through the retrieval and generation pipeline.

The objective is to explore the balance between:

- Reducing unnecessary LLM calls.
- Improving response time for repeated queries.
- Maintaining answer quality.
- Preventing incorrect cache reuse.
- Measuring the trade-offs through evaluation.

## Architecture

The system follows this workflow:

1. **Query Input:** The user submits a question through the application.
2. **Embedding Generation:** The incoming query is converted into a sentence embedding.
3. **Semantic Cache Lookup:** The embedding is compared with previously cached queries using cosine similarity.
4. **Cache Validation:** Similarity thresholds and additional validation checks determine whether a cached answer is safe to reuse.
5. **Retrieval:** If no valid cache match is found, relevant document chunks are retrieved from the knowledge base.
6. **LLM Generation:** The retrieved context is passed to the local language model to generate an answer.
7. **Cache Storage:** Eligible responses are stored for potential reuse.
8. **Evaluation and Logging:** Requests, cache activity, latency, and quality measurements are recorded for analysis.

## Key Features

### 1. Semantic Caching

- Uses sentence embeddings to identify semantically similar queries.
- Uses cosine similarity for cache matching.
- Applies a configurable similarity threshold.
- Reuses eligible cached answers without another LLM generation call.

### 2. Cache Safety Mechanisms

Similarity alone is not sufficient to establish that two questions can safely share an answer.

The project incorporates additional checks:

- **Similarity threshold:** Rejects matches below the configured threshold.
- **Entity validation:** Checks recognized entities to reduce incorrect matches involving different planets, moons, and other listed celestial objects.
- **Comparison validation:** Handles supported comparison patterns to reduce incorrect reuse of answers involving different entities or relationships.
- **Corpus versioning:** Associates cache entries with a corpus version.
- **Time-to-live (TTL):** Prevents cached entries from remaining valid indefinitely.
- **Response eligibility checks:** Avoids caching selected refusals, empty responses, insufficient-context responses, and other ineligible answers.

These checks are designed to reduce false cache matches, not guarantee that every possible incorrect match will be detected.

### 3. Retrieval-Augmented Generation

- Uses a small Solar System text corpus.
- Splits documents into chunks using heuristic heading-based chunking.
- Retrieves relevant context for incoming questions.
- Generates responses using a locally running language model.

### 4. Evaluation and Comparison

The project evaluates a plain RAG baseline against a semantic-cache-enabled RAG pipeline.

The evaluation considers:

- Cache hit rate.
- Response quality.
- Estimated inference cost.
- Response latency.
- Incorrect cache matches in the tested question pairs.

### 5. Interactive Dashboard

The Streamlit interface provides a way to interact with the system and explore its evaluation results.

It includes question answering and comparison views for examining the behavior of the baseline and cached pipelines.

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| Local LLM runtime | Ollama |
| Language model | Llama 3.2 (3B) |
| Embedding model | all-MiniLM-L6-v2 |
| Embedding comparison | Cosine similarity |
| Numerical operations | NumPy |
| Database | SQLite |
| LLM integration | LiteLLM |
| Dashboard | Streamlit |
| Data analysis | Pandas |
| Configuration | python-dotenv |

## Evaluation

The system was evaluated using 60 requests:

- 30 original questions.
- 30 manually written rewordings of those questions.

The baseline and semantic-cache-enabled pipeline were evaluated using the same question set.

### Evaluation Results

| Metric | Plain RAG | Semantic Cache |
|---|---:|---:|
| Total requests | 60 | 60 |
| Cache hits | 0 | 19 |
| Cache hit rate | 0% | 31.67% |
| Average estimated cost/request | $0.0000524 | $0.0000359 |
| Average quality on first 30 original questions | 0.862 | 0.862 |

### Key Observations

- The semantic cache successfully reused answers for 19 of the 30 reworded questions.
- No cache hits occurred for the first-time original questions.
- The measured quality score for the first 30 original questions was the same in both runs.
- The estimated average cost per request was approximately 31.5% lower in the cache-enabled run.
- Cache hits were substantially faster than generating a new response through the local LLM.
- No incorrect cache matches were observed in the tested evaluation pairs at the selected threshold.

These results demonstrate the behavior of the system on a small, manually prepared evaluation dataset. They should not be interpreted as a guarantee of performance on larger or real-world workloads.

## Cache Threshold and Validation Experiments

The cache threshold was tested against manually prepared paraphrase and near-miss question pairs.

The selected threshold was 0.86.

At this threshold, the tested set of 27 paraphrase pairs and 26 near-miss pairs produced no false cache matches.

This experiment helped illustrate an important trade-off:

- A lower threshold can improve cache coverage but may increase incorrect matches.
- A higher threshold can reduce false matches but may reject valid paraphrases.

The threshold is therefore an experimental configuration rather than a universally optimal value.

## Model Routing Experiment

An additional experiment investigated whether routing simpler questions to a smaller language model and escalating more complex questions to a larger model could reduce inference cost.

The smaller model did not consistently maintain the required response quality in the tested evaluation.

The experiment demonstrated that reducing model size does not automatically result in a better cost-quality trade-off.

The routing approach was not retained as part of the final primary pipeline.

## Limitations

This project is an educational implementation and has several limitations:

- The evaluation dataset is small and manually prepared.
- The Solar System corpus is limited in size and scope.
- The quality evaluation method may not capture every aspect of answer correctness.
- The cache safety checks cover selected cases rather than all possible semantic ambiguities.
- The comparison validation supports specific patterns and should not be considered a general factual verification system.
- Cost figures are estimated using assumed token pricing and do not represent actual API expenditure.
- Performance measurements depend on the local hardware and model configuration.
- The current implementation is intended for local experimentation rather than concurrent production workloads.
- The corpus and evaluation results have not been independently validated as a general-purpose benchmark.

## Running the Project

### Prerequisites

- Python installed.
- Ollama installed and running.
- The required local language model downloaded.
- Git installed.

### Setup

Clone the repository:

```bash
git clone https://github.com/harinee-jayakumar/RAG2.0.git
cd RAG2.0
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Pull the language model:

```bash
ollama pull llama3.2:3b
```

Start the interactive application:

```bash
streamlit run dashboard/Ask.py
```

Refer to the source code and project configuration for additional evaluation and experimentation workflows.

## Disclaimer

This repository is an independently developed educational and learning project.

It was created to explore the concepts and practical implementation of semantic caching in Retrieval-Augmented Generation systems.

It is **not intended for production deployment**, and no guarantees are made regarding accuracy, reliability, security, performance, or suitability for any particular application.

The evaluation results are based on a limited, manually prepared dataset and local experimental conditions. They should not be treated as independently validated benchmarks or guarantees of real-world performance.

The generated answers may contain inaccuracies or incomplete information. The corpus is limited in scope and should not be treated as an authoritative scientific reference.

Users are responsible for reviewing the code, verifying information, and evaluating the system before adapting it for other purposes.

## Acknowledgements

This project was developed with AI assistance from Claude (Anthropic) during code development, corpus preparation, and test-question creation.

The system design decisions, implementation direction, experiment execution, testing, and review were guided by the project author.

The project also uses open-source libraries and models maintained by their respective contributors and communities. Their original licences and terms remain applicable.

## License

This project is licensed under the MIT License.

See the `LICENSE` file for details.

