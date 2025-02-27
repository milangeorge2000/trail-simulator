# Live Testing — With Real API Keys (Not Unit Tests)

Unit tests mock the LLM. **Live tests call the real APIs** and assert on real outputs (protocol parsed, power computed, report generated). They cost ~$0.40/run and need keys.

---

## Setup (once)

1. Copy `E:\trail-simulator\.env.example` → `E:\trail-simulator\.env` (gitignored):
   ```
   OPENAI_API_KEY=sk-proj-...
   TAVILY_API_KEY=tvly-...
   ```
2. `pip install -r requirements.txt` (includes `deepagents`, `langgraph-codeact`, `tavily-python`)

No `.env` → tests **skip** with `pytest.skip("No OPENAI_API_KEY")` — they don't fail.

---

## What live tests do

| Test file | What it calls live | What it asserts (real output) |
|---|---|---|
| `tests/test_live_codeact.py` | `write_and_execute_python` (no LLM — just subprocess) | `01_profile.py` exits 0, `protocol.json` exists, `n=10251` |
| `tests/test_live_literature.py` | `search_literature("ACCORD control MACE rate")` → Tavily API | Returns `352/5123` or `6.8%`, has `citations` |
| `tests/test_live_simulation.py` | `write_and_execute_python(03_simulate.py)` | `power_results.json` exists, `0.2 < honest < 0.6`, `sponsor > honest` |
| `tests/test_live_deep_agent.py` | `create_deep_agent(...).invoke(...)` → **OpenAI gpt-4o** | Agent writes ≥3 files to `outputs/code/`, final message contains `"power"` |

All tests use **real data**: `data/clinicaltrials_gov/NCT00000620_full.json` + `data/biolincc/ACCORD_Protocol.pdf`.

---

## Run

```bash
# All live tests (needs keys):
cd E:\trail-simulator
python -m pytest tests/test_live_*.py -v -s

# Single:
python -m pytest tests/test_live_simulation.py::test_simulation_produces_power -v -s

# See CodeAct loop in real time (streams write→execute):
python -m pytest tests/test_live_simulation.py -v -s --capture=no
```

Output (with keys):

```
tests/test_live_codeact.py::test_codeact_writes_and_executes PASSED
  [CodeAct] Wrote outputs/code/test_hello.py
  [CodeAct] Exit 0 — SUCCEEDED

tests/test_live_literature.py::test_search_returns_citations PASSED
  [Tavily] Queried "ACCORD control MACE" → 3 results, answer: 6.87% ...

tests/test_live_simulation.py::test_simulation_produces_power PASSED
  [Agent] Simulating 10,000 virtual trials...
  SPONSOR 52.9% vs HONEST 22.0% — power_results.json written
```

Without keys:

```
tests/test_live_deep_agent.py::test_deep_agent_writes_files SKIPPED (No OPENAI_API_KEY)
```

---

## Cost & time

| Test | Cost | Time |
|---|---|---|
| `test_live_codeact` | $0 | 5s |
| `test_live_literature` | ~$0.01 (Tavily) | 8s |
| `test_live_simulation` | $0 | 90s (10k trials) |
| `test_live_deep_agent` | ~$0.35 (gpt-4o, 6 steps) | 4–6 min |

---

## Writing a new live test

```python
import os, pytest
pytestmark = pytest.mark.skipif(not os.getenv("OPENAI_API_KEY"), reason="No OPENAI_API_KEY")

def test_your_feature():
    from agent.tools.codeact import write_and_execute_python
    out = write_and_execute_python("print('hello')", "test_your_feature.py")
    assert "SUCCEEDED" in out
    assert "hello" in out
```

Never mock `write_and_execute_python` — the point is to hit the subprocess.

---

## CI (optional)

Add to GitHub Actions (secrets: `OPENAI_API_KEY`, `TAVILY_API_KEY`):

```yaml
- run: python -m pytest tests/test_live_*.py -v
  env:
    OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
    TAVILY_API_KEY: ${{ secrets.TAVILY_API_KEY }}
```
