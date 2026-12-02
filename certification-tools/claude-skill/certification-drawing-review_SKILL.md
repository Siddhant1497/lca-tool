---
name: "certification-drawing-review"
description: "Use whenever Siddhant shares drawings (architectural, MEP, civil, landscape; PDF, DWG, DXF, images) to review for LEED, IGBC, GRIHA, EDGE, WELL, Fitwel or other certification, or asks for drawing comments, gaps, a marked-up drawing, or a list of what to change on which drawing."
---

# Certification drawing review

Review drawings the way a certification consultant would before submission. Every finding must trace to a sheet and a requirement.

Clients do not like re-issuing drawings or sending more documents. So the consultant marks up whatever is already in the drawing, and asks the design team only for real gaps, once, on the drawing where each belongs.

## 1. Confirm the basis
Take these from the conversation or the title blocks. Ask only for what is missing:
- Rating system, version and project type
- Stage (concept, design, tender, GFC, as-built, resubmission)
- Targeted credits or measures, the scorecard, or reviewer comments
- Disciplines to cover

If Siddhant is not available, state the assumption at the top and carry on.

## 2. Get the requirements
Use the project's own workbook, guide, checklist or reviewer comments first. Siddhant's calculation and documentation workbooks are in the certification-toolkit skill. Their credit tabs and Guideline Values sheet carry the thresholds for each rating. Otherwise, verify the current requirement from the official source for that exact version. Never quote a threshold from memory. If it cannot be verified, mark it "to be verified".

## 3. Build the drawing register
For each drawing record:
- sheet number, title and discipline;
- revision, date and scale;
- status, and whether it is readable.

List the missing drawings needed for the targeted credits. If a DWG cannot be opened, ask for a DXF export (or a PDF exported from CAD, not a scan).

## 4. Read each drawing in the way that suits its format
- **DWG / DXF.**
  - Read the layers, block names, hatches, closed polylines and text (ezdxf; DWG goes through the ODA converter first).
  - Typical evidence:
    - layer SOFTSCAPE or HARDSCAPE;
    - blocks such as TREE_*, EV_CHARGER, EWC, URINAL;
    - layers E-LIGHT and A-GLAZING;
    - closed outlines on site, boundary or footprint layers.
  - Take areas from closed outlines and hatches using the drawing units ($INSUNITS). Label them "measured from the drawing".
- **Vector PDF** (exported from CAD). Words carry their position on the page, so items can be found and highlighted where they sit.
- **Image-only PDF, scan or photo.**
  - Render each page and zoom into title blocks, legends, schedules and notes.
  - Do not rely on text extraction alone.
  - Work in batches of 5 to 8 sheets for large sets.
  - Never guess an unreadable number.

If the certification-toolkit skill is available, run its markup tool (section 7) instead of doing all of this by hand.

## 5. Sort every finding three ways
This is the core of the review. Put each item the targeted credits need in one of these:

1. **Present and labelled.** It is on the drawing and written. Record it as evidence with the sheet reference.
2. **Present but not labelled.** It is drawn but nothing on the sheet says what it is, or the area is drawn but not written. Examples: EV bays as unnamed blocks, softscape as an unlabelled hatch, trees drawn but not counted, glazing drawn but WWR not stated. **The consultant marks it** on the markup (labels it, counts it, measures it) and does not ask the client. Ask the author to confirm a measured figure only when it feeds a calculation that will be submitted.
3. **Missing.** It is not on any drawing in the set. Only these go to the design team.

Rules that keep the client list short:
- **Check the whole set first.** If an item is shown on any current drawing, it is not missing anywhere.
- **Ask once.** Put each gap on the drawing where it belongs: parking, EV and site areas on the site plan; WWR on elevations; room areas and accessible toilets on floor plans; species, turf and irrigation on the landscape plan; fixtures and flow rates on the plumbing drawings. If no such drawing exists, say "new <type> drawing needed".
- **Title-block items** (drawing number, revision and date, scale, project name, north point) are one line per drawing. They are never separate comments, and there is no north point on elevations, sections or schedules.
- **Use written dimensions and schedules.** Do not scale off a drawing unless asked, and label any scaled or measured value as approximate.
- **"Not shown on the sheets reviewed" is different from "non-compliant".**

## 6. Coordination checks
Compare areas, counts, levels, tags, capacities and specifications across sheets, disciplines, narratives, calculations and the energy model. Report each conflict with both sources. Never pick one silently.

## 7. Output
Default is an Excel workbook plus marked-up drawings, unless Siddhant asks otherwise.
1. **Summary:** basis, top risks, and status credit by credit.
2. **Comment register:**
   - No., discipline, sheet and revision, location;
   - credit or measure, requirement, observation;
   - action required, responsible party, priority (Critical, Major, Minor), status.
3. **Drawing update schedule:**
   - Drawing, Action, Item, Credit, What to change / what we did, Who, Priority, Markup file.
   - Action is one of: *Author to update*, *Consultant marks*, *Check* (a measured value to confirm).
   - Sort with author items first, grouped by author and drawing, so each consultant sees one list per drawing.
4. **Drawing register and missing documents.**
5. **Cross-drawing conflicts.**
6. **Marked-up drawings** (`<drawing>_MARKUP.pdf`):
   - A cover page lists, for that drawing only:
     - what the author must add or correct;
     - what was found;
     - what we marked;
     - the areas we measured.
   - The drawing itself:
     - **DWG / DXF:** credit items coloured with a legend.
     - **Vector PDF:** the original with credit words highlighted and a note on each.
     - **Image-only PDF:** marked by hand on rendered pages.
7. **A short request letter per author,** covering only the "Author to update" rows. Open with how many items we marked ourselves, so the client sees how little is asked.

With the certification-toolkit skill (Evidence Desk scripts):
```python
import sys; sys.path.insert(0, "/tmp/evidence_desk")   # copied from the skill first
import evidence_desk as ed, markup
ed.load_state("<project folder>", "<workbook.xlsx>"); ed.scan()
markup.build(ed.STATE, ed.STATE["folder"], "<out dir>", ed.cross_checks())
```
This writes the markups, `Drawing_Update_Schedule.xlsx` and `Drawing_Update_Request.docx`. Then add your visual review of image-only pages to the schedule.

Status values: Complies, Partly shown, Does not comply, Not shown, To be verified.

Each comment states three things, one issue per row:
- what is on the drawing;
- what is required;
- what the design team must change or add, or what we marked instead.

For resubmissions, keep the earlier comment numbers and mark each Closed or Open with the evidence.

## 8. Check before sending
- Recheck every Critical item against the sheet image.
- Rerun the calculations and confirm the sheet references.
- Check that no "Author to update" row asks for something already drawn somewhere in the set.
- Say which sheets were not reviewed.

## Writing and format
Natural, direct, technically precise language. No em dashes. Apply office-formatting-standards and humanize-writing if available. For EDGE auditor reviews, use edge-auditor-comments-qc for the comment template.
