from .labels import condition_phrase, enzyme_label

IDENTITY_COLUMNS = ["run_id", "well", "role", "sample_id", "replicate", "blank_group"]
BASE_CONDITIONS = [
    "enzyme",
    "enzyme_conc",
    "enzyme_conc_unit",
    "preinc_time_h",
    "preinc_temp_C",
    "preinc_pH",
    "reaction_temp_C",
    "reaction_pH",
]
BLANK_MATCH_COLUMNS = ["preinc_time_h", "preinc_temp_C", "preinc_pH", "reaction_temp_C", "reaction_pH"]
LAYOUT_REQUIRED = IDENTITY_COLUMNS + BASE_CONDITIONS
LABEL_FIXED = ["enzyme", "enzyme_conc", "enzyme_conc_unit"]


def condition_columns(layout):
    return BASE_CONDITIONS + [c for c in layout.columns if c.startswith("x_")]


def group_columns(layout, x_factor):
    return [c for c in condition_columns(layout) if c != x_factor]


def make_group_labels(table, group_cols):
    groups = table[group_cols].drop_duplicates().reset_index(drop=True)
    varying = [c for c in group_cols if c not in LABEL_FIXED and groups[c].nunique(dropna=False) > 1]
    labels = []
    for _, row in groups.iterrows():
        phrases = [condition_phrase(c, row[c]) for c in varying]
        labels.append(", ".join([enzyme_label(row), *[p for p in phrases if p]]))
    groups["group_label"] = labels
    return groups


def attach_labels(table, labels, group_cols):
    return table.merge(labels, on=group_cols, how="left", validate="many_to_one")
