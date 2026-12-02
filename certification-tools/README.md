# Certification tools (IGBC / LEED / EDGE)

Offline tools for green building certification documentation, kept here so a reset of a cloud workspace cannot lose them.

## leed-edge/

Documentation workbooks for **LEED v4.1 BD+C: New Construction**, **LEED v4.1 O+M: Existing Buildings** and **EDGE**, in the same
layout as the IGBC calculation workbooks, so the IGBC Evidence Desk can read them (Scorecard, Document Tracker, Project Inputs,
one sheet per category, Name Index, narrative content).

- `leed_data.py` – credit lists and maximum points from the official USGBC scorecards
  (LEED v4.1 BD+C checklist updated 4.26, New Construction sheet; LEED v4.1 O+M scorecard 190213, Existing Buildings sheet),
  with the usual LEED Online submittals per credit.
- `build_leed.py` – builds the two LEED workbooks and `narratives/leed_bdc.json`, `narratives/leed_om.json`.
- `build_edge.py` – builds the EDGE workbook and `narratives/edge.json`.
- `workbooks/` – the generated workbooks.

Rebuild: `python build_leed.py out && python build_edge.py out`

Points are calculated from the official tables where a credit has a numeric threshold and entered by hand elsewhere. EDGE measure codes are
entered from the EDGE App for the project's version and typology, and the EDGE certification thresholds are editable cells
to be checked against the current EDGE protocol.

## evidence-desk/

The Evidence Desk (local Windows tool): reads a project folder, matches every file to the Document Tracker of the loaded
rating workbook (six IGBC ratings, LEED v4.1 BD+C / O+M, EDGE), reviews each document against what the rating needs from it,
fills a reviewed copy of the workbook, writes narratives, pending lists, corrections letters and the submission pack.

- `letters.py` – drafts of declarations, commitment / manufacturer letters, lease clauses and policies for every tracker line that
  asks for one (written on every export into `Declarations_and_Letters/`).
- `kickoff.py` – day-one kick-off pack: meeting document, responsibility matrix, per-stakeholder requests, declaration drafts,
  workbook copy with Responsible / Due filled, optional credit folder structure.
- `roles.py` – who issues each tracker document, used when the Responsible column is blank.
- `markup.py` – consultant markups of DWG / DXF / PDF drawings and the Drawing Update Schedule (present and labelled /
  drawn but not labelled, marked by us / missing, requested once on the right drawing).
- `briefs.py` – morning summary, weekly client status report, draft IGBC query replies, narrative-vs-credit check.
- `python evidence_desk.py --selftest` runs the self-test (sample project plus every workbook in `Rating_Workbooks/`).

## claude-skill/

`certification-toolkit.skill` (templates and tools) and `certification-drawing-review.skill` (drawing review method) for claude.ai.

## igbc-workbooks/, igbc-build-scripts/

The IGBC calculation workbooks, narrative templates, worked samples, portfolio trackers and consultant input templates, and the
scripts that build them.

## Sources added
- LEED points tables: LEED v4.1 BD+C Rating System (USGBC, February 2025) and LEED v4.1 O+M Guide (USGBC, February 2024),
  from build.usgbc.org; each table is reproduced on the workbook's "Points Tables" sheet.
- EDGE measures, codes and the preliminary / post-construction evidence for each measure: EDGE User Guide Parts 3, 4 and 5
  (Rev 1) from edgebuildings.com; certification levels from EDGE Part 1 Building Certification Guidance (Rev 1).
  `parse_edge.py` extracts them into `edge_measures.json`.
