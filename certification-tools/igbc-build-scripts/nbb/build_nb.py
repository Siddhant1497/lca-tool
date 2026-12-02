import os
import sys, os; sys.path.insert(0,'.'); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shared'))
import lib
import layers
from lib import *
import nb1, nb2, nb3, nb4, nb5, nb6, nb7, nb8, nb10

ORDER = ["README","Dashboard","Scorecard","Review Checks","Next Points","IGBC Queries","Document Tracker","Data Request","Snapshots & Timeline","Project Inputs","Space Register","Simulation Import","Material Master","Factor Library",
 "SSP MR1-3","SSP CR1","SSP CR2","SSP CR3","SSP CR4","SSP CR5-6",
 "WC MR1 & CR2","WC MR2 & CR3","WC CR1","WC CR4","WC CR5-6","WC CR7",
 "EE MR1 & MR3","EE MR2 & CR2","EE CR1","EE CR3","EE CR4-5",
 "BMR MR1-2 & CR3","BMR CR1","BMR CR2","BMR CR4",
 "IEQ MR1-2","IEQ CR1-2","IEQ CR3","IEQ CR4,6,7","IEQ CR5",
 "ID","Narrative Drafts","Guideline Values","Guideline Log","Verification","Lists","GV Original","Name Index"]

def build():
    lib.init()
    lib.REG.clear(); lib.NAMES.clear(); lib.DOCS.clear(); lib.LABELS.clear()
    nb1.build_gv(); nb1.build_lists(); nb2.build_inputs(); nb2.space_register(); nb2.material_master(); layers.factor_library(); nb10.sim_import()
    for f in (nb3.ssp_mr, nb3.ssp1, nb3.ssp2, nb3.ssp3, nb3.ssp4, nb3.ssp56): f()
    for f in (nb4.wc_rwh, nb4.wc_fixtures, nb4.wc1, nb4.wc4, nb4.wc56, nb4.wc7): f()
    for f in (nb5.ee_mr13, nb5.ee_energy, nb5.ee1, nb5.ee3, nb5.ee45): f()
    for f in (nb6.bmr_waste, nb6.bmr1, nb6.bmr2, nb6.bmr4, nb6.ieq_mr, nb6.ieq12, nb6.ieq3, nb6.ieq467, nb6.ieq5): f()
    nb7.id_sheet(); nb8.doc_tracker(); nb8.data_request(); nb8.scorecard(); nb8.narrative_drafts(); nb7.log_sheet(); nb8.query_tracker(); nb8.snapshots(); nb8.opportunity(); nb8.dashboard(); nb8.review_checks(); nb7.readme(); layers.verification(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'verify_results.json')); nb8.gv_original(); nb8.name_index()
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
