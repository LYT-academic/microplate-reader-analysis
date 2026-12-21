import argparse
from pathlib import Path

import numpy as np
import pandas as pd

INTERCEPT, SLOPE_A_PER_MM = 0.052, 2.80
TIMES_S = np.arange(0, 301, 20.0)
PREINC_HOURS = (0.0, 0.5, 1.0, 3.0)
ENZYMES = {
    "EnzymeA": {"preinc_temp_C": 30, "rate_uM_min_per_10nM": 1.60, "half_life_h": 4.0},
    "EnzymeB": {"preinc_temp_C": 40, "rate_uM_min_per_10nM": 0.60, "half_life_h": 0.8},
}
CONCENTRATIONS_NM = (10.0, 20.0)
REPLICATES = 3
NOISE_SD = 0.0004
BLANK_BASELINE = 0.046
ANOMALY = ("pre1h", "blank40-2")

CONFIG = """signal_type: absorbance
signal_unit: A
standard_curve:
  intercept: {intercept}
  slope: {slope}
  slope_unit: A/mM
  concentration_unit: mM
report_unit: uM

anomaly:
  window_s: 180
  min_r2: 0.7
  min_drop: 0.003

method_a:
  window_s: 180
  n_edge_points: 3

method_b:
  min_points: 6
  min_r2: 0.98

residual:
  x_factor: preinc_time_h
  reference_value: 0
  min_reference_activity: 0
"""


def true_rate(enzyme, conc_nm, hours):
    spec = ENZYMES[enzyme]
    base = spec["rate_uM_min_per_10nM"] * conc_nm / 10
    return base * 0.5 ** (hours / spec["half_life_h"])


def well_signal(rng, rate_um_min, drift=0.0):
    ideal = BLANK_BASELINE + SLOPE_A_PER_MM * rate_um_min / 1000 * TIMES_S / 60 + drift * TIMES_S
    return ideal + rng.normal(0, NOISE_SD, len(TIMES_S))


def build(seed):
    rng = np.random.default_rng(seed)
    readings, layout = [], []
    for hours in PREINC_HOURS:
        run_id = f"pre{hours:g}h"
        for enzyme, spec in ENZYMES.items():
            temp = spec["preinc_temp_C"]
            group = f"blank{temp}_{hours:g}h"
            wells = [(f"blank{temp}-{i}", "blank", None, 0.0) for i in range(1, REPLICATES + 1)]
            for conc in CONCENTRATIONS_NM:
                rate = true_rate(enzyme, conc, hours)
                wells += [(f"{enzyme}{conc:g}nM-{i}", "sample", conc, rate) for i in range(1, REPLICATES + 1)]
            for well, role, conc, rate in wells:
                drift = -0.00015 if (run_id, well) == ANOMALY else 0.0
                signal = well_signal(rng, rate, drift)
                readings += [
                    {"run_id": run_id, "well": well, "time_s": t, "signal": round(s, 5)}
                    for t, s in zip(TIMES_S, signal, strict=True)
                ]
                sample = role == "sample"
                layout.append(
                    {
                        "run_id": run_id,
                        "well": well,
                        "role": role,
                        "sample_id": f"{enzyme}{conc:g}nM" if sample else f"blank{temp}",
                        "replicate": int(well.rsplit("-", 1)[1]),
                        "enzyme": enzyme if sample else None,
                        "enzyme_conc": conc,
                        "enzyme_conc_unit": "nM" if sample else None,
                        "preinc_time_h": hours,
                        "preinc_temp_C": temp,
                        "preinc_pH": None,
                        "reaction_temp_C": 30,
                        "reaction_pH": None,
                        "blank_group": group,
                    }
                )
    return pd.DataFrame(readings), pd.DataFrame(layout)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="examples/synthetic_assay")
    parser.add_argument("--seed", type=int, default=20261215)
    args = parser.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    readings, layout = build(args.seed)
    readings.to_csv(out / "readings.csv", index=False)
    layout.to_csv(out / "layout.csv", index=False)
    (out / "experiment.yaml").write_text(CONFIG.format(intercept=INTERCEPT, slope=SLOPE_A_PER_MM), encoding="utf-8")


if __name__ == "__main__":
    main()
