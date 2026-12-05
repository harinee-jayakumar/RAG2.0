import os
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Compare runs", layout="wide")
st.title("Baseline vs semantic cache")
st.caption("Model: llama3.2:3b via Ollama. Costs use assumed prices because Ollama is free, "
           "so compare runs, not dollar amounts.")

path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.csv")
df = pd.read_csv(path)
runs = list(dict.fromkeys(df["run_id"]))
default = [r for r in ("baseline-4", "cache-3") if r in runs]
picked = st.sidebar.multiselect("Runs to compare", runs, default=default)
if not picked:
    st.info("Pick at least one run in the sidebar.")
    st.stop()

def summarize(d):
    return pd.Series({
        "requests": len(d),
        "hit_rate": d["cache_hit"].mean(),
        "avg_cost": d["cost"].mean(),
        "p50_latency_s": d["latency"].quantile(0.5),
        "p95_latency_s": d["latency"].quantile(0.95),
        "avg_quality": d["quality"].mean(),
    })

summary = df[df["run_id"].isin(picked)].groupby("run_id").apply(summarize).reindex(picked)
st.subheader("Run summary")
st.caption("Latency caution: in baseline-4 vs cache-3 the same model calls were also faster in the second run (about 10 s against 6.5 s), so the p50 and p95 gains come from the machine, not the cache. Rely on cost and hit rate, and on hits taking about 0.03 s.")
st.dataframe(summary.style.format({
    "requests": "{:.0f}", "hit_rate": "{:.1%}", "avg_cost": "${:.7f}",
    "p50_latency_s": "{:.1f}", "p95_latency_s": "{:.1f}", "avg_quality": "{:.3f}"}),
    use_container_width=True)

if len(picked) >= 2:
    a, b = summary.iloc[0], summary.iloc[1]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Hit rate", f"{b['hit_rate']:.1%}")
    c2.metric("Cost per request", f"${b['avg_cost']:.7f}",
              f"{100 * (b['avg_cost'] / a['avg_cost'] - 1):.1f}% vs {picked[0]}", delta_color="inverse")
    c3.metric("p50 latency", f"{b['p50_latency_s']:.1f} s",
              f"{100 * (b['p50_latency_s'] / a['p50_latency_s'] - 1):.1f}%", delta_color="inverse")
    c4.metric("Quality", f"{b['avg_quality']:.3f}", f"{b['avg_quality'] - a['avg_quality']:+.3f}")

left, right = st.columns(2)
left.subheader("Average cost per request")
left.bar_chart(summary["avg_cost"])
right.subheader("Latency (p50 and p95, seconds)")
right.bar_chart(summary[["p50_latency_s", "p95_latency_s"]])

st.subheader("Latency per request")
run = st.selectbox("Run", picked, index=len(picked) - 1)
d = df[df["run_id"] == run].reset_index(drop=True)
st.bar_chart(pd.DataFrame({
    "cache hit": d["latency"].where(d["cache_hit"] == 1, 0),
    "model call": d["latency"].where(d["cache_hit"] == 0, 0)}))

st.subheader("Requests in this run")
d["result"] = d["cache_hit"].map({1: "HIT", 0: "MISS"})
st.dataframe(d[["result", "query", "latency", "cost", "quality"]], use_container_width=True)

st.subheader("Routing (tested and rejected)")
st.write("A small model (llama3.2:1b) scored 0.67 on simple and 0.42 on complex questions, versus "
         "1.00 and 0.87 for llama3.2:3b. Estimated small-first routing with escalation lowered "
         "quality from 0.95 to 0.86 and raised latency from 17.5 s to 22.7 s, so only the cache was kept.")

st.caption("Limitations: 30 requests per run, repeat traffic simulated with hand-written rewordings, "
           "so the hit rate is not a real-user figure. p95 is not improved, because the slowest "
           "requests are all model calls.")

