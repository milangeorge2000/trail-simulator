# CodeAct — Write, Execute, Observe, Fix

> **Manus.im pattern in LangGraph.** CodeAct replaces JSON tool-calling with **executable Python as the action space**. The LLM writes code that calls tools, transforms results, and handles errors — in one turn. (Wang et al., *Executable Code Actions Elicit Better LLM Agents*, ICML 2024 — 20% higher success vs JSON tools on 17 LLMs.)

---

## Why CodeAct (vs JSON tools)

| JSON function-calling | CodeAct |
|---|---|
| One tool per turn → 8 turns for 8 files | One Python block does `glob → loop → task() → filter` in 1 turn |
| Can't compose: `search().then(filter)` needs 2 turns | `results = search("diabetes"); filtered = [r for r in results if "RCT" in r.title]` — in-code |
| Error = new turn to fix | `try: ... except ConvergenceError: patch priors; rerun` — in-code |

For Trial Simulator: **8 sensitivity sims in one `Promise.all` block** vs 8 sequential tool calls. This is why the demo needs CodeAct.

---

## How it works in this repo

### 1. The tool — `agent/tools/codeact.py`

```python
from agent.tools.codeact import write_and_execute_python

# The LLM calls this (via DeepAgents):
result = write_and_execute_python(
    code="""
import json, pandas as pd
# ——— LLM generated this ———
with open("data/clinicaltrials_gov/NCT00000620_full.json", encoding="utf-8-sig") as f:
    data = json.load(f)
print(data["protocolSection"]["identificationModule"]["briefTitle"])
# cit: Cochrane Handbook §4.4.5
""",
    filename="01_parse_protocol.py",
    description="Parse ACCORD protocol → protocol.json"
)
# Returns: stdout + stderr + exit code (string)
# Agent READS it → if "FAILED", patches the file and re-calls the tool
```

**What the tool does** (`codeact.py:10-55`):

1. Writes `code` to `outputs/code/<filename>` (creates dir if needed)
2. Runs `subprocess.run([sys.executable, file], cwd=PROJECT_ROOT, timeout=120)`
3. Returns `Exit: 0/1 + STDOUT + STDERR + "SUCCEEDED/FAILED"` — the agent's observation

Every `.py` is standalone: `python outputs/code/01_parse_protocol.py` reproduces its step (audit trail for FDA CID).

### 2. The harness — `agent/deep_agent.py`

```python
from deepagents import create_deep_agent
from agent.tools.codeact import write_and_execute_python, execute_python_file, read_file_content

agent = create_deep_agent(
    model="openai:gpt-4o",
    tools=[write_and_execute_python, execute_python_file, read_file_content, search_literature],
    subagents=[reader, modeler, simulator, adversary],  # each also has the same tools
    system_prompt="Solve by writing Python to outputs/code/ and executing it..."
)
agent.invoke({"messages": [{"role": "user", "content": "Simulate NCT00000620"}]})
```

DeepAgents adds:
- **Planning middleware** — `todo: [parse, model, simulate, sensitivity×8, adversary, amend]`
- **Filesystem (StateBackend)** — `outputs/code/` persists across turns & subagents (shared memory, no context blowup)
- **Memory** — cross-session recall

### 3. The workflow — `agent/skills/trial-sim/SKILL.md`

Six steps, each = one `write_and_execute_python` call. No step is "done" until its file exits 0. See `SKILL.md` for the exact per-file spec.

---

## Live execution trace (real run you just saw)

```
[Agent] Writing 01_profile.py → python 01_profile.py
  → JSONDecodeError: BOM  → agent reads STDERR → patches utf-8 → utf-8-sig → re-executes → SUCCEEDED
  → writes protocol.json (10,251 pts, MACE)

[Agent] Writing 02_disease_model.py → python 02_disease_model.py
  → UnicodeEncodeError: → → patches → re-executes → SUCCEEDED
  → writes disease_model.json: Beta(352, 4771), prior 6.87%

[Agent] Writing 03_simulate.py → python 03_simulate.py (~90s, 10k trials)
  → sponsor 52.9% vs honest 22.0% → + SSR 34.1% → power_results.json
```

You watched the **write → execute → observe → fix** loop live. That's CodeAct.

---

## Where it executes

| Mode | Where `python file.py` runs | Config |
|---|---|---|
| **Local (today)** | `subprocess.run` on your `E:` drive (`cwd=PROJECT_ROOT`, 120s timeout) | `agent/tools/codeact.py` |
| **Sandbox (prod)** | Daytona / Modal / StateBackend remote | swap `subprocess.run` for `sandbox.execute(code)` — same `outputs/code/` files |

Streamlit shows it live: left = code streaming, right = `python 03_simulate.py` stdout.

---

## Adding a new CodeAct step

1. Add to `SKILL.md`: what `XX_name.py` must read/write.
2. The agent will generate it. To test manually:

```bash
# Write a test step without the LLM (local CodeAct):
python -c "
from agent.tools.codeact import write_and_execute_python
print(write_and_execute_python(open('my_test.py').read(), 'my_test.py'))
"
# Or just:
python outputs/code/01_profile.py
```

---

## References

- Wang et al., *Executable Code Actions Elicit Better LLM Agents* (ICML 2024) — [arxiv:2402.01030](https://arxiv.org/abs/2402.01030)
- LangGraph CodeAct: [langchain-ai/langgraph-codeact](https://github.com/langchain-ai/langgraph-codeact)
- DeepAgents: [langchain-ai/deepagents](https://github.com/langchain-ai/deepagents)
- Manus.im — production CodeAct agent
