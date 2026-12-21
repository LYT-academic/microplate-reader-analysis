import pandas as pd

from .config import display_unit

# 列名 -> (图中使用的名称, 单位)；pH 无单位
COLUMN_NAMES = {
    "preinc_time_h": ("Pre-incubation time", "h"),
    "preinc_temp_C": ("Pre-incubation temperature", "°C"),
    "preinc_pH": ("Pre-incubation pH", None),
    "reaction_temp_C": ("Assay temperature", "°C"),
    "reaction_pH": ("Assay pH", None),
}
# 作为分组条件写入标题时的短语
CONDITION_PHRASES = {
    "preinc_time_h": "pre-incubated for {v} h",
    "preinc_temp_C": "pre-incubated at {v} °C",
    "preinc_pH": "pre-incubation pH {v}",
    "reaction_temp_C": "assayed at {v} °C",
    "reaction_pH": "assay pH {v}",
}


def _name_and_unit(column):
    if column in COLUMN_NAMES:
        return COLUMN_NAMES[column]
    return column.removeprefix("x_").replace("_", " ").capitalize(), None


def number(value):
    return format(value, "g") if isinstance(value, float) else str(value)


def column_title(column):
    name, unit = _name_and_unit(column)
    return f"{name} ({unit})" if unit else name


def format_condition(column, value):
    name, unit = _name_and_unit(column)
    return f"{name} {number(value)} {unit}" if unit else f"{name} {number(value)}"


def reference_tag(column, value):
    if column == "preinc_time_h":
        return f"T{number(value)}"
    name, unit = _name_and_unit(column)
    return f"{number(value)} {unit}" if unit else f"{name} {number(value)}"


def enzyme_label(row):
    return f"{row['enzyme']} {number(row['enzyme_conc'])} {display_unit(row['enzyme_conc_unit'])}"


def condition_phrase(column, value):
    if pd.isna(value):
        return None
    template = CONDITION_PHRASES.get(column)
    if template:
        return template.format(v=number(value))
    name, _ = _name_and_unit(column)
    return f"{name.lower()}: {number(value)}"
