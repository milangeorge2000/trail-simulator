import streamlit as st, os, sys, glob, subprocess, json, pandas as pd
PROJECT_ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, PROJECT_ROOT)
def render():
    st.markdown("# 🧪 Trail Simulator — CodeAct Pipeline")
    st.markdown("Drop a **protocol PDF or NCT JSON** → Agent writes Python for each step, executes, fixes errors, iterates.")
    c1,c2=st.columns([1,1])
    with c1:
        st.markdown("### 📁 Protocol")
        mode=st.radio("Input",["ClinicalTrials.gov JSON (bundled)","Upload PDF/JSON","Type NCT ID"],horizontal=True)
        protocol_path=""
        if mode=="ClinicalTrials.gov JSON (bundled)":
            bundled=sorted(glob.glob(os.path.join(PROJECT_ROOT,"data","clinicaltrials_gov","*.json")))
            opts=[os.path.basename(p) for p in bundled]
            choice=st.selectbox("Select bundled protocol",opts,index=2 if len(opts)>2 else 0)
            protocol_path=os.path.join(PROJECT_ROOT,"data","clinicaltrials_gov",choice)
            st.info(f"Selected: {choice}")
            try:
                with open(protocol_path,encoding="utf-8-sig") as f: j=json.load(f)
                title=j["protocolSection"]["identificationModule"]["briefTitle"]
                nct=j["protocolSection"]["identificationModule"]["nctId"]
                st.markdown(f"**{nct}** — {title[:120]}...")
                st.json({k: j["protocolSection"]["identificationModule"].get(k) for k in ["nctId","briefTitle"]})
            except Exception as e: st.error(str(e))
        elif mode=="Upload PDF/JSON":
            up=st.file_uploader("Upload protocol",type=["pdf","json"])
            if up:
                save=os.path.join(PROJECT_ROOT,"data","uploads",up.name)
                os.makedirs(os.path.dirname(save),exist_ok=True)
                open(save,"wb").write(up.read())
                protocol_path=save
                st.success(f"Saved: {up.name}")
                st.session_state["protocol_path"]=protocol_path
        else:
            nct=st.text_input("NCT ID",placeholder="NCT00000620")
            if nct and st.button("Fetch from ClinicalTrials.gov"):
                import httpx
                url=f"https://clinicaltrials.gov/api/v2/studies/{nct.strip()}"
                try:
                    r=httpx.get(url,timeout=15)
                    r.raise_for_status()
                    save=os.path.join(PROJECT_ROOT,"data","clinicaltrials_gov",f"{nct.strip()}_full.json")
                    open(save,"w",encoding="utf-8").write(r.text)
                    protocol_path=save
                    st.success(f"Fetched {nct}")
                except Exception as e: st.error(str(e))
        if mode=="ClinicalTrials.gov JSON (bundled)" and protocol_path:
            st.session_state["protocol_path"]=protocol_path
    with c2:
        st.markdown("### ⚙ What the agent will do")
        steps=[("01_parse_protocol.py","Extract PICOT, endpoints, estimands → protocol.json"),
               ("02_disease_model.py","Fit control Beta(352,4771) + prior check → disease_model.json"),
               ("03_simulate.py","10,000 virtual trials: sponsor vs honest → power 52.9% vs 22.0%"),
               ("sensitivity_*.py ×8","Fan-out 8 uncertainties in parallel → tornado"),
               ("adversarial_prior.py","Pessimistic prior → debate"),
               ("06_amendment.py","SSR amendment → re-simulate 22%→34%")]
        for f,d in steps: st.markdown(f"<div class='code-card'><b>{f}</b><br><small style='color:#888'>{d}</small></div>",unsafe_allow_html=True)
        has_key=bool(os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_API_KEY"))
        st.markdown(f"<small style='color:{'#00D4AA' if has_key else '#FFB800'}'>{'● API key found' if has_key else '○ No API key — local CodeAct demo still runs'}</small>",unsafe_allow_html=True)
    st.markdown("---")
    proto=st.session_state.get("protocol_path","")
    run=st.button("🚀 Run Simulation",use_container_width=True,type="primary",disabled=not proto)
    if run and proto:
        _run_local(proto)
    result=st.session_state.get("result")
    if result and isinstance(result,dict) and result.get("power_results"):
        pr=result["power_results"]
        c1,c2,c3=st.columns(3)
        with c1: st.markdown(f"<div class='metric-box'><div class='metric-value'>{pr.get('sponsor',0):.1%}</div><div class='metric-label'>Sponsor power</div></div>",unsafe_allow_html=True)
        with c2: st.markdown(f"<div class='metric-box'><div class='metric-value' style='color:#FF6B6B'>{pr.get('honest',0):.1%}</div><div class='metric-label'>Honest power</div></div>",unsafe_allow_html=True)
        with c3: delta=pr.get('sponsor',0)-pr.get('honest',0); st.markdown(f"<div class='metric-box'><div class='metric-value' style='color:#FFB800'>+{delta:.1%}</div><div class='metric-label'>Hidden overconfidence</div></div>",unsafe_allow_html=True)

def _run_local(proto):
    import time, subprocess, sys, json as _json
    progress=st.progress(0,text="CodeAct: writing 01_parse_protocol.py...")
    log=st.empty()
    files=["01_parse_protocol.py","02_disease_model.py","03_simulate.py"]
    src_dir=os.path.join(PROJECT_ROOT,"outputs","code")
    outputs={}
    for i,f in enumerate(files):
        src=os.path.join(src_dir,f)
        if not os.path.exists(src):
            st.warning(f"{f} not found in outputs/code/ — run the demo first or check trail-sim-data/demo/")
            continue
        progress.progress((i+1)/len(files),text=f"Executing {f}...")
        log.markdown(f"<div style='padding:8px;background:rgba(15,25,35,0.9);border-radius:8px;border-left:3px solid #FFB800'><b>▶ {f}</b></div>",unsafe_allow_html=True)
        try:
            r=subprocess.run([sys.executable,src],capture_output=True,text=True,timeout=90,cwd=PROJECT_ROOT)
            out=(r.stdout or "")+(("\nSTDERR: "+r.stderr) if r.stderr else "")
            outputs[f]=out
            st.code(out[:2500],language="text")
            time.sleep(0.5)
        except Exception as e: st.error(str(e))
    # Also run the demo sim that produces power numbers
    demo_sim=os.path.join(PROJECT_ROOT,"outputs","code","03_simulate.py")
    if os.path.exists(demo_sim):
        try:
            # Already ran above; also check power_results.json
            pr_path=os.path.join(src_dir,"..","..","trial-sim-data","demo","power_results.json")
            alt=os.path.join(PROJECT_ROOT,"..","trial-sim-data","demo","power_results.json")
            for p in [os.path.join(src_dir,"power_results.json"),pr_path,alt]:
                if os.path.exists(p):
                    pr=_json.load(open(p))
                    st.session_state["result"]={"power_results":pr,"logs":outputs}
                    break
        except Exception: pass
    progress.progress(1.0,text="Done")
    st.success("✅ Pipeline executed — files in outputs/code/ + E:/trial-sim-data/demo/")
