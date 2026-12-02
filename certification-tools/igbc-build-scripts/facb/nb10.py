"""Factory V2.0: Simulation Import – paste daylight and energy results from DesignBuilder, IES VE, Ladybug or similar."""
from common import *
import lib
from lib import *

N_D = 400
N_E = 200
END_USES = ["Space cooling", "Space heating", "Fans", "Pumps", "Heat rejection", "Interior lighting", "Exterior lighting", "Receptacle / equipment", "Domestic hot water",
            "Lifts and escalators", "Process", "Other"]


def sim_import():
    sh = S("Simulation Import", tab="2E75B6", widths={"A": 2, "B": 20, "C": 32, "D": 14, "E": 14, "F": 14, "G": 14, "H": 16, "I": 3, "J": 30}, standard=False)
    sh.span_end = "H"
    sh.cpl = 180
    sh.head("Simulation Import – paste results instead of retyping them",
            "Paste values (Paste Special > Values) into the yellow columns. Space and building names must match the Space Register and the building list. "
            "A value typed on the Space Register or the energy tab always overrides the imported one.")
    sh.section("1. Daylight – share of each space meeting UDI 100-2,000 lux (feeds Space Register and IEQ CR6)")
    sh.text(["DesignBuilder (Radiance, daylight autonomy / UDI), IES VE (RadianceIES) or Ladybug / Honeybee: run an annual climate-based simulation at work-plane height, occupied 8 am-5 pm (8 hours a day), and report for each space the area achieving UDI 100-2,000 lux for at least 50% of the occupied hours (IGBC Factory V2.0 IEQ CR6).",
             "Enter either the area meeting UDI or the percentage – not both. The ECBC 2017 daylight extent factor method can be used instead; enter its result the same way."])
    f, l = grid(sh, ["Building (as on the building list)", "Space name (as on the Space Register)", "Floor area (m2)", "Area meeting UDI 100-2,000 lux (m2)", "Share meeting UDI (%)", "Share used", "Found on Space Register?"], N_D, [
        dict(kind="in"), dict(kind="in"), dict(kind="in", fmt=FMT_AREA), dict(kind="in", fmt=FMT_AREA), dict(kind="in", fmt=FMT_PCT),
        dict(kind="calc", fmt=FMT_PCT, v=lambda r, i: '=IF(C%d="","",IF(ISNUMBER(F%d),MIN(1,F%d),IF(AND(N(D%d)>0,ISNUMBER(E%d)),MIN(1,E%d/D%d),"")))' % (r, r, r, r, r, r, r)),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(C%d="","",IF(COUNTIFS(SR_BLD,B%d&"",SR_NAME,C%d)>0,"Yes","No – check name"))' % (r, r, r)),
    ], height=47)
    for r in range(f, l + 1):
        sh.ws["J%d" % r].value = '=B%d&"|"&C%d' % (r, r)
    sh.ws.column_dimensions["J"].hidden = True
    add_name("IMP_DKEY", sh.title, "J%d:J%d" % (f, l))
    add_name("IMP_DSH", sh.title, "G%d:G%d" % (f, l))
    sh.cf_status("H%d:H%d" % (f, l))
    sh.ws.conditional_formatting.add("H%d:H%d" % (f, l), FormulaRule(formula=['H%d="Yes"' % f], **GREEN_CF))
    sh.kv("Rows pasted", '=COUNTA(C%d:C%d)' % (f, l), "calc", "0")
    sh.kv("Rows not matched to the Space Register", '=COUNTIF(H%d:H%d,"No*")' % (f, l), "res", "0", name="IMP_DMiss")
    sh.section("2. Energy – annual energy cost by building and end use (feeds EE MR2 & CR2 Option 2)")
    sh.text(["Paste one row per building and end use from the simulation report (base case and proposed case). A single-building project uses 'Whole project' as the building name. "
             "Factory V2.0 Option 2 awards points on energy cost savings (NBC 2016 or ASHRAE 90.1-2016 Appendix G). Paste energy cost (Rs/yr) in both columns, or kWh only if one blended tariff applies to every fuel."])
    f2, l2 = grid(sh, ["Building", "End use", "Base case (Rs/yr)", "Proposed case (Rs/yr)", "Saving", "Building known?"], N_E, [
        dict(kind="in"), dict(kind="in", dv=END_USES), dict(kind="in", fmt=FMT_INT), dict(kind="in", fmt=FMT_INT),
        dict(kind="calc", fmt="0.0%", v=lambda r, i: '=IF(N(D%d)>0,1-N(E%d)/D%d,"")' % (r, r, r)),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(B%d="","",IF(OR(COUNTIF(BLD_NAME,B%d)>0,B%d="Whole project"),"Yes","No – check name"))' % (r, r, r)),
    ], height=32)
    add_name("IMP_EBLD", sh.title, "B%d:B%d" % (f2, l2))
    add_name("IMP_EUSE", sh.title, "C%d:C%d" % (f2, l2))
    add_name("IMP_EBASE", sh.title, "D%d:D%d" % (f2, l2))
    add_name("IMP_EPROP", sh.title, "E%d:E%d" % (f2, l2))
    sh.cf_status("G%d:G%d" % (f2, l2))
    sh.kv("Rows with an unknown building name", '=COUNTIF(G%d:G%d,"No*")' % (f2, l2), "res", "0", name="IMP_EMiss")
    sh.section("3. End-use summary (project)")
    sh.header(["End use", "Base case (Rs/yr)", "Proposed (Rs/yr)", "Saving"])
    for u in END_USES:
        r = sh.r
        sh.cell("B%d" % r, u, border=True)
        sh.cell("C%d" % r, '=SUMIFS(IMP_EBASE,IMP_EUSE,B%d)' % r, "calc", "#,##0;-#,##0;", align="center")
        sh.cell("D%d" % r, '=SUMIFS(IMP_EPROP,IMP_EUSE,B%d)' % r, "calc", "#,##0;-#,##0;", align="center")
        sh.cell("E%d" % r, '=IF(C%d>0,1-D%d/C%d,"")' % (r, r, r), "calc", "0.0%", align="center")
        sh.r += 1
    sh.freeze("A4")
    return sh
