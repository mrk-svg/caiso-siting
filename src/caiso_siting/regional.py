"""A small, explicitly dated selection from the ISO transmission plan."""

from html import escape

PLAN = "https://stakeholdercenter.caiso.com/InitiativeDocuments/updated-board-approved-2025-2026-transmission-plan.pdf"
ROWS = (
    ("Greater Bay Area", "Tesla-Trimble-Metcalf 230 kV corridor expansion",
     "To supply the south Greater Bay Area", "Listed among recommended projects"),
    ("East of Pisgah", "Trout Canyon-Lugo 500 kV line",
     "To access resources in the East of Pisgah area", "Listed among recommended projects"),
    ("Path 15", "Gates-Los Banos #3 500 kV line series compensation",
     "To address congestion on Path 15", "Listed among recommended projects"),
    ("Path 15", "Windhub-Tesla 500 kV line",
     "Need identified to address congestion on the Path 15 corridor",
     "Further technical assessment in the next planning cycle before recommending approval"),
)


def transmission_body() -> str:
    """Return a partial plan-context table, not node-level eligibility."""
    rows = "".join("<tr>" + "".join(f"<td>{escape(value)}</td>" for value in row) + "</tr>" for row in ROWS)
    return f'''<h1>Regional transmission plan context</h1>
<p>Selected examples only, not a complete inventory. Source: <a href="{PLAN}#page=11">
CAISO updated Board-approved 2025-2026 Transmission Plan, August 27, 2026, page 5 (PDF page 11)</a>.
The plan describes needs and recommendations at that date; it is not a live construction-status feed.</p>
<p>These are regional planning statements, not available POI capacity,
deliverability or a node-specific connection decision.
No project-to-node link is inferred. Consult the plan and current CAISO/PTO material before use.</p>
<style>.plan-table {{width:100%;table-layout:fixed;min-width:700px}}
.plan-table th,.plan-table td {{white-space:normal;overflow:visible;text-overflow:clip;overflow-wrap:anywhere}}</style>
<div style="overflow-x:auto"><table class="plan-table"><thead><tr><th>Area in plan</th><th>Project/alternative</th>
<th>Purpose described in plan</th><th>Plan wording</th></tr></thead><tbody>{rows}</tbody></table></div>'''
