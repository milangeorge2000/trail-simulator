"""Live simulation — executes 03_simulate.py via CodeAct (no LLM, real 10k trials)."""
import os, json
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def test_simulation_produces_power():
    from agent.tools.codeact import write_and_execute_python
    code = open(os.path.join(PROJECT_ROOT, "outputs", "code", "02_disease_model.py"), encoding="utf-8").read()
    out2 = write_and_execute_python.invoke({"code": code, "filename": "test_live_02_disease.py", "description": "disease model"})
    assert "SUCCEEDED" in out2, out2
    code3 = open(os.path.join(PROJECT_ROOT, "outputs", "code", "03_simulate.py"), encoding="utf-8").read()
    out3 = write_and_execute_python.invoke({"code": code3, "filename": "test_live_03_simulate.py", "description": "10k sim"})
    assert "SUCCEEDED" in out3, out3
    assert "power" in out3.lower(), out3
    for p in [os.path.join(PROJECT_ROOT, "outputs", "code", "power_results.json"), r"E:\trial-sim-data\demo\power_results.json"]:
        if os.path.exists(p):
            pr = json.load(open(p, encoding="utf-8"))
            assert "sponsor" in pr and "honest" in pr
            assert 0.15 < pr["sponsor"] < 0.65, pr["sponsor"]
            assert 0.10 < pr["honest"] < 0.45, pr["honest"]
            assert pr["sponsor"] > pr["honest"]
            break
    else:
        assert False, "power_results.json not found"
