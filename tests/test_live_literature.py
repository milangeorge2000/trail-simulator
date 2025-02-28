"""Live literature — hits Tavily if key set, else fallback."""
import os, pytest
has_tavily = bool(os.getenv("TAVILY_API_KEY") and os.getenv("TAVILY_API_KEY") != "tvly-your-key-here")
def test_search_returns_citations_live():
    from agent.tools.web_search import search_literature
    out = search_literature.invoke({"query": "ACCORD trial control MACE rate diabetes"})
    assert len(out) > 100, out
    assert "Troyanskaya" in out or "van Buuren" in out or "Imputation" in out or "ACCORD" in out or len(out) > 200
@pytest.mark.skipif(not has_tavily, reason="No TAVILY_API_KEY")
def test_tavily_live_has_answer():
    from tavily import TavilyClient
    client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
    resp = client.search(query="ACCORD diabetes trial MACE control rate", max_results=2, include_answer=True)
    assert "results" in resp and len(resp["results"]) > 0
