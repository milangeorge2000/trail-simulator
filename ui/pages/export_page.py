import streamlit as st, os, glob, json
PROJECT_ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def render():
    st.markdown("# 📥 Export")
    c1,c2,c3=st.columns(3)
    with c1:
        st.markdown("### 📊 Power Results")
        for p in [os.path.join(PROJECT_ROOT,"outputs","code","power_results.json"), r"E:\trial-sim-data\demo\power_results.json"]:
            if os.path.exists(p):
                st.download_button("Download power_results.json", open(p,"rb").read(), "power_results.json","application/json",use_container_width=True)
                st.json(json.load(open(p)))
                break
        else: st.info("Run simulation first.")
    with c2:
        st.markdown("### 💻 Code Bundle")
        files=glob.glob(os.path.join(PROJECT_ROOT,"outputs","code","*.py"))
        if files: st.markdown("\n".join([f"- `{os.path.basename(f)}`" for f in files]))
        else: st.info("No code yet.")
    with c3:
        st.markdown("### 📄 Protocol")
        proto=r"E:\trial-sim-data\01_protocols\clinicaltrials_gov\NCT00000620_full.json"
        if os.path.exists(proto): st.download_button("Download NCT00000620.json", open(proto,"rb").read(),"NCT00000620.json","application/json",use_container_width=True)
        pdf=r"E:\trail-simulator\data\biolincc\ACCORD_Protocol.pdf"
        if os.path.exists(pdf): st.download_button("Download ACCORD_Protocol.pdf", open(pdf,"rb").read(),"ACCORD_Protocol.pdf","application/pdf",use_container_width=True)
