"""site.py: the node page reads as seven questions, dims ratios with too few projects behind them, marks what is
not public, and the methodology page states every metric."""
from __future__ import annotations

import pandas as pd
import pytest

from caiso_siting import site

PROV = dict(run_date="2026-09-14", commit="abc123", run="2026-09-14T00:00:00Z", built="2026-09-14T00:00:01Z")


def node(**kw) -> pd.Series:
    base = dict(node_key="VIEJO", poi_base="VIEJO", county="ORANGE", utility="SCE", state="CA",
                legacy_active_mw=300.0, legacy_active_projects=1, c15_active_mw=0.0, c15_active_projects=0,
                operating_mw=0.0, operating_projects=0, committed_mw=300.0, committed_projects=1,
                c15_fcds_req_mw=0.0, p2_reached_mw=300.0, p2_withdrawn_mw=0.0, p2_withdrawn_projects=0,
                p2_attrition=0.0, p2_n=1, tpd25_req_mw=300.0, tpd25_alloc_mw=300.0, tpd25_projects=1,
                tpd25_denied_ppa_mw=0.0, tpd25_denied_D_mw=0.0, tpd24_fcdsa_projects=1, tpd24_pcdsa_projects=0,
                lcr_status="", lcr_area="", lcr_sub_area="", lcr_note="", lcr_source="",
                wd_recent_mw=1000.0, wd_recent_projects=1, wd_recent_storage_mw=1000.0, storage_churn=3.33,
                churn_n=2, c15_survival=0.0, c15_n=1, c15_withdrawn_mw=1000.0, pipeline_storage_mw=300.0,
                operating_storage_mw=0.0, wd_alltime_mw=1000.0, wd_alltime_projects=1, c16_poi_status="",
                c16_poi_note="", geo_method="exact", geo_score=1.0, osm_name="Viejo", lat=33.6, lon=-117.7)
    base.update(kw)
    return pd.Series(base)


PROJECTS = pd.DataFrame([
    dict(node_key="VIEJO", project_name="TYRELL", queue_position="2125", sheet_status="ACTIVE", cluster="C14",
         net_mw=300.0, storage_mw=300.0, deliverability="FULL CAPACITY", ia_status="EXECUTED", cod="2032-05-26",
         withdrawn_date="", report="PUBLIC"),
    dict(node_key="VIEJO", project_name="CRUSADE", queue_position="2350", sheet_status="WITHDRAWN", cluster="C15",
         net_mw=1000.0, storage_mw=1000.0, deliverability="FULL CAPACITY (REQ)", ia_status="", cod="",
         withdrawn_date="2026-07-14", report="C15"),
])

def test_dry_lake_pilot_is_scoped_to_record_and_coordinates():
    good = dict(node_key="DRY LAKE", poi_base="DRY LAKE SW STA", utility="PGAE", utility_unambiguous=1,
                geo_method="override", lat=35.753928, lon=-119.744631)
    html = site.node_page(node(**good), PROJECTS, PROV)
    assert "Single-source proposed location" in html
    assert "not a second source" in html
    assert "pg-e-information-on-poi-availability-for-cluster-16" in html
    for change in (dict(utility="SCE"), dict(utility_unambiguous=0), dict(poi_base="OTHER"),
                   dict(lat=35.8), dict(geo_method="fuzzy"), dict(lon=None)):
        assert "Dry Lake pilot review" not in site.node_page(node(**(good | change)), PROJECTS, PROV)


def test_node_page_has_seven_questions_in_order_and_dims_small_n():
    html = site.node_page(node(), PROJECTS, PROV)
    qs = ["Can you get in?", "Who is ahead of you?", "Do projects leave after seeing the costs?",
          "Will you be deliverable?", "Will the power be worth anything here?", "Will the land pass intake?",
          "How long, and who gave up?"]
    pos = [html.index(q) for q in qs]
    assert pos == sorted(pos)
    assert html.count("<b>Not public:</b>") >= 4
    assert "3.33" in html and 'class="fact dim"' in html          # the Viejo ratio is shown, and dimmed
    assert "(n=2)" in html
    assert "2032-05-26" in html and "2032-05-26 to 2032-05-26" not in html
    assert "methodology.html" in html


def test_node_page_does_not_dim_a_well_supported_ratio():
    html = site.node_page(node(storage_churn=0.09, churn_n=33, pipeline_storage_mw=3000.0, c15_survival=1.0,
                               c15_n=3, c15_active_mw=801.0, c15_withdrawn_mw=0.0, p2_attrition=0.23, p2_n=35,
                               p2_reached_mw=5954.0), PROJECTS, PROV)
    assert 'class="fact dim"' not in html
    assert "0.09" in html and "(n=33)" in html


def test_node_page_lcr_in_and_outside_render_differently():
    inside = site.node_page(node(lcr_status="in LA Basin", lcr_area="LA Basin", lcr_source="LCT [2026-04-29]"),
                            PROJECTS, PROV)
    outside = site.node_page(node(lcr_status="outside LA Basin", lcr_note="Lugo is out", lcr_source="LCT"),
                             PROJECTS, PROV)
    assert "Local Capacity Area: LA Basin" in inside and 'class="ok"' in inside
    assert "Outside LA Basin local area boundary" in outside and "Lugo is out" in outside


def test_node_page_escapes_hostile_source_text():
    html = site.node_page(node(poi_base='<script>alert(1)</script>', lcr_status="in X", lcr_area="<b>X</b>",
                               lcr_source="s", c16_poi_status="AVAILABLE", c16_poi_note="<img src=x>"),
                          PROJECTS, PROV)
    assert "<script>alert(1)</script>" not in html and "<img src=x>" not in html and "<b>X</b>" not in html


def test_methodology_page_lists_every_metric_and_the_not_public_list():
    html = site.methodology_page(PROV)
    for m, _ in site.METRIC_DEFS:
        assert f"<code>{m}</code>" in html, m
    for what, _ in site.NOT_PUBLIC:
        assert what in html
    assert "Attrition compares regimes" in html and "No composite score" in html
    assert str(site.MIN_N) in html and f"{site.MIN_DENOM_MW:,}" in html


def test_ratio_distinguishes_undefined_from_small_n():
    assert site.ratio(float("nan"), 10, 5000.0) == ("n/a", False, True)
    assert site.ratio(0.5, 2, 5000.0) == ("0.50", True, False)
    assert site.ratio(0.5, 10, 100.0) == ("0.50", True, False)
    assert site.ratio(0.5, 10, 5000.0) == ("0.50", False, False)
    html = site.node_page(node(storage_churn=float("nan"), churn_n=8), PROJECTS, PROV)
    assert 'class="fact undefined"' in html


def test_fact_escapes_its_value_and_markdown_links_cannot_inject_attributes():
    assert "<b>" not in site.fact("x", "<b>1</b>")
    out = site.md_to_html('[x](https://a/"onmouseover="alert(1))')
    assert 'onmouseover="alert' not in out and "onmouseover=&quot;" in out or "<a" not in out


def test_reliance_disclaimer_on_every_page():
    """The reliance line is the boundary between a screening tool and a study. It is not optional
    decoration on one page; it must survive on all of them."""
    pages = [site.node_page(node(), PROJECTS, PROV), site.methodology_page(PROV)]
    for html in pages:
        assert "Screening tool, not engineering advice" in html
        assert "not a licensed PE" in html
        assert "Verify every figure against the source filing" in html
        assert "No warranty of any kind" in html
        assert "Not affiliated with CAISO" in html


def test_reliance_disclaimer_is_escaped():
    assert "&amp;" not in site.RELIANCE  # constant itself is plain text
    html = site.node_page(node(), PROJECTS, PROV)
    assert "<script" not in site.RELIANCE
    assert html.count('class="disclaimer reliance"') == 1


def _site_is_current() -> bool:
    """Skip the built-site guards when site/ predates the code that builds it — a stale build is
    something to rebuild, not a code defect. After `caiso-siting site` these run for real."""
    import os
    if not os.path.isdir("site") or not os.path.exists("site/map.html"):
        return False
    built = os.path.getmtime("site/map.html")
    src = max(os.path.getmtime(f"src/caiso_siting/{m}.py") for m in ("site", "nodes"))
    # A fresh git checkout stamps every file at roughly the same moment and the ordering is
    # arbitrary, so an exact comparison would make this test a coin flip in CI. The tolerance keeps
    # it deterministic there (site/ is committed and built from the committed source) while still
    # skipping locally when the source has genuinely moved on since the last build.
    return built >= src - 120


def test_every_built_page_carries_the_reliance_line():
    """The map is copied verbatim rather than rendered, so it used to be the one shareable page
    with no disclaimer on it at all. Walk the built tree instead of naming pages by hand."""
    import glob
    if not _site_is_current():
        pytest.skip("site/ not built from the current source")
    missing = []
    for f in glob.glob("site/**/*.html", recursive=True):
        if "/vendor/" in f:
            continue
        html = open(f, encoding="utf-8").read()
        if "not engineering advice" not in html:
            missing.append(f)
    assert not missing, f"pages with no reliance disclaimer: {missing[:5]}"


def test_built_map_loads_no_third_party_script():
    if not _site_is_current():
        pytest.skip("site/ not built from the current source")
    html = open("site/map.html", encoding="utf-8").read()
    assert "unpkg.com" not in html, "the vendored-Leaflet rewrite stopped matching"
    assert "vendor/leaflet" in html
    assert "OpenStreetMap contributors, ODbL" in html, "the ODbL attribution the repo promises on every map"
    assert html.count("https://www.openstreetmap.org/copyright") == 2


def test_one_hour_storage_is_not_stated_as_fact():
    html = site.node_page(node(eia_plants=6, eia_nameplate_mw=706.0, eia_storage_mw=147.0, eia_storage_mwh=147.0,
                               eia_storage_1h_mw=147.0), PROJECTS, PROV)
    assert "duration not established" in html
    assert "147 MW / 147 MWh storage" not in html


def test_node_ahead_includes_c16():
    label = "queued ahead of a new request (legacy + C15 + C16)"
    r = node(c15_active_mw=200, c15_active_projects=2)
    r["c16_active_mw"] = 100
    r["c16_active_projects"] = 3
    html = site.node_page(r, PROJECTS, PROV)
    assert site.fact(label, site.mw(600), 6) in html
    assert site.fact(label, site.mw(300), 1) in site.node_page(node(), PROJECTS, PROV)


def test_headline_labels_c15_plus_totals():
    projects = pd.DataFrame()
    projects["report"] = ["PUBLIC", "C15", "C15", "C15"]
    projects["sheet_status"] = ["ACTIVE", "ACTIVE", "ACTIVE", "WITHDRAWN"]
    projects["cluster"] = ["14", "15", "16", "16"]
    projects["net_mw"] = [10, 100, 200, 50]
    result = site.headline(projects)
    assert ("2", "Cluster 15+ active projects") in result
    assert ("300 MW", "Cluster 15+ active MW") in result
    assert ("1 / 50 MW", "Cluster 15+ withdrawn since intake") in result
    


def test_node_page_labels_historical_notice_and_unknown():
    historic = site.node_page(node(c16_poi_status="", c16_poi_note="Historical AVAILABLE: <old>"), PROJECTS, PROV)
    assert "Historical notice, not current availability" in historic
    assert "Historical AVAILABLE: &lt;old&gt;" in historic
    assert "Official Cluster 16 POI statement" not in historic
    unknown = site.node_page(node(c16_poi_status="", c16_poi_note=""), PROJECTS, PROV)
    assert "No current matched Cluster 16 notice" in unknown
    assert "Absence of a notice is not availability" in unknown

def test_lmp_scenario_is_labeled_and_evidence_escaped():
    html = site.node_page(node(lmp_tb4_12mo_mean=42.0, lmp_months=11,
                               lmp_last_month="2026-11", lmp_pnode="<PN>",
                               lmp_mapping_note="<source>"), PROJECTS, PROV)
    assert "$61,320/year" in html
    assert "11 months; last 2026-11" in html
    assert "&lt;PN&gt;" in html and "&lt;source&gt;" in html
    assert "<PN>" not in html and "<source>" not in html
    assert "not a forecast" in html and "chronological constraints" in html
    missing = site.node_page(node(), PROJECTS, PROV)
    assert "Illustrative gross spread scenario" not in missing
    assert "absence does not imply a zero spread" in missing

def test_parcel_summary_match_is_fail_closed_and_labeled(tmp_path):
    record = dict(node_key="DRY LAKE", utility_unambiguous=1, geo_method="override",
                  lat=35.753928, lon=-119.744631)
    content = "# Parcels within 5.0 km of dry_lake (35.75393, -119.74463)\n\n<script>bad</script>"
    content += "\n- nearest parcel 4.44 km, median 4.87 km"
    (tmp_path / "parcels_dry_lake_summary.md").write_text(content)
    match = site.matched_parcel_summaries(pd.DataFrame([record]), tmp_path)
    assert match == {"DRY LAKE": content}
    for change in ({"lat": 35.8}, {"geo_method": "fuzzy"}, {"utility_unambiguous": 0}):
        assert not site.matched_parcel_summaries(pd.DataFrame([record | change]), tmp_path)
    assert not site.matched_parcel_summaries(pd.DataFrame([record, record]), tmp_path)
    assert not site.matched_parcel_summaries(pd.DataFrame([{"node_key": "DRY LAKE"}]), tmp_path)
    html = site.node_page(node(), PROJECTS, PROV, parcel_summary=content)
    assert "Generation and source-data dates are unknown" in html
    assert "not a current screening" in html
    assert "intersecting a 5.0 km buffer around dry_lake" in html
    assert "simple vertex average" in html
    assert "minimum vertex-mean distance 4.44 km" in html
    assert "median vertex-mean distance 4.87 km" in html
    assert "<script>bad</script>" not in html and "&lt;script&gt;bad&lt;/script&gt;" in html
    assert "missing screens do not mean no constraints" in html
    modern = content.replace("# Parcels within 5.0 km of", "# Parcels intersecting a 5.0 km buffer around")
    modern = (modern.replace("nearest parcel ", "minimum vertex-mean distance ")
              .replace("median ", "median vertex-mean distance "))
    (tmp_path / "parcels_dry_lake_summary.md").write_text(modern)
    assert site.matched_parcel_summaries(pd.DataFrame([record]), tmp_path) == {"DRY LAKE": modern}
    html2 = site.node_page(node(), PROJECTS, PROV, parcel_summary=modern)
    assert "median vertex-mean distance 4.87 km" in html2
    assert "median vertex-mean distance vertex-mean distance" not in html2
    (tmp_path / "parcels_dry_lake_summary.md").write_text("# wrong header")
    assert not site.matched_parcel_summaries(pd.DataFrame([record]), tmp_path)


def test_geo_score_is_not_survey_accuracy():
    html = site.node_page(node(), PROJECTS, PROV)
    assert "not probabilities or surveyed accuracy" in html
