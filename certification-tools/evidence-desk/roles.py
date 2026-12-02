"""Who issues each tracker document. Used when the workbook's Responsible column is blank: the kick-off pack,
the pending-documents list and the declaration drafts all use the same guess, and the kick-off copy of the
workbook writes it into the Responsible column so the team can correct it once."""
import re

# Order matters: the first role that matches is the lead. Specialist sources come before the architect,
# the contractor and the owner, because a line such as "narrative; photometric data sheets; owner declaration"
# is led by the electrical consultant even though the owner also signs.
RULES = [
    ("Energy modeller", r"simulat|energy model|eQUEST|DesignBuilder|IES ?VE|whole[- ]building|performance rating|baseline|proposed model|parametric|unmet hours|thermal zoning|cooling[- ]load|PVWatts|climate analysis|90\.1|energy cost|EPI\b|ECSBC|ECBC"),
    ("Landscape consultant", r"landscap|planting|species|vegetation|turf|sapling|habitat|native|adaptive|tree"),
    ("Plumbing / PHE consultant", r"plumbing|flow rate|fixture|water balance|\bSTP\b|treatment (plant|system)|treated[- ]water|rainwater|water meter|wastewater|gr[ae]y ?water|irrigation|percolation|water requirement"),
    ("HVAC consultant", r"\bHVAC\b|refrigerant|fresh[- ]air|\bACH\b|ventilation|62\.1|chiller|cooling tower|thermal comfort|CO2|sensor|IAQ|filter|exhaust|halon"),
    ("Electrical consultant", r"\blighting|\bLPD\b|photometric|meter(ing)?\b|\bSLD\b|single[- ]line|renewable|solar|\bPV\b|\bEV\b|charger|\bBMS\b|\bEMS\b|lux|DG\b"),
    ("Structural engineer", r"structural|cement and steel"),
    ("Architect", r"drawing|layout|floor plan|site plan|section|elevation|daylight|views?\b|glazing|\bWWR\b|window|parking|accessible|ramp|toilet|roof|shading|area statement|built[- ]up area|BUA"),
    ("Contractor", r"invoice|\bBOQ\b|purchase|photograph|erosion|sedimentation|construction|admixture|curing|recycled|manufacturer|cut[- ]?sheet|data ?sheet|brochure|test report|commissioning|salvage|topsoil|material"),
    ("Owner / developer", r"declaration|policy|letter|lease|agreement|commitment|covering|authori[sz]ation|undertaking|registration|occupancy|approval|consent|committee|programme|guidelines|tenant"),
]
DEFAULT = "Green building consultant"
ORDER = [r for r, _ in RULES] + [DEFAULT]
_RX = [(r, re.compile(p, re.I)) for r, p in RULES]


def infer(text):
    """All roles that the document line points to, lead first. A line with nothing specific goes to the consultant."""
    t = str(text or "")
    # LEED / EDGE lines start with the credit name ("EEM22 Efficient Lighting ...: the signed tenant fit-out guides");
    # the part after the colon is the document itself.
    if re.match(r"^\s*((EEM|WEM|MEM)\d{2}|(IP|LT|SS|WE|EA|MR|EQ|IN|RP) [pc]\d{1,2})\b", t) and ":" in t:
        t = t.split(":", 1)[1]
    out = [r for r, rx in _RX if rx.search(t)]
    # a line that is only site photographs is the contractor's, whatever the photographs show
    body = re.sub(r"^\s*((MR|CR|Option|Case)[^:]{0,20}:\s*)", "", t, flags=re.I)
    if re.match(r"(geotagged )?photographs?\b", body, re.I) and ";" not in body:
        out = ["Contractor"] + [r for r in out if r != "Contractor"]
    return out or [DEFAULT]


def lead(text, responsible=None):
    """The workbook's own Responsible entry wins; otherwise the inferred lead."""
    r = str(responsible or "").strip()
    if r and r.lower() not in ("none", "not assigned", "-"):
        return r
    return infer(text)[0]
