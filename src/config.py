MODEL = "ollama/llama3.2:3b"

# Assumed prices in dollars per token. Ollama is free, so these exist
# only to make cost comparisons meaningful.
PRICES = {
    "ollama/llama3.2:3b": {"input": 0.10 / 1_000_000, "output": 0.40 / 1_000_000},
}
