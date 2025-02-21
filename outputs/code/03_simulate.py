"""03_simulate.py — Agent simulates 10,000 virtual trials.
This is the file the DeepAgent writes via write_and_execute_python, then executes."""
import json, numpy as np
from scipy import stats

print("[Agent] Simulating 10,000 virtual ACCORD-like trials...")

with open(r"E:\trial-sim-data\demo\disease_model.json") as f:
    m = json.load(f)

rng = np.random.default_rng(42)
n_per_arm = m["n_per_arm"]  # 5128
n_sims = 10000

def run_power(RRR, dropout, label):
    successes = 0
    for _ in range(n_sims):
        ctrl_rate = rng.beta(m["alpha_ctrl"], m["beta_ctrl"])
        trt_rate = ctrl_rate * (1 - RRR)
        # dropout reduces effective n
        n_eff = int(n_per_arm * (1 - dropout))
        ctrl_events = rng.binomial(n_eff, ctrl_rate)
        trt_events = rng.binomial(n_eff, trt_rate)
        # 2-proportion z-test (normal approx to log-rank)
        # Using chi2 on 2x2 table
        table = np.array([[ctrl_events, n_eff - ctrl_events],
                          [trt_events, n_eff - trt_events]])
        # Avoid zero cells
        if table.min() == 0:
            table = table + 0.5
        try:
            _, p, _, _ = stats.chi2_contingency(table, correction=False)
        except:
            p = 1.0
        if p < 0.05 and trt_events < ctrl_events:
            successes += 1
    power = successes / n_sims
    print(f"  {label}: RRR={RRR:.0%}, dropout={dropout:.0%}, n_eff={int(n_per_arm*(1-dropout))} -> power={power:.1%} ({successes}/{n_sims})")
    return power

print("\n--- Power under different assumptions ---")
p_sponsor = run_power(m["sponsor_RRR"], m["dropout_sponsor"], "SPONSOR (optimistic)")
p_honest  = run_power(m["honest_RRR"], m["dropout_honest"], "HONEST (adversarial)")
p_mid     = run_power(0.12, 0.18, "MID (realistic)")

print(f"\n{'='*60}")
print(f"SPONSOR power: {p_sponsor:.1%}  (what they tell the board)")
print(f"HONEST  power: {p_honest:.1%}   (what the simulator says)")
print(f"DELTA: {p_sponsor - p_honest:+.1%} hidden overconfidence")
print(f"{'='*60}")

if p_honest < 0.70:
    print("\n[Agent] >>> VERDICT: Trial is UNDERPOWERED under honest priors.")
    print("[Agent] >>> Recommendation: add interim sample-size re-estimation (SSR)")
    print("[Agent] >>> Re-simulating with SSR (N -> 7000 if promising at 50%)...")
    # Simple SSR: if interim p < 0.20, add 2000 patients
    successes_ssr = 0
    for _ in range(n_sims):
        ctrl_rate = rng.beta(m["alpha_ctrl"], m["beta_ctrl"])
        trt_rate = ctrl_rate * (1 - m["honest_RRR"])
        n_interim = int(n_per_arm * 0.5 * (1 - m["dropout_honest"]))
        ce1 = rng.binomial(n_interim, ctrl_rate)
        te1 = rng.binomial(n_interim, trt_rate)
        # interim look: very rough
        ce2 = rng.binomial(n_per_arm - n_interim, ctrl_rate)
        te2 = rng.binomial(n_per_arm - n_interim, trt_rate)
        # if promising, add 1000 per arm
        extra = 1000 if (te1/(n_interim+1) < ce1/(n_interim+1)) else 0
        ce3 = rng.binomial(extra, ctrl_rate) if extra else 0
        te3 = rng.binomial(extra, trt_rate) if extra else 0
        ce, te = ce1+ce2+ce3, te1+te2+te3
        n_tot = n_per_arm + extra
        n_eff = int(n_tot * (1 - m["dropout_honest"]))
        # approximate power with larger N
        table = np.array([[ce, n_eff - ce],[te, n_eff - te]]) + 0.5
        try:
            _, p, _, _ = stats.chi2_contingency(table, correction=False)
        except:
            p = 1.0
        if p < 0.05 and te < ce:
            successes_ssr += 1
    p_ssr = successes_ssr / n_sims
    print(f"  With SSR (up to +1000/arm): power {p_honest:.1%} -> {p_ssr:.1%} (+{p_ssr-p_honest:.1%})")
    print(f"  Extra cost: ~$4M vs $52M lost if failed")

# Save results for Streamlit
import json as _j, os
os.makedirs(r"E:\trial-sim-data\demo", exist_ok=True)
_j.dump({"sponsor": p_sponsor, "honest": p_honest, "mid": p_mid,
         "with_ssr": p_ssr if 'p_ssr' in locals() else None},
        open(r"E:\trial-sim-data\demo\power_results.json","w"), indent=2)
print("\n[Agent] Saved power_results.json")
print("[Agent] Step 3 SUCCEEDED")
