from caiso_siting.regional import PLAN, transmission_body


def test_regional_plan_context_is_dated_partial_and_not_a_poi_decision():
    body = transmission_body()
    assert PLAN + "#page=11" in body
    assert "August 27, 2026" in body and "not a complete inventory" in body
    assert "not a live construction-status feed" in body
    assert "not available POI capacity" in body and "No project-to-node link is inferred" in body
    assert "Windhub-Tesla" in body and "before recommending approval" in body
    assert "Gates-Los Banos #3" in body and body.count("<tr>") == 5
