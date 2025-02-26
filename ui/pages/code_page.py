import streamlit as st, os, glob
PROJECT_ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def render():
    st.markdown("# 💻 Generated Code")
    st.markdown("Every step **wrote a `.py` to `outputs/code/` and executed it** — CodeAct, not static functions.")
    code_dir=os.path.join(PROJECT_ROOT,"outputs","code")
    if not os.path.exists(code_dir):
        st.info("No code yet. Run the pipeline.")
        return
    files=sorted(glob.glob(os.path.join(code_dir,"*.py")))
    if not files:
        st.info("No Python files in outputs/code/.")
        return
    st.markdown(f"**{len(files)} files** in `outputs/code/`:")
    for f in files: st.markdown(f"- `{os.path.basename(f)}` ({os.path.getsize(f)} bytes)")
    st.markdown("---")
    choice=st.selectbox("View file",[os.path.basename(f) for f in files])
    content=open(os.path.join(code_dir,choice),encoding="utf-8").read()
    st.code(content,language="python")
