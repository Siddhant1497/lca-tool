import sys
from openpyxl import load_workbook
wb=load_workbook(sys.argv[1],data_only=True)
for sh in sys.argv[2:]:
    ws=wb[sh]; print('=====',sh)
    for r in range(1,ws.max_row+1):
        b=ws.cell(r,2).value
        vals=[ws.cell(r,c).value for c in range(3,10)]
        if b is None and all(v is None for v in vals): continue
        if isinstance(b,str) and b.startswith('•'): continue
        vs=[ (round(v,4) if isinstance(v,float) else v) for v in vals]
        while vs and vs[-1] is None: vs.pop()
        print(r,'|',(b or '')[:70],'|',vs)
