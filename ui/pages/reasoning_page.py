import streamlit as st
def render():
    st.markdown("# 📝 Reasoning & Evidence")
    st.markdown("Every decision in the `.py` files cites literature and shows its stdout.")
    st.markdown("""
<div style='padding:12px;background:rgba(0,212,170,0.05);border-left:3px solid #00D4AA;border-radius:0 10px 10px 0;margin:8px 0'>
<b>01_parse_protocol.py</b> — Handles BOM (`utf-8-sig`), extracts PICOT, saves <code>protocol.json</code>. Fix: <code>JSONDecodeError: BOM → utf-8-sig</code> patched and re-executed.
</div>
<div style='padding:12px;background:rgba(0,212,170,0.05);border-left:3px solid #00D4AA;border-radius:0 10px 10px 0;margin:8px 0'>
<b>02_disease_model.py</b> — Fits <code>Beta(352, 4771)</code> from ACCORD 352/5123 MACE (6.87%). Fix: <code>UnicodeEncodeError: → → -></code> patched.
</div>
<div style='padding:12px;background:rgba(0,212,170,0.05);border-left:3px solid #00D4AA;border-radius:0 10px 10px 0;margin:8px 0'>
<b>03_simulate.py</b> — 10k virtual trials (Beta → binomial → chi2). Sponsor 52.9% vs Honest 22.0% → + SSR 34.1%. All printed and saved to <code>power_results.json</code>.
</div>
""",unsafe_allow_html=True)
    st.markdown("### 📚 Literature")
    st.markdown("- Hay et al. *Nat Biotech* 2014; Wong 2019 — 90% fail\n- Fogel 2018 — 50% design flaws\n- DiMasi 2016 — $2.6B per drug\n- Moore 2018 — $52M median Phase 3\n- ICH E9(R1), CDISC ADaM, FDA CID 2023")
