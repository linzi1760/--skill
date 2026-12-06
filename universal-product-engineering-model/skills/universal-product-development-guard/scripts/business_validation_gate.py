#!/usr/bin/env python3
"""Validate business-case evidence and calculate declared unit economics."""
from __future__ import annotations
import argparse, json, math, sys
from pathlib import Path

REVENUE_MODELS = {"subscription", "usage", "project", "license"}


def validate(d: dict, phase: str) -> tuple[list[str], dict]:
    errors = []
    for key in ("case_id", "product_name", "customer_segment", "problem_statement"):
        if not str(d.get(key, "")).strip(): errors.append(f"missing {key}")
    evidence = d.get("evidence", [])
    if not isinstance(evidence, list): evidence = []
    if phase == "decision":
        if not evidence: errors.append("decision requires at least one evidence item")
        for i, item in enumerate(evidence):
            if not str(item.get("source_ref", "")).strip(): errors.append(f"evidence[{i}] missing source_ref")
            if not str(item.get("observation", "")).strip(): errors.append(f"evidence[{i}] missing observation")
        if not d.get("alternatives"): errors.append("decision requires current alternatives")
        if not d.get("value_hypotheses"): errors.append("decision requires measurable value_hypotheses")
        pilot = d.get("pilot", {})
        if not pilot.get("success_metrics"): errors.append("decision requires pilot.success_metrics")
        if not pilot.get("stop_conditions"): errors.append("decision requires pilot.stop_conditions")
        decision = d.get("decision", {})
        if decision.get("status") not in {"proceed", "pilot", "defer", "stop"}:
            errors.append("decision.status must be proceed, pilot, defer, or stop")
        if not str(decision.get("rationale", "")).strip(): errors.append("decision.rationale is required")
    model = d.get("business_model", {})
    result = {"model_type": model.get("type"), "unit_contribution": None, "break_even_units": None}
    if model.get("type") in REVENUE_MODELS:
        try:
            price = float(model["revenue_per_unit"])
            variable = float(model["variable_cost_per_unit"])
            fixed = float(model["fixed_cost_per_period"])
            if price < 0 or variable < 0 or fixed < 0: raise ValueError("cost and revenue values cannot be negative")
            contribution = price - variable
            result["unit_contribution"] = contribution
            result["break_even_units"] = math.ceil(fixed / contribution) if contribution > 0 else None
            if phase == "decision" and contribution <= 0:
                errors.append("unit contribution is not positive; pricing/cost assumptions must be revised or explicitly justified")
        except (KeyError, TypeError, ValueError) as exc:
            errors.append(f"business_model requires valid revenue_per_unit, variable_cost_per_unit, fixed_cost_per_period: {exc}")
    elif model.get("type") == "internal_efficiency":
        try:
            benefit = float(model["benefit_per_period"])
            cost = float(model["cost_per_period"])
            result["net_value_per_period"] = benefit - cost
        except (KeyError, TypeError, ValueError) as exc:
            errors.append(f"internal_efficiency requires benefit_per_period and cost_per_period: {exc}")
    elif phase == "decision":
        errors.append("business_model.type must be subscription, usage, project, license, or internal_efficiency")
    return errors, result


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--phase", choices=("draft", "decision"), default="draft")
    ap.add_argument("--report")
    args = ap.parse_args()
    try:
        d = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
        if d.get("schema_version") != "1.0": raise ValueError('schema_version must be "1.0"')
        errors, result = validate(d, args.phase)
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr); return 2
    report = {"case_id": d.get("case_id"), "decision": d.get("decision", {}).get("status"), "calculation": result}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.report: Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    if errors:
        for error in errors: print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print("PASS: business-case structure and declared calculations are valid; market truth and customer willingness still require real evidence.")
    return 0

if __name__ == "__main__": raise SystemExit(main())
