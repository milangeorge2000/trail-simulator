import os
from deepagents import create_deep_agent
from agent.tools.codeact import write_and_execute_python, execute_python_file, read_file_content, list_output_files
from agent.tools.web_search import search_literature

TRIAL_SYSTEM_PROMPT = """You are an autonomous clinical trial simulator. You solve protocol simulation by WRITING AND EXECUTING PYTHON CODE.

Tools:
- write_and_execute_python: Write .py to outputs/code/ and execute (CodeAct core)
- execute_python_file: Re-run existing file
- read_file_content: Read any output
- list_output_files: Audit outputs/
- search_literature: Find historical control rates, effect sizes, dropout rates

Skill: agent/skills/trial-sim/SKILL.md defines the 6-step workflow.
RULES: 1. Write code and execute — never claim done without running.
2. Read stdout/stderr — if FAILED, fix and re-execute.
3. Cite literature for priors and assumptions.
"""

SUBAGENTS = [
    {
        "name": "reader",
        "description": "Parses trial protocols (PDF/JSON) by writing code",
        "system_prompt": "You parse trial protocols by writing Python that reads NCT JSON or PDF tables, extracts PICOT, estimands, and saves protocol.json. Execute and fix until success.",
    },
    {
        "name": "modeler",
        "description": "Fits disease generative model from historical data",
        "system_prompt": "You fit the control arm generative model (Beta, survival) from BioLINCC or published rates. Write disease_model.py, execute, prior predictive check.",
    },
    {
        "name": "simulator",
        "description": "Writes and runs 10k virtual trial simulations",
        "system_prompt": "You write 03_simulate.py that runs 10k virtual trials, executes it, handles ConvergenceError by switching models, and saves power_results.json.",
    },
    {
        "name": "adversary",
        "description": "Adversarial checker with pessimistic priors",
        "system_prompt": "You deliberately pick pessimistic but plausible priors from a different historical dataset, re-run the simulation, and force debate if power collapses.",
    },
]

TOOLS = [write_and_execute_python, execute_python_file, read_file_content, list_output_files, search_literature]


def get_trail_agent(model: str = None):
    from config import LLM_MODEL

    return create_deep_agent(
        model=model or LLM_MODEL,
        tools=TOOLS,
        system_prompt=TRIAL_SYSTEM_PROMPT,
        subagents=SUBAGENTS,
    )


def run_trial_sim(protocol_path: str) -> str:
    agent = get_trail_agent()
    prompt = (
        f"Simulate the trial protocol at: {protocol_path}\n"
        f"Follow agent/skills/trial-sim/SKILL.md step by step. "
        f"Delegate to subagents: reader->modeler->simulator->adversary->writer. "
        f"Every step writes Python to outputs/code/ and executes it."
    )
    result = agent.invoke({"messages": [{"role": "user", "content": prompt}]})
    msgs = result.get("messages", [])
    return msgs[-1].content if msgs and hasattr(msgs[-1], "content") else str(result)
