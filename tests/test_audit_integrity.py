"""Unit tests for LabelLens audit outputs and data accounting."""
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

def test_clean_labels_accounting():
    audit = pd.read_csv(ROOT / "AUDIT_PHASE_6" / "label_audit.csv")
    clean = pd.read_csv(ROOT / "AUDIT_PHASE_6" / "clean_labels.csv")
    assert len(audit) == 450
    counts = audit["action"].value_counts().to_dict()
    assert counts["KEEP"] == 386
    assert counts["RELABEL"] == 47
    assert counts["REMOVE"] == 9
    assert counts["UNCERTAIN"] == 8
    assert len(clean) == 433

def test_no_excluded_or_uncertain_in_clean():
    audit = pd.read_csv(ROOT / "AUDIT_PHASE_6" / "label_audit.csv")
    clean = pd.read_csv(ROOT / "AUDIT_PHASE_6" / "clean_labels.csv")
    bad = set(audit[audit["action"].isin(["REMOVE", "UNCERTAIN"])]["image_id"])
    assert len(bad & set(clean["image_id"])) == 0

def test_gold_results_match():
    p7 = json.loads((ROOT / "AUDIT_PHASE_7" / "phase7_summary.json").read_text(encoding="utf-8"))
    res = {r["strategy"]: r for r in p7["results"]}
    assert res["A_HOUSE_RULE"]["gold_macro_f1"] == 0.8814
    assert res["B_UNANIMOUS_ONLY"]["gold_macro_f1"] == 0.9077
    assert res["C_FINAL_CLEANED"]["gold_macro_f1"] == 0.9153
