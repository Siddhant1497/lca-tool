"""Writes illustrative EnergyPlus tabular reports (HTML, same layout as eplustbl.htm) for a 10,000 m2 office:
a baseline and two parametric runs. Fictional numbers for trying the cost-benefit import; not a real project."""
import pathlib
OUT = pathlib.Path(__file__).resolve().parent.parent / 'docs' / 'samples'
USES = ['Heating', 'Cooling', 'Interior Lighting', 'Exterior Lighting', 'Interior Equipment', 'Exterior Equipment', 'Fans', 'Pumps',
        'Heat Rejection', 'Humidification', 'Heat Recovery', 'Water Systems', 'Refrigeration', 'Generators']
BASE = {'Cooling': 520000, 'Interior Lighting': 285000, 'Exterior Lighting': 18000, 'Interior Equipment': 410000, 'Fans': 165000,
        'Pumps': 62000, 'Heat Rejection': 38000, 'Water Systems': 12000}
RUNS = {
  'baseline': ('Baseline (ASHRAE 90.1 App. G / ECSBC)', BASE, 1450.0),
  'run1_glazing': ('Run 1: DGU low-e glazing (SHGC 0.25)', {**BASE, 'Cooling': 452000, 'Fans': 150000, 'Pumps': 57000, 'Heat Rejection': 33000}, 1320.0),
  'run2_chiller': ('Run 2: 5-star centrifugal chiller plant', {**BASE, 'Cooling': 405000, 'Pumps': 52000, 'Heat Rejection': 31000}, 1365.0),
}
def table(head, rows):
  h = '  <tr>\n    <td></td>\n' + ''.join(f'    <td align="right">{c}</td>\n' for c in head) + '  </tr>\n'
  b = ''.join('  <tr>\n    <td align="right">' + r[0] + '</td>\n' + ''.join(f'    <td align="right">{v:>14.2f}</td>\n' for v in r[1:]) + '  </tr>\n' for r in rows)
  return '<table border="1" cellpadding="4" cellspacing="0">\n' + h + b + '</table>\n'
for key, (title, eu, peak) in RUNS.items():
  gas = {'Heating': 0.0, 'Water Systems': 0.0}
  rows = [[u, eu.get(u, 0.0), gas.get(u, 0.0), 0.0] for u in USES]
  rows.append(['Total End Uses', sum(eu.values()), 0.0, 0.0])
  drows = [[u, (eu.get(u, 0.0) / 2500.0) * 1000.0, 0.0] for u in USES] + [['Total End Uses', peak * 1000.0, 0.0]]
  html = f"""<!DOCTYPE html PUBLIC "-//W3C//DTD HTML 4.0 Transitional//EN">
<html>
<head><title> SAMPLE OFFICE 10000 M2 (illustrative, not a real project) {title}</title></head>
<body>
<p><a href="#toc" style="float: right">Table of Contents</a></p>
<p>Program Version:<b>EnergyPlus, Version 24.2.0</b></p>
<p>Building: <b>SAMPLE OFFICE - {title}</b></p>
<hr>
<p>Report:<b> Annual Building Utility Performance Summary</b></p>
<p>For:<b> Entire Facility</b></p>
<b>Building Area</b><br><br>
{table(['Area [m2]'], [['Total Building Area', 10000.0], ['Net Conditioned Building Area', 9200.0]])}
<b>End Uses</b><br><br>
{table(['Electricity [kWh]', 'Natural Gas [kWh]', 'Water [m3]'], rows)}
<hr>
<p>Report:<b> Demand End Use Components Summary</b></p>
<p>For:<b> Entire Facility</b></p>
<b>End Uses</b><br><br>
{table(['Electricity [W]', 'Natural Gas [W]'], drows)}
</body>
</html>
"""
  (OUT / f'EnergyPlus_{key}_SAMPLE.htm').write_text(html)
  print('wrote', key, sum(eu.values()))
