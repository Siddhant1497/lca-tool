"""Green Homes V3.0: Simulation Import – daylight lux by room and energy by typology."""
from common import *
import lib
from lib import *

N_D = 400


def sim_import():
    sh = S("Simulation Import", tab="2E75B6", widths={"A": 2, "B": 24, "C": 26, "D": 14, "E": 18, "F": 3, "G": 30}, standard=False)
    sh.span_end = "E"
    sh.cpl = 160
    sh.head("Simulation Import – paste results instead of retyping them",
            "Paste values (Paste Special > Values) into the yellow columns. Typology and room names must match 'Project Inputs' and the Room Register. A value typed on the Room Register or the energy tab overrides the imported one.")
    sh.section("1. Daylight – simulated illuminance by room (feeds Room Register and RHW MR1 / CR1)")
    sh.text(["Simulation route: 21 September, 12 noon, clear sky. Enter the illuminance the guide asks for at the work plane for each regularly occupied room of the best-, average- and worst-case floors (DesignBuilder, IES VE or Ladybug).",
             "Compliance band: 110 lux minimum and the maximum on Guideline Values (open point: 2000 or 2200 lux)."])
    f, l = grid(sh, ["Typology (as on Project Inputs)", "Room name (as on the Room Register)", "Illuminance (lux)", "Found on Room Register?"], N_D, [
        dict(kind="in"), dict(kind="in"), dict(kind="in", fmt=FMT_INT),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(C%d="","",IF(COUNTIFS(RR_TYPO,B%d,RR_NAME,C%d)>0,"Yes","No – check name"))' % (r, r, r)),
    ], height=32)
    for r in range(f, l + 1):
        sh.ws["G%d" % r].value = '=B%d&"|"&C%d' % (r, r)
    sh.ws.column_dimensions["G"].hidden = True
    add_name("IMPH_KEY", sh.title, "G%d:G%d" % (f, l))
    add_name("IMPH_LUX", sh.title, "D%d:D%d" % (f, l))
    sh.cf_status("E%d:E%d" % (f, l))
    sh.ws.conditional_formatting.add("E%d:E%d" % (f, l), FormulaRule(formula=['E%d="Yes"' % f], **GREEN_CF))
    sh.kv("Rows not matched to the Room Register", '=COUNTIF(E%d:E%d,"No*")' % (f, l), "res", "0", name="IMPH_DMiss")
    sh.section("2. Energy – annual results by typology / use (feeds EE MR2 & CR1, simulation route)")
    sh.text(["Baseline per Annexure 6 is the average of the 0, 90, 180 and 270 degree orientations. Use the same typology names as in the simulation table on EE MR2 & CR1."])
    f2, l2 = grid(sh, ["Typology / use", "Baseline 0 deg (kWh)", "Baseline 90 deg (kWh)", "Baseline 180 deg (kWh)", "Baseline 270 deg (kWh)", "Baseline average (kWh)", "Proposed (kWh)"], 12, [
        dict(kind="in"), dict(kind="in", fmt=FMT_INT), dict(kind="in", fmt=FMT_INT), dict(kind="in", fmt=FMT_INT), dict(kind="in", fmt=FMT_INT),
        dict(kind="calc", fmt=FMT_INT, v=lambda r, i: '=IF(COUNT(C%d:F%d)=0,"",AVERAGE(C%d:F%d))' % (r, r, r, r)),
        dict(kind="in", fmt=FMT_INT),
    ], height=32)
    sh.ws.column_dimensions["F"].width = 14
    sh.ws.column_dimensions["H"].width = 14
    add_name("IMPH_TYP", sh.title, "B%d:B%d" % (f2, l2))
    add_name("IMPH_BAVG", sh.title, "G%d:G%d" % (f2, l2))
    add_name("IMPH_PROP", sh.title, "H%d:H%d" % (f2, l2))
    sh.freeze("A4")
    return sh
