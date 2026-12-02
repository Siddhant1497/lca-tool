import sys, os; sys.path.insert(0, '.'); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shared'))
import lib
import layers
from lib import *
import nb1, nb2, nb3, nb4, nb5, nb6, nb7, nb8, nb9, nb10

ORDER = ["README", "Dashboard", "Scorecard", "Review Checks", "Next Points", "IGBC Queries", "Document Tracker", "Data Request", "Snapshots & Timeline", "Project Inputs", "Space Register",
         "Simulation Import",
         "PPD MR1-2", "PPD CR1-2", "PPD CR3-5", "PFO CR1-2", "PFO CR3-5", "PFO CR6-7", "TE CR1-3", "TE CR4-5",
         "EE MR1 & CR1", "EE MR2", "EE CR2-3", "WC MR1 & CR1", "WC MR2 & CR2", "WC CR3-5", "RM MR1 & CR4", "RM CR1-3 & CR5", "HWB MR1-2 & CR1", "HWB CR2-4",
         "IDO", "Narrative Drafts", "Guideline Values", "Guideline Log", "Verification", "Lists", "GV Original", "Name Index"]


def build():
    lib.init()
    lib.REG.clear(); lib.NAMES.clear(); lib.DOCS.clear(); lib.LABELS.clear()
    nb1.build_gv(); nb1.build_lists(); nb2.build_inputs(); nb2.space_register(); nb10.sim_import()
    nb3.ppd_mr(); nb3.ppd12(); nb3.ppd35(); nb4.pfo12(); nb4.pfo35(); nb4.pfo67(); nb4.te13(); nb4.te45()
    nb5.ee_energy(); nb5.ee_cx(); nb5.ee23(); nb6.wc_rwh(); nb6.wc_fixtures(); nb6.wc35()
    nb7.rm_waste(); nb7.rm_other(); nb7.hwb_mr(); nb7.hwb24()
    nb8.id_sheet(); nb9.doc_tracker(); nb9.data_request(); nb9.scorecard(); nb9.narrative_drafts(); nb8.log_sheet(); nb9.query_tracker(); nb9.snapshots(); nb9.opportunity(); nb9.dashboard(); nb9.review_checks(); nb8.readme()
    layers.verification(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'verify_results.json')); nb9.gv_original(); nb9.name_index()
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
