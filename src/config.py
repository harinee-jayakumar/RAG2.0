MODEL = "ollama/llama3.2:3b"          # baseline model, used for every run so far
SMALL_MODEL = "ollama/llama3.2:1b"    # used by the router for simple questions
LARGE_MODEL = MODEL

# Assumed prices in dollars per token. Ollama is free, so these exist
# only to make cost comparisons meaningful.
PRICES = {
    "ollama/llama3.2:3b": {"input": 0.10 / 1_000_000, "output": 0.40 / 1_000_000},
    "ollama/llama3.2:1b": {"input": 0.05 / 1_000_000, "output": 0.15 / 1_000_000},
    "ollama/llama3.1:8b": {"input": 0.50 / 1_000_000, "output": 1.50 / 1_000_000},
}
