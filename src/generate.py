import time
from dotenv import load_dotenv
from litellm import completion
from retrieve import build_index, retrieve
from config import MODEL, PRICES
from comparison import check_comparison

load_dotenv()
chunks, vectors = build_index()

SYSTEM = (
    "You answer questions using ONLY the context provided. "
    "If the context does not contain the answer, say \"I don't know.\" "
    "Keep answers short and factual."
)

def rag_pipeline(query, model=MODEL, k=3):
    start = time.time()
    hits = retrieve(query, chunks, vectors, k)
    retrieval_latency = time.time() - start
    context = "\n\n---\n\n".join(chunk for _, chunk in hits)

    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {query}"},
    ]
    resp = completion(model=model, messages=messages, num_retries=3, temperature=0, api_base="http://localhost:11434")
    latency = time.time() - start

    answer_text, verification = check_comparison(query, resp.choices[0].message.content)
    in_tok = resp.usage.prompt_tokens
    out_tok = resp.usage.completion_tokens
    price = PRICES[model]
    cost = in_tok * price["input"] + out_tok * price["output"]

    return {
        "query": query,
        "answer": answer_text,
        "verification": verification,
        "model": model,
        "input_tokens": in_tok,
        "output_tokens": out_tok,
        "cost": cost,
        "retrieval_latency": retrieval_latency,
        "latency": latency,
        "top_score": hits[0][0],
        "sources": [chunk[:40] for _, chunk in hits],
    }

if __name__ == "__main__":
    for q in [
        "How many moons does Saturn have?",
        "Why is Venus hotter than Mercury?",
        "Who won the 2022 football world cup?",
    ]:
        r = rag_pipeline(q)
        print(f"\nQ: {q}")
        print(f"A: {r['answer']}")
        print(f"   tokens in/out: {r['input_tokens']}/{r['output_tokens']} | "
              f"retrieval: {r['retrieval_latency']:.3f}s | total: {r['latency']:.1f}s | "
              f"cost: ${r['cost']:.6f} | top score: {r['top_score']:.2f}")






