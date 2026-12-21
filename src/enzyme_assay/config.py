from dataclasses import dataclass
from pathlib import Path

import yaml

UNIT_TO_MOLAR = {"M": 1.0, "mM": 1e-3, "uM": 1e-6, "nM": 1e-9, "pM": 1e-12}
SIGNAL_TYPES = ("absorbance", "fluorescence", "concentration")


def normalize_unit(unit):
    return str(unit).strip().replace("µ", "u").replace("μ", "u")


def display_unit(unit):
    unit = normalize_unit(unit)
    return "µ" + unit[1:] if unit.startswith("u") else unit


def unit_factor(source, target):
    source, target = normalize_unit(source), normalize_unit(target)
    for unit in (source, target):
        if unit not in UNIT_TO_MOLAR:
            raise ValueError(f"unknown concentration unit: {unit}; available: {sorted(UNIT_TO_MOLAR)}")
    return UNIT_TO_MOLAR[source] / UNIT_TO_MOLAR[target]


@dataclass(frozen=True)
class StandardCurve:
    intercept: float
    slope: float
    slope_unit: str
    concentration_unit: str


@dataclass(frozen=True)
class AnomalyParams:
    window_s: float
    min_r2: float
    min_drop: float


@dataclass(frozen=True)
class MethodAParams:
    window_s: float
    n_edge_points: int


@dataclass(frozen=True)
class MethodBParams:
    min_points: int
    min_r2: float
    activity_alpha: float


@dataclass(frozen=True)
class ResidualParams:
    x_factor: str
    reference_value: float
    min_reference_activity: float


@dataclass(frozen=True)
class Config:
    signal_type: str
    signal_unit: str
    report_unit: str
    standard_curve: StandardCurve | None
    data_concentration_unit: str | None
    anomaly: AnomalyParams
    method_a: MethodAParams
    method_b: MethodBParams
    residual: ResidualParams


def _section(raw, name, defaults):
    section = dict(raw.get(name) or {})
    unknown = set(section) - set(defaults)
    if unknown:
        raise ValueError(f"{name} contains unknown parameters: {sorted(unknown)}; available: {sorted(defaults)}")
    return {**defaults, **section}


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _standard_curve(raw):
    curve = raw.get("standard_curve")
    _require(curve, "standard_curve is required for absorbance/fluorescence")
    missing = {"intercept", "slope", "slope_unit", "concentration_unit"} - set(curve)
    _require(not missing, f"standard_curve is missing: {sorted(missing)}")
    blank = sorted(k for k in missing | set(curve) if curve.get(k) is None)
    _require(not blank, f"standard_curve is not filled in: {blank}")
    expected = f"{raw['signal_unit']}/{normalize_unit(curve['concentration_unit'])}"
    _require(
        normalize_unit(curve["slope_unit"]) == expected,
        f"slope_unit must be {expected} (signal_unit/concentration_unit), got {curve['slope_unit']}",
    )
    _require(float(curve["slope"]) != 0, "slope must not be 0")
    return StandardCurve(
        float(curve["intercept"]),
        float(curve["slope"]),
        normalize_unit(curve["slope_unit"]),
        normalize_unit(curve["concentration_unit"]),
    )


def load_config(path):
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    signal_type = raw.get("signal_type")
    _require(signal_type in SIGNAL_TYPES, f"signal_type must be one of {SIGNAL_TYPES}")
    report_unit = normalize_unit(raw.get("report_unit", "uM"))
    unit_factor(report_unit, report_unit)

    curve = data_unit = None
    if signal_type == "concentration":
        _require("concentration_unit" in raw, "concentration_unit is required for signal_type=concentration")
        data_unit = normalize_unit(raw["concentration_unit"])
        unit_factor(data_unit, report_unit)
    else:
        _require("signal_unit" in raw, "signal_unit is required for absorbance/fluorescence")
        curve = _standard_curve(raw)
        unit_factor(curve.concentration_unit, report_unit)

    min_drop_default = 0.003 if signal_type == "absorbance" else None
    anomaly = _section(raw, "anomaly", {"window_s": 180, "min_r2": 0.7, "min_drop": min_drop_default})
    _require(
        anomaly["min_drop"] is not None,
        "anomaly.min_drop (in signal units) must be set explicitly for non-absorbance signals",
    )
    method_a = _section(raw, "method_a", {"window_s": 180, "n_edge_points": 3})
    method_b = _section(raw, "method_b", {"min_points": 6, "min_r2": 0.98, "activity_alpha": 0.05})
    residual = _section(
        raw,
        "residual",
        {
            "x_factor": "preinc_time_h",
            "reference_value": 0,
            "min_reference_activity": 0,
        },
    )
    _require(method_a["n_edge_points"] >= 1, "n_edge_points must be at least 1")
    _require(method_b["min_points"] >= 3, "min_points must be at least 3")
    _require(0 < method_b["activity_alpha"] < 1, "activity_alpha must be between 0 and 1")

    return Config(
        signal_type=signal_type,
        signal_unit=str(raw.get("signal_unit", "")),
        report_unit=report_unit,
        standard_curve=curve,
        data_concentration_unit=data_unit,
        anomaly=AnomalyParams(**{k: float(v) for k, v in anomaly.items()}),
        method_a=MethodAParams(float(method_a["window_s"]), int(method_a["n_edge_points"])),
        method_b=MethodBParams(
            int(method_b["min_points"]), float(method_b["min_r2"]), float(method_b["activity_alpha"])
        ),
        residual=ResidualParams(
            residual["x_factor"],
            float(residual["reference_value"]),
            float(residual["min_reference_activity"]),
        ),
    )


def _number(value):
    return None if value in (None, "") else float(value)


def _config_dict(fields):
    signal_type, unit = fields["signal_type"], fields.get("concentration_unit")
    raw = {"signal_type": signal_type, "report_unit": fields.get("report_unit", "uM")}
    if signal_type == "concentration":
        raw["concentration_unit"] = unit
    else:
        signal_unit = fields.get("signal_unit")
        raw["signal_unit"] = signal_unit
        raw["standard_curve"] = {
            "intercept": _number(fields.get("intercept")),
            "slope": _number(fields.get("slope")),
            "slope_unit": f"{signal_unit}/{unit}",
            "concentration_unit": unit,
        }
    window = _number(fields.get("window_s"))
    if window is not None:
        raw["anomaly"] = {"window_s": window}
        raw["method_a"] = {"window_s": window}
    min_drop = _number(fields.get("min_drop"))
    if min_drop is not None:
        raw.setdefault("anomaly", {})["min_drop"] = min_drop
    return raw


def write_config(path, fields):
    path = Path(path)
    path.write_text(yaml.safe_dump(_config_dict(fields), sort_keys=False, allow_unicode=True), encoding="utf-8")
    try:
        return load_config(path)
    except ValueError:
        path.unlink()
        raise
