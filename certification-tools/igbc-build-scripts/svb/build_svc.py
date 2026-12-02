import sys, os; sys.path.insert(0, '.'); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shared'))
import lib
import layers
from lib import *
import nb1, nb2, nb3, nb4, nb5, nb6, nb7, nb10

ORDER = ["README", "Dashboard", "Scorecard", "Review Checks", "Next Points", "IGBC Queries", "Document Tracker", "Data Request", "Snapshots & Timeline", "Project Inputs", "Space Register",
         "Simulation Import",
         "SPD MR1 & CR1-2", "SPD CR3-4", "WC MR1 & CR1", "WC MR2 & CR2", "WC CR3", "EE MR1 & CR2", "EE CR1", "EE CR3-5", "BMR MR1 & CR1-5", "HWB MR1-2 & CR1", "HWB CR2-6",
         "GM & IP", "Narrative Drafts", "Guideline Values", "Guideline Log", "Verification", "Lists", "GV Original", "Name Index"]


def build():
    lib.init()
    lib.REG.clear(); lib.NAMES.clear(); lib.DOCS.clear(); lib.LABELS.clear()
    nb1.build_gv(); nb1.build_lists(); nb2.build_inputs(); nb2.space_register(); nb10.sim_import()
    nb3.spd12(); nb3.spd34(); nb3.wc_rwh(); nb3.wc_fixtures(); nb3.wc3()
    nb4.ee_energy(); nb4.ee1(); nb4.ee3_5(); nb5.bmr(); nb5.hwb_mr(); nb5.hwb26()
    nb6.gm_ip(); nb7.doc_tracker(); nb7.data_request(); nb7.scorecard(); nb7.narrative_drafts(); nb6.log_sheet(); nb7.query_tracker(); nb7.snapshots(); nb7.opportunity(); nb7.dashboard(); nb7.review_checks(); nb6.readme()
    layers.verification(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'verify_results.json')); nb7.gv_original(); nb7.name_index()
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
    out = sys.argv[1] if len(sys.argv) > 1 else 'blank.xlsx'
    wb.save(out)
    print('saved', out, len(wb.sheetnames), 'sheets', len(lib.NAMES), 'names')
