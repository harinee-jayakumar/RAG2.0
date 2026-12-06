import os, sys
import pandas as pd
import streamlit as st

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, "src"))

BASE_LATENCY = 10.1      # average model-call latency in baseline-4
BASE_COST = 0.0000524    # average model-call cost in baseline-4
LIMIT = 10

st.set_page_config(page_title="Semantic cache demo", layout="wide")
st.title("Semantic cache for a RAG system")
st.caption("Ask about the Solar System. A reworded repeat of an earlier question is answered from the "
           "cache instead of calling the model. Model: llama3.2:3b via Ollama on a laptop. "
           "Costs use assumed prices because Ollama is free.")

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
               "model and Ollama, which only run on the local machine. See the Compare page.")
    st.stop()
cache, cached_answer, log_request = loaded

if "history" not in st.session_state:
    st.session_state.history = []

def set_q(text):
    st.session_state.q = text

with st.sidebar:
    st.write(f"Entries in cache: {len(cache.entries)}")
    if not os.environ.get("DEMO_MODE") and st.button("Clear cache"):
        cache.vectors, cache.entries = [], []
        cache._save()
        st.rerun()
    st.markdown("**Try this sequence**")
    st.markdown("1. First question: a MISS, the model answers\n"
                "2. Reworded version: a HIT, no model call\n"
                "3. Same wording but a different planet or spacecraft: a MISS, with its own answer")

st.markdown("**Examples**")
cols = st.columns(5)
examples = [
    ("Saturn: original", "How many moons does Saturn have?"),
    ("Saturn: reworded", "What is the number of moons Saturn has?"),
    ("Jupiter: near-miss", "How many moons does Jupiter have?"),
    ("Voyager 1", "When did Voyager 1 enter interstellar space?"),
    ("Voyager 2: near-miss", "When did Voyager 2 enter interstellar space?"),
]
for col, (label, text) in zip(cols, examples):
    col.button(label, on_click=set_q, args=(text,), use_container_width=True)

query = st.text_input("Ask a question about the Solar System", key="q")
used = len(st.session_state.history)
if used >= LIMIT:
    st.warning(f"Demo limit reached: {LIMIT} questions per visit.")

if st.button("Ask", type="primary") and query.strip() and used < LIMIT:
    with st.spinner("Working (a model call can take 10 to 30 seconds)..."):
        try:
            r = cached_answer(query.strip(), cache)
        except Exception as e:
            st.error(f"The model call failed ({type(e).__name__}). Is Ollama running?")
            st.stop()
    log_request(r, run_id="live")
    hit = bool(r.get("cache_hit"))
    st.session_state.history.append({
        "question": query.strip(), "result": "HIT" if hit else "MISS",
        "latency_s": r["latency"], "cost": r["cost"], "answer": r["answer"]})

    if hit:
        st.success("HIT: answered from the cache, no model call.")
    else:
        st.warning("MISS: no similar question was cached, so the model answered.")
    st.subheader("Answer")
    st.write(r["answer"])
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Result", "HIT" if hit else "MISS")
    c2.metric("Latency", f"{r['latency']:.2f} s")
    c3.metric("Cost", f"${r['cost']:.7f}")
    c4.metric("Tokens in / out", f"{r['input_tokens']} / {r['output_tokens']}")
    if hit:
        st.info(f"Similarity to the saved question: {r.get('cache_score', 0):.3f} (threshold 0.86). "
                f"A typical model call takes about {BASE_LATENCY:.0f} s and costs about "
                f"${BASE_COST:.6f}, so this hit saved roughly {BASE_LATENCY - r['latency']:.0f} s "
                f"and the full model cost.")
    if r.get("sources"):
        with st.expander("Retrieved chunks"):
            for s in r["sources"]:
                st.write(s)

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
