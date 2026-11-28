from generate import rag_pipeline
from logging_db import log_request

r = rag_pipeline("How many moons does Saturn have?")
log_request(r)
print(r["answer"], "| retrieval:", round(r["retrieval_latency"], 3), "s | total:", round(r["latency"], 2), "s")
