"""Regression: feature tests on top of the sample fill."""
import subprocess, sys, json
from openpyxl import load_workbook
RC="/root/.claude/skills/synced/61f5681e-407a-4ab5-bb13-c683fe3b471e_2aa6caa8-d278-4d79-a09e-4f0d814388b7/xlsx/scripts/recalc.py"
def find(ws,label,col='B',exact=False):
    for r in range(1,ws.max_row+1):
        v=ws['%s%d'%(col,r)].value
        if isinstance(v,str) and (v==label if exact else v.startswith(label)): return r
    raise KeyError(label)
def recalc(f):
    out=subprocess.run([sys.executable,RC,f,'300'],capture_output=True,text=True).stdout
    return json.loads(out[out.index('{'):])
def val(f,sheet,label,col='C'):
    wb=load_workbook(f,data_only=True); ws=wb[sheet]; return ws['%s%d'%(col,find(ws,label))].value
res={}
# T1: GV edit detected
wb=load_workbook('sample.xlsx'); g=wb['Guideline Values']; r=find(g,'SSP CR2',exact=True)
g['D%d'%r].value=0.15; wb.save('r1.xlsx'); res['T1 recalc']=recalc('r1.xlsx')['status']
res['T1 GV change flagged']=val('r1.xlsx','Review Checks','Guideline values unchanged')
# T2: doc tracker -> credit tab + docs %
wb=load_workbook('sample.xlsx'); d=wb['Document Tracker']
for rr in range(1,d.max_row+1):
    if d['B%d'%rr].value=='SSP CR2': d['F%d'%rr].value='Ready'; d['I%d'%rr].value='SSP-CR2-01.pdf'
s=wb['Scorecard']; rr=find(s,'WC CR3',exact=True); s['G%d'%rr].value='No'
rr=find(s,'EE CR1',exact=True); s['G%d'%rr].value='Maybe'
p=wb['Project Inputs']; p['C%d'%find(p,'Submission stage')].value='Certification'
wb.save('r2.xlsx'); res['T2 recalc']=recalc('r2.xlsx')['status']
w2=load_workbook('r2.xlsx',data_only=True)
c=w2['SSP CR2']; rr=find(c,'Narrative; calculation of EVs'); res['T2 credit tab status']=(c['F%d'%rr].value,c['G%d'%rr].value)
s=w2['Scorecard']
for lab in ('SSP CR2','WC CR3','EE CR1'):
    rr=find(s,lab,exact=True); res['T2 scorecard '+lab]=[s.cell(rr,cc).value for cc in range(7,15)]
res['T2 totals']=(val('r2.xlsx','Scorecard','Claimed points',col='F'),val('r2.xlsx','Scorecard','Potential points',col='F'),val('r2.xlsx','Scorecard','Certification level with',col='F'))
res['T2 docs needed at certification']=val('r2.xlsx','Document Tracker','Documents needed at this stage')
# T3: building fails own base case
wb=load_workbook('sample.xlsx'); e=wb['EE MR2 & CR2']; rr=find(e,'Building',exact=True)+2; e['D%d'%rr].value=2100000; wb.save('r3.xlsx'); recalc('r3.xlsx')
res['T3 EE MR2 one building above base']=val('r3.xlsx','EE MR2 & CR2','Option 1 mandatory check')
res['T3 review']=val('r3.xlsx','Review Checks','Every building meets')
# T4: IEQ basis aggregate
wb=load_workbook('sample.xlsx'); p=wb['Project Inputs']; p['C%d'%find(p,'IEQ CR5 / CR6 assessment basis')].value='Whole project (aggregate)'; wb.save('r4.xlsx'); recalc('r4.xlsx')
res['T4 IEQ5 share aggregate']=val('r4.xlsx','IEQ CR5','Share used')
res['T4 IEQ5 points']=val('r4.xlsx','IEQ CR5','Points achieved')
for k,v in res.items(): print(k,':',v)
