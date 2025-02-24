import streamlit as st, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
st.set_page_config(page_title="Trail Simulator", page_icon="🧪", layout="wide", initial_sidebar_state="expanded")
st.markdown("""
<style>
.stApp{background:linear-gradient(135deg,#080a12 0%,#0f1a2a 50%,#0a2a1a 100%);color:#e0e0e0}
h1,h2,h3{color:#00D4AA !important}
.stButton>button{background:linear-gradient(135deg,#00D4AA 0%,#0099CC 100%)!important;color:#000!important;border:none!important;border-radius:8px!important;font-weight:600!important}
.code-card{background:rgba(15,25,35,0.95);border:1px solid rgba(0,212,170,0.2);border-radius:10px;padding:12px;margin:6px 0;font-family:monospace;font-size:11px;color:#00D4AA}
.step-indicator{display:inline-block;background:linear-gradient(135deg,#00D4AA,#0099CC);color:#000;padding:2px 8px;border-radius:20px;font-size:10px;font-weight:700}
.metric-box{background:rgba(15,25,35,0.9);border:1px solid rgba(0,212,170,0.3);border-radius:10px;padding:16px;text-align:center}
.metric-value{font-size:22px;font-weight:700;color:#00D4AA;font-family:monospace}
.metric-label{font-size:9px;color:#888;text-transform:uppercase;letter-spacing:1px}
div[data-testid="stExpander"]{background:rgba(15,25,35,0.7)!important;border:1px solid rgba(0,212,170,0.15)!important;border-radius:10px!important}
</style>
""", unsafe_allow_html=True)
st.sidebar.markdown("""
<div style='text-align:center;padding:8px 0'>
<span style='font-size:26px'>🧪</span><br>
<span style='font-size:16px;font-weight:700;color:#00D4AA'>Trail Simulator</span><br>
<span style='font-size:10px;color:#888'>Protocol → Simulation → Amendment</span><br>
<span style='font-size:9px;color:#666'>DeepAgents + CodeAct</span>
</div><hr style='border-color:#1a2a3a'>
""", unsafe_allow_html=True)
if "result" not in st.session_state: st.session_state.result=None
page=st.sidebar.radio("Navigate",["🧪 Pipeline","📊 Results","💻 Generated Code","📝 Reasoning","📥 Export"])
from ui.pages import pipeline_page, results_page, code_page, reasoning_page, export_page
if page=="🧪 Pipeline": pipeline_page.render()
elif page=="📊 Results": results_page.render()
elif page=="💻 Generated Code": code_page.render()
elif page=="📝 Reasoning": reasoning_page.render()
elif page=="📥 Export": export_page.render()
st.sidebar.markdown("---")
st.sidebar.markdown("""
<div style='padding:8px;background:rgba(0,212,170,0.06);border-radius:8px;border:1px solid rgba(0,212,170,0.2)'>
<span style='font-size:9px;color:#00D4AA'><b>CodeAct</b> — every step writes a <code>.py</code> to <code>outputs/code/</code> and executes it.<br>
Data: <code>data/clinicaltrials_gov/</code> + <code>data/biolincc/ACCORD_Protocol.pdf</code></span>
</div>
""", unsafe_allow_html=True)
