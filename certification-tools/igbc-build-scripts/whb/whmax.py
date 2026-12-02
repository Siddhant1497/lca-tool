"""Maximum points by scheme: (owner existing, owner new, tenant existing, tenant new, fit-out existing, fit-out new); 0 = not applicable. [LPW V1.0 checklists p25-32]"""
MX = {
    "PPD CR1": (4, 4, 4, 4, 0, 0), "PPD CR2": (4, 4, 4, 4, 2, 2), "PPD CR3": (1, 1, 1, 1, 1, 1), "PPD CR4": (2, 2, 2, 2, 0, 0), "PPD CR5": (2, 2, 2, 2, 1, 1),
    "PFO CR1": (0, 0, 4, 0, 0, 0), "PFO CR2": (0, 0, 0, 0, 3, 5), "PFO CR3": (2, 2, 2, 2, 2, 2), "PFO CR4": (2, 2, 1, 1, 2, 2), "PFO CR5": (2, 1, 0, 0, 2, 1),
    "PFO CR6": (3, 2, 3, 2, 3, 2), "PFO CR7": (2, 2, 2, 2, 2, 2),
    "TE CR1": (2, 2, 2, 2, 2, 2), "TE CR2": (3, 3, 0, 0, 3, 3), "TE CR3": (2, 2, 0, 0, 2, 2), "TE CR4": (4, 2, 0, 0, 4, 2), "TE CR5": (2, 2, 2, 2, 2, 2),
    "EE CR1": (13, 15, 11, 13, 7, 7), "EE CR2": (5, 5, 6, 6, 3, 5), "EE CR3": (2, 2, 2, 2, 2, 2),
    "WC CR1": (5, 5, 5, 5, 2, 2), "WC CR2": (4, 4, 4, 4, 4, 4), "WC CR3": (1, 1, 1, 1, 0, 0), "WC CR4": (4, 4, 4, 4, 0, 0), "WC CR5": (1, 1, 2, 2, 1, 1),
    "RM CR1": (2, 1, 0, 0, 2, 1), "RM CR2": (1, 1, 1, 1, 1, 1), "RM CR3": (1, 3, 1, 3, 1, 3), "RM CR4": (3, 3, 3, 3, 2, 2), "RM CR5": (0, 1, 0, 1, 0, 0),
    "HWB CR1": (2, 2, 2, 2, 2, 2), "HWB CR2": (2, 2, 2, 2, 1, 1), "HWB CR3": (3, 3, 3, 3, 3, 3), "HWB CR4": (0, 1, 0, 1, 0, 0),
    "IDO CR1": (4, 4, 4, 4, 3, 3), "IDO CR2": (4, 4, 4, 4, 4, 4), "IDO CR3": (2, 1, 2, 1, 2, 1), "IDO CR4": (2, 2, 2, 2, 2, 2), "IDO CR5": (2, 2, 2, 2, 2, 2),
}
# Mandatory requirements that do not apply to a scheme: (owner E, owner N, tenant E, tenant N, fit-out E, fit-out N) True = applies
MR_APPLIES = {"PPD MR2": (1, 1, 1, 1, 0, 0), "WC MR1": (1, 1, 1, 1, 0, 0), "EE MR2": (0, 1, 0, 1, 0, 1)}


def mx(cid):
    t = MX[cid]
    return "CHOOSE(WH_Cat,IF(Is_Existing=1,%d,%d),IF(Is_Existing=1,%d,%d),IF(Is_Existing=1,%d,%d))" % t


def cap(cid, raw):
    return "MIN(%s,%s)" % (mx(cid), raw)


def na(cid):
    """Formula text: TRUE when the credit does not apply to this scheme."""
    return "%s=0" % mx(cid)


def mr_na(mid):
    t = MR_APPLIES[mid]
    return "CHOOSE(WH_Cat,IF(Is_Existing=1,%d,%d),IF(Is_Existing=1,%d,%d),IF(Is_Existing=1,%d,%d))=0" % t


def stat(cid, raw_ok, entered):
    """Status text: N/A when the scheme has no points for the credit."""
    return '=IF(%s,"N/A – not applicable to this scheme",IF(%s,IF(%s,"Compliant","Not compliant"),"Enter data"))' % (na(cid), entered, raw_ok)
