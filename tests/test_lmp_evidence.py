import pandas as pd
import pytest

from caiso_siting import freshness, nodes, oasis


@pytest.fixture
def evidence(tmp_path, monkeypatch):
    monkeypatch.setattr(nodes, "OUT", tmp_path)
    monkeypatch.setattr(freshness, "load_registry", lambda: pd.DataFrame([{
        "source_id": "caiso_oasis_lmp", "stale_days": 120
    }]))
    summary = {"node_key": "A", "pnode": "PN_A", "months": 12,
               "last_month": "2026-11", "tb4_12mo_mean": 42, "tb4_12mo_p90": 80}
    mapping = {"node_key": "A", "pnode": "PN_A", "confirmed": "yes", "note": "source", "utility": "SCE"}
    def run(summary_rows=None, mapping_rows=None, eligible=1, withheld=False):
        pd.DataFrame(summary_rows if summary_rows is not None else [summary]).to_csv(
            tmp_path / "lmp_tb4_summary.csv", index=False)
        m = mapping_rows if mapping_rows is not None else [mapping]
        monkeypatch.setattr(oasis, "load_mapping", lambda path: pd.DataFrame(m))
        n = pd.DataFrame([{"node_key": "A", "utility_unambiguous": eligible, "utility": "sce"}])
        return nodes.join_lmp(n, withheld=withheld, today="2026-12-01").iloc[0]
    return summary, mapping, run


def test_current_documented_unique_mapping_joins(evidence):
    _, _, run = evidence
    row = run()
    assert row.lmp_tb4_12mo_mean == 42
    assert row.lmp_tb4_12mo_p90 == 80
    assert row.lmp_months == 12
    assert row.lmp_pnode == "PN_A"
    assert row.lmp_last_month == "2026-11"
    assert row.lmp_mapping_note == "source"


@pytest.mark.parametrize("change", [
    {"last_month": "2025-11"}, {"last_month": "2027-01"},
    {"last_month": ""}, {"last_month": "2026-99"}, {"pnode": "WRONG"},
    {"months": 0}, {"months": 1.5}, {"tb4_12mo_mean": -1},
    {"tb4_12mo_p90": "inf"},
])


def test_bad_or_stale_summary_is_withheld(evidence, change):
    summary, _, run = evidence
    row = run(summary_rows=[summary | change])
    assert pd.isna(row.lmp_tb4_12mo_mean)
    assert row.lmp_months == 0
    assert row.lmp_pnode == ""


@pytest.mark.parametrize("change", [
    {"confirmed": "no"}, {"note": ""}, {"pnode": ""}, {"pnode": "OTHER"}, {"utility": ""}, {"utility": "OTHER"}
])


def test_mapping_requires_documented_confirmation(evidence, change):
    _, mapping, run = evidence
    row = run(mapping_rows=[mapping | change])
    assert pd.isna(row.lmp_tb4_12mo_mean)
    assert row.lmp_pnode == ""


def test_ambiguous_duplicate_and_policy_withholding(evidence):
    summary, mapping, run = evidence
    rows = [
        run(summary_rows=[summary, summary]),
        run(mapping_rows=[mapping, mapping | {"pnode": "OTHER"}]),
        run(eligible=0),
        run(withheld=True),
    ]
    assert all(pd.isna(row.lmp_tb4_12mo_mean) and row.lmp_pnode == "" for row in rows)


def test_missing_mapping_utility_column_is_withheld(evidence):
    _, mapping, run = evidence
    missing = {key: value for key, value in mapping.items() if key != "utility"}
    row = run(mapping_rows=[missing])
    assert pd.isna(row.lmp_tb4_12mo_mean)
    assert row.lmp_pnode == ""


def test_mapping_utility_roundtrip(tmp_path):
    path = tmp_path / "mapping.csv"
    row = {"node_key": "A", "pnode": "PN_A", "confirmed": "yes", "note": "source", "utility": "SCE"}
    oasis.save_mapping(pd.DataFrame([row]), path)
    assert oasis.load_mapping(path).utility.tolist() == ["SCE"]
