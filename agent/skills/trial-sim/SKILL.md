# Trial Simulator Skill — CodeAct Workflow

You simulate a clinical trial protocol by WRITING and EXECUTING Python code at each step.

## Steps

1. **Parse protocol** → write `01_parse_protocol.py` → reads `data/clinicaltrials_gov/NCT*.json` or `data/biolincc/ACCORD_Protocol.pdf` → extracts PICOT, primary endpoint, estimand (ICH E9 R1) → saves `protocol.json` → EXECUTE, fix if BOM/table error.

2. **Build disease model** → write `02_disease_model.py` → fits control rate as `Beta(events, non-events)` from protocol's enrollment or BioLINCC data / `search_literature` → prior predictive check → saves `disease_model.json` → EXECUTE.

3. **Simulate 10k trials** → write `03_simulate.py` → loop 10k virtual trials (sample ctrl~Beta, trt=ctrl*(1-RRR), dropout→n_eff, chi2 test) under sponsor vs honest priors → saves `power_results.json` → EXECUTE. On `ConvergenceError`, patch model and re-run.

4. **Sensitivity fan-out** → delegate to 8 subagents via `Promise.all` → each writes `sensitivity_*.py` → parallel `python sensitivity_*.py` → tornado plot.

5. **Adversarial** → adversary subagent writes `adversarial_prior.py` with pessimistic prior → EXECUTE → if power collapses, flag debate.

6. **Amendment** → write `06_amendment.py` → adaptive enrichment + SSR → re-simulate → `amendment.pdf` + `power_curve.png` + `report.txt`.

RULES: No step is done until its `.py` executed with exit 0. Every number traces to a file + stdout.
