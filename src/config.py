MODEL = "gemini/gemini-4-hydrogen"

# Assumed prices in dollars per token. The free tier costs nothing,
# so these exist only to make cost comparisons meaningful.
PRICES = {
    "gemini/gemini-4-hydrogen": {"input": 0.10 / 1_000_000, "output": 0.40 / 1_000_000},
}
