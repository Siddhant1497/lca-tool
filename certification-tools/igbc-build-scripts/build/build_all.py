import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shared'))
import sys; sys.path.insert(0,'.')
import lib
import layers
from lib import *
import stage1, stage2, stage3, stage4, stage5, stage6, stage7, stage8, h8, h10

ORDER = ["README","Dashboard","Scorecard","Review Checks","Next Points","IGBC Queries","Document Tracker","Data Request","Snapshots & Timeline","Project Inputs","Room Register","Simulation Import","Material Master",
 "SD MR1-2","SD CR1","SD CR2","SD CR3","SD CR4","SD CR5","SD CR6","SD CR7-8",
 "WC MR1 & CR1","WC MR2 & CR6","WC CR2","WC CR3","WC CR4","WC CR5","WC CR7",
 "EE MR1","EE MR2 & CR1","EE CR2","EE CR3","EE CR4","EE CR5",
 "MR MR1 & CR1","MR CR2","MR CR3-6","MR CR7","MR CR8",
 "RHW MR1 & CR1","RHW MR2 & CR2","RHW CR3-4","RHW MR3","RHW CR5","RHW CR6",
 "ID","Narrative Drafts","Guideline Values","Guideline Log","Verification","Lists","GV Original","Name Index"]

def build():
    lib.init()
    lib.REG.clear(); lib.NAMES.clear(); lib.DOCS.clear(); lib.LABELS.clear()
    stage1.build_gv(); stage1.build_lists(); stage2.build_inputs()
    for f in (stage3.sd_mr, stage3.sd1, stage3.sd2, stage3.sd3, stage3.sd4, stage3.sd5, stage3.sd6, stage3.sd78): f()
    for f in (stage4.wc1, stage4.wc2_rwh, stage4.wc2, stage4.wc3, stage4.wc4, stage4.wc5, stage4.wc7): f()
    for f in (stage5.ee_mr1, stage5.ee_main, stage5.ee2, stage5.ee3, stage5.ee4, stage5.ee5): f()
    for f in (stage6.mr1, stage6.mr2, stage6.master, stage6.mr3456, stage6.mr7, stage6.mr8): f()
    stage7.room_register(); h10.sim_import()
    for f in (stage7.rhw1, stage7.rhw2, stage7.rhw34, stage7.rhw_mr3, stage7.rhw5, stage7.rhw6): f()
    stage8.id_sheet(); h8.doc_tracker(); h8.data_request(); h8.scorecard(); h8.narrative_drafts(); stage8.log_sheet(); h8.query_tracker(); h8.snapshots(); h8.opportunity(); h8.dashboard(); h8.review_checks(); stage8.readme(); layers.verification(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'verify_results.json')); h8.gv_original(); h8.name_index()
    wb = lib.WB
    layers.protect_all(wb)
    missing = [n for n in ORDER if n not in wb.sheetnames]
    extra = [n for n in wb.sheetnames if n not in ORDER]
    assert not missing and not extra, (missing, extra)
    wb._sheets = [wb[n] for n in ORDER]
    wb.active = 0
    for ws in wb.worksheets:
        ws.sheet_view.zoomScale = 90
        ws.page_setup.orientation = 'landscape'
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
    return wb

if __name__ == '__main__':
    wb = build()
    out = sys.argv[1] if len(sys.argv)>1 else 'blank.xlsx'
    wb.save(out)
    print('saved', out, len(wb.sheetnames), 'sheets', len(lib.NAMES), 'names')
