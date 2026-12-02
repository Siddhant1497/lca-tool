import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shared'))
from fillkit import Filler
SRC = sys.argv[1] if len(sys.argv) > 1 else 'blank.xlsx'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'sample.xlsx'
F = Filler(SRC)
PI = 'Project Inputs'
F.put(PI, 'Project name', 'SAMPLE DATA – Test Factory (illustrative, not a real project)'); F.put(PI, 'IGBC registration ID', 'SAMPLE-FAC-0000'); F.put(PI, 'Developer / owner', 'Sample Manufacturer')
F.put(PI, 'Project city', 'Pune')
F.put(PI, 'Factory type', 'New factory'); F.put(PI, 'Air-conditioning', 'Partly air-conditioned', exact=True); F.put(PI, 'Daylighting building type', 'Single floor')
F.put(PI, 'Total site area', 60000); F.put(PI, 'Total built-up area (BUA)', 22000, exact=True); F.put(PI, 'Air-conditioned built-up area', 4000)
F.put(PI, 'Regularly occupied area (carpet)', 16000); F.put(PI, 'Building footprint', 18000); F.put(PI, 'Highest block', 2); F.put(PI, 'Regular employees in the largest shift', 300)
F.grid(PI, 'Building / tower name', [['Production block', 'Industrial / other', 18000, 1000, 1], ['Admin block', 'Office / business', 4000, 3000, 2]])
F.put(PI, 'Four-wheeler parking spaces', 80); F.put(PI, 'Two-wheeler parking spaces', 300); F.put(PI, 'Visitor parking spaces – four-wheeler', 10); F.put(PI, 'Visitor parking spaces – two-wheeler', 10)
F.grid(PI, 'Occupant group', [['Shop floor (two shifts)', 'Industrial / other', 600, 0, 0.8, 'No', None, None, None, None, 600], ['Admin staff', 'Office / business', 120, 30, 0.6, 'No', None, None, None, None, 120]])
F.grid(PI, "Description (for example 'Central lawn')", [['Production roof', 'Cemented / tiled roof', 18000], ['Admin roof garden', 'Roof garden / podium garden (100-200 mm soil)', 500],
                                                     ['Lawn', 'Turf, flat (0-1% slope)', 2000], ['Planting', 'Vegetation, flat (0-1% slope)', 16000], ['Roads and paving', 'Concrete pavement', 15000],
                                                     ['Grass pavers', 'Open-grid grass pavement', 3500], ['Natural area', 'Vegetation, average (1-3% slope)', 5000]])
F.put(PI, 'Roof area excluded', 500); F.put(PI, 'Non-roof hardscape in service areas', 1000); F.put(PI, 'Existing landscape retained', 0)
# SSP
F.yes_all('SSP MR1-2')
F.setn('SSP1_Dist', 1500)
F.grid('SSP CR1-2', 'Amenity', [[None, 'Bank', 800, 'Yes'], [None, 'Clinic', 1500, 'Yes'], [None, 'Pharmacy', 1600, 'Yes'], [None, 'Courier', 1900, 'Yes']], nth=1)
F.grid('SSP CR1-2', 'Amenity', [[None, 'Ground floor', '20 persons', 'Yes'], [None, None, None, 'No'], [None, 'Change rooms', '600', 'Yes'], [None, 'Canteen block', '300 seats', 'Yes']], nth=2)
F.grid('SSP CR3-4', 'Roof finish', [['Metal roof with cool coating', 'Steep-sloped (above 2:12)', 14000, 60]])
F.put('SSP CR3-4', 'Area under tree shade', 3000); F.put('SSP CR3-4', 'Open-grid pavers', 3500); F.put('SSP CR3-4', 'Hardscape with SRI 29-64', 5000)
F.put('SSP CR5-8', 'Option 1: parking spaces with EV charging', 85); F.put('SSP CR5-8', 'Option 2: eco-friendly', 'Yes'); F.put('SSP CR5-8', 'Option 2: agreement period', 3)
F.yes_all('SSP CR5-8'); F.put('SSP CR5-8', 'At least two outreach', 'No')
F.setn('SSP7_Up', 0.0); F.setn('SSP7_LPD', 0.32)
# WC
sh = 'WC MR1 & CR3'
ws = F.wb[sh]; r = F.find(sh, 'Calendar year')
for i, c in enumerate('CDEFG'):
    ws['%s%d' % (c, r)].value = 2020 + i
vals = [0, 0, 0, 5, 20, 300, 600, 450, 250, 100, 20, 0]
for k in range(12):
    for i, c in enumerate('CDEFG'):
        ws['%s%d' % (c, r + 1 + k)].value = vals[k] * (1 + 0.05 * i)
F.grid(sh, 'Element', [['Tank', 2, 400], ['Pits', 30, 25], ['Trench', 10, 15]])
F.put(sh, 'Infiltration rate', 15); F.put(sh, 'Infiltration area', 1500); F.yes_all(sh); F.put(sh, 'Case B only', 'N/A')
F.grid('WC MR2 & CR6', 'Make and model', [['WC-A', 'WC - full flush', 60, 4.8], ['WC-A', 'WC - half flush', 60, 2.8], ['Ur-A', 'Urinal', 40, 1.5], ['Tap-A', 'Faucet / tap', 120, 4],
                                          ['HF-A', 'Health faucet', 60, 4], ['Sh-A', 'Showerhead / hand-held spray', 30, 7]])
F.put('WC CR1-2', 'Area with drought-tolerant', 15000); F.put('WC CR1-2', 'Steepest turf slope', 0.02); F.yes_all('WC CR1-2'); F.put('WC CR1-2', 'Other innovative', 'No')
F.setn('WC4_Gen', 60); F.setn('WC4_Cap', 70); F.put('WC CR4-5', 'Treated water meets', 'Yes')
F.grid('WC CR4-5', 'Water use / source', [['Municipal supply', 15000, 'Yes'], ['Borewell', 5000, 'Yes'], ['Treated water', 12000, 'Yes'], ['Process top-up', 1500, 'No']])
F.setn('WC7_Days', 300); F.put('WC CR7', 'Process water', 4000); F.put('WC CR7', 'Cooling-tower make-up', 3000)
F.put('WC CR7', 'Treated wastewater reused', 12000); F.put('WC CR7', 'Captured rainwater used', 2000)
# EE
F.yes_all('EE MR1 & CR1')
F.grid('EE MR1 & CR1', 'Equipment / refrigerant', [['VRF R410A (admin)', 10, 45, 14, 0, 2088], ['Split R32', 20, 5.2, 1.0, 0, 675]])
F.setn('EE_WWR', 0.25)
F.grid('EE MR2 & CR2', 'Parameter', [[None, 0.55], [None, 0.7], [None, 0.28], [None, 0.9], [None, 1.4], [None, 0.38]])
F.setn('EE_LPDMR', 0.35); F.setn('EE2_LPDRed', 0.32); F.setn('EE2_Ctrl', 0.6)
F.put('EE MR2 & CR2', 'Unitary / split up to 10.5 kWr', 5); F.put('EE MR2 & CR2', 'Above 10.5 kWr air-cooled', 3.2)
F.put('EE MR2 & CR2', 'HVAC case', 'Case B – other / non-conditioned'); F.setn('EE2_ACStar', 5); F.put('EE MR2 & CR2', 'Case B: HVLS fans', 'Yes'); F.put('EE MR2 & CR2', 'Case B: evaporative', 'Yes')
for lab in ('Desiccant', 'Radiant', 'Solar air', 'Ground-source', 'Trigeneration'):
    F.put('EE MR2 & CR2', lab, 'No')
F.put('EE MR2 & CR2', 'Adiabatic cooling', 'Yes')
F.yes_all('EE MR3')
F.setn('EE3_Total', 1500000); F.put('EE CR3-5', 'On-site solar PV capacity', 500); F.put('EE CR3-5', 'Specific yield', 1450); F.setn('EE3_Off', 0)
F.setn('EE4_DGShare', 0.1)
F.yes_all('EE CR3-5'); F.put('EE CR3-5', 'BTU meter', 'No'); F.put('EE CR3-5', 'Any other end use', 'No')
# MR
F.yes_all('MR MR1 & CR2'); F.put('MR MR1 & CR2', 'Separate bins for medical', 'N/A')
F.put('MR MR1 & CR2', 'Food waste generated', 120); F.put('MR MR1 & CR2', 'Food waste treated', 100); F.put('MR MR1 & CR2', 'Garden waste generated', 80); F.put('MR MR1 & CR2', 'Garden waste treated', 40)
F.setn('MR1_Policy', 'Yes')
F.grid('Material Register', 'Material / BOQ group', [
    ['Structural steel', 'Civil', 300000000, None, None, 'Yes', 'No', 0.30, 250, None, 'No', 'No'],
    ['Ready-mix concrete', 'Civil', 200000000, None, None, 'No', 'No', 0.10, 30, None, 'No', 'No'],
    ['Fly-ash bricks', 'Civil', 40000000, None, None, 'Yes', 'No', 0.50, 60, None, 'No', 'No'],
    ['Metal roofing and cladding', 'Civil', 80000000, None, None, 'No', 'No', 0.20, 700, None, 'No', 'No'],
    ['Doors and frames (wood)', 'Interior', 10000000, None, None, 'No', 'No', 0, 600, None, 'Yes', 'Yes'],
    ['Flooring (industrial)', 'Civil', 50000000, None, None, 'No', 'No', 0.05, 350, None, 'No', 'No'],
    ['Salvaged steel racks', 'Interior', 6000000, None, None, 'No', 'Yes', 0, 20, None, 'No', 'No'],
    ['Process equipment', 'Excluded', 500000000]])
F.grid('MR CR1 & CR3', 'Waste stream', [[None, 800, 200, 600], [None, 120, 0, 118], [None, 20, 5, 12], [None, 10, 0, 9], [None, 40, 0, 30], [None, 30, 10, 15], [None, 10, 0, 5], [None, 30, 0, 15]])
# IEQ
rows = [['Production block', 'G', 'Assembly hall', 'Regularly occupied', 12000, 1, None, 'Natural', 500, None, None, 0.55, None, 'Yes', 'No', 'No', 'Yes', 'Yes'],
        ['Production block', 'G', 'Quality lab', 'Regularly occupied', 1000, 1, None, 'Mechanical (AC)', None, None, None, 0.40, None, 'Yes', 'No', 'Yes', 'Yes', 'Yes'],
        ['Admin block', '1-2', 'Offices (typical floor)', 'Regularly occupied', 1500, 2, None, 'Mechanical (AC)', None, None, None, 0.45, None, 'Yes', 'Yes', 'Yes', 'Yes', 'Yes'],
        ['Production block', 'G', 'Stores', 'Not regularly occupied', 2000, 1, None, 'Natural']]
F.grid('Space Register', 'Building / tower', rows)
F.yes_all('IEQ MR1-3'); F.put('IEQ MR1-3', 'Outdoor smoking areas', 'N/A'); F.put('IEQ MR1-3', 'Smoking rooms', 'N/A'); F.put('IEQ MR1-3', 'Ventilation rates to NBC', 'N/A')
F.setn('IEQ1_AC', 0.30); F.setn('IEQ1_NV', 0.042)
F.put('IEQ CR1-2', 'Route', 'Forced ventilation'); F.put('IEQ CR1-2', 'Forced route: air changes', 6); F.put('IEQ CR1-2', 'Forced route: days', 5)
F.grid('IEQ CR3-5', 'Product (make and model)', [['Paint A', 'Paint – non-flat (glossy)', 40], ['Paint B', 'Paint – flat (mat)', 30], ['Primer', 'Anti-corrosive / anti-rust paint', 200],
                                                ['Tile adhesive', 'Ceramic tile adhesive', 50], ['Duct adhesive', 'HVAC duct insulation adhesive', 300]])
F.setn('IEQ3_PaintPct', 1.0); F.yes_all('IEQ CR3-5')
F.setn('IEQ5_N', 40); F.setn('IEQ5_Ok', 34); F.put('IEQ CR3-5', 'Option 2: CO2 sensors', 'Yes')
F.setn('IEQ7_Games', 3); F.setn('IEQ7_Cap', 20)
# ID
F.grid('ID', 'Innovation strategy (short name)', [['Process heat recovery', 'Yes', 'Waste heat from compressors used for process water heating']])
F.grid('ID', 'Base credit claimed for exemplary performance', [['WC CR7 – Alternative water sources', 'Yes']])
F.put('ID', 'Principal participant', 'SAMPLE AP'); F.put('ID', 'IGBC AP certificate number', 'AP-0000')
F.save(OUT)
print('filled', OUT)
