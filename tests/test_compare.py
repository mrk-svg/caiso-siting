import pandas as pd

from caiso_siting.compare import latest_node_changes
from caiso_siting.decision import comparison_body


def record(key, node, utility, poi):
    return dict(report="PUBLIC", key="PUBLIC:" + key, queue_position=key, node_key=node, utility=utility,
                poi=poi, poi_base=poi,
                county="Kern", project_name="Project", cluster="C16",
                sheet_status="ACTIVE", net_mw=100, storage_mw=0,
                current_cod="2028-01-01", ia_status="", deliverability="", tpd_group="")


def snapshot(root, date, rows):
    d = root / date
    d.mkdir()
    pd.DataFrame(rows).to_csv(d / "projects.csv", index=False)


def test_changes_use_both_sides_exact_utility_and_ignore_future(tmp_path):
    snapshot(tmp_path, "2026-01-01", [record("P1", "A", "PGE", "A")])
    snapshot(tmp_path, "2026-01-08", [record("P1", "B", "PGE", "B"),
                                      record("P2", "B", "SCE", "B")])
    snapshot(tmp_path, "2028-01-01", [record("P3", "B", "PGE", "B")])
    nodes = pd.DataFrame([dict(node_key="A", utility="PGE", utility_unambiguous=1),
                          dict(node_key="B", utility="PGE", utility_unambiguous=1)])
    period, changes = latest_node_changes(nodes, tmp_path, today="2026-02-01")
    assert period == "2026-01-01 to 2026-01-08"
    assert any(e["change"] == "POI_CHANGE" and e["role"] == "old" for e in changes["A"])
    assert any(e["change"] == "POI_CHANGE" and e["role"] == "new" for e in changes["B"])
    assert all(e["key"] != "P2" for e in changes["B"])
    nodes.loc[1, "utility_unambiguous"] = 0
    assert "B" not in latest_node_changes(nodes, tmp_path, today="2026-02-01")[1]


def test_invalid_snapshots_and_ambiguous_identity_fail_closed(tmp_path):
    nodes = pd.DataFrame([dict(node_key="A", utility="PGE", utility_unambiguous=1)])
    assert latest_node_changes(nodes, tmp_path, today="2026-02-01") == (None, {})
    snapshot(tmp_path, "2026-01-01", [record("P1", "A", "PGE", "A")])
    snapshot(tmp_path, "2026-01-08", [record("P1", "A", "PGE", "A"),
                                      record("P1", "A", "PGE", "A")])
    assert latest_node_changes(nodes, tmp_path, today="2026-02-01") == (None, {})
    pd.DataFrame([record("P1", "A", "PGE", "A")]).drop(columns=["utility"]).to_csv(
        tmp_path / "2026-01-08" / "projects.csv", index=False)
    assert latest_node_changes(nodes, tmp_path, today="2026-02-01") == (None, {})


def test_comparison_escapes_and_labels_missing_evidence():
    nodes = pd.DataFrame([dict(node_key="A", poi_base="X<script>", utility="PGE",
                               utility_unambiguous=1, pipeline_mw=100)])
    body = comparison_body(nodes, {"A": "a"}, "2026-01-01 to 2026-01-08",
                           {"A": [dict(change="NEW", project="<evil>", detail="&", role="new")]})
    assert "X&lt;script&gt;" in body and "&lt;evil&gt;" in body
    assert "<evil>" not in body and "100" in body
    assert "not POI availability" in body and "localStorage" in body
    assert "Comparison unavailable" in comparison_body(nodes, {}, None, {})
    nodes.loc[0, "utility_unambiguous"] = 0
    assert "Not linked" in comparison_body(nodes, {}, "period", {})


def test_unkeyed_or_inconsistent_records_are_omitted(tmp_path):
    old = [record("1", "A", "PGE", "A"), record("nan", "A", "PGE", "A")]
    bad = record("2", "B", "PGE", "B")
    bad["key"] = "PUBLIC:3"
    new = [record("1", "A", "PGE", "A"), record("nan", "B", "PGE", "B"), bad]
    snapshot(tmp_path, "2026-01-01", old)
    snapshot(tmp_path, "2026-01-08", new)
    nodes = pd.DataFrame([dict(node_key="A", utility="PGE", utility_unambiguous=1),
                          dict(node_key="B", utility="PGE", utility_unambiguous=1)])
    period, changes = latest_node_changes(nodes, tmp_path, today="2026-02-01")
    assert period == "2026-01-01 to 2026-01-08"
    assert changes == {}
