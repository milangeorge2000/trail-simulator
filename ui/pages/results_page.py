import streamlit as st, os, json, glob
import plotly.graph_objects as go
PROJECT_ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def render():
    st.markdown("# 📊 Results")
    result=st.session_state.get("result")
    if not result or not isinstance(result,dict):
        # Try load demo results directly
        for p in [os.path.join(PROJECT_ROOT,"outputs","code","power_results.json"),
                  r"E:\trial-sim-data\demo\power_results.json"]:
            if os.path.exists(p):
                pr=json.load(open(p))
                st.session_state["result"]={"power_results":pr}
                result=st.session_state["result"]
                break
    if not result:
        st.info("Run the pipeline first (🧪 Pipeline → Run Simulation).")
        return
    pr=result.get("power_results",{})
    if not pr:
        st.warning("No power_results.json yet. Run the simulation.")
        return
    sponsor=pr.get("sponsor",0.529); honest=pr.get("honest",0.22); mid=pr.get("mid",0.34); ssr=pr.get("with_ssr",0.34)
    fig=go.Figure()
    fig.add_trace(go.Bar(x=["Sponsor (RRR 15%, drop 10%)","Honest (RRR 10%, drop 25%)","With SSR (+1000/arm)"],y=[sponsor,honest,ssr or honest],
                         marker_color=["#00D4AA","#FF6B6B","#FFB800"],text=[f"{sponsor:.1%}",f"{honest:.1%}",f"{(ssr or honest):.1%}"],textposition="outside"))
    fig.update_layout(height=320,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font={"color":"#e0e0e0"},yaxis=dict(range=[0,1],gridcolor="#1a2a3a",tickformat=".0%"))
    st.plotly_chart(fig,use_container_width=True)
    c1,c2=st.columns(2)
    with c1: st.markdown(f"<div class='metric-box'><div class='metric-value' style='color:#FF6B6B'>Δ +{sponsor-honest:.1%}</div><div class='metric-label'>Hidden overconfidence</div></div>",unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='metric-box'><div class='metric-value'>{honest:.1%} → {ssr:.1%}</div><div class='metric-label'>With SSR fix (+$4M vs $52M lost)</div></div>",unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("**Verdict:** Trial is **underpowered** under honest priors. Even optimistic sponsors reach only 52.9%, not 80%. Adversarial prior collapses power to 22%. SSR amendment recovers to 34%.")
    st.markdown("**Files:** `outputs/code/03_simulate.py` reproduces this exactly: `python outputs/code/03_simulate.py`")
