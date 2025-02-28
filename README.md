# Trail Simulator — Clinical Protocol → Simulation → Amendment

**DeepAgents + CodeAct** — the agent **writes Python files to `outputs/code/` and executes them**, reading stdout/stderr, fixing errors, and iterating. No static `simulate()` function.

> Drop `ACCORD_Protocol.pdf` → get `power 52.9% → 22.0% + SSR 34.1% + amendment.pdf` — before burning $52M.

---

## 1. CodeAct in 30 seconds

```python
from agent.tools.codeact import write_and_execute_python

out = write_and_execute_python(
    code="""
import json
with open("data/clinicaltrials_gov/NCT00000620_full.json", encoding="utf-8-sig") as f:
    print(json.load(f)["protocolSection"]["identificationModule"]["briefTitle"])
""",
    filename="01_profile.py",
)
# out = "Exit 0\nTitle: ACCORD...\nSUCCEEDED"  — agent reads this to decide next step
# If "FAILED", agent patches the file and re-calls the tool (write → execute → observe → fix)
```

Every `outputs/code/*.py` is standalone: `python outputs/code/03_simulate.py` reproduces the 10k trials.

Full deep dive: [`docs/CODEACT.md`](docs/CODEACT.md) (why CodeAct vs JSON tools, harness, live trace, where it executes).

---

## 2. Quickstart

```bash
pip install -r requirements.txt
# For live LLM + Tavily (optional):
cp .env.example .env  # fill OPENAI_API_KEY, TAVILY_API_KEY
```

**Without API key (local CodeAct demo — still writes & executes code):**

```bash
streamlit run app.py
# → Pipeline → select bundled NCT00000620 → Run Simulation
# Watch outputs/code/01_profile.py → 02_disease_model.py → 03_simulate.py appear and execute
```

**With API key (full DeepAgent):**

```bash
streamlit run app.py
# → Pipeline → choose "CodeAct via DeepAgent" → Run
# Main agent delegates to subagents (reader, modeler, simulator, adversary), each CodeAct-ing
```

Or headless:

```bash
python -c "from agent.deep_agent import run_trial_sim; print(run_trial_sim('data/clinicaltrials_gov/NCT00000620_full.json'))"
```

---

## 3. What executes and where

| Step | File the agent writes | Where it executes | Reads | Writes |
|---|---|---|---|---|
| 1 | `01_parse_protocol.py` | `subprocess.run([python, file], cwd=PROJECT_ROOT)` local (prod: Daytona/Modal) | `data/clinicaltrials_gov/*.json` or `data/biolincc/ACCORD_Protocol.pdf` | `outputs/code/protocol.json` |
| 2 | `02_disease_model.py` | same | `protocol.json` + BioLINCC or `search_literature` | `disease_model.json` |
| 3 | `03_simulate.py` | same (~90s) | `disease_model.json` | `power_results.json` |
| 4 | `sensitivity_*.py` ×8 | parallel `Promise.all` via subagents | `disease_model.json` | `tornado.png` |
| 5 | `adversarial_prior.py` | same | `disease_model.json` | `adversarial.json` |
| 6 | `06_amendment.py` | same | all above | `outputs/reports/` + `power_curve.png` |

All under `outputs/code/` — the DeepAgents StateBackend filesystem (shared memory for subagents).

---

## 4. Live testing (real APIs, not mocks)

```bash
# Needs OPENAI_API_KEY + TAVILY_API_KEY for full suite; without keys, Lite tests still run
python -m pytest tests/test_live_*.py -v -s

# No keys → CodeAct + simulation still pass:
#   test_live_codeact.py         — write→execute→fix loop on real NCT JSON
#   test_live_simulation.py      — 10k trial sim via CodeAct, asserts 0.2 < honest < sponsor
# With keys:
#   test_live_literature.py      — Tavily search for ACCORD MACE rate
#   test_live_deep_agent.py      — gpt-4o writes a file and executes it (~$0.35)
```

Details, cost, and CI: [`docs/LIVE_TESTING.md`](docs/LIVE_TESTING.md).

---

## 5. Project layout

```
trail-simulator/
├── agent/
│   ├── deep_agent.py              # create_deep_agent(tools, subagents)
│   ├── tools/codeact.py           # write_and_execute_python (subprocess)
│   ├── tools/web_search.py        # search_literature (Tavily)
│   └── skills/trial-sim/SKILL.md  # 6-step workflow
├── data/
│   ├── clinicaltrials_gov/*.json  # 8 NCT protocols (ACCORD + GLP-1)
│   └── biolincc/ACCORD_*.pdf      # 200-page protocol + data dictionary
├── outputs/code/                  # every .py the agent wrote (audit trail)
├── docs/CODEACT.md                # deep CodeAct docs
├── docs/LIVE_TESTING.md           # live test guide
├── app.py                         # Streamlit (4 pages)
└── ui/pages/{pipeline,results,code,reasoning,export}_page.py
```

---

## 6. Data sources (open)

- **ClinicalTrials.gov v2** (`api.clinicaltrials.gov`) — 480k protocols, free, no key (live at runtime)
- **EMA Clinical Data** (`clinicaldata.ema.europa.eu`) — 130 CSRs/SAPs, open
- **BioLINCC** (`biolincc.nhlbi.nih.gov/studies/accord/`) — ACCORD IPD, free registration
- **FDA Drugs@FDA** — approval packages

See `data/` and `E:\trial-sim-data\INDEX.md` for inventory.
