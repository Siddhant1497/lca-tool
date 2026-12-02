import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shared'))
from fillkit import Filler
SRC = sys.argv[1] if len(sys.argv) > 1 else 'blank.xlsx'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'sample.xlsx'
F = Filler(SRC)
PI = 'Project Inputs'
F.put(PI, 'Project name', 'SAMPLE DATA – Test Fire Station (illustrative, not a real project)'); F.put(PI, 'IGBC registration ID', 'SAMPLE-SVC-0000'); F.put(PI, 'Developer / owner', 'Sample Municipal Authority')
F.put(PI, 'Project city', 'Pune')
F.setn('SV_Type', 'Fire station'); F.setn('SV_Age', 'New')
F.put(PI, 'Total site area', 4000); F.put(PI, 'Total built-up area (BUA)', 1800, exact=True); F.put(PI, 'Air-conditioned built-up area', 200)
F.put(PI, 'Regularly occupied area (carpet)', 900); F.put(PI, 'Building footprint', 1100); F.put(PI, 'Highest block', 2)
F.setn('AC_RO_Share', 0.15); F.setn('Tenant_Share', 0)
F.grid(PI, 'Building / tower name', [['Fire station', 'Fire station', 1800, 200, 2]])
F.put(PI, 'Four-wheeler parking spaces', 10); F.put(PI, 'Two-wheeler parking spaces', 30)
F.grid(PI, 'Occupant group', [['Fire crew (three shifts)', 'Fire station', 40, 0, 0.9, 'No', None, None, None, None, 0], ['Staff quarters', 'Residential (staff)', 10, 0, 0.5, 'Yes', None, None, None, None, 0],
                              ['Visitors', 'Fire station', 0, 5, 0.6, 'No', None, None, None, None, 0]])
F.grid(PI, "Description (for example 'Central lawn')", [['Main roof', 'Cemented / tiled roof', 900], ['Roof garden', 'Roof garden (100-200 mm)', 200], ['Lawn', 'Turf', 300],
                                                     ['Planting', 'Vegetation', 500], ['Apron and driveway', 'Concrete / paved hardscape', 1800], ['Grass pavers', 'Open-grid / grass pavers', 300]])
F.put(PI, 'Non-roof hardscape in service areas', 100)
# SPD
F.yes_all('SPD MR1 & CR1-2'); F.put('SPD MR1 & CR1-2', 'Oil and grease traps', 'N/A'); F.setn('SPD2_Trees', 36)
F.put('SPD CR3-4', 'Area under tree shade', 300); F.put('SPD CR3-4', 'Open-grid / grass pavers', 300); F.put('SPD CR3-4', 'Hardscape with SRI 29-64', 400)
F.grid('SPD CR3-4', 'Roof finish', [['White china mosaic', 'Low-sloped (below 2:12)', 860, 82]])
F.yes_all('SPD CR3-4'); F.setn('SPD4_Comm', 'Yes'); F.setn('SPD4_Guide', 'Yes')
# WC
sh = 'WC MR1 & CR1'
ws = F.wb[sh]; r = F.find(sh, 'Calendar year')
for i, c in enumerate('CDEFG'):
    ws['%s%d' % (c, r)].value = 2020 + i
vals = [0, 0, 0, 5, 20, 300, 600, 450, 250, 100, 20, 0]
for k in range(12):
    for i, c in enumerate('CDEFG'):
        ws['%s%d' % (c, r + 1 + k)].value = vals[k] * (1 + 0.05 * i)
F.setn('RWH_Prov', 60); F.yes_all(sh); F.put(sh, 'Case B only', 'N/A')
F.grid('WC MR2 & CR2', 'Make and model', [['WC-A', 'WC - full flush', 10, 4.5], ['WC-A', 'WC - half flush', 10, 2.5], ['Ur-A', 'Urinal', 6, 1.0], ['Tap-A', 'Faucet / tap', 14, 3.5],
                                          ['HF-A', 'Health faucet', 10, 4], ['Sh-A', 'Showerhead / hand-held spray', 8, 6]])
F.setn('WC3_Bld', 'Yes'); F.setn('WC3_Proc', 'N/A'); F.yes_all('WC CR3'); F.put('WC CR3', 'Landscape', 'No'); F.put('WC CR3', 'Other major use', 'No')
# EE
F.setn('EE_WWR', 0.22)
F.grid('EE MR1 & CR2', 'Parameter', [[None, 0.30], [None, 3.1], [None, 1.6], [None, 0.45]])
F.setn('EE2_LPD', 0.34); F.setn('EE2_Ctrl', 'Yes'); F.setn('EE2_Unit', 5); F.setn('EE2_VRFMR', 'N/A'); F.setn('EE2_FanStar', 5); F.setn('EE2_Fan5', 0.8); F.setn('EE2_FanDC', 0.1)
F.setn('EE2_HW', 'Yes'); F.setn('EE2_Pump', 'Yes'); F.setn('EE2_Motor', 'No')
F.yes_all('EE CR1')
for lab in ('Skylights', 'Courtyard', 'Light shelves', '75% of external walls', 'Roof garden on 50%', 'Vertical landscaping', 'Passive cooling', 'Corridors exposed', '75% of windows'):
    F.put('EE CR1', lab, 'No')
F.setn('EE3_Total', 160000); F.put('EE CR3-5', 'Solar PV capacity', 12); F.put('EE CR3-5', 'Specific yield', 1450)
F.put('EE CR3-5', 'Total rated power of appliances', 20); F.put('EE CR3-5', 'Rated power of BEE 3-star', 14)
F.setn('EE5_Bld', 'Yes'); F.setn('EE5_Proc', 'N/A'); F.yes_all('EE CR3-5'); F.put('EE CR3-5', 'Ground water pumping', 'No'); F.put('EE CR3-5', 'Other equipment', 'No')
# BMR
F.yes_all('BMR MR1 & CR1-5'); F.put('BMR MR1 & CR1-5', 'Separate bins: medical', 'N/A')
F.grid('BMR MR1 & CR1-5', 'Product (make and model)', [['Fly-ash blocks Y', 'Masonry', 'GreenPro', 'GP-0001'], ['Paint Z', 'Interior paint', 'GreenPro', 'GP-0002']])
F.setn('BMR3_Tech', 'No'); F.setn('BMR3_Mat', 'Yes')
F.put('BMR MR1 & CR1-5', 'Total cost of hard and composite wood', 1500000); F.put('BMR MR1 & CR1-5', 'Of which salvaged', 900000)
F.grid('BMR MR1 & CR1-5', 'Waste stream', [[None, 80, 10, 55], [None, 10, 0, 10], [None, 3, 1, 1], [None, 1, 0, 1], [None, 4, 0, 2], [None, 3, 0, 2], [None, 2, 0, 1]])
# HWB
rows = [['Fire station', 'G', 'Control room', 'Regularly occupied', 60, 1, None, 'Mechanical (AC)', None, None, None, 0.8, None, 'Yes', 'No', 'Yes', 'No', 'No'],
        ['Fire station', 'G', 'Crew room', 'Regularly occupied', 180, 1, None, 'Natural', 24, None, None, 0.85, None, 'Yes', 'No', 'No', 'No', 'No'],
        ['Fire station', '1', 'Offices', 'Regularly occupied', 90, 1, None, 'Natural', 8, None, None, 0.78, None, 'Yes', 'No', 'No', 'No', 'No'],
        ['Fire station', 'G', 'Engine bay', 'Not regularly occupied', 400, 1, None, 'Natural']]
F.grid('Space Register', 'Building / tower', rows)
F.yes_all('HWB MR1-2 & CR1'); F.put('HWB MR1-2 & CR1', 'Spaces above 50 m2', 'Yes')
F.grid('HWB CR2-6', 'Product (make and model)', [['Paint A', 'Paint – flat (mat)', 30], ['Primer B', 'Metallic / anti-corrosive / anti-rust paint', 200], ['Tile adh', 'Ceramic tile adhesive', 50]])
F.setn('HWB2_Paint', 0.97); F.yes_all('HWB CR2-6'); F.setn('HWB4_OK', 'Yes')
F.grid('HWB CR2-6', 'Equipment', [['Split AC', 'R32', 1.1, 'Yes', 0, 675]])
F.put('HWB CR2-6', 'Braille and audio', 'N/A')
# GM & IP
for lab in ('Rainwater harvesting at', 'Sewage treatment plant at', 'Water body', 'Public park', 'Renewable energy at', 'Three basic', 'Other measure approved'):
    F.put('GM & IP', lab, 'No')
F.put('GM & IP', 'Mass plantation', 'Yes')
F.grid('GM & IP', 'Innovation strategy (short name)', [['Wastewater reuse', 'Yes', 'Treated wastewater for 100% of landscaping and flushing']])
F.setn('IP3_Matrix', 'Yes'); F.setn('IP4_AP', 'SAMPLE AP, AP-0000')
F.save(OUT)
print('filled', OUT)
