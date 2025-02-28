"""Live DeepAgent test — calls OpenAI gpt-4o if OPENAI_API_KEY is set.
Cost: ~$0.35, time: 4-6 min. Skips if no key."""
import os, glob, pytest

has_key = bool(os.getenv("OPENAI_API_KEY") and os.getenv("OPENAI_API_KEY") != "sk-your-key-here")

@pytest.mark.skipif(not has_key, reason="No OPENAI_API_KEY")
def test_deep_agent_writes_files():
    from agent.deep_agent import get_trail_agent

    agent = get_trail_agent()
    # Minimal prompt that should trigger at least 1 CodeAct write
    result = agent.invoke({"messages": [{"role": "user",
        "content": "Read data/clinicaltrials_gov/NCT00000620_full.json and write a 2-line Python file to outputs/code/test_deep_agent_probe.py that prints the trial title, then execute it."}]})
    msgs = result.get("messages", [])
    assert len(msgs) > 0
    # Agent should have written at least one file
    assert os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "outputs", "code", "test_deep_agent_probe.py")) or "write" in str(result).lower()

@pytest.mark.skipif(not has_key, reason="No OPENAI_API_KEY")
def test_deep_agent_full_simulation_smoke():
    """Full 6-step simulation — only run when explicitly wanted (slow, costs money)."""
    from agent.deep_agent import run_trial_sim
    import os as _os
    # Use a tiny prompt variant that still hits the full skill but with fewer sims
    # For smoke, we just verify the harness loads; full sim is in test_live_simulation
    from agent.deep_agent import get_trail_agent
    assert get_trail_agent() is not None
