"""NB V4 stage 6: Building Materials & Resources and Indoor Environmental Quality tabs."""
from common import *
import lib
from lib import *


# ============================ BMR ============================
def bmr_waste():
    sh = new_credit("BMR MR1-2 & CR3", "BMR Mandatory Requirements 1 and 2; Credit 3 – Waste Segregation, Organic Waste Management Post-occupancy",
                    "Segregation checklist, on-site organic waste treatment (mandatory 50%) and the enhanced organic and landscape waste credit.", "BMR")
    requirement(sh, [
        "MR1: four-stream segregation at source on all floors and common areas - biodegradable / organic; dry and recyclable; sanitary and medical; special care (CFL, tube lights, expired medicines, batteries). Divert to a centralised facility with separate bins for hazardous and e-waste. Follow SWM Rules 2026 and MoEF hazardous-waste guidelines; permanent signage on bins at building and central facility. [V4.0]",
        "MR2: on-site treatment of at least 50% of organic (kitchen) waste, including tenant areas; manure or biogas utilised. The organic waste converter (OWC) room is enclosed with exhaust or mechanical ventilation, self-closing door and deck-to-deck partition. Converter energy not more than 0.06 kW/kg. "
        "Buildings under 5,000 m2 BUA may hand wet waste to the local body if pick-up exists. [V4.0]",
        "Waste generation: 0.06 kg per person per day for total occupants and visitors, or the local byelaw if stricter; 0.18 kg per person per day for occupants catered by hotels, restaurants and food courts with a kitchen. Landscape waste 0.2 kg/m2/day or byelaw. [V4.0]",
        "CR3 Option 1: on-site treatment of 100% organic waste plus at least 50% of landscape waste = 1 point; 100% organic plus 95% landscape = 2 points. Option 2: biogas plant for 100% of organic and landscape waste (waste to energy) = 2 points. [V4.0]",
    ], "1. Guideline requirements")
    sh.section("2. BMR MR1 – segregation")
    f, l = yn(sh, ["Four-stream segregation at source on all floors and common areas", "Separate bins for hazardous waste and e-waste at the centralised facility",
                   "Permanent signage on bins at the building and the central facility", "Compliance with SWM Rules 2026 and MoEF hazardous-waste guidelines"], "Requirement")
    result(sh, "BMR_MR1", mr=all_yes(rng(sh, f, l)), heading="Result – BMR MR1")
    sh.section("3. Waste generation")
    hd = sh.kv("Occupants and visitors (headcount) – leave blank to use FTE total", None, "in", FMT_NUM)
    sh.kv("Occupants and visitors used", "=IF(N(%s)>0,%s,N(FTE_Total))" % (hd, hd), "calc", FMT_NUM, name="BMR_Occ")
    sh.kv("Occupants catered by an on-site kitchen", "=MIN(N(FTE_Kitchen),BMR_Occ)", "calc", FMT_NUM, name="BMR_Cat")
    bl = sh.kv("Local byelaw rate if stricter (kg/person/day, optional)", None, "in", "0.000")
    sh.kv("Organic waste generated (kg/day)", "=(BMR_Occ-BMR_Cat)*MAX(GV_BMR_FOOD,N(%s))+BMR_Cat*MAX(GV_BMR_FOOD_KIT,N(%s))" % (bl, bl), "res", FMT_NUM, name="BMR_Org")
    sh.kv("Landscape waste generated (kg/day) = landscape area x 0.2 kg/m2/day", "=N(Landscape_Area)*GV_BMR_LAND", "res", FMT_NUM, name="BMR_Land")
    sh.section("4. On-site treatment")
    oc = sh.kv("Organic waste treated on site by OWC / composting (kg/day capacity)", None, "in", FMT_NUM)
    lc = sh.kv("Landscape waste treated on site (kg/day capacity)", None, "in", FMT_NUM)
    en = sh.kv("OWC specific energy consumption (kW per kg)", None, "in", "0.000")
    bg = sh.kv("Biogas plant treats 100% of organic and landscape waste (Option 2)?", None, "in", dv="L_YesNo")
    sh.kv("Organic waste treated on site", '=IF(N(BMR_Org)>0,MIN(1,N(%s)/BMR_Org),"")' % oc, "res", FMT_PCT, name="BMR_OrgPct")
    sh.kv("Landscape waste treated on site", '=IF(N(BMR_Land)>0,MIN(1,N(%s)/BMR_Land),IF(N(%s)>=0,1,""))' % (lc, lc), "res", FMT_PCT, name="BMR_LandPct",
          note="Shows 100% when the project has no landscape waste.")
    f2, l2 = yn(sh, ["OWC room enclosed with exhaust / mechanical ventilation, self-closing door and deck-to-deck partition", "Manure or biogas utilised on site",
                     "Wet-waste hand-over to local body (only for BUA under 5,000 m2 with confirmed pick-up) – mark N/A otherwise"], "Design check")
    sh.kv("Handing over to the local body is allowed for this BUA?", '=IF(N(BUA_Total)<GV_BMR_SMALL_BUA,"Yes","No")', "calc")
    mr2 = ('IF(NOT(ISNUMBER(BMR_OrgPct)),"Enter data",IF(OR(AND(BMR_OrgPct>=GV_BMR2_PCT,ISNUMBER(%s),N(%s)<GV_BMR_OWC_KW,%s="Yes",%s="Yes"),AND(N(BUA_Total)<GV_BMR_SMALL_BUA,%s="Yes")),"Compliant","Not compliant"))') % (en, en, "C%d" % f2, "C%d" % (f2 + 1), "C%d" % (f2 + 2))
    result(sh, "BMR_MR2", mr=mr2, heading="Result – BMR MR2")
    p1 = ('IF(AND(ISNUMBER(BMR_OrgPct),BMR_OrgPct>=1,N(%s)<GV_BMR_OWC_KW),IF(BMR_LandPct>=INDEX(LAD_BMR3_LS_T,3),2,IF(BMR_LandPct>=INDEX(LAD_BMR3_LS_T,2),1,0)),0)') % en
    sh.kv("Option 1 points", "=" + p1, "calc", "0", name="BMR3_P1")
    sh.kv("Option 2 points (biogas plant)", '=IF(%s="Yes",2,0)' % bg, "calc", "0", name="BMR3_P2")
    result(sh, "BMR_3", pts="=MAX(BMR3_P1,BMR3_P2)", maxpts=2, stat='=IF(NOT(ISNUMBER(BMR_OrgPct)),"Enter data",IF(MAX(BMR3_P1,BMR3_P2)>0,"Compliant","Not compliant"))', heading="Result – BMR CR3")
    docs(sh, [
        ("MR1: narrative on four-stream segregation; layout of segregation bins and the central facility; signage; owner declaration", "Both"),
        ("MR2 and CR3: narrative; waste-generation and treatment-capacity calculation (this tab); OWC / biogas cut-sheets showing specific energy; plan of OWC room; owner declaration", "Both"),
        ("Purchase invoices, commissioning report and photographs of OWC, bins and signage", "Certification"),
    ], "5. Documents to submit")
    return sh


def bmr1():
    sh = new_credit("BMR CR1", "BMR Credit 1 – Building Reuse and Sustainable Materials Procurement (up to 5 points)",
                    "Material reuse (1 point, major renovation only) and certified green products (4 points major renovation, 5 points new building). Products come from 'Material Master'.", "BMR")
    requirement(sh, [
        "Option 1 material reuse (1 point, major renovation only): retain at least 50% (by area) of structural and / or at least 25% of non-structural (interior) elements. Exemplary performance: retain at least 75% structural and / or 50% non-structural. [V4.0]",
        "Option 2 green materials procurement (5 points new building, 4 points major renovation): certified green products (GreenPro or other Type 1 ecolabel). Civil materials: 2 products = 1 point, 4 = 2, 6 = 3. Electrical / mechanical systems and equipment: 2 products = 1 point. Other categories (plumbing fixtures, housekeeping chemicals, wood / furniture): 2 products = 1 point. [V4.0]",
        "Civil includes glazing, insulation, paints, adhesives, fly-ash blocks, cement, concrete, false ceiling, wood, flooring, gypsum products and high-reflective materials. Materials addressed in another credit (for example CRI carpet) cannot count. Tenant-occupied: materials outside the developer's scope cannot count. [V4.0]",
    ])
    sh.section("2. Option 1 – material reuse (major renovation only)")
    ts = sh.kv("Structural elements – total area of existing building (m2)", None, "in", FMT_AREA)
    rs = sh.kv("Structural elements retained (m2)", None, "in", FMT_AREA)
    tn = sh.kv("Non-structural (interior) elements – total area of existing building (m2)", None, "in", FMT_AREA)
    rn = sh.kv("Non-structural elements retained (m2)", None, "in", FMT_AREA)
    sh.kv("Structural retained", '=IF(N(%s)>0,N(%s)/%s,"")' % (ts, rs, ts), "res", FMT_PCT, name="BMR1_S")
    sh.kv("Non-structural retained", '=IF(N(%s)>0,N(%s)/%s,"")' % (tn, rn, tn), "res", FMT_PCT, name="BMR1_N")
    sh.kv("Option 1 point", '=IF(Is_Reno=1,IF(OR(AND(ISNUMBER(BMR1_S),N(BMR1_S)>=GV_BMR1_REUSE_S),AND(ISNUMBER(BMR1_N),N(BMR1_N)>=GV_BMR1_REUSE_N)),1,0),0)', "calc", "0", name="BMR1_P1")
    sh.kv("Exemplary performance eligible?", '=IF(Is_Reno=1,IF(OR(N(BMR1_S)>=GV_BMR1_EX_S,N(BMR1_N)>=GV_BMR1_EX_N),"Yes","No"),"N/A")', "calc", name="Ex_BMR1")
    sh.section("3. Option 2 – certified green products (from Material Master)")
    sh.kv("Qualifying civil products", "=PR_Civil", "calc", "0")
    sh.kv("Civil points (2 = 1, 4 = 2, 6 = 3)", "=" + ladder_pts("PR_Civil", "LAD_BMR1_CIV_T", "LAD_BMR1_CIV_P"), "calc", "0", name="BMR1_PC")
    sh.kv("Qualifying electrical / mechanical products", "=PR_EM", "calc", "0")
    sh.kv("Electrical / mechanical point", "=IF(PR_EM>=GV_BMR1_PROD,1,0)", "calc", "0", name="BMR1_PE")
    sh.kv("Qualifying other products", "=PR_Other", "calc", "0")
    sh.kv("Other categories point", "=IF(PR_Other>=GV_BMR1_PROD,1,0)", "calc", "0", name="BMR1_PO")
    sh.kv("Procurement points (capped at 5 new / 4 major renovation)", "=MIN(IF(Is_Reno=1,GV_BMR1_MAX_RENO,GV_BMR1_MAX_NEW),BMR1_PC+BMR1_PE+BMR1_PO)", "calc", "0", name="BMR1_P2")
    result(sh, "BMR_1", pts="=MIN(5,BMR1_P1+BMR1_P2)", maxpts=5, stat='=IF(AND(PR_Civil+PR_EM+PR_Other=0,N(BMR1_S)+N(BMR1_N)=0),"Enter data",IF(BMR1_P1+BMR1_P2>0,"Compliant","Not compliant"))', heading="4. Result")
    docs(sh, [
        ("Option 1: narrative; drawings showing retained and new elements; area calculation of structure and interiors retained (pre-renovation survey)", "Both"),
        ("Option 2: narrative; list of products with GreenPro / Type 1 ecolabel certificates and validity; owner declaration", "Precert"),
        ("Option 2: purchase invoices for certified products; photographs", "Certification"),
    ], "5. Documents to submit")
    return sh


def bmr2():
    sh = new_credit("BMR CR2", "BMR Credit 2 – Embodied Carbon Assessment (2 to 4 points, reporting-based)",
                    "Embodied carbon of materials from the BOQ, reported in kg CO2e per m2 of built-up area. The BOQ is entered on 'Material Master'.", "BMR")
    requirement(sh, [
        "Option 1 (2 points): embodied carbon of high-impact materials - steel, concrete, cement, blocks, glass - from the BOQ, reported as kg CO2e/m2 BUA. Elements: substructure (concrete, reinforcement / structural steel), superstructure (concrete, steel, structural timber), external envelope (glass, bricks / blocks). [V4.0]",
        "Option 2 (4 points): extended materials (steel, concrete, cement, blocks, glass, aluminium, gypsum, metal, wood, tiles, RMC, stone / marble, UPVC and others) including insulation and metal cladding; internal elements for owner-occupied buildings (partitions, drywall, gypsum boards, frames, doors, laminates, tiles / stone); and MEP (HVAC, common lighting, common plumbing). [V4.0]",
        "LCA boundary: A1-A3 plus A4 only (excludes A5, B and C). Data from GreenPro / ecolabel, ISO 14067 verified or peer-reviewed factors. There is no quantitative threshold; the credit is for reporting. No exemplary performance. [V4.0]",
    ])
    sh.section("2. Coverage of the BOQ")
    classes = [("Steel", "Opt 1 and 2", "Yes"), ("Concrete", "Opt 1 and 2", "Yes"), ("Cement", "Opt 1 and 2", "Yes"), ("Blocks / bricks", "Opt 1 and 2", "Yes"), ("Glass", "Opt 1 and 2", "Yes"),
               ("Aluminium", "Opt 2", None), ("Gypsum", "Opt 2", None), ("Metal (other)", "Opt 2", None), ("Wood", "Opt 2", None), ("Tiles", "Opt 2", None), ("Stone / marble", "Opt 2", None),
               ("UPVC / plastics", "Opt 2", None), ("Insulation", "Opt 2", "Yes"), ("Metal cladding", "Opt 2", None), ("Doors / frames / laminates", "Opt 2 (owner-occupied)", "Yes"),
               ("HVAC", "Opt 2", "Yes"), ("Common lighting", "Opt 2", "Yes"), ("Common plumbing", "Opt 2", "Yes")]
    f, l = grid(sh, ["Material class", "Needed for", "Used in this project?", "BOQ lines", "Reported?"], len(classes), [
        dict(kind="label", v=lambda r, i: classes[i][0]), dict(kind="label", v=lambda r, i: classes[i][1]),
        dict(kind="in", align="center", v=lambda r, i: classes[i][2], dv="L_YesNo"),
        dict(kind="calc", fmt="0", v=lambda r, i: '=COUNTIF(BQ_CLASS,B%d)' % r),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(D%d="Yes",IF(E%d>0,"Yes","No"),"")' % (r, r)),
    ])
    sh.kv("Option 1 materials all reported", '=IF(COUNTIF(F%d:F%d,"Yes")=5,"Compliant","Not compliant")' % (f, f + 4), "calc", name="BMR2_O1")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.kv("Option 2 materials, MEP and (owner-occupied) internal elements reported", '=IF(AND(BMR2_O1="Compliant",COUNTIF(F%d:F%d,"No")=0,OR(Is_Tenant=1,F%d="Yes")),"Compliant","Not compliant")' % (f + 5, l, f + 14), "calc", name="BMR2_O2",
          note="Mark each extended class 'Yes' if the project uses it; it then needs BOQ lines. Doors / frames / laminates are needed only for owner-occupied buildings.")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.section("3. Reporting")
    sh.kv("Embodied carbon A1-A3 (kg CO2e)", "=EC_A13", "calc", FMT_INT)
    sh.kv("Embodied carbon A4 (kg CO2e)", "=EC_A4", "calc", FMT_INT)
    sh.kv("Embodied carbon intensity A1-A4 (kg CO2e per m2 BUA)", "=EC_Intensity", "res", FMT_NUM, name="BMR2_EC")
    f2, l2 = yn(sh, ["Boundary is A1-A3 plus A4 only (A5, B and C excluded)", "Emission factors are from GreenPro / ecolabel, ISO 14067-verified EPDs or peer-reviewed sources (listed in Material Master)", "Result reported in kg CO2e per m2 of built-up area"], "Reporting check")
    sh.kv("Option 1 points", '=IF(AND(BMR2_O1="Compliant",ISNUMBER(BMR2_EC),COUNTIF(C%d:C%d,"Yes")=3),2,0)' % (f2, l2), "calc", "0", name="BMR2_P1")
    sh.kv("Option 2 points", '=IF(AND(BMR2_O2="Compliant",ISNUMBER(BMR2_EC),COUNTIF(C%d:C%d,"Yes")=3),4,0)' % (f2, l2), "calc", "0", name="BMR2_P2")
    result(sh, "BMR_2", pts="=MAX(BMR2_P1,BMR2_P2)", maxpts=4, stat='=IF(NOT(ISNUMBER(BMR2_EC)),"Enter data",IF(MAX(BMR2_P1,BMR2_P2)>0,"Compliant","Not compliant"))', heading="4. Result")
    docs(sh, [
        ("Narrative on scope (Option 1 or 2) and data sources; BOQ with quantities by building element; embodied-carbon calculation (Material Master)", "Both"),
        ("GreenPro / ecolabel certificates or EPDs (ISO 14067 verified) and peer-reviewed emission factors; transport distances", "Both"),
        ("Owner declaration; final BOQ and purchase invoices at certification", "Certification"),
    ], "5. Documents to submit")
    return sh


def bmr4():
    sh = new_credit("BMR CR4", "BMR Credit 4 – Towards Zero Waste to Landfill (2 points)",
                    "Option 1 construction waste diversion (1 point) and Option 2 zero-waste roadmap for the post-occupancy stage (1 point).", "BMR")
    requirement(sh, [
        "Option 1 (1 point): at least 75% of construction waste in the owner / developer's scope diverted from landfill by reuse or recycling - non-hazardous, packaging and hazardous streams. Designated waste yard. Exclude excavated earth, stones and temporary materials. Use one consistent metric (weight or volume). Exemplary performance: at least 95% diverted. [V4.0]",
        "Option 2 (1 point): roadmap towards zero waste to landfill after occupancy - contracts with authorised agencies, a renovation / fit-out waste plan and monitoring. [V4.0]",
    ])
    sh.section("2. Option 1 – construction waste")
    mu = sh.kv("Unit used (weight or volume)", "Tonnes", "in", dv='"Tonnes,m3"')
    f, l = grid(sh, ["Waste stream", "Generated", "Diverted from landfill (reuse / recycling)"], 6, [
        dict(kind="in"), dict(kind="in", fmt=FMT_NUM), dict(kind="in", fmt=FMT_NUM),
    ])
    sh.kv("Total generated", "=SUM(%s)" % colrng(sh, f, l, "C"), "calc", FMT_NUM)
    sh.kv("Total diverted", "=SUM(%s)" % colrng(sh, f, l, "D"), "calc", FMT_NUM)
    sh.kv("Share diverted from landfill", '=IF(SUM(%s)>0,SUM(%s)/SUM(%s),"")' % (colrng(sh, f, l, "C"), colrng(sh, f, l, "D"), colrng(sh, f, l, "C")), "res", FMT_PCT, name="BMR4_Div")
    yy = yn(sh, ["Designated waste yard on site", "Excavated earth, stones and temporary materials excluded; one consistent metric used"], "Check")
    sh.kv("Option 1 point", '=IF(AND(ISNUMBER(BMR4_Div),BMR4_Div>=GV_BMR4_DIV,COUNTIF(C%d:C%d,"Yes")=2),1,0)' % yy, "calc", "0", name="BMR4_P1")
    sh.kv("Exemplary performance eligible? (95% or more)", '=IF(ISNUMBER(BMR4_Div),IF(BMR4_Div>=GV_BMR4_EX,"Yes","No"),"")', "calc", name="Ex_BMR4")
    sh.section("3. Option 2 – roadmap")
    y2 = yn(sh, ["Contracts or MoUs with authorised waste agencies (recyclers, e-waste, hazardous)", "Renovation / fit-out waste plan for tenants and occupants", "Monitoring of waste quantities and diversion (records, reporting)"], "Roadmap element")
    sh.kv("Option 2 point", '=IF(COUNTIF(C%d:C%d,"Yes")=3,1,0)' % y2, "calc", "0", name="BMR4_P2")
    result(sh, "BMR_4", pts="=BMR4_P1+BMR4_P2", maxpts=2, stat='=IF(AND(NOT(ISNUMBER(BMR4_Div)),BMR4_P2=0),"Enter data",IF(BMR4_P1+BMR4_P2>0,"Compliant","Not compliant"))', heading="4. Result")
    docs(sh, [
        ("Option 1: narrative; construction-waste management plan; waste log by stream; hauler / recycler receipts; calculation of diversion (this tab)", "Both"),
        ("Option 2: roadmap document; contracts with authorised agencies; fit-out waste plan; monitoring format", "Both"),
        ("Photographs of waste yard and segregation", "Certification"),
    ], "5. Documents to submit")
    return sh


# ============================ IEQ ============================
def ieq_mr():
    sh = new_credit("IEQ MR1-2", "IEQ Mandatory Requirement 1 – Minimum Fresh Air Ventilation; Mandatory Requirement 2 – Tobacco Smoke Control",
                    "Mechanical ventilation per ASHRAE 62.1-2022 and natural ventilation by openable area. Room data comes from 'Space Register'.", "IEQ")
    requirement(sh, [
        "MR1 Option 1 (mechanically ventilated): ASHRAE 62.1-2022 ventilation rates in all regularly occupied areas. Unitary AC serving under 10% of regularly occupied area can use Option 2. Exhaust outlets at least 3 m above ground and away from doors and windows; fresh-air intake at least 7.6 m from exhaust stacks and cooling towers. Inline fans only for spaces under 100 m2 integrated with indoor units. AHU louver face velocity 2.0-2.5 m/s. [V4.0]",
        "Tenant scope: the lease mandates fresh air per ASHRAE 62.1-2022, installed and operational in at least 50% of regularly occupied areas at certification. [V4.0]",
        "MR1 Option 2 (naturally ventilated): openable area at least 8% of carpet area for regularly occupied spaces under 100 m2 and 12% for spaces of 100 m2 or more; only openable area counts; no obstruction within 2 m; intake at least 7.6 m from exhaust, parking and cooling towers. Options 1 and 2 may be combined. [V4.0]",
        "MR2: Option 1 no smoking in the project (per MoHFW); Option 2 outdoor smoking areas at least 7.6 m from all outdoor air intakes; Option 3 designated smoking rooms exhausted directly outdoors with no recirculation, deck-to-deck impermeable partitions, sealed, conditioned air not returned, exhaust at least 7.6 m from entries and intakes, ventilation per ASHRAE 62.1-2022. [V4.0]",
    ])
    sh.section("2. IEQ MR1 – summary from Space Register")
    sh.kv("Regularly occupied area", "=RO_Area", "calc", FMT_AREA)
    sh.kv("Mechanically ventilated area", "=SR_MV_Area", "calc", FMT_AREA)
    sh.kv("Naturally ventilated area", "=SR_NV_Area", "calc", FMT_AREA)
    sh.kv("Naturally ventilated area meeting the openable-area limit", "=SR_NVOK_Area", "calc", FMT_AREA)
    sh.kv("Spaces on the register that fail the openable-area test", '=COUNTIF(SR_NVOK,"No")', "calc", "0", name="IEQ1_NVFail")
    sh.kv("Fresh air installed and operational (mechanical area)", '=IF(SR_MV_Area>0,SR_Fresh_Area/SR_MV_Area,"")', "calc", FMT_PCT, name="IEQ1_FreshPct")
    sh.kv("Natural ventilation result", '=IF(SR_NV_Area=0,"N/A",IF(IEQ1_NVFail=0,"Compliant","Not compliant"))', "calc", name="IEQ1_NV")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.section("3. Option 1 – mechanical ventilation design")
    lv = sh.kv("AHU louver face velocity (m/s)", None, "in", FMT_NUM)
    sh.kv("Louver velocity check", '=IF(NOT(ISNUMBER(%s)),"Enter data",IF(AND(%s>=GV_IEQ1_VEL_MIN,%s<=GV_IEQ1_VEL_MAX),"Compliant","Not compliant"))' % (lv, lv, lv), "calc", name="IEQ1_Vel")
    sh.cf_status("C%d" % (sh.r - 1))
    f, l = yn(sh, ["Ventilation rates per ASHRAE 62.1-2022 in all regularly occupied mechanically ventilated areas", "Exhaust outlets at least 3 m above ground and away from doors and windows",
                   "Fresh-air intake at least 7.6 m from exhaust stacks, cooling towers and similar sources", "Inline fans only in spaces under 100 m2 integrated with indoor units",
                   "Natural ventilation: no obstruction within 2 m of openings; intake at least 7.6 m from exhaust, parking and cooling towers (N/A if no natural ventilation)",
                   "Tenant-occupied: lease mandates ASHRAE 62.1-2022 fresh air (N/A if owner-occupied)"], "Requirement")
    tn = 'IF(Is_Tenant=1,IF(AND(ISNUMBER(IEQ1_FreshPct),N(IEQ1_FreshPct)>=GV_IEQ1_TENANT),"ok","fail"),"ok")'
    mr1 = ('IF(RO_Area=0,"Enter data",IF(AND(COUNTIF(C%d:C%d,"No")=0,COUNTBLANK(C%d:C%d)=0,IEQ1_NV<>"Not compliant",OR(SR_MV_Area=0,IEQ1_Vel="Compliant"),%s="ok"),"Compliant","Not compliant"))') % (f, l, f, l, tn)
    result(sh, "IEQ_MR1", mr=mr1, heading="Result – IEQ MR1")
    sh.section("4. IEQ MR2 – tobacco smoke control")
    op = sh.kv("Option chosen", "Option 1 – no smoking in the project", "in", dv='"Option 1 – no smoking in the project,Option 2 – outdoor smoking areas,Option 3 – designated smoking rooms"', span=4, name="IEQ2_Opt")
    d = sh.kv("Option 2: shortest distance from a smoking area to an outdoor air intake (m)", None, "in", FMT_NUM)
    f2, l2 = yn(sh, ["Option 1: no-smoking policy for the whole project, signage per MoHFW", "Option 3: smoking rooms exhausted directly outdoors, no recirculation, deck-to-deck partitions, sealed, conditioned air not returned",
                     "Option 3: exhaust at least 7.6 m from entries and intakes; ventilation per ASHRAE 62.1-2022"], "Item")
    mr2 = ('IF(LEFT(IEQ2_Opt,8)="Option 1",IF(C%d="Yes","Compliant","Not compliant"),IF(LEFT(IEQ2_Opt,8)="Option 2",IF(NOT(ISNUMBER(%s)),"Enter data",IF(%s>=GV_IEQ2_SMOKE_DIST,"Compliant","Not compliant")),IF(AND(C%d="Yes",C%d="Yes"),"Compliant","Not compliant")))') % (f2, d, d, f2 + 1, f2 + 2)
    result(sh, "IEQ_MR2", mr=mr2, heading="Result – IEQ MR2")
    docs(sh, [
        ("MR1 Option 1: narrative; ASHRAE 62.1-2022 ventilation calculation by space; HVAC schedule with fresh air; drawings showing exhaust and intake locations and distances", "Both"),
        ("MR1 Option 2: narrative; floor plans, window and door schedule; openable-area calculation (Space Register); section showing no obstruction", "Both"),
        ("MR1 tenant scope: lease agreement clause mandating fresh air; photographs of fresh-air installation and nameplates at certification", "Both"),
        ("MR2: narrative; no-smoking policy and signage, or plan showing smoking areas and distances, or smoking-room design with exhaust details; owner declaration; photographs", "Both"),
    ], "5. Documents to submit")
    return sh


def ieq12():
    sh = new_credit("IEQ CR1-2", "IEQ Credit 1 – Air Quality Management During Construction (1 point); Credit 2 – Low-emitting Materials (2 points)",
                    "Construction IAQ checklists and the VOC product register.", "IEQ")
    requirement(sh, [
        "CR1: Case A outdoor air quality - stockpile covers, water suppression, dust barriers, low-emission equipment, site barricading, green cloth enclosure, wheel washing and covered vehicles, air-quality monitors (if mandated) and reporting; and Case B IAQ management plan - scheduling, equipment protection, housekeeping, isolation and source control. No exemplary performance. [V4.0]",
        "CR2: any two of three options, 1 point each. Option 1: low-VOC paints and coatings on 95% of interior wall and ceiling area. Option 2: low-VOC adhesives and sealants. Option 3: carpets GreenPro or CRI Green Label Plus (eligible only if carpet is at least 10% of the total carpet / floor area). GreenPro-certified products are accepted; a VOC budget is allowed. [V4.0]",
        "VOC limits (g/L less water) are listed on Guideline Values section 7d. V4.0 prints 350 g/L for HVAC duct-insulation adhesive (V3.0 printed 850 g/L). [V4.0]",
    ])
    sh.section("2. IEQ CR1 – construction air quality")
    sh.sub("Case A – outdoor air quality")
    fa, la = yn(sh, ["Stockpiles covered", "Water suppression", "Dust barriers", "Low-emission construction equipment", "Site barricading and green cloth enclosure", "Wheel washing; vehicles covered",
                     "Air-quality monitors installed (N/A if not mandated)", "Reporting of dust and air-quality measures"], "Measure")
    sh.sub("Case B – IAQ management plan")
    fb, lb = yn(sh, ["Construction scheduling to limit contamination", "Protection of HVAC equipment and ducts", "Housekeeping (wet cleaning, vacuuming)", "Isolation of work areas", "Source control (low-emitting materials)"], "Measure")
    c1 = 'IF(COUNTBLANK(C%d:C%d)+COUNTBLANK(C%d:C%d)>0,"Enter data",IF(AND(COUNTIF(C%d:C%d,"No")=0,COUNTIF(C%d:C%d,"No")=0),"Compliant","Not compliant"))' % (fa, la, fb, lb, fa, la, fb, lb)
    result(sh, "IEQ_1", pts='=IF(%s="Compliant",1,0)' % c1, maxpts=1, stat="=" + c1, heading="Result – IEQ CR1")
    sh.section("3. IEQ CR2 – low-emitting materials")
    sh.sub("3.1 Product register (paints, coatings, adhesives, sealants)")
    f, l = grid(sh, ["Product (make and model)", "Material type", "VOC (g/L less water)", "Area applied (m2) – paints", "Limit", "Compliant?", "Compliant paint area"], 20, [
        dict(kind="in"), dict(kind="in", dv="VOC_TYPE"), dict(kind="in", fmt=FMT_INT), dict(kind="in", fmt=FMT_AREA),
        dict(kind="calc", fmt=FMT_INT, v=lambda r, i: '=IF(C%d="","",IFERROR(INDEX(VOC_LIMIT,MATCH(C%d,VOC_TYPE,0)),""))' % (r, r)),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(OR(NOT(ISNUMBER(D%d)),NOT(ISNUMBER(F%d))),"",IF(D%d<=F%d,"Yes","No"))' % (r, r, r, r)),
        dict(kind="calc", fmt="#,##0.00;-#,##0.00;", v=lambda r, i: '=IF(AND(G%d="Yes",IFERROR(INDEX(VOC_GROUP,MATCH(C%d,VOC_TYPE,0)),"")="Paint"),N(E%d),0)' % (r, r, r)),
    ], height=47)
    add_name("VP_TYPE", sh.title, colrng(sh, f, l, "C"))
    add_name("VP_OK", sh.title, colrng(sh, f, l, "G"))
    add_name("VP_PAINT", sh.title, colrng(sh, f, l, "H"))
    ia = sh.kv("Total interior wall and ceiling area to be painted (m2)", None, "in", FMT_AREA)
    sh.kv("Compliant paint and coating area (m2)", "=SUM(VP_PAINT)", "calc", FMT_AREA)
    sh.kv("Share of interior wall and ceiling area with low-VOC paint", '=IF(N(%s)>0,SUM(VP_PAINT)/%s,"")' % (ia, ia), "res", FMT_PCT, name="IEQ2_PaintPct")
    sh.kv("Listed products that exceed their limit", '=COUNTIFS(VP_OK,"No")', "calc", "0", name="IEQ2_Fail")
    sh.kv("Option 1 (paints) met", '=IF(ISNUMBER(IEQ2_PaintPct),IF(IEQ2_PaintPct>=GV_IEQ2_PCT,1,0),0)', "calc", "0", name="IEQ2_O1")
    sh.sub("3.2 Option 2 – adhesives and sealants")
    sh.kv("Adhesive / sealant products listed", '=COUNTIFS(VP_TYPE,"Adhesive*")', "calc", "0", name="IEQ2_NAdh")
    sh.kv("Option 2 (adhesives and sealants) met", '=IF(AND(N(IEQ2_NAdh)>0,COUNTIFS(VP_TYPE,"Adhesive*",VP_OK,"No")=0,COUNTIFS(VP_TYPE,"Adhesive*",VP_OK,"Yes")=IEQ2_NAdh),1,0)', "calc", "0", name="IEQ2_O2")
    sh.sub("3.3 Option 3 – carpets")
    ca = sh.kv("Total carpet area (m2)", None, "in", FMT_AREA)
    fa_ = sh.kv("Total floor area on which flooring is installed (m2)", None, "in", FMT_AREA)
    cc = sh.kv("Carpet area that is GreenPro or CRI Green Label Plus certified (m2)", None, "in", FMT_AREA)
    sh.kv("Carpet as share of flooring", '=IF(N(%s)>0,N(%s)/%s,"")' % (fa_, ca, fa_), "calc", FMT_PCT, name="IEQ2_CarpPct")
    sh.kv("Option 3 (carpets) met", '=IF(AND(ISNUMBER(IEQ2_CarpPct),N(%s)>0),IF(AND(IEQ2_CarpPct>=GV_IEQ2_CARPET,N(%s)>=N(%s)),1,0),0)' % (ca, cc, ca), "calc", "0", name="IEQ2_O3",
          note="Eligible only if carpet is at least 10% of the flooring; all carpet must be certified.")
    result(sh, "IEQ_2", pts="=MIN(GV_IEQ2_ANY,IEQ2_O1+IEQ2_O2+IEQ2_O3)", maxpts=2,
           stat='=IF(SUM(VP_PAINT)+N(IEQ2_NAdh)+N(%s)=0,"Enter data",IF(IEQ2_O1+IEQ2_O2+IEQ2_O3>0,"Compliant","Not compliant"))' % ca, heading="Result – IEQ CR2")
    docs(sh, [
        ("CR1: narrative on construction air-quality measures and IAQ management plan; photographs during construction; reports from monitors if mandated", "Both"),
        ("CR2: list of paints, coatings, adhesives and sealants with VOC content (technical data sheets or test reports) and areas; calculation of compliant area (this tab); GreenPro certificates", "Both"),
        ("CR2: carpet certificates (GreenPro or CRI Green Label Plus) and area calculation", "Both"),
        ("Purchase invoices and photographs of products used", "Certification"),
    ], "4. Documents to submit")
    return sh


def ieq3():
    sh = new_credit("IEQ CR3", "IEQ Credit 3 – IEQ Monitoring (4 points)",
                    "Option 1 IAQ monitoring (up to 3 points, by class) and Option 2 thermal-comfort monitoring (1 point).", "IEQ")
    requirement(sh, [
        "Option 1 (up to 3 points): monitor IAQ in at least 50% of regularly occupied spaces with at least 80% of measurements within the threshold; daily monitoring. Class C = 1 point, Class B = 2 points, Class A = 3 points. Thresholds on Guideline Values section 7e: CO2 above ambient +350 / +500 / +700 ppm; PM2.5 below 15 / 25 / 25; PM10 below 50 / 100 / 100 ug/m3; CO in parking below 2 / 9 / 9 ppm (Class A / B / C). [V4.0]",
        "Option 2 (1 point): temperature and humidity monitored in at least 50% of regularly occupied spaces within the band for at least 75% of operating hours. Low activity (offices, conference, workstations, cafeteria, common areas, reception): summer 24.5 +/- 2.5 deg C, winter 23.0 +/- 3.0 deg C, RH 30-70%. Medium activity (retail, malls): summer 23.0 +/- 3.0, winter 19.0 +/- 4.0. "
        "Operative temperature may be used instead; PMV between -0.5 and +0.5. [V4.0]",
    ])
    sh.section("2. Option 1 – IAQ monitoring")
    sh.kv("Share of regularly occupied area with IAQ monitored (Space Register)", '=IF(RO_Area>0,SR_IAQ_Area/RO_Area,"")', "res", FMT_PCT, name="IEQ3_IAQCov")
    sh.text(["For each parameter enter the share of measurements that fell within the Class A, B and C threshold. Mark a parameter 'No' under 'Applies?' if the project has none (for example no enclosed parking for CO)."], bullet=False, italic=True)
    names = ["CO2 (rise above ambient)", "PM2.5", "PM10", "CO (parking)"]
    f, l = grid(sh, ["Parameter", "Applies?", "Within Class A", "Within Class B", "Within Class C", "Best class met"], 4, [
        dict(kind="label", v=lambda r, i: names[i]), dict(kind="in", align="center", v=lambda r, i: "Yes", dv="L_YesNo"),
        dict(kind="in", fmt=FMT_PCT), dict(kind="in", fmt=FMT_PCT), dict(kind="in", fmt=FMT_PCT),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(C%d="No","n/a",IF(AND(ISNUMBER(D%d),D%d>=GV_IEQ3_MEAS),"A",IF(AND(ISNUMBER(E%d),E%d>=GV_IEQ3_MEAS),"B",IF(AND(ISNUMBER(F%d),F%d>=GV_IEQ3_MEAS),"C","-"))))' % (r, r, r, r, r, r, r)),
    ], height=32)
    sh.kv("Overall class (lowest of the applicable parameters)", '=IF(COUNTIF(G%d:G%d,"-")>0,"None",IF(COUNTIF(G%d:G%d,"A")+COUNTIF(G%d:G%d,"n/a")=ROWS(G%d:G%d),IF(COUNTIF(G%d:G%d,"A")=0,"None","A"),IF(COUNTIF(G%d:G%d,"C")>0,"C","B")))' % ((f, l) * 6), "res", name="IEQ3_Class")
    sh.kv("Option 1 points (A = 3, B = 2, C = 1)", '=IF(AND(ISNUMBER(IEQ3_IAQCov),N(IEQ3_IAQCov)>=GV_IEQ3_SPACES),IF(IEQ3_Class="A",3,IF(IEQ3_Class="B",2,IF(IEQ3_Class="C",1,0))),0)', "calc", "0", name="IEQ3_P1")
    sh.section("3. Option 2 – thermal comfort monitoring")
    sh.kv("Share of regularly occupied area with temperature and humidity monitored", '=IF(RO_Area>0,SR_TH_Area/RO_Area,"")', "res", FMT_PCT, name="IEQ3_THCov")
    sh.kv("Activity class", "Low (office, conference, workstation, cafeteria)", "in", dv="L_Activity", span=4, name="IEQ3_Act")
    sh.kv("Summer band used (deg C)", '=IF(LEFT(IEQ3_Act,3)="Low",TEXT(GV_TC_LOW_SUM-GV_TC_LOW_SUM_TOL,"0.0")&" to "&TEXT(GV_TC_LOW_SUM+GV_TC_LOW_SUM_TOL,"0.0"),TEXT(GV_TC_MED_SUM-GV_TC_MED_SUM_TOL,"0.0")&" to "&TEXT(GV_TC_MED_SUM+GV_TC_MED_SUM_TOL,"0.0"))', "calc")
    sh.kv("Winter band used (deg C)", '=IF(LEFT(IEQ3_Act,3)="Low",TEXT(GV_TC_LOW_WIN-GV_TC_LOW_WIN_TOL,"0.0")&" to "&TEXT(GV_TC_LOW_WIN+GV_TC_LOW_WIN_TOL,"0.0"),TEXT(GV_TC_MED_WIN-GV_TC_MED_WIN_TOL,"0.0")&" to "&TEXT(GV_TC_MED_WIN+GV_TC_MED_WIN_TOL,"0.0"))', "calc")
    sh.kv("Relative humidity band", '=TEXT(GV_TC_RH_LO,"0%")&" to "&TEXT(GV_TC_RH_HI,"0%")', "calc")
    hrs = sh.kv("Share of operating hours with temperature and RH inside the band", None, "in", FMT_PCT)
    sh.kv("Option 2 point", '=IF(AND(ISNUMBER(IEQ3_THCov),ISNUMBER(%s)),IF(AND(IEQ3_THCov>=GV_IEQ3_SPACES,%s>=GV_IEQ3_THERM_HRS),1,0),0)' % (hrs, hrs), "calc", "0", name="IEQ3_P2")
    result(sh, "IEQ_3", pts="=MIN(4,IEQ3_P1+IEQ3_P2)", maxpts=4, stat='=IF(AND(NOT(ISNUMBER(IEQ3_IAQCov)),NOT(ISNUMBER(IEQ3_THCov))),"Enter data",IF(IEQ3_P1+IEQ3_P2>0,"Compliant","Not compliant"))', heading="4. Result")
    docs(sh, [
        ("Narrative; layout showing sensor locations and coverage; sensor cut-sheets with accuracy and calibration; monitoring plan; owner declaration", "Both"),
        ("Option 1: IAQ monitoring data (daily) and percentage of measurements within thresholds by class", "Certification"),
        ("Option 2: temperature and humidity logs against the comfort band, or PMV / operative-temperature results", "Certification"),
    ], "5. Documents to submit")
    return sh


def ieq467():
    sh = new_credit("IEQ CR4,6,7", "IEQ Credit 4 – Minimise Indoor and Outdoor Pollutants (1); Credit 6 – Outdoor Views (1); Credit 7 – Occupant Well-being Facilities (1)",
                    "Three single-point credits.", "IEQ")
    requirement(sh, [
        "CR4: at least two of four measures, as applicable. Option 1 entryway systems at least 2 m long at all main entrances; Option 2 chemical storage and janitor rooms isolated with exhaust, self-closing door, deck-to-deck partition, negative pressure of 5 Pa and eco-friendly housekeeping chemicals; "
        "Option 3 MERV 13 / EU7 filters on fresh air installed after flush-out (mechanically ventilated); Option 4 germicidal / UV lamps on AHU cooling coils. Options 3 and 4 are not applicable where under tenant scope. No exemplary performance. [V4.0]",
        "CR6: direct line of sight to vision glazing (0.9-2.1 m above floor) for at least 75% of regularly occupied spaces, and no obstruction of the view for at least 8 m or access to sky, flora or fauna. Tenant-occupied: feasible typical floors / sections. Internal vegetated courtyards count; each building independently. No exemplary performance. [V4.0]",
        "CR7: at least two of the following, catering to at least 5% of building occupants at one time: wellness room (rest / prayer / nursing), yoga / meditation room, dedicated outdoor social space, spiritual space, gymnasium / fitness, rooftop garden / sky deck, indoor recreation (chess, carrom), library / art corner. No exemplary performance. [V4.0]",
    ])
    sh.section("2. IEQ CR4 – pollutants")
    f, l = yn(sh, ["Option 1: entryway systems at least 2 m long at all main entrances", "Option 2: chemical storage / janitor rooms isolated with exhaust, self-closing door, deck-to-deck partition, 5 Pa negative pressure, eco-friendly chemicals",
                   "Option 3: MERV 13 / EU7 filters on fresh air installed after flush-out (N/A if naturally ventilated or under tenant scope)", "Option 4: germicidal / UV lamps on AHU cooling coils (N/A if under tenant scope)"], "Option")
    result(sh, "IEQ_4", pts='=IF(COUNTIF(C%d:C%d,"Yes")>=GV_IEQ4_MIN,1,0)' % (f, l), maxpts=1,
          stat='=IF(COUNTBLANK(C%d:C%d)=%d,"Enter data",IF(COUNTIF(C%d:C%d,"Yes")>=GV_IEQ4_MIN,"Compliant","Not compliant"))' % (f, l, l - f + 1, f, l), heading="Result – IEQ CR4")
    sh.section("3. IEQ CR6 – outdoor views")
    sh.kv("Share of regularly occupied area with a direct view (project aggregate)", '=IF(RO_Area>0,SR_View_Area/RO_Area,"")', "calc", FMT_PCT)
    sh.kv("Share used (lowest building, or aggregate per the basis on Project Inputs)", '=IF(IEQ_Basis="Whole project (aggregate)",IF(RO_Area>0,SR_View_Area/RO_Area,""),PB_VIEW_MIN)', "res", FMT_PCT, name="IEQ6_Pct")
    f2, l2 = yn(sh, ["No obstruction of the view for at least 8 m, or access to sky, flora or fauna", "Vision glazing 0.9 to 2.1 m above finished floor level"], "Check")
    result(sh, "IEQ_6", pts='=IF(AND(ISNUMBER(IEQ6_Pct),N(IEQ6_Pct)>=GV_IEQ6_SHARE,COUNTIF(C%d:C%d,"Yes")=2),1,0)' % (f2, l2), maxpts=1,
          stat='=IF(NOT(ISNUMBER(IEQ6_Pct)),"Enter data",IF(AND(IEQ6_Pct>=GV_IEQ6_SHARE,COUNTIF(C%d:C%d,"Yes")=2),"Compliant","Not compliant"))' % (f2, l2), heading="Result – IEQ CR6")
    sh.section("4. IEQ CR7 – occupant well-being facilities")
    f3, l3 = yn(sh, ["Wellness room (rest / prayer / nursing)", "Yoga / meditation room", "Dedicated outdoor social space", "Spiritual space", "Gymnasium / fitness", "Rooftop garden / sky deck", "Indoor recreation (chess, carrom)", "Library / art corner"], "Facility provided")
    cap = sh.kv("Number of occupants the facilities can serve at one time", None, "in", FMT_INT)
    sh.kv("Share of building occupants served at one time", '=IF(N(FTE_Total)>0,N(%s)/FTE_Total,"")' % cap, "calc", FMT_PCT, name="IEQ7_Pct")
    result(sh, "IEQ_7", pts='=IF(AND(COUNTIF(C%d:C%d,"Yes")>=GV_IEQ7_MIN,ISNUMBER(IEQ7_Pct),N(IEQ7_Pct)>=GV_IEQ7_OCC),1,0)' % (f3, l3), maxpts=1,
          stat='=IF(COUNTBLANK(C%d:C%d)=%d,"Enter data",IF(AND(COUNTIF(C%d:C%d,"Yes")>=GV_IEQ7_MIN,N(IEQ7_Pct)>=GV_IEQ7_OCC),"Compliant","Not compliant"))' % (f3, l3, l3 - f3 + 1, f3, l3), heading="Result – IEQ CR7")
    docs(sh, [
        ("CR4: narrative; layouts of entryway systems; plan and details of chemical storage; filter and UV cut-sheets; owner declaration; photographs", "Both"),
        ("CR6: narrative; floor plans and sections showing views; calculation of area with views (Space Register); owner declaration", "Both"),
        ("CR7: narrative; plans showing the facilities; capacity calculation; owner declaration; photographs", "Both"),
    ], "5. Documents to submit")
    return sh


def ieq5():
    sh = new_credit("IEQ CR5", "IEQ Credit 5 – Daylighting and Controls (up to 5 points owner-occupied, 2 tenant-occupied)",
                    "Option 1 UDI daylight simulation and Option 2 daylight-responsive lighting controls (owner-occupied only). Room data comes from 'Space Register'.", "IEQ")
    requirement(sh, [
        "Option 1: daylight illuminance of 100-2000 lux at the work plane (0.8 m), analysed for at least 8 continuous hours a day on a 1 m2 grid, for at least 90% of potential daylight hours. Owner-occupied: at least 40% of regularly occupied area = 1 point, 45% = 2, 50% = 3. Tenant-occupied: 40% = 1, 50% = 2. [V4.0]",
        "Modelling: actual visible light transmittance; obstructions within 2x their height modelled (reflectance 30% man-made, 0% natural); interior reflectance walls 50%, floor 20%, ceiling 70%, furniture 50%. [V4.0]",
        "Option 2 (not for tenant-occupied): daylight sensors in at least 25% of regularly occupied area = 1 point, 50% = 2 points. Sensors switch off or dim / step down up to 10% of full power maintaining 100-2000 lux; one sensor per 250 m2 (space up to 1000 m2) or per 1000 m2 (space above 1000 m2); sensors within 6 m of the periphery. Auditoriums and conference rooms with AV may be excluded with justification. [V4.0]",
        "Exemplary performance (owner-occupied): UDI on at least 60% of floor area for at least 90% of daylight hours. [V4.0]",
    ])
    sh.section("2. Option 1 – daylight simulation")
    sh.kv("Regularly occupied area (Space Register)", "=RO_Area", "calc", FMT_AREA)
    sh.kv("Area with UDI 100-2000 lux for at least 90% of potential daylight hours", "=SR_UDI_Area", "calc", FMT_AREA)
    sh.kv("Share of regularly occupied area (project aggregate)", '=IF(RO_Area>0,SR_UDI_Area/RO_Area,"")', "calc", FMT_PCT)
    sh.kv("Share used (lowest building, or aggregate per the basis on Project Inputs)", '=IF(IEQ_Basis="Whole project (aggregate)",IF(RO_Area>0,SR_UDI_Area/RO_Area,""),PB_UDI_MIN)', "res", FMT_PCT, name="IEQ5_Pct")
    f, l = yn(sh, ["Simulation uses actual VLT, obstructions within 2x height, specified reflectances and 1 m2 grid at 0.8 m work plane", "Analysis covers at least 8 continuous hours a day for 90% of potential daylight hours"], "Modelling check")
    pt1 = pick(ladder_pts("IEQ5_Pct", "LAD_IEQ5_O_T", "LAD_IEQ5_O_P"), ladder_pts("IEQ5_Pct", "LAD_IEQ5_T_T", "LAD_IEQ5_T_P"))
    sh.kv("Option 1 points", '=IF(COUNTIF(C%d:C%d,"Yes")=2,%s,0)' % (f, l, pt1), "calc", "0", name="IEQ5_P1")
    sh.kv("Exemplary performance eligible? (owner-occupied, 60% or more)", '=IF(Is_Tenant=1,"N/A",IF(ISNUMBER(IEQ5_Pct),IF(IEQ5_Pct>=GV_IEQ5_EX,"Yes","No"),""))', "calc", name="Ex_IEQ5")
    sh.section("3. Option 2 – daylight sensors (owner-occupied only)")
    sh.kv("Area with daylight sensors (Space Register)", "=SR_Sens_Area", "calc", FMT_AREA)
    sh.kv("Share of regularly occupied area (project aggregate)", '=IF(RO_Area>0,SR_Sens_Area/RO_Area,"")', "calc", FMT_PCT)
    sh.kv("Share used (lowest building, or aggregate per the basis on Project Inputs)", '=IF(IEQ_Basis="Whole project (aggregate)",IF(RO_Area>0,SR_Sens_Area/RO_Area,""),PB_SENS_MIN)', "res", FMT_PCT, name="IEQ5_SensPct")
    f2, l2 = yn(sh, ["Sensors dim / step down or switch off, maintaining 100-2000 lux", "One sensor per 250 m2 (spaces up to 1000 m2) or per 1000 m2 (larger); sensors within 6 m of the periphery"], "Control check")
    sh.kv("Option 2 points", '=IF(AND(Is_Tenant=0,COUNTIF(C%d:C%d,"Yes")=2),' % (f2, l2) + ladder_pts("IEQ5_SensPct", "LAD_IEQ5_SENS_T", "LAD_IEQ5_SENS_P") + ',0)', "calc", "0", name="IEQ5_P2")
    result(sh, "IEQ_5", pts="=MIN(IF(Is_Tenant=1,2,5),IEQ5_P1+IEQ5_P2)", maxpts="5 owner / 2 tenant", stat='=IF(AND(NOT(ISNUMBER(IEQ5_Pct)),NOT(ISNUMBER(IEQ5_SensPct))),"Enter data",IF(IEQ5_P1+IEQ5_P2>0,"Compliant","Not compliant"))', heading="4. Result")
    docs(sh, [
        ("Option 1: narrative; daylight simulation report (UDI plots, inputs, VLT, reflectances, obstructions); area calculation by space (Space Register)", "Both"),
        ("Option 2: lighting layout showing sensors and zones; sensor cut-sheets and control description; calculation of area served", "Both"),
        ("Photographs of installed sensors and glazing; purchase invoices", "Certification"),
    ], "5. Documents to submit")
    return sh
