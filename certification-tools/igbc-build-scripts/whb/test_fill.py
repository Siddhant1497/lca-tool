import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shared'))
from fillkit import Filler
SRC = sys.argv[1] if len(sys.argv) > 1 else 'blank.xlsx'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'sample.xlsx'
F = Filler(SRC)
PI = 'Project Inputs'
F.put(PI, 'Project name', 'SAMPLE DATA – Test Warehouse (illustrative, not a real project)'); F.put(PI, 'IGBC registration ID', 'SAMPLE-LPW-0000'); F.put(PI, 'Developer / owner', 'Sample Logistics Operator')
F.put(PI, 'Project city', 'Pune')
F.setn('WH_Category', 'Warehouse (up to 3 warehouses)'); F.setn('WH_Occ', 'Owner-occupied'); F.setn('WH_Type', 'New')
F.put(PI, 'Total site area', 80000); F.put(PI, 'Total built-up area (BUA)', 42000, exact=True); F.put(PI, 'Air-conditioned built-up area', 2000)
F.put(PI, 'Regularly occupied area (carpet)', 38000); F.put(PI, 'Building footprint', 40000); F.put(PI, 'Highest block', 1)
F.setn('WH_Storage', 36000); F.setn('WH_Docks', 40); F.setn('WH_SvcPark', 50); F.setn('WH_TrucksDay', 80)
F.grid(PI, 'Building / tower name', [['Warehouse A', 'Warehouse / storage', 24000, 1000, 1], ['Warehouse B', 'Warehouse / storage', 18000, 1000, 1]])
F.put(PI, 'Four-wheeler parking spaces', 40); F.put(PI, 'Two-wheeler parking spaces', 200); F.put(PI, 'Visitor parking spaces – four-wheeler', 10); F.put(PI, 'Visitor parking spaces – two-wheeler', 10)
F.grid(PI, 'Occupant group', [['Warehouse staff (two shifts)', 'Warehouse / storage', 300, 0, 0.8, 'No', None, None, None, None, 300], ['Office and drivers', 'Office / administration', 60, 40, 0.8, 'No', None, None, None, None, 0]])
F.grid(PI, "Description (for example 'Central lawn')", [['Warehouse roofs', 'Corrugated GI sheet roof', 40000], ['Docking canopies', 'Cemented / tiled roof', 2000], ['Lawn', 'Turf', 3000],
                                                     ['Planting belts', 'Vegetation', 9000], ['Truck yard and roads', 'Concrete pavement', 22000], ['Grass pavers', 'Open-grid grass pavers', 4000]])
F.put(PI, 'Roof area excluded', 0); F.put(PI, 'Vertical landscaping', 0); F.put(PI, 'Natural features retained', 1500)
# PPD
F.yes_all('PPD MR1-2'); F.put('PPD MR1-2', 'Environmental clearance', 'N/A'); F.put('PPD MR1-2', 'Oil and grease traps', 'N/A')
F.setn('PPD1_Saplings', 520)
F.grid('PPD CR1-2', 'Roof finish', [['Metal roof with cool coating', 'Steep-sloped (above 2:12)', 33000, 60]])
F.put('PPD CR1-2', 'Uncovered parking areas and driveways', 8000); F.put('PPD CR1-2', 'Of which shaded (trees', 2600)
F.put('PPD CR1-2', 'Roads and pathways', 14000); F.put('PPD CR1-2', 'Of which shaded, open-grid', 4000)
F.setn('PPD3_Dist', 900); F.setn('PPD4_Lux', 35); F.setn('PPD4_LuxMax', 80); F.setn('PPD4_Shade', 'Yes')
F.put('PPD CR3-5', 'Case B: docking bays with EN 1398', 12)
# PFO
F.setn('PFO3_A', 'Yes'); F.setn('PFO3_B', 'Yes'); F.setn('PFO4_MH', 1.0); F.put('PFO CR3-5', 'Case B Option 2: parking spaces with e-charging', 50)
F.setn('PFO5_WMS', 'Yes'); F.setn('PFO5_Int', 'Yes')
F.setn('PFO6_Acct', 'Yes'); F.setn('PFO6_Policy', 'Yes'); F.setn('PFO6_Plan', 'Yes')
F.setn('PFO7_Comm', 'Yes'); F.yes_all('PFO CR6-7'); F.setn('PFO7_Guide', 'Yes'); F.setn('PFO7_Reno', 'Yes')
# TE
F.setn('TE1_Hwy', 8); F.setn('TE1_Rail', 65); F.setn('TE1_Port', 140)
F.setn('TE3_Plan', 'Yes'); F.setn('TE3_Soft', 'No')
F.setn('TE4_EV', 0.06); F.setn('TE4_BS', 0.8); F.setn('TE4_Serv', 'Yes'); F.setn('TE4_Aware', 'Yes')
F.put('TE CR4-5', 'Option 1: dedicated service parking zone', 9000); F.setn('TE5_B', 'Yes')
# EE
F.setn('EE1_IntLPD', 0.35); F.setn('EE1_ExtLPD', 0.45); F.setn('EE1_Ctrl', 'Yes')
F.grid('EE MR1 & CR1', 'Parameter', [[None, 0.40], [None, 0.45], [None, 0.45], [None, 1.5]])
F.setn('EE1_HVLS', 0.6); F.setn('EE1_Pump', 'Yes'); F.setn('EE1_Motor', 'Yes'); F.setn('EE1_DGStar', 4); F.setn('EE1_Trf', 'Yes')
F.setn('EE2_Base', 900000); F.put('EE CR2-3', 'On-site solar PV capacity', 120); F.put('EE CR2-3', 'Specific yield', 1450)
F.setn('EE3_WhMeter', 'Yes'); F.setn('EE3_ProcMeter', 'Yes'); F.yes_all('EE CR2-3'); F.setn('EE3_Logger', 'No')
# WC
sh = 'WC MR1 & CR1'
ws = F.wb[sh]; r = F.find(sh, 'Calendar year')
for i, c in enumerate('CDEFG'):
    ws['%s%d' % (c, r)].value = 2020 + i
vals = [0, 0, 0, 5, 20, 300, 600, 450, 250, 100, 20, 0]
for k in range(12):
    for i, c in enumerate('CDEFG'):
        ws['%s%d' % (c, r + 1 + k)].value = vals[k] * (1 + 0.05 * i)
F.setn('RWH_Cap_Roof', 700); F.setn('RWH_Cap_Non', 200); F.setn('RWH_Drain', 'Yes'); F.yes_all(sh); F.put(sh, 'Case B only', 'N/A')
F.grid('WC MR2 & CR2', 'Make and model', [['WC-A', 'WC - full flush', 40, 4.8], ['WC-A', 'WC - half flush', 40, 2.8], ['Ur-A', 'Urinal', 30, 1.5], ['Tap-A', 'Faucet / tap', 80, 4],
                                          ['HF-A', 'Health faucet', 40, 4.5], ['Sh-A', 'Showerhead / hand-held spray', 20, 7]])
F.yes_all('WC CR3-5'); F.put('WC CR3-5', 'Soil moisture', 'No'); F.put('WC CR3-5', 'Other innovative', 'No')
for lab in ('Tanker water', 'Cooling-tower make-up', 'Other major use'):
    F.put('WC CR3-5', lab, 'No')
F.setn('WC4_Gen', 25); F.setn('WC4_Cap', 30); F.setn('WC4_Std', 'Yes'); F.setn('WC4_Used', 40); F.setn('WC5_WhMeter', 'Yes')
# RM
F.yes_all('RM MR1 & CR4'); F.put('RM MR1 & CR4', 'Separate bins: medical', 'N/A'); F.setn('RM4_Kitchen', 'Yes'); F.setn('RM4_FoodCap', 80); F.setn('RM4_GardenCap', 600)
F.setn('RM1_Policy', 'Yes'); F.setn('RM2_Policy', 'Yes'); F.setn('RM2_Years', 3)
F.grid('RM CR1-3 & CR5', 'Application (one product per application)', [['Roof coating', 'Cool coat X', 'GreenPro', 9000000], ['Fly-ash blocks', 'Block Y', 'GreenPro', 12000000],
                                                                        ['Paints', 'Paint Z', 'GreenPro', 3000000], ['LED high-bays', 'Fixture Q', 'GreenPro', 15000000]])
F.setn('RM3_Total', 400000000)
F.grid('RM CR1-3 & CR5', 'Waste stream', [[None, 600, 100, 420], [None, 90, 0, 88], [None, 10, 2, 6], [None, 5, 0, 4], [None, 25, 0, 20], [None, 20, 5, 10], [None, 8, 0, 4], [None, 20, 0, 10]])
# HWB
F.yes_all('HWB MR1-2 & CR1'); F.put('HWB MR1-2 & CR1', 'Outdoor smoking areas', 'N/A')
F.setn('HWB_NVOpen', 0.06); F.setn('HWB_NVACH', 6.5)
rows = [['Warehouse A', 'G', 'Storage hall', 'Regularly occupied', 22000, 1, None, 'Natural', 1200, None, None, 0.62, None, 'No', 'No', 'No', 'No', 'No'],
        ['Warehouse B', 'G', 'Storage hall', 'Regularly occupied', 16500, 1, None, 'Natural', 900, None, None, 0.58, None, 'No', 'No', 'No', 'No', 'No'],
        ['Warehouse A', 'G', 'Office', 'Regularly occupied', 900, 1, None, 'Mechanical (AC)', None, None, None, 0.5, None, 'Yes', 'No', 'Yes', 'No', 'No']]
F.grid('Space Register', 'Building / tower', rows)
F.setn('HWB3_Med', 'Yes'); F.setn('HWB3_Water', 'Yes'); F.setn('HWB3_Toilets', 6); F.setn('HWB3_Dorm', 4)
F.setn('HWB4_Workers', 300); F.put('HWB CR2-4', 'Of which women', 30); F.put('HWB CR2-4', 'Toilet seats provided', 6); F.put('HWB CR2-4', 'Urinals provided', 6)
F.yes_all('HWB CR2-4'); F.put('HWB CR2-4', 'Creche', 'N/A')
# IDO
F.grid('IDO', 'Innovation strategy (short name)', [['Reverse logistics', 'Yes', 'Returnable crates replace single-use cartons for regional dispatch']])
F.grid('IDO', 'Base credit claimed for exemplary performance', [['TE CR4 – Service vehicles', 'Yes']])

for lab in ('Rainwater harvesting at', 'Sewage treatment plant at', 'Water body', 'Public park', 'Renewable energy for', 'Four basic', 'Other measure approved'):
    F.put('IDO', lab, 'No')
F.put('IDO', 'Mass plantation', 'Yes')
F.setn('IDO3_Plan', 'Yes'); F.setn('IDO3_Commit', 'Yes'); F.setn('IDO4_Matrix', 'Yes'); F.setn('IDO5_AP', 'SAMPLE AP, AP-0000')
F.save(OUT)
print('filled', OUT)
