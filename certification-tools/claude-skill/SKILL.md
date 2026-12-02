---
name: certification-toolkit
description: >
  Siddhant's own certification templates and tools: IGBC calculation workbooks (NB V4, NB V3, Homes V3, Factory V2, Warehouses V1,
  Service Pilot), narrative templates for all six, consultant input templates and portfolio tracker, LEED v4.1 BD+C / O+M and EDGE
  documentation workbooks, and the Evidence Desk scripts (project folder review, per-document review, kick-off pack,
  declaration / letter / policy drafts, pending lists, narratives, submission pack). Use this skill whenever a project needs
  any of these: starting a new IGBC/LEED/EDGE project, kick-off pack, responsibility matrix, document requests to
  consultants, owner declarations, commitment letters, policies, lease clauses, calculation workbooks, narrative templates,
  reviewing a project folder, pending documents, credit folder structure, or any IGBC / LEED / EDGE documentation task where his standard templates should be used instead
  of building new ones. Prefer these files over making a workbook or template from scratch.
---

# Certification toolkit

These are Siddhant's standard templates and the Evidence Desk tool. Use them as they are; don't rebuild a workbook or template
that already exists here. The master copy, with the build scripts and worked samples, is in the GitHub repo `lca-tool`,
folder `certification-tools/` (branch `ccr-2199f694-ol9leo` until it is merged).

## What is inside

| Path | What it is |
|---|---|
| `assets/igbc/*_Calculation_Workbook.xlsx` | IGBC calculation workbooks: NB V4.0, NB V3.0, Homes V3.0, Factory V2.0, Logistics Parks & Warehouses V1.0, Service Buildings Pilot. Scorecard, Document Tracker, Data Request, credit tabs, Name Index. |
| `assets/igbc/*_Narrative_Templates.docx` | Credit narrative templates for each IGBC rating. |
| `assets/igbc/IGBC_Consultant_Input_Templates/` | Input templates to send to consultants. |
| `assets/igbc/IGBC_Portfolio_Tracker_TEMPLATE.xlsx` | Multi-project tracker. |
| `assets/igbc/IGBC_Evidence_Desk_Guide.docx` | User guide for the Evidence Desk. |
| `assets/leed-edge/workbooks/` | LEED v4.1 BD+C New Construction, LEED v4.1 O+M Existing Buildings and EDGE documentation workbooks (same layout as the IGBC ones). Builders and `edge_measures.json` alongside. |
| `scripts/evidence_desk/` | The Evidence Desk (Python). `Rating_Workbooks/` holds blank copies of all nine workbooks; `narratives/` holds the narrative content per rating. |

## Before running any script

The skill folder may be read-only. Copy the tool first and install its packages:

```bash
cp -r <skill dir>/scripts/evidence_desk /tmp/evidence_desk
pip install -r /tmp/evidence_desk/requirements.txt
```

Always work on a copy of the project workbook too, never on the user's only file.

## Common jobs

**New project – kick-off pack.** Copy the right blank workbook from `Rating_Workbooks/` into the project, ask Siddhant (or read
from his brief) the Yes / Maybe / No targets and the design and final submission dates, then:

```bash
python /tmp/evidence_desk/evidence_desk.py --kickoff <project folder> <workbook.xlsx> 2027-03-31 2028-01-31 --folders
```

It writes into `<project>/_evidence_desk/kickoff/<date>/` the kick-off meeting pack (Word), the responsibility matrix (Excel),
one request per stakeholder, drafts of every declaration, letter, lease clause and policy the tracker asks for, and a copy of the
workbook with Responsible and Due date filled where blank. `--folders` also creates the credit folders
`10_Submittal/<category>/<credit>`. Responsible parties it proposes are guesses from the document description; say so.

**Declarations and letters only.**

```python
import sys; sys.path.insert(0, "/tmp/evidence_desk")
import workbook, letters
m = workbook.read_map("<workbook.xlsx>")
letters.build("<workbook.xlsx>", m, "<output folder>")
```

**Review a whole project folder** (match files to the tracker, review each document, fill a reviewed workbook copy,
narratives, pending list, corrections letter, submission pack):

```bash
python /tmp/evidence_desk/evidence_desk.py --loop <project folder> <workbook.xlsx>
```

Outputs go to `<project>/_evidence_desk/outputs/<date>/`. Matches made automatically are marked pending senior review;
tell Siddhant they need his sign-off before anything is submitted.

**Drawing markups and update schedule.** Every `--loop` / export also writes `Drawing_Markups/` (a marked-up PDF per
drawing, `Drawing_Update_Schedule.xlsx`, `Drawing_Update_Request.docx`): items drawn but not labelled are marked by us, and only
real gaps go to the design team, once, on the drawing where they belong. Follow the certification-drawing-review skill for the method.

**Weekly and daily outputs.** Each export also writes `Morning_Summary.html` (what changed since the last run),
`Client_Status_Report.docx` (one page for the client) and `Query_Responses_DRAFT.docx` (draft replies to open queries in the
workbook's IGBC Queries sheet; facts stay as placeholders until Siddhant confirms them).

**Self-test** after any change to the scripts: `python /tmp/evidence_desk/evidence_desk.py --selftest` (needs `ezdxf`;
LibreOffice or Excel for recalculation).

**On his Windows PC** he uses the packaged version: `Install_Evidence_Desk.bat`, `Start_Evidence_Desk.bat`,
`Schedule_Nightly_Run.bat` (runs the loop every night). Point him to these rather than the command line.

## Rules that always apply

- Never invent emission factors, thresholds, points or document contents. The workbooks take thresholds from the official
  rating manuals and USGBC / EDGE guides; anything else is entered by the user.
- Every project fact not in the workbook stays a yellow `[[placeholder]]`. Narratives and letters go through the
  confirmation gate of the certification-narrative-writer skill before anything is final.
- Sample and worked-example data is marked SAMPLE and is never reused as project data.
- Word and Excel output follows office-formatting-standards (Times New Roman); written text follows humanize-writing.
- If a template seems out of date against a newer rating version or addendum, say so and ask for the current manual rather
  than editing thresholds from memory.
