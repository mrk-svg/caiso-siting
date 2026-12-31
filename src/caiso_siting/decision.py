"""Static, browser-local node comparison and latest queue-change watch."""
import math
from html import escape

import pandas as pd


def _value(v):
    if v is None or pd.isna(v) or str(v).strip() == "":
        return "Unknown"
    return str(v)


def _number(v, digits=0):
    try:
        n = float(v)
        return f"{n:,.{digits}f}" if math.isfinite(n) else "Unknown"
    except (TypeError, ValueError):
        return "Unknown"


def comparison_body(nodes, slugs, period, changes):
    """Escaped static rows; selections stay on this browser, not a server."""
    h = lambda v: escape(str(v), quote=True)
    counts = nodes["node_key"].value_counts(dropna=False)
    rows = []
    for _, r in nodes.iterrows():
        key = _value(r.get("node_key"))
        utility = _value(r.get("utility"))
        eligible = (key != "Unknown" and utility != "Unknown" and counts.get(key, 0) == 1
                    and str(r.get("utility_unambiguous", "")) in ("1", "1.0", "True"))
        identity = key + "|" + utility
        name = h(_value(r.get("poi_base", key)))
        if key in slugs:
            name = f'<a href="nodes/{h(slugs[key])}.html">{name}</a>'
        if period is None:
            watch = "Comparison unavailable: two valid snapshots are required."
        elif not eligible:
            watch = "Not linked: node or utility is ambiguous."
        elif not changes.get(key):
            watch = "No linked events; not proof of no change."
        else:
            items = "".join(
                f"<li>{h(e['change'])}: {h(e['project'])} {h(e['detail'])} "
                f"({h(e['role'])})</li>" for e in changes[key]
            )
            watch = f"<details><summary>{len(changes[key])} linked events</summary><ul>{items}</ul></details>"
        rows.append(
            f'<tr data-search="{h(key + " " + utility + " " + _value(r.get("county")))}">'
            f'<td><input class="pick" type="checkbox" value="{h(identity)}" '
            f'aria-label="Select {h(key)}"></td><td>{name}<br><small>{h(utility)} '
            f'{h(_value(r.get("county")))}</small></td>'
            f'<td>{_number(r.get("pipeline_mw"))}</td><td>{_number(r.get("operating_mw"))}</td>'
            f'<td>{h(_value(r.get("geo_method")))}</td>'
            f'<td>{h(_value(r.get("c16_poi_status")))}</td>'
            f'<td>{_number(r.get("lmp_tb4_12mo_mean"), 2)}</td><td>{watch}</td></tr>'
        )
    dates = h(period) if period else "Unavailable"
    return f"""<h1>Compare &amp; watch nodes</h1>
<p>Select rows, then show selected only. Selections are stored in this browser, not sent or synced.
If a node identity changes or disappears, it may no longer appear. Clearing browser data removes the list.</p>
<p>Latest CAISO queue snapshots: <b>{dates}</b>. Events are matched only by exact normalized node and
unambiguous utility.
They compare keyed queue records, not proof of real-world additions or removals.
Unkeyed and unmatched records are omitted; duplicate keys may already have been collapsed in snapshots.
This is not an alert service.
Values are screening indicators, not POI availability or a connection decision. See node pages for provenance.</p>
<label>Search node, utility or county <input id="search" type="search"></label>
<label><input id="selected" type="checkbox"> Show selected only</label>
<button id="clear-picks" type="button">Clear selections</button>
<span id="pick-count"></span><p id="storage-status"></p>
<style>.compare-table {{width:100%;table-layout:fixed;min-width:700px}}
.compare-table th,.compare-table td {{white-space:normal;overflow:visible;text-overflow:clip;
overflow-wrap:anywhere}}</style>
<div style="overflow-x:auto"><table class="compare-table"><thead><tr><th>Select</th><th>Node / utility / county</th>
<th>Pipeline MW</th><th>Operating MW</th><th>Location method</th><th>C16 current statement</th>
<th>TB4 mean $/MWh</th><th>Linked queue events</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
<script>
(() => {{
  const rows = [...document.querySelectorAll('tr[data-search]')];
  const search = document.getElementById('search'), selected = document.getElementById('selected');
  const count = document.getElementById('pick-count'), status = document.getElementById('storage-status');
  let saved = [];
  try {{ const x = JSON.parse(localStorage.getItem('caiso-watch-v1') || '[]'); if (Array.isArray(x)) saved = x; }}
  catch (_) {{ status.textContent = 'Browser storage unavailable; selections last only for this page.'; }}
  rows.forEach(r => {{ const c = r.querySelector('.pick'); c.checked = saved.includes(c.value); }});
  function update() {{
    let n = 0;
    rows.forEach(r => {{
      const c = r.querySelector('.pick'); if (c.checked) n++;
      r.hidden = (selected.checked && !c.checked) ||
       !r.dataset.search.toLowerCase().includes(search.value.toLowerCase());
    }});
    count.textContent = n + ' selected';
  }}
  function save() {{
    try {{ localStorage.setItem('caiso-watch-v1', JSON.stringify(rows.map(r => r.querySelector('.pick'))
      .filter(c => c.checked).map(c => c.value))); }}
    catch (_) {{ status.textContent = 'Browser storage unavailable; selections last only for this page.'; }}
    update();
  }}
  rows.forEach(r => r.querySelector('.pick').addEventListener('change', save));
  search.addEventListener('input', update); selected.addEventListener('change', update);
  document.getElementById('clear-picks').addEventListener('click', () => {{
    rows.forEach(r => r.querySelector('.pick').checked = false); save();
  }});
  update();
}})();
</script>"""
