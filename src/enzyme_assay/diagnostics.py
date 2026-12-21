import pandas as pd

from .texts import LANGUAGES, warning_row


def _blank_warnings(samples):
    rows = []
    extrapolated = samples[samples["blank_extrapolated"]].groupby(["run_id", "well"]).size()
    for (run_id, well), count in extrapolated.items():
        rows.append(warning_row("blank_extrapolated", f"{run_id}/{well}", "w_blank_extrapolated", count=count))
    blank_n = samples.groupby("blank_group")["blank_n"].min()
    for group in blank_n[blank_n == 1].index:
        rows.append(warning_row("blank_single_replicate", str(group), "w_blank_single"))
    return rows


def _nc_warnings(replicates, x_col):
    rows = []
    failed = replicates[replicates["status_B"].astype(str).str.startswith("NC")]
    totals = replicates.groupby(["group_label", x_col]).size()
    for (group, x), count in failed.groupby(["group_label", x_col]).size().items():
        rows.append(warning_row("Method_B_NC", f"{group} @ {x:g}", "w_nc", count=count, total=totals[(group, x)]))
    return rows


def _low_n_warnings(summary, x_col):
    rows = []
    low = summary[summary["activity"].isin(["A", "B"]) & (summary["n"] < 2)]
    for _, r in low.iterrows():
        rows.append(
            warning_row(
                "insufficient_replicates",
                f"{r['group_label']} @ {r[x_col]:g} ({r['activity']})",
                "w_low_n",
                n=int(r["n"]),
            )
        )
    return rows


def _reference_warnings(residual):
    rows = []
    unique = residual.drop_duplicates(["group_label", "activity"])
    for _, r in unique.iterrows():
        if r["status"] == "NC_no_reference":
            group = residual[(residual["group_label"] == r["group_label"]) & (residual["activity"] == r["activity"])]
            all_nd = (group["n_nd"] == group["n"]).all() and group["n"].sum() > 0
            key = "w_ref_all_nd" if all_nd else "w_ref_none"
            rows.append(warning_row("reference_missing", f"{r['group_label']} ({r['activity']})", key))
        elif r["reference_fallback"]:
            rows.append(
                warning_row(
                    "reference_fallback",
                    f"{r['group_label']} ({r['activity']})",
                    "w_ref_fallback",
                    x=r["reference_x"],
                )
            )
    return rows


def collect_warnings(schema_warnings, tidy, replicates, summary, residual, x_col):
    samples = tidy[tidy["role"] == "sample"]
    rows = list(schema_warnings)
    rows += _blank_warnings(samples) + _nc_warnings(replicates, x_col)
    rows += _low_n_warnings(summary, x_col) + _reference_warnings(residual)
    return pd.DataFrame(rows, columns=["category", "subject", *[f"message_{lang}" for lang in LANGUAGES]])
