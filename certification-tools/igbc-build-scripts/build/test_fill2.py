import sys; sys.path.insert(0,'.')
import lib, build_all
from lib import REG, NAMES
wb = build_all.build()
import re

def addr_of(name):
    ref = NAMES[name]; sh, a = ref.rsplit('!',1); return sh.strip("'"), a.replace('$','')
def setn(name, v):
    sh, a = addr_of(name); wb[sh][a] = v
def setk(key, v):
    sh, a = REG[key]; wb[sh][a] = v
def getn(name, wbv):
    sh, a = addr_of(name); return wbv[sh][a].value

# project
setn('Proj_Name','Test Towers'); setn('Proj_RegID','GH-TEST-001'); setn('Proj_City','Mumbai')
setn('Site_Area',20000); setn('BUA_Res',60000); setn('BUA_Com',0); setn('Num_Towers',2); setn('Max_Floors',20)
setn('Park_4W',300); setn('Park_2W',200); setn('Area_Basement_Park',6000); setn('Basement_Height',3.5)
setn('Area_Ext',8000); setn('Area_Common',6000); setn('Area_Parking',9000)
setn('Roof_Excl',500); setn('Veg_Vertical',0)
sh = wb['Project Inputs']
tr = REG['typo_rows']
rows = [("2 BHK Type A","Residential",2,200,70,20),("3 BHK Type B","Residential",3,100,100,20),("Clubhouse","Clubhouse / common",None,1,800,2)]
for r,(n,u,b,units,ca,fl) in zip(tr,rows):
    sh['B%d'%r]=n; sh['C%d'%r]=u; sh['D%d'%r]=b; sh['E%d'%r]=units; sh['F%d'%r]=ca; sh['G%d'%r]=fl
f2,l2 = REG['surf_rows']
surf = [("Roofs","Cemented / tiled roof",6000,None),("Podium garden","Roof garden / podium garden (>500 mm soil)",1000,None),("Lawn","Turf, flat (0-1% slope)",2000,None),
        ("Planting","Vegetation, flat (0-1% slope)",4000,None),("Roads","Concrete pavement",3000,None),("Grass pavers","Open-grid grass pavement",1500,None),
        ("Pool","Water body, lined (e.g. swimming pool)",500,None),("Paver blocks","Other hardscape (enter coefficient)",2000,0.8)]
for i,(d,t,a,c) in enumerate(surf):
    r=f2+i; sh['B%d'%r]=d; sh['C%d'%r]=t; sh['D%d'%r]=a
    if c: sh['E%d'%r]=c
# SD
setk('sd1_bylaw','Yes'); setk('sd2_tree',1500); setk('sd2_sri',1000)
s2=wb['SD CR2']
# roof table first row: find 'Low-sloped' rows - use header search
for row in s2.iter_rows(min_row=1,max_row=60):
    for c in row:
        if c.value=="Roof finish / material":
            r0=c.row+1
s2['B%d'%r0]='China mosaic'; s2['C%d'%r0]='Low-sloped (< 1:6)'; s2['D%d'%r0]=85; s2['E%d'%r0]=5000
setk('sd3_fen',2000); setk('sd3_pf',1800); setk('sd3_sky',700); setk('sd3_com',3000); setk('sd3_com_ok',1800); setk('sd3_passive','No')
setk('sd4_park',2); setk('sd4_w',3.9); setk('sd4_l',5.4); setk('sd4_near','Yes'); setk('sd4_toilet',2); setk('sd4_door','Yes'); setk('sd4_wc','Yes')
setk('sd5_ptype','Basement'); setk('sd5_fan',105000); setk('sd5_rach',6); setk('sd5_co','Yes'); setk('sd5_af','Yes')
setk('sd5_c1',20); setk('sd5_c2',20); setk('sd5_c3',2); setk('sd5_c3_h',1.5); setk('sd5_c4',50); setk('sd5_c5',30); setk('sd5_bike',20); setk('sd5_bsign','Yes')
# WC1 fixtures
f,l = REG['wf_rows']; w=wb['WC MR1 & CR1']
fx=[("WC dual","Residential","WC - full flush",300,4.0,None),("WC dual","Residential","WC - reduced flush",300,2.5,None),
    ("HF","Residential","Health faucet / bidet / hand-held spray",300,5,4),("Basin","Residential","Faucet / tap",900,5,3),
    ("Kitchen","Residential","Kitchen sink tap",300,5,4),("Shower","Residential","Showerhead / hand-held spray",600,9,4)]
for i,(m,a,c,q,v,p) in enumerate(fx):
    r=f+i; w['B%d'%r]=m; w['C%d'%r]=a; w['D%d'%r]=c; w['E%d'%r]=q; w['F%d'%r]=v
    if p: w['G%d'%r]=p
# RWH
rf,rl = REG['rain_grid']; rw=wb['WC MR2 & CR6']
yrs=[800,700,900,750,850]
for j,col in enumerate('CDEFG'):
    rw['%s%d'%(col,rf+6)]=yrs[j]   # July
    rw['%s%d'%(col,rf+7)]=300
setk('rwh_wt',12); setk('rwh_waive','No'); setk('rwh_tank',150); setk('rwh_pits',300); setk('rwh_pond',0)
# WC2..7
setk('wc2_native',2500); setk('wc2_fruit',500); setk('wc2_slope','Yes')
setk('wc3_drip',0.6); setk('wc3_sprinkler','Yes')
setk('wc4_gen',120); setk('wc4_cap',130); setk('wc4_cpcb','Yes'); setk('wc4_dual','Yes'); setk('wc4_land',20); setk('wc4_other',5)
setk('wc5_src','Municipal source only'); setk('wc5_noc','Yes')
setk('wc7_du',0.8)
# EE
setk('ee_approach','Prescriptive')
e=wb['EE MR2 & CR1']
for row in e.iter_rows(min_row=1,max_row=80):
    for c in row:
        if c.value=="Building / typology": b0=c.row+1
        if c.value=="Area" and c.column==2: l0=c.row+1
e['B%d'%b0]='Tower A'; 
for col,v in zip('CDEFGH',[5.5,0.45,1.5,1.0,13.8,20000]): e['%s%d'%(col,b0)]=v
e['B%d'%(b0+1)]='Tower B'
for col,v in zip('CDEFGH',[5.5,0.45,1.5,1.0,14.2,10000]): e['%s%d'%(col,b0+1)]=v
# lighting rows: interior DU(l0), non-res, ext, common, parking
e['E%d'%(l0+2)]=14000; e['E%d'%(l0+3)]=16000; e['E%d'%(l0+4)]=14000
setk('ee_acshare',0.1); setk('ee_lc','Yes'); setk('ee_heat','N/A')
setk('ee2_extra',0); 
# EE2 system rows: find header
e2=wb['EE CR2']
for row in e2.iter_rows(min_row=1,max_row=40):
    for c in row:
        if c.value=="System": s0=c.row+1
e2['B%d'%s0]='Solar'; e2['C%d'%s0]='Solar water heater'; e2['D%d'%s0]=26000
setk('ee3_load',20); setk('ee3_hours',4000); setk('ee3_kwp',40); setk('ee3_yield',1400)
# MR
setk('mr2_basis','RCC')
m2=wb['MR CR2']
for row in m2.iter_rows(min_row=1,max_row=40):
    for c in row:
        if c.value=="Steel": sr=c.row
m2['C%d'%sr]=3000; m2['D%d'%sr]=2900; m2['C%d'%(sr+1)]=8000; m2['D%d'%(sr+1)]=7700
mf,ml = REG['mm_rows']; mm=wb['Material Master']
mats=[("Cement","Civil",1000,"t",6000,None,"Yes",150,"No",None,"No",None),("Steel","Civil",300,"t",60000,None,"No",800,"No",None,"No",None),
      ("Flooring tiles","Architectural / interior",5000,"m2",900,1500000,"Yes",300,"No",None,"No",None),
      ("Plywood","Architectural / interior",2000,"sheet",1500,None,"No",250,"Yes","FSC / PEFC certified","No",None),
      ("GGBS","Civil",500,"t",3000,None,"No",100,"No",None,"Yes","GGBS / GGBFS"),
      ("Lift","MEP equipment (excluded)",4,"nos",2000000,None,"No",50,"No",None,"No",None)]
for i,(d,cat,q,u,rate,lab,gr,dist,wd,wt,alt,at) in enumerate(mats):
    r=mf+i
    mm['C%d'%r]=d; mm['D%d'%r]=cat; mm['F%d'%r]=q; mm['G%d'%r]=u; mm['H%d'%r]=rate
    if lab: mm['J%d'%r]=lab
    mm['L%d'%r]=gr; mm['N%d'%r]=dist; mm['P%d'%r]=wd
    if wt: mm['Q%d'%r]=wt
    mm['S%d'%r]=alt
    if at: mm['T%d'%r]=at
# MR7 / MR8
m7=wb['MR CR7']
for row in m7.iter_rows(min_row=1,max_row=40):
    for c in row:
        if c.value=="Concrete and masonry": c0=c.row
m7['C%d'%c0]=100; m7['D%d'%c0]=20; m7['F%d'%c0]=75; m7['C%d'%(c0+1)]=20; m7['F%d'%(c0+1)]=20
setk('mr8_cap',400); setk('mr8_reuse','Yes')
# RHW rooms
rr0,rr1 = REG['rr_rows']; R=wb['Room Register']
rooms=[
 ("2 BHK Type A","Living","Living",20,4.5,0.7,0,"Yes","Yes",None,"Natural",2.5,None,None,None,None,"Yes","No","Yes","Yes","Yes"),
 ("2 BHK Type A","Bedroom 1","Bedroom",12,2.0,0.7,0,"Yes","Yes",None,"Natural",1.5,None,None,None,None,"Yes","No","Yes","Yes","Yes"),
 ("2 BHK Type A","Kitchen","Kitchen",8,2.0,0.7,0,"Yes","Yes",None,"Natural",0.8,None,None,None,None,"No","Yes","Yes","Yes","Yes"),
 ("2 BHK Type A","Toilet","Bathroom / toilet",4,0.3,0.7,0,"Yes","Yes",None,"Natural",0.2,None,None,None,None,"No","No","No","No","No"),
 ("3 BHK Type B","Living","Living",25,6.0,0.7,0,"Yes","Yes",None,"Natural",3.0,None,None,None,None,"Yes","Yes","Yes","Yes","Yes"),
 ("3 BHK Type B","Bedroom 1","Bedroom",14,1.2,0.7,0,"Yes","Yes",None,"Natural",1.8,None,None,None,None,"No","No","Yes","Yes","Yes"),
]
cols=['B','C','D','F','G','H','I','J','K','N','P','Q','U','V','W','X','AA','AB','AC','AE','AF']
for i,rm in enumerate(rooms):
    r=rr0+i
    for c,v in zip(cols,rm):
        if v is not None: R['%s%d'%(c,r)]=v
# RHW5
setk('rhw5_total',90000); setk('rhw5_comp',90000); setk('rhw5_eco_paint','Yes'); setk('rhw5_eco_adh','Yes')
setk('id_ap','Yes')

# ---- mixed-use test additions ----
setn('Mixed_Use','Yes'); setn('BUA_Com',5000); setn('FTE_M',100); setn('FTE_F',100)
cf=[("WC full","Commercial","WC - full flush",40,4.0,None),("WC red","Commercial","WC - reduced flush",40,2.5,None),("Urinal","Commercial","Urinal",20,2.0,None),
    ("HF","Commercial","Health faucet / bidet / hand-held spray",40,5,4),("Basin","Commercial","Faucet / tap",80,5,4),("Shower","Commercial","Showerhead / hand-held spray",10,9,4)]
for i,(m,a,c,q,v,p) in enumerate(cf):
    r=f+len(fx)+i; w['B%d'%r]=m; w['C%d'%r]=a; w['D%d'%r]=c; w['E%d'%r]=q; w['F%d'%r]=v
    if p: w['G%d'%r]=p
for row in e.iter_rows(min_row=1,max_row=140):
    for c in row:
        if c.value=="Typology / use" and c.column==2: print('typo row', c.row)
sim=[r for r in range(1,140) if e['B%d'%r].value=="Typology / use"]
s0=sim[0]+1
e['B%d'%s0]='Residential'; 
for col,v in zip('CDEF',[1000000,1000000,1000000,1000000]): e['%s%d'%(col,s0)]=v
e['H%d'%s0]=8; e['I%d'%s0]=900000
e['B%d'%(s0+1)]='Commercial'
for col,v in zip('CDEF',[200000,200000,200000,200000]): e['%s%d'%(col,s0+1)]=v
e['H%d'%(s0+1)]=10; e['I%d'%(s0+1)]=170000
c0=sim[1]+1
e['D%d'%c0]=20000
wb.save('filled2.xlsx')

print('filled')
