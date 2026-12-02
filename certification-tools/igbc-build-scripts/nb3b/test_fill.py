import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shared'))
from fillkit import Filler
SRC = sys.argv[1] if len(sys.argv) > 1 else 'blank.xlsx'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'sample.xlsx'
F = Filler(SRC)
PI = 'Project Inputs'
F.put(PI, 'Project name', 'SAMPLE DATA – Test Tower V3 (illustrative, not a real project)'); F.put(PI, 'IGBC registration ID', 'SAMPLE-V3-0000'); F.put(PI, 'Developer', 'Sample Developer')
F.put(PI, 'Project city', 'Pune')
F.put(PI, 'Occupancy type', 'Owner-occupied'); F.put(PI, 'Share of built-up area occupied by the owner', 0.9); F.put(PI, 'Air-conditioning', 'Air-conditioned', exact=True)
F.put(PI, 'Total site area', 10000); F.put(PI, 'Total built-up area (BUA)', 40000, exact=True); F.put(PI, 'Air-conditioned built-up area', 36000)
F.put(PI, 'Regularly occupied area (carpet)', 28000); F.put(PI, 'Building footprint', 3000); F.put(PI, 'Highest block', 12)
F.grid(PI, 'Building / tower name', [['Tower A', 'Office / business', 24000, 22000, 12], ['Tower B', 'Office / business', 16000, 14000, 10]])
F.put(PI, 'Four-wheeler parking spaces', 300); F.put(PI, 'Two-wheeler parking spaces', 200); F.put(PI, 'Visitor parking spaces – four-wheeler', 20); F.put(PI, 'Visitor parking spaces – two-wheeler', 20)
F.grid(PI, 'Occupant group', [['Office floors', 'Office / business', 2000, 200, 0.5, 'No', None, None, None, None, 0], ['Retail', 'Retail / mall', 300, 500, 0.5, 'No', None, None, None, None, 0]])
F.grid(PI, "Description (for example 'Central lawn')", [['Roof', 'Cemented / tiled roof', 3000], ['Podium garden', 'Roof garden / podium garden (100-200 mm soil)', 500], ['Lawn', 'Turf, flat (0-1% slope)', 1000],
                                                     ['Planting', 'Vegetation, average (1-3% slope)', 3000], ['Paving', 'Concrete pavement', 2000], ['Grass pavers', 'Open-grid grass pavement', 500]])
F.put(PI, 'Roof area excluded', 200); F.put(PI, 'Non-roof hardscape in service areas', 100); F.put(PI, 'Vertical greenery', 100); F.put(PI, 'Existing landscape retained', 1200)
# SA
F.setn('SA1_Meet', 4); F.yes_all('SA CR1-3')
F.setn('SA2_Topo', 0.12); F.setn('SA2_Trees', 0.8); F.put('SA CR1-3', 'All water bodies', 'N/A')
F.put('SA CR1-3', 'Site slope is 25%', 'No'); F.put('SA CR1-3', 'Skylights meet', 'N/A'); F.put('SA CR1-3', 'Passive cooling', 'Yes'); F.put('SA CR1-3', 'Other passive measures', 'No')
F.put('SA CR1-3', 'Exterior openings shaded', 0.85)
# SSP
for s in ('SSP MR1-2', 'SSP CR8-11'):
    F.yes_all(s)
for lab in ('Case A (owner): green', 'Case A (owner): renovation'):
    F.put('SSP CR8-11', lab, 'Yes')
for lab in ('Case B (tenant): design', 'Case B (tenant): post', 'Case B (tenant): renovation'):
    F.put('SSP CR8-11', lab, 'N/A')
F.grid('SSP CR1-3', 'Amenity (13 allowed)', [[None, 'ATM', 300, 'Yes'], [None, 'Clinic', 500, 'Yes'], [None, 'School', 900, 'Yes'], [None, 'Grocery', 200, 'Yes'], [None, None, None, None],
                                            [None, 'Park', 100, 'Yes'], [None, 'Pharmacy', 400, 'Yes'], [None, 'Post', 600, 'Yes'], [None, 'Cafe', 250, 'Yes']])
F.setn('SSP2_Dist', 700); F.put('SSP CR1-3', 'Option 2: parking spaces with low-emitting', 30)
F.put('SSP CR4-5', 'Case A: existing fully grown trees', 40); F.put('SSP CR4-5', 'Case A: preserved or transplanted', 32); F.setn('SSP5_Trees', 40)
F.put('SSP CR6-7', 'Area under tree shade', 500); F.put('SSP CR6-7', 'Open-grid / grass pavers', 500); F.put('SSP CR6-7', 'Hardscape with SRI 29-64', 600)
F.grid('SSP CR6-7', 'Roof finish', [['Cool roof tiles', 'Low-sloped (up to 2:12)', 2700, 85]])
F.setn('SSP8_LPD', 0.32); F.put('SSP CR8-11', 'Option 1: highest share', 0.03)
F.setn('SSP9_Prov', 4); F.setn('SSP10_Workers', 250); F.put('SSP CR8-11', 'Of which women', 40); F.put('SSP CR8-11', 'Toilet seats provided', 6); F.put('SSP CR8-11', 'Urinals provided', 5)
F.put('SSP CR8-11', 'Crèche (N/A', 'N/A')
# WC
sh = 'WC MR1 & CR3'
ws = F.wb[sh]; r = F.find(sh, 'Calendar year')
for i, c in enumerate('CDEFG'):
    ws['%s%d' % (c, r)].value = 2020 + i
vals = [0, 0, 0, 5, 20, 300, 600, 450, 250, 100, 20, 0]
for k in range(12):
    for i, c in enumerate('CDEFG'):
        ws['%s%d' % (c, r + 1 + k)].value = vals[k] * (1 + 0.05 * i)
F.grid(sh, 'Element', [['Tank', 2, 150], ['Pits', 10, 20], ['Trench', 5, 10]])
F.put(sh, 'Infiltration rate', 15); F.put(sh, 'Infiltration area', 400); F.yes_all(sh); F.put(sh, 'Ground water table shallower', 'N/A')
F.grid('WC MR2 & CR4', 'Make and model', [['WC-A', 'WC - full flush', 100, 4.8], ['WC-A', 'WC - half flush', 100, 2.8], ['Ur-A', 'Urinal', 60, 1.8], ['Tap-A', 'Faucet / tap', 250, 4.5],
                                          ['HF-A', 'Health faucet', 100, 4.5], ['Sh-A', 'Showerhead / hand-held spray', 20, 7]])
F.put('WC CR1-2', 'Area with drought-tolerant', 2500); F.put('WC CR1-2', 'Steepest turf slope', 0.05); F.yes_all('WC CR1-2')
F.put('WC CR1-2', 'Pressure-regulating', 'No'); F.put('WC CR1-2', 'Other innovative', 'No')
F.setn('WC5_Gen', 90); F.setn('WC5_Cap', 100); F.put('WC CR5', 'Treated water meets', 'Yes'); F.setn('WC5_CT', 20)
F.put('WC CR5', 'Treated wastewater used', 30); F.put('WC CR5', 'Captured rainwater used', 5)
F.yes_all('WC CR6'); F.put('WC CR6', 'Other (describe)', 'No'); F.put('WC CR6', 'Tenant-level', 'N/A')
# EE
F.yes_all('EE MR1 & CR1')
F.grid('EE MR1 & CR1', 'Equipment / refrigerant', [['Chiller R134a', 2, 1055, 350, 0, 1430], ['VRF R410A', 20, 28, 9, 0, 2088], ['Split R32 (small)', 10, 3.5, 0.2, 0, 675]])
F.grid('EE MR2 & CR2', 'Building', [[None, 30000000, 22000000], [None, 20000000, 15000000]])
F.yes_all('EE MR2 & CR2'); F.put('EE MR2 & CR2', 'Tenant-occupied: lease', 'N/A')
F.yes_all('EE MR3 & CR5')
F.setn('EE3_TotE', 3900000); F.put('EE CR3-4', 'Solar PV capacity', 100); F.put('EE CR3-4', 'Specific yield', 1450); F.setn('EE4_REC', 1000000)
F.yes_all('EE CR6'); F.put('EE CR6', 'BTU meter', 'No'); F.put('EE CR6', 'Other (describe)', 'No'); F.put('EE CR6', 'Commitment to share', 'Yes')
# BMR
F.yes_all('BMR MR1 & CR2'); F.put('BMR MR1 & CR2', 'Separate bins: medical', 'N/A'); F.put('BMR MR1 & CR2', 'On-site treatment capacity', 240)
F.grid('Material Register', 'Product (make and model)', [['AAC blocks', 'Passive', 'GreenPro'], ['Glazing', 'Passive', 'GreenPro'], ['Paint', 'Passive', 'GreenPro'], ['Pumps', 'Active', 'GreenPro']])
F.grid('Material Register', 'Material / BOQ group', [
    ['Reinforcement steel', 'Civil', 150000000, None, None, None, 0.25, 250, None, 'No', 'No'],
    ['Ready-mix concrete', 'Civil', 200000000, None, None, None, 0.10, 30, None, 'No', 'No'],
    ['AAC blocks', 'Civil', 40000000, None, None, None, 0.40, 120, None, 'No', 'No'],
    ['Glazing', 'Civil', 60000000, None, None, None, 0, 900, None, 'No', 'No'],
    ['Doors and frames (wood)', 'Interior', 20000000, None, None, None, 0, 600, None, 'Yes', 'Yes'],
    ['Flooring tiles', 'Interior', 30000000, None, None, None, 0.05, 350, None, 'No', 'No'],
    ['Salvaged bricks', 'Civil', 5000000, None, None, 'Yes', 0, 20, None, 'No', 'No'],
    ['HVAC equipment', 'Excluded', 120000000]])
F.grid('BMR CR3-4', 'Waste stream', [[None, 500, 100, 330], [None, 60, 0, 55], [None, 20, 5, 10], [None, 10, 0, 8], [None, 30, 0, 20], [None, 40, 10, 25], [None, 15, 0, 5], [None, 25, 0, 10]])
# IEQ
rows = []
for t, n in (('Tower A', 12), ('Tower B', 10)):
    rows.append([t, 'Typical', 'Open office (typical floor)', 'Regularly occupied', 1000 * (1.6 if t == 'Tower A' else 1.2), n, None, 'Mechanical (AC)', None, None, None, 0.80 if t == 'Tower A' else 0.78, None, 'Yes', 'Yes', 'Yes', 'Yes', 'Yes'])
rows.append(['Tower A', 'G', 'Cafeteria', 'Regularly occupied', 400, 1, None, 'Natural', 60, None, None, 0.9, None, 'Yes', 'No', 'Yes', 'Yes', 'Yes'])
rows.append(['Tower B', 'G', 'Store', 'Not regularly occupied', 100, 1, None, 'Natural'])
F.grid('Space Register', 'Building / tower', rows)
F.yes_all('IEQ MR1-2'); F.put('IEQ MR1-2', 'Tenant AC in tenant scope', 'N/A'); F.put('IEQ MR1-2', 'Case B: outdoor smoking', 'N/A'); F.put('IEQ MR1-2', 'Case C: smoking rooms', 'N/A')
F.put('IEQ CR1-4', 'CO2 sensors in all', 'Yes'); F.yes_all('IEQ CR1-4'); F.put('IEQ CR1-4', 'UV lamps', 'No')
F.grid('IEQ CR5', 'Product (make and model)', [['Paint A', 'Paint – non-flat', 40], ['Paint B', 'Paint – flat', 30], ['Seal A', 'Glazing adhesive', 60], ['Tile adh', 'Ceramic tile adhesive', 50]])
F.put('IEQ CR5', 'Interior wall and ceiling area painted', 0.97); F.put('IEQ CR5', 'Carpets', 'N/A'); F.put('IEQ CR5', 'Composite wood', 'Yes'); F.put('IEQ CR5', 'New wood furniture', 'No')
F.put('IEQ CR6-8', 'Occupants the facilities', 150); F.put('IEQ CR6-8', 'Sampling points tested', 14)
F.grid('IEQ CR6-8', 'Parameter', [[None, 20], [None, 35], [None, 300], [None, None], [None, 3]]); F.put('IEQ CR6-8', 'CO above outdoor', 1); F.yes_all('IEQ CR6-8')
# ID
F.grid('ID', 'Innovation strategy (short name)', [['Smart parking', 'Yes', 'Smart parking for 30% of spaces']])
F.grid('ID', 'Base credit claimed for exemplary performance', [['SSP CR7 – Heat island, roof', 'Yes']])
F.put('ID', 'Baseline steel', 2600); F.put('ID', 'Design steel', 2450); F.put('ID', 'Baseline cement', 9000); F.put('ID', 'Design cement', 8500)
F.put('ID', 'Baseline potable water', 10000); F.put('ID', 'Potable water used', 8800); F.put('ID', 'Treated wastewater quality', 'Yes')
F.put('ID', 'Principal participant', 'SAMPLE AP'); F.put('ID', 'IGBC AP certificate number', 'AP-0000')
F.save(OUT)
print('filled', OUT)
