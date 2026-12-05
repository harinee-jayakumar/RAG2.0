import os, sys
import pandas as pd
import streamlit as st

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, "src"))

st.set_page_config(page_title="Ask the RAG", layout="wide")
st.title("Ask the Solar System RAG")
st.caption("Model: llama3.2:3b via Ollama (runs locally). Cost uses assumed prices, because Ollama is free.")

@st.cache_resource
def load():
    try:
        from cache import SemanticCache, cached_answer
        from logging_db import log_request
        return SemanticCache("cache_store.json"), cached_answer, log_request
    except Exception:
        return None

loaded = load()
if loaded is None:
    st.warning("The live pipeline isn't available in this environment. It needs the embedding "
               "model and Ollama, which only run on the local machine. The Compare page "
               "(sidebar) shows the measured results.")
    st.stop()
cache, cached_answer, log_request = loaded

if "history" not in st.session_state:
    st.session_state.history = []

with st.sidebar:
    st.write(f"Entries in cache: {len(cache.entries)}")
    if st.button("Clear cache"):
        cache.vectors, cache.entries = [], []
        cache._save()
        st.rerun()

query = st.text_input("Ask a question about the Solar System")
if len(st.session_state.history) >= 10:
    st.warning("Demo limit reached: 10 questions per visit.")
if st.button("Ask") and query.strip() and len(st.session_state.history) < 10:
    with st.spinner("Thinking (a model call can take 10 to 30 seconds)..."):
        try:
            r = cached_answer(query.strip(), cache)
        except Exception as e:
            st.error(f"The model call failed ({type(e).__name__}). Is Ollama running?")
            st.stop()
    log_request(r, run_id="live")
    hit = bool(r.get("cache_hit"))
    st.session_state.history.append({
        "question": query.strip(), "result": "HIT" if hit else "MISS",
        "latency_s": r["latency"], "cost": r["cost"],
        "in_tokens": r["input_tokens"], "out_tokens": r["output_tokens"],
        "answer": r["answer"]})

    st.subheader("Answer")
    st.write(r["answer"])
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Result", "HIT (from cache)" if hit else "MISS (model call)")
    c2.metric("Latency", f"{r['latency']:.2f} s")
    c3.metric("Cost", f"${r['cost']:.7f}")
    c4.metric("Tokens in / out", f"{r['input_tokens']} / {r['output_tokens']}")
    if hit and "cache_score" in r:
        st.caption(f"Similarity to the saved question: {r['cache_score']:.3f} (threshold 0.86)")
    if r.get("sources"):
        with st.expander("Retrieved chunks"):
            for s in r["sources"]:
                st.text(s)

h = pd.DataFrame(st.session_state.history)
if not h.empty:
    st.divider()
    st.subheader("This session")
    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Questions", len(h))
    s2.metric("Hit rate", f"{(h['result'] == 'HIT').mean():.0%}")
    s3.metric("Total cost", f"${h['cost'].sum():.6f}")
    s4.metric("Avg latency", f"{h['latency_s'].mean():.1f} s")
    st.bar_chart(pd.DataFrame({
        "cache hit": h["latency_s"].where(h["result"] == "HIT", 0),
        "model call": h["latency_s"].where(h["result"] == "MISS", 0)}))
    st.dataframe(h[["result", "question", "latency_s", "cost", "answer"]],
                 use_container_width=True)


