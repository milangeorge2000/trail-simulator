"""Live CodeAct — no LLM key. Tests write->execute->observe on real NCT JSON."""
import os, json

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def test_codeact_writes_and_executes():
    from agent.tools.codeact import write_and_execute_python
    code = """
import json
path = r"E:\\trail-simulator\\data\\clinicaltrials_gov\\NCT00000620_full.json"
with open(path, encoding="utf-8-sig") as f:
    data = json.load(f)
title = data["protocolSection"]["identificationModule"]["briefTitle"]
assert "ACCORD" in title, title
print(f"Title: {title[:80]}")
print("OK")
"""
    out = write_and_execute_python.invoke({"code": code, "filename": "test_live_codeact_hello.py", "description": "Live CodeAct hello"})
    assert "SUCCEEDED" in out, out
    assert "ACCORD" in out, out
    assert os.path.exists(os.path.join(PROJECT_ROOT, "outputs", "code", "test_live_codeact_hello.py"))

def test_codeact_fixes_on_error():
    from agent.tools.codeact import write_and_execute_python
    bad = """
import json
with open(r"E:\\trail-simulator\\data\\clinicaltrials_gov\\NCT00000620_full.json", encoding="utf-8") as f:
    data = json.load(f)
print("should fail")
"""
    out1 = write_and_execute_python.invoke({"code": bad, "filename": "test_live_codeact_bom.py", "description": "bad BOM"})
    assert "FAILED" in out1, "Expected BOM failure"
    assert "BOM" in out1 or "utf-8-sig" in out1 or "JSONDecodeError" in out1
    fixed = bad.replace('encoding="utf-8"', 'encoding="utf-8-sig"')
    out2 = write_and_execute_python.invoke({"code": fixed, "filename": "test_live_codeact_bom.py", "description": "fixed BOM"})
    assert "SUCCEEDED" in out2, out2

def test_protocol_parse_produces_json():
    from agent.tools.codeact import write_and_execute_python
    code = open(os.path.join(PROJECT_ROOT, "outputs", "code", "01_profile.py"), encoding="utf-8").read()
    out = write_and_execute_python.invoke({"code": code, "filename": "test_live_01_profile.py", "description": "protocol parse"})
    assert "SUCCEEDED" in out, out
    assert "ACCORD" in out
    # 01_profile.py writes to E:\trial-sim-data\demo\protocol.json (demo corpus path)
    found = None
    for p in [os.path.join(PROJECT_ROOT, "outputs", "code", "protocol.json"), r"E:\trial-sim-data\demo\protocol.json"]:
        if os.path.exists(p):
            found = p
            break
    assert found, "protocol.json not found in outputs/code/ or demo/"
    proto = json.load(open(found, encoding="utf-8"))
    assert proto["n"] == 10251 or "10251" in str(proto)
