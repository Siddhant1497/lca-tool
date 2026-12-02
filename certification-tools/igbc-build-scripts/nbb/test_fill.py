import sys, subprocess, json, datetime
from openpyxl import load_workbook
SRC = sys.argv[1] if len(sys.argv)>1 else 'blank.xlsx'
OUT = sys.argv[2] if len(sys.argv)>2 else 'filled.xlsx'
SCEN = sys.argv[3] if len(sys.argv)>3 else 'A'
wb = load_workbook(SRC)

def find(ws, label, nth=1, col='B', exact=False):
    k=0
    for r in range(1, ws.max_row+1):
        v = ws['%s%d'%(col,r)].value
        if isinstance(v,str) and ((v==label) if exact else v.lower().startswith(label.lower())):
            k+=1
            if k==nth: return r
    raise KeyError((ws.title,label))

def put(sheet, label, value, col='C', nth=1, exact=False):
    ws = wb[sheet]; r = find(ws,label,nth,exact=exact); ws['%s%d'%(col,r)].value = value

def grid(sheet, header_first, rows, nth=1, col0='B'):
    """rows: list of lists starting at column col0; None skips"""
    ws = wb[sheet]; r0 = find(ws, header_first, nth, exact=True)+1
    c0 = ord(col0)-64
    for i,row in enumerate(rows):
        for j,v in enumerate(row):
            if v is not None: ws.cell(r0+i, c0+j).value = v

PI='Project Inputs'
put(PI,'Project name','SAMPLE DATA – Test Tower (illustrative, not a real project)'); put(PI,'IGBC registration ID','SAMPLE-0000'); put(PI,'Developer','Sample Developer')
put(PI,'Project city','Pune'); put(PI,'Project latitude',18.5)
if SCEN=='A':
    put(PI,'Occupancy type','Owner-occupied'); put(PI,'Share of built-up area occupied by the owner',0.9)
    put(PI,'Air-conditioning','Air-conditioned',exact=True)
else:
    put(PI,'Occupancy type','Owner-occupied'); put(PI,'Share of built-up area occupied by the owner',0.9)
    put(PI,'Air-conditioning','Non-air-conditioned',exact=True)
put(PI,'Building typology','Business / office')
put(PI,'Total site area',10000); put(PI,'Total built-up area (BUA)',40000, exact=True); put(PI,'Air-conditioned built-up area',36000 if SCEN=='A' else 0)
put(PI,'Above-grade area',36000); put(PI,'Regularly occupied area (carpet)',28000); put(PI,'Building footprint',3000)
put(PI,'Highest block',12)
grid(PI,'Building / tower name',[['Tower A','Office / business',24000,22000,12],['Tower B','Office / business',16000,14000,10]])
put(PI,'Four-wheeler parking spaces',300); put(PI,'Two-wheeler parking spaces',200); put(PI,'Visitor parking spaces – four-wheeler',20); put(PI,'Visitor parking spaces – two-wheeler',20)
grid(PI,'Occupant group',[['Office floors','Office / business',2000,200,0.5,'No',None,None,None,None,0],['Retail','Retail / mall',300,500,0.5,'No',None,None,None,None,0],['Food court','Hotel / service apartment',50,50,0.5,'No',None,None,None,None,100]])
grid(PI,'Description (for example \'Central lawn\')',[['Roof','Cemented / tiled roof',3000],['Podium garden','Roof garden / podium garden (100-200 mm soil)',500],['Lawn','Turf, flat (0-1% slope)',1500],['Planting','Vegetation, average (1-3% slope)',2500],['Paving','Concrete pavement',2000],['Grass pavers','Open-grid grass pavement',500]])
put(PI,'Roof area excluded',200); put(PI,'Non-roof hardscape in service areas',100); put(PI,'Vertical greenery',100)
# SSP
sh='SSP MR1-3'
put(sh,'Peak number of construction workers',250); put(sh,'Toilet seats provided – men',6); put(sh,'Toilet seats provided – women',3); put(sh,'Urinals provided',5)
put(sh,'Accessible parking spaces provided',8); put(sh,'Accessible space width',3.9); put(sh,'Accessible space length',5.4); put(sh,'Accessible toilets provided',1)
ws=wb[sh]
for r in range(1,ws.max_row+1):
    if ws['C%d'%r].fill.fgColor.rgb in ('00FFF2CC','FFFFF2CC') and ws['B%d'%r].value and ws['C%d'%r].value is None and ws['D%d'%r].value is None:
        pass
# fill all Provided? cells with Yes in yn tables on SSP/others (C col data validation 'L_YesNoNA')
def yes_all(sheet):
    ws=wb[sheet]
    for dv in ws.data_validations.dataValidation:
        if dv.formula1 and 'L_YesNo' in dv.formula1:
            for rng in str(dv.sqref).split():
                cells = ws[rng]
                if not isinstance(cells, tuple): cells=((cells,),)
                for row in cells:
                    if not isinstance(row, tuple): row=(row,)
                    for c in row:
                        if c.column_letter=='C' and c.value is None: c.value='Yes'
for s in ['SSP MR1-3','SSP CR5-6']: yes_all(s)
sh='SSP CR1'
grid(sh,'Amenity (13 allowed)',[[None,'ATM',300,'Yes'],[None,'Clinic',500,'Yes'],[None,'Grocery',200,'Yes'],[None,'Park',100,'Yes'],[None,'Pharmacy',400,'Yes'],[None,'Post',600,'Yes'],[None,'Cafe',250,'Yes'],[None,'Gym',900,'Yes']])
grid(sh,'Public transport',[[None,'Metro',700,'Yes']])
sh='SSP CR2'
grid(sh,'Charger type',[[None,20],[None,5],[None,30],[None,2]]); put(sh,'Parking spaces that are EV-ready',60)
sh='SSP CR3'
put(sh,'Existing vegetated area on site',2000); put(sh,'Existing vegetated area retained',500)
put(sh,'Native / adaptive / drought-tolerant planting area',3500); put(sh,'Maximum slope of turf',0.1)
grid(sh,'Tree group',[[None,40],[None,20],[None,90]])
sh='SSP CR4'
grid(sh,'Hardscape product',[['Paver',800,45]]); put(sh,'Area shaded by trees',500); put(sh,'Area of open-grid',500)
grid(sh,'Roof surface',[['Cool roof',2800,'Low-sloped (<2:12)',85]])
sh='SSP CR5-6'
put(sh,'Upward light ratio',0.003); put(sh,'Correlated colour temperature',2700); put(sh,'Adjustment from fixed',5); put(sh,'Integrated design meetings',4)
# WC
sh='WC MR1 & CR2'
ws=wb[sh]; r=find(ws,'Calendar year')
for i,c in enumerate('CDEFG'): ws['%s%d'%(c,r)].value=2020+i
vals=[0,0,0,5,20,300,600,450,250,100,20,0]
for k in range(12):
    for i,c in enumerate('CDEFG'): ws['%s%d'%(c,r+1+k)].value=vals[k]*(1+0.05*i)
grid(sh,'Element',[['Tank',2,150],['Pits',10,20],['Trench',5,10],[None,None,None]])
put(sh,'Infiltration rate',15); put(sh,'Infiltration area',400)
yes_all(sh)
sh='WC MR2 & CR3'
grid(sh,'Make and model',[['WC-A','WC - full flush',100,4.8],['WC-A','WC - half flush',100,2.8],['Ur-A','Urinal',60,1.8],['Tap-A','Faucet / tap',250,5.1,3],['HF-A','Health faucet',100,4,3],['Kit-A','Kitchen faucet',10,5,3],['Sh-A','Showerhead / hand-held spray',20,6.8,3]])
sh='WC CR1'
put(sh,'Baseline potable water',10000); put(sh,'Reduction from treated wastewater',900); put(sh,'Reduction from admixtures',100); put(sh,'Treated water meets','Yes')
sh='WC CR4'
ws=wb[sh]; r=find(ws,'ET (mm)',1)
for i,c in enumerate('CDEFGH'): ws['%s%d'%(c,r)].value=100+10*i
r=find(ws,'ET (mm)',2)
for i,c in enumerate('CDEFGH'): ws['%s%d'%(c,r)].value=140-10*i
grid(sh,'Planting zone',[['Lawn','Lawn / turf','Sprinkler',1500],['Shrubs','Native shrubs','Drip',2500],['Podium','Native trees on podium','Drip',500]])
put(sh,'Irrigation demand met by treated',2000)
sh='WC CR5-6'
put(sh,'On-site treatment capacity',100)
grid(sh,'End use',[[None,None,None,None,5,22,0,0],[None,None,None,None,0,0,0,0],[None,None,0],[None,None,None,None,0,14,0,0],[None,None,80,None,5,0,0,60],[None,None,5]])
yes_all(sh)
sh='WC CR7'; yes_all(sh); put(sh,'Number of smart',5); put(sh,'Commitment to provide','Yes')
# EE
sh='EE MR1 & MR3'
grid(sh,'HVAC system / equipment',[['Chiller','R134a',1430],['VRF','R410A',2088]]); yes_all(sh)
sh='EE MR2 & CR2'
grid(sh,'Building',[[None,3000000,2300000],[None,2000000,1600000]])
yes_all(sh)
sh='EE CR1'
put(sh,'Baseline annual energy',5000000); put(sh,'Passive-design annual energy',4800000); put(sh,'HVAC, LPD, EPD and schedules held','Yes')
sh='EE CR3'
put(sh,'Specific yield',1450); put(sh,'On-site solar PV capacity',300); put(sh,'Off-site RE',600000); yes_all(sh)
sh='EE CR4-5'; yes_all(sh); put(sh,'Commitment to provide','Yes')
# BMR
sh='BMR MR1-2 & CR3'
put(sh,'Organic waste treated on site by OWC',700); put(sh,'Landscape waste treated on site',900); put(sh,'OWC specific energy',0.05); yes_all(sh)
sh='Material Master'
grid(sh,'Product (make and model)',[['P1','Civil','GreenPro'],['P2','Civil','GreenPro'],['P3','Civil','Other Type 1 ecolabel'],['P4','Civil','GreenPro'],['P5','Electrical / mechanical','GreenPro'],['P6','Electrical / mechanical','GreenPro'],['P7','Other (plumbing, housekeeping, wood / furniture)','GreenPro'],['P8','Other (plumbing, housekeeping, wood / furniture)','GreenPro']])
rows=[]
for cls,el,q,u,m,a13 in [('Steel','Superstructure',2500,'t',1000,2200),('Concrete','Superstructure',20000,'m3',2400,300),('Cement','Superstructure',1000,'t',1000,900),('Blocks / bricks','External envelope',9000,'m3',700,200),('Glass','External envelope',3000,'m2',25,30),
    ('Insulation','External envelope',2000,'m2',3,5),('HVAC','MEP',1,'lot',20000,50000),('Common lighting','MEP',1,'lot',5000,20000),('Common plumbing','MEP',1,'lot',8000,15000),('Doors / frames / laminates','Internal elements',500,'nos',30,40)]:
    lib_id = {'Steel':'S-STEEL','Concrete':'S-CONC','Cement':'S-CEM','Blocks / bricks':'S-BLOCK'}.get(cls)
    if lib_id:
        rows.append(['BOQ '+cls,cls,el,q,u,m,None,150,None,None,None,None,lib_id,'S-TRUCK'])
    else:
        rows.append(['BOQ '+cls,cls,el,q,u,m,a13,150,None,None,None,'SAMPLE – illustrative value, not a real factor',None,'S-TRUCK'])
grid(sh,'Material (BOQ line)',rows)
SRC='SAMPLE – illustrative value, not from a real EPD or database'
grid('Factor Library','Factor ID',[['S-STEEL','Steel (sample)','A1-A3 per BOQ unit','t',2200,'Other',SRC,'India',2024,'SMP',datetime.date(2026,10,1)],
    ['S-CONC','Concrete (sample)','A1-A3 per BOQ unit','m3',300,'Other',SRC,'India',2024,'SMP',datetime.date(2026,10,1)],
    ['S-CEM','Cement (sample)','A1-A3 per BOQ unit','t',900,'Other',SRC,'India',2024,'SMP',datetime.date(2026,10,1)],
    ['S-BLOCK','AAC blocks (sample)','A1-A3 per BOQ unit','m3',200,'Other',SRC,'India',2024,'SMP',datetime.date(2026,10,1)],
    ['S-TRUCK','Road freight, truck (sample)','A4 transport per tonne-km','t-km',0.1,'Other',SRC,'India',2024,'SMP',datetime.date(2026,10,1)]])
sh='BMR CR2'; yes_all(sh)
ws=wb[sh]
sh='BMR CR4'
grid(sh,'Waste stream',[['Non-hazardous',500,430],['Packaging',100,90],['Hazardous',10,5]]); yes_all(sh)
# IEQ
sh='Space Register'
rows=[]
for t,n in (('Tower A',12),('Tower B',10)):
    rows.append([t,'Typical','Open office (typical floor)','Regularly occupied',1000*(1.6 if t=='Tower A' else 1.2),n,None,'Mechanical (AC)',None,None,None,0.55 if t=='Tower A' else 0.42,None,'Yes','Yes','Yes','Yes','Yes'])
rows.append(['Tower A','G','Cafeteria','Regularly occupied',400,1,None,'Natural',60,None,None,0.5,None,'Yes','No','Yes','Yes','Yes'])
rows.append(['Tower B','G','Store','Not regularly occupied',100,1,None,'Natural'])
grid(sh,'Building / tower',rows)
sh='IEQ MR1-2'; put(sh,'AHU louver face velocity',2.2); yes_all(sh); put(sh,'Option 2: shortest distance',9)
sh='IEQ CR1-2'
yes_all(sh)
grid(sh,'Product (make and model)',[['Paint A','Paint – interior non-flat',40,20000],['Paint B','Paint – interior flat',30,8000],['Seal A','Adhesive – glazing',60,None],['Tile adh','Adhesive – ceramic tile',50,None]])
put(sh,'Total interior wall and ceiling area',28000); put(sh,'Total carpet area',2000); put(sh,'Total floor area on which flooring',20000); put(sh,'Carpet area that is GreenPro',2000)
sh='IEQ CR3'
grid(sh,'Parameter',[['CO2','Yes',0.7,0.85,0.95],['PM2.5','Yes',0.82,0.9,0.95],['PM10','Yes',0.85,0.9,0.95],['CO','No']])
put(sh,'Share of operating hours',0.8)
sh='IEQ CR4,6,7'; yes_all(sh); put(sh,'Number of occupants the facilities',200)
sh='IEQ CR5'; yes_all(sh)
# ID
sh='ID'
grid(sh,'Innovation strategy (short name)',[['Smart parking','Yes','Smart parking 30% spaces']])
grid(sh,'Base credit claimed for exemplary performance',[['SSP CR2 – EV charging equipment','Yes'],['WC CR3 – Plumbing fixtures','Yes']])
put(sh,'Electricity use',3700000); put(sh,'Grid emission factor',0.71); put(sh,'Replacement of materials',1000000)
yes_all(sh)
ws=wb[sh]
for r in range(1,ws.max_row+1):
    if ws['B%d'%r].value in (None,'') and ws['C%d'%r].value=='Yes': ws['C%d'%r].value=None
# measures
ws=wb[sh]; r=find(ws,'Measure and what must be shown',exact=True)+1
for i in range(10): ws['C%d'%r].value = 5 if i<5 else 0; r+=1
grid(sh,'Team',[['Developer team','A','1','Yes'],['Green building consultant','B','2','Yes'],['MEP team','C','3','Yes']])
wb.save(OUT)
print('filled',OUT)
