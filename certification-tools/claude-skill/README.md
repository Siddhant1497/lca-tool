# Claude skill: certification-toolkit

`certification-toolkit.skill` packs the IGBC / LEED / EDGE workbooks, narrative and input templates and the Evidence Desk
scripts as a Claude skill, so any chat or project can use them. Upload it once in claude.ai: Settings > Capabilities > Skills >
Upload skill. `SKILL.md` is the instruction file inside it.

Rebuild after changing the tools: copy `evidence-desk/` to `scripts/evidence_desk/`, the blank workbooks and templates to
`assets/`, and package with the skill-creator `package_skill.py`.
