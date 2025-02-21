"""01_profile.py — Written by agent, not hand-coded.
This is what the agent's write_and_execute_python tool creates."""
import json, os
import pandas as pd
import numpy as np

# Agent decided to try reading the ACCORD JSON first
path = r"E:\trial-sim-data\01_protocols\clinicaltrials_gov\NCT00000620_full.json"
print(f"[Agent] Reading protocol: {path}")

with open(path, encoding="utf-8-sig") as f:
    data = json.load(f)

ident = data["protocolSection"]["identificationModule"]
design = data["protocolSection"]["designModule"]
elig = data["protocolSection"]["eligibilityModule"]
outcomes = data["protocolSection"]["outcomesModule"]

print(f"Title: {ident['briefTitle']}")
print(f"NCT ID: {ident['nctId']}")
print(f"Enrollment: {design['enrollmentInfo']['count']} participants")
print(f"Study type: {design['studyType']}")
print(f"Phases: {design.get('phaseList', {}).get('phase', 'N/A')}")

print(f"\n--- Eligibility ---")
print(f"Criteria preview: {elig['eligibilityCriteria'][:400]}...")

print(f"\n--- Primary Outcome ---")
primary = outcomes["primaryOutcomes"][0]
print(f"Measure: {primary['measure']}")
print(f"Time frame: {primary.get('timeFrame', 'N/A')}")
print(f"Description: {primary.get('description', '')[:300]}")

print(f"\n--- Conditions ---")
conds = data["protocolSection"]["conditionsModule"]["conditions"]
print(f"Conditions: {conds}")

# Agent saves its understanding for next step
profile = {
    "nctId": ident["nctId"],
    "title": ident["briefTitle"],
    "n": design["enrollmentInfo"]["count"],
    "population": "Type 2 Diabetes + high CV risk",
    "primary_outcome": primary["measure"],
    "conditions": conds,
}
os.makedirs(r"E:\trial-sim-data\demo", exist_ok=True)
with open(r"E:\trial-sim-data\demo\protocol.json", "w") as f:
    json.dump(profile, f, indent=2)
print(f"\n[Agent] Saved protocol.json")
print("[Agent] Step 1 SUCCEEDED")
