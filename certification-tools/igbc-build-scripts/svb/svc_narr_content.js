// Narrative content for IGBC Green Service Buildings (Pilot Version, May 2020) – one source for the Word template, the filled Word file,
// the 'Narrative Drafts' sheet and the Narrative Builder page.
//   {{Name|format}} = value read from the workbook (defined name, Excel number format; @ = text).
//   [[...]]         = project fact the team types and confirms (drawing numbers, dates, product names).
// Each credit: id, name, pts, tab, intent, approach[], evidence[], result, preempt[]

const SECTIONS = [
{
  title: "Project summary",
  credits: [
  { id: "Project", name: "Project description", pts: "", tab: "Project Inputs",
    intent: `{{Proj_Name|@}} (IGBC registration {{Proj_RegID|@}}) is a {{SV_Age|@}} {{SV_Type|@}} in {{Proj_City|@}} ({{Climate_Zone|@}} climate zone).`,
    approach: [
      `Site area {{Site_Area|#,##0}} m2; built-up area {{BUA_Total|#,##0}} m2 on {{Max_Floors|0}} floor(s); air-conditioning serves {{AC_RO_Share|0%}} of the regularly occupied area. Scope check: {{Scope_Check|@}}.`,
      `Occupancy: {{FTE_Total|#,##0}} full-time-equivalent occupants including visitors.`,
      `The project targets {{Total_Points|0}} points ({{Cert_Level|@}}) under the IGBC Green Service Buildings Rating System (Pilot Version).`,
    ],
    evidence: [`Project brief with area statement and FTE calculation; drawing set [[drawing list reference]].`],
    result: `Mandatory requirements: {{Mandatory_All|@}}.`,
    preempt: [`Use the same site area, BUA and occupancy in every credit.`] },
  ]
},
{
  title: "Site Planning and Design",
  credits: [
  { id: "SPD MR1", name: "Local Building Regulations", pts: "Mandatory", tab: "SPD MR1 & CR1-2",
    intent: `Confirm statutory approvals.`, approach: [`Site and building plans approved by [[authority, reference, date]]; [[occupancy / completion certificate]].`],
    evidence: [`Approved drawings; certificate; photographs.`], result: `Status: {{R_SPD_MR1_MR|@}}.`, preempt: [] },
  { id: "SPD CR1", name: "Erosion and Sedimentation Control", pts: "1 point", tab: "SPD MR1 & CR1-2",
    intent: `Control erosion and keep the topsoil.`, approach: [`[[Measures before, during and after construction; topsoil volume and use; oil and grease traps]].`],
    evidence: [`Erosion control narrative and drawings; photographs.`], result: `The project earns {{R_SPD_1_PTS|0}} of 1 point.`, preempt: [] },
  { id: "SPD CR2", name: "Sustainable Landscape", pts: "3 points", tab: "SPD MR1 & CR1-2",
    intent: `Keep or restore natural vegetation.`, approach: [`Natural topography and vegetation cover {{SPD2_Pct|0.0%}} of the site. {{SPD2_Trees|0}} trees and saplings are on site against {{SPD2_Req|0}} required.`],
    evidence: [`Landscape drawing and calculation; tree survey; photographs.`], result: `The project earns {{R_SPD_2_PTS|0}} of 3 points.`, preempt: [`Turf counts only up to 25% of the vegetated area.`] },
  { id: "SPD CR3", name: "Heat Island Reduction, Non-roof and Roof", pts: "2 points", tab: "SPD CR3-4",
    intent: `Reduce heat gain from paving and roofs.`, approach: [`Treated non-roof area: {{SPD3_NR|0.0%}}. High-SRI or vegetated roof: {{SPD3_Roof|0.0%}} ([[finish and SRI]]).`],
    evidence: [`Site and roof plans with areas; SRI data; invoices and photographs.`], result: `The project earns {{R_SPD_3_PTS|0}} of 2 points.`, preempt: [] },
  { id: "SPD CR4", name: "Green Education", pts: "1 point", tab: "SPD CR3-4",
    intent: `Raise awareness among occupants and visitors.`, approach: [`{{SPD4_N|0}} awareness activities; sustainability committee: {{SPD4_Comm|@}}; renovation guidelines: {{SPD4_Guide|@}}.`],
    evidence: [`Material, signage and programme records; committee list; guidelines.`], result: `The project earns {{R_SPD_4_PTS|0}} of 1 point.`, preempt: [] },
  ]
},
{
  title: "Water Conservation",
  credits: [
  { id: "WC MR1", name: "Rainwater Harvesting, Roof", pts: "Mandatory", tab: "WC MR1 & CR1",
    intent: `Capture roof run-off.`, approach: [`Average peak-month rainfall is {{RWH_Avg|#,##0}} mm ([[IMD district]]). The roof system holds {{RWH_Prov|#,##0.0}} m3 against {{RWH_Req|#,##0.0}} m3 required.`],
    evidence: [`Rainfall data; run-off calculation; RWH layout and sections.`], result: `Status: {{R_WC_MR1_MR|@}}.`, preempt: [] },
  { id: "WC MR2", name: "Water Efficient Plumbing Fixtures", pts: "Mandatory", tab: "WC MR2 & CR2",
    intent: `Keep fixture water use at or below the baseline.`, approach: [`Fixture use is {{WC2_Prop_KLD|0.00}} kL/day against {{WC2_Base_KLD|0.00}} kL/day at 3 bar.`],
    evidence: [`Fixture schedule; cut-sheets; FTE calculation.`], result: `Status: {{R_WC_MR2_MR|@}}.`, preempt: [] },
  { id: "WC CR1", name: "Rainwater Harvesting, Roof", pts: "new 4 / existing 3", tab: "WC MR1 & CR1",
    intent: `Capture more roof run-off than the minimum.`, approach: [`The roof system captures {{RWH_Ach|0.0%}} of the average peak-month rainfall ({{RWH_Case|@}}).`],
    evidence: [`Same calculation as WC MR1.`], result: `The project earns {{R_WC_1_PTS|0}} point(s).`, preempt: [] },
  { id: "WC CR2", name: "Water Efficient Plumbing Fixtures", pts: "3 points", tab: "WC MR2 & CR2",
    intent: `Use fixtures well below the baseline.`, approach: [`The fixtures save {{WC2_Sav|0.0%}} against the Table 4 baseline.`],
    evidence: [`Fixture schedule and calculation.`], result: `The project earns {{R_WC_2_PTS|0}} of 3 points.`, preempt: [] },
  { id: "WC CR3", name: "Water Metering", pts: "1 point", tab: "WC CR3",
    intent: `Measure water use.`, approach: [`Building meter: {{WC3_Bld|@}}; {{WC3_N|0}} sub-meters.`],
    evidence: [`Metering schematic.`], result: `The project earns {{R_WC_3_PTS|0}} of 1 point.`, preempt: [] },
  ]
},
{
  title: "Energy Efficiency",
  credits: [
  { id: "EE MR1", name: "Minimum Energy Efficiency", pts: "Mandatory", tab: "EE MR1 & CR2",
    intent: `Meet the minimum energy efficiency of ASHRAE 90.1-2013 / ECBC 2017.`, approach: [`Route: {{EE_Route|@}}. LPD reduction {{EE2_LPD|0%}}; [[AC, VRF, chiller and fan ratings, or simulation result]].`],
    evidence: [`LPD calculation and equipment ratings, or simulation report.`], result: `Status: {{R_EE_MR1_MR|@}}.`, preempt: [] },
  { id: "EE CR1", name: "Passive Architecture", pts: "3 points", tab: "EE CR1",
    intent: `Reduce energy demand through design.`, approach: [`Passive saving (simulation): {{EE1_Sav|0.0%}}. Passive measures implemented: {{EE1_N|0}} ([[list]]).`],
    evidence: [`Simulation isolating passive measures, or drawings and calculations per measure.`], result: `The project earns {{R_EE_1_PTS|0}} of 3 points.`, preempt: [] },
  { id: "EE CR2", name: "Enhanced Energy Efficiency", pts: "10 points", tab: "EE MR1 & CR2",
    intent: `Reduce energy use beyond the minimum.`, approach: [`Prescriptive points: {{EE2_PB|0}} (envelope {{EE2_PEnv|0}}). Simulation saving: {{EE_Sav|0.0%}}.`],
    evidence: [`Prescriptive calculations and specifications, or simulation report.`], result: `The project earns {{R_EE_2_PTS|0}} of 10 points.`, preempt: [] },
  { id: "EE CR3", name: "On-site Renewable Energy", pts: "5 points", tab: "EE CR3-5",
    intent: `Generate renewable energy on site.`, approach: [`On-site RE of {{EE3_On|#,##0}} kWh/yr is {{EE3_Pct|0.0%}} of {{EE3_Total|#,##0}} kWh/yr.`],
    evidence: [`RE system details and generation estimate.`], result: `The project earns {{R_EE_3_PTS|0}} of 5 points.`, preempt: [] },
  { id: "EE CR4", name: "Energy Saving Appliances", pts: "1 point", tab: "EE CR3-5",
    intent: `Use efficient appliances.`, approach: [`BEE 3-star or better appliances make up {{EE4_Pct|0%}} of appliance rated power.`],
    evidence: [`Appliance list with labels.`], result: `The project earns {{R_EE_4_PTS|0}} of 1 point.`, preempt: [] },
  { id: "EE CR5", name: "Energy Metering", pts: "1 point", tab: "EE CR3-5",
    intent: `Measure energy use.`, approach: [`Building meter: {{EE5_Bld|@}}; {{EE5_N|0}} sub-meters.`],
    evidence: [`Metering diagram.`], result: `The project earns {{R_EE_5_PTS|0}} of 1 point.`, preempt: [] },
  ]
},
{
  title: "Building Materials and Resources",
  credits: [
  { id: "BMR MR1", name: "Segregation of Waste, Post-occupancy", pts: "Mandatory", tab: "BMR MR1 & CR1-5",
    intent: `Segregate waste at source.`, approach: [`[[Bins, central facility, hazardous waste handling]].`],
    evidence: [`Waste plan and photographs.`], result: `Status: {{R_BMR_MR1_MR|@}}.`, preempt: [] },
  { id: "BMR CR1", name: "Green Procurement Policy", pts: "1 point (existing)", tab: "BMR MR1 & CR1-5",
    intent: `Buy lower-impact products.`, approach: [`Policy: {{BMR1_Policy|@}}, valid {{BMR1_Years|0}} years.`],
    evidence: [`Procurement policy.`], result: `The project earns {{R_BMR_1_PTS|0}} point(s).`, preempt: [] },
  { id: "BMR CR2", name: "Eco-labelled Products", pts: "3 points (new)", tab: "BMR MR1 & CR1-5",
    intent: `Use certified green products.`, approach: [`{{BMR2_N|0}} eco-labelled products: [[list]].`],
    evidence: [`Certificates and invoices.`], result: `The project earns {{R_BMR_2_PTS|0}} point(s).`, preempt: [] },
  { id: "BMR CR3", name: "Alternative Construction Technologies and Materials", pts: "3 points (new)", tab: "BMR MR1 & CR1-5",
    intent: `Save natural resources in construction.`, approach: [`Technology: {{BMR3_Tech|@}}; materials: {{BMR3_Mat|@}} ([[describe]]).`],
    evidence: [`Drawings and specifications.`], result: `The project earns {{R_BMR_3_PTS|0}} point(s).`, preempt: [] },
  { id: "BMR CR4", name: "Alternate Wood-based Materials", pts: "1 point (new)", tab: "BMR MR1 & CR1-5",
    intent: `Reduce new wood use.`, approach: [`Alternate wood is {{BMR4_Pct|0%}} of wood cost.`],
    evidence: [`Wood cost calculation and certificates.`], result: `The project earns {{R_BMR_4_PTS|0}} point(s).`, preempt: [] },
  { id: "BMR CR5", name: "Handling of Construction Waste", pts: "1 point (new)", tab: "BMR MR1 & CR1-5",
    intent: `Keep construction waste out of landfill.`, approach: [`{{BMR5_Div|0.0%}} of construction waste was diverted.`],
    evidence: [`Waste log and receipts.`], result: `The project earns {{R_BMR_5_PTS|0}} point(s).`, preempt: [] },
  ]
},
{
  title: "Health and Well-being",
  credits: [
  { id: "HWB MR1", name: "Minimum Fresh Air Ventilation", pts: "Mandatory", tab: "HWB MR1-2 & CR1",
    intent: `Ventilate occupied spaces.`, approach: [`Naturally ventilated spaces meeting the 8% / 12% openable area: {{SR_NVOK_Area|#,##0}} of {{SR_NV_Area|#,##0}} m2; mechanically ventilated area {{SR_MV_Area|#,##0}} m2 to ASHRAE 62.1-2013.`],
    evidence: [`Openable-area and fresh-air calculations.`], result: `Status: {{R_HWB_MR1_MR|@}}.`, preempt: [] },
  { id: "HWB MR2", name: "No Smoking Premises", pts: "Mandatory", tab: "HWB MR1-2 & CR1",
    intent: `Keep the building smoke-free.`, approach: [`[[Policy and signage locations]].`], evidence: [`Policy and photographs.`], result: `Status: {{R_HWB_MR2_MR|@}}.`, preempt: [] },
  { id: "HWB CR1", name: "Daylighting", pts: "2 points", tab: "HWB MR1-2 & CR1",
    intent: `Light occupied spaces with daylight.`, approach: [`{{HWB1_Pct|0.0%}} of regularly occupied area is at 110-2,200 lux ([[simulation or measurement]]).`],
    evidence: [`Daylight report by space.`], result: `The project earns {{R_HWB_1_PTS|0}} of 2 points.`, preempt: [] },
  { id: "HWB CR2", name: "Low-emitting Materials", pts: "1 point (new)", tab: "HWB CR2-6",
    intent: `Limit indoor VOC.`, approach: [`Compliant paints cover {{HWB2_Paint|0%}} of interior wall and ceiling area; adhesives within limits: [[products]].`],
    evidence: [`VOC data sheets.`], result: `The project earns {{R_HWB_2_PTS|0}} point(s).`, preempt: [] },
  { id: "HWB CR3", name: "Eco-friendly Housekeeping Chemicals", pts: "1 point", tab: "HWB CR2-6",
    intent: `Use safer cleaning chemicals.`, approach: [`[[Policy, plan, chemicals and storage exhaust]].`], evidence: [`Policy, chemical list, exhaust details.`], result: `The project earns {{R_HWB_3_PTS|0}} of 1 point.`, preempt: [] },
  { id: "HWB CR4", name: "Access to Quality Drinking Water", pts: "1 point", tab: "HWB CR2-6",
    intent: `Provide safe drinking water.`, approach: [`[[Purifier type and capacity]]; test to IS 10500-2012.`], evidence: [`Specification and test report.`], result: `The project earns {{R_HWB_4_PTS|0}} of 1 point.`, preempt: [] },
  { id: "HWB CR5", name: "Eco-friendly Refrigerants", pts: "1 point (new)", tab: "HWB CR2-6",
    intent: `Use low-impact refrigerants.`, approach: [`[[Equipment and refrigerants with ODP and GWP]].`], evidence: [`HVAC schedule.`], result: `The project earns {{R_HWB_5_PTS|0}} point(s).`, preempt: [] },
  { id: "HWB CR6", name: "Universal Design", pts: "1 point", tab: "HWB CR2-6",
    intent: `Make the building accessible.`, approach: [`[[Provisions per NBC 2016]].`], evidence: [`Drawings and photographs.`], result: `The project earns {{R_HWB_6_PTS|0}} of 1 point.`, preempt: [] },
  ]
},
{
  title: "Green Measures and Innovation",
  credits: [
  { id: "GM CR1", name: "Green Measures Beyond the Fence", pts: "4 points", tab: "GM & IP",
    intent: `Support nearby communities.`, approach: [`{{GM1_N|0}} measure(s) within 250 km: [[describe]].`], evidence: [`Agreements, records, photographs.`], result: `The project earns {{R_GM_1_PTS|0}} of 4 points.`, preempt: [] },
  { id: "IP CR1", name: "Innovation in Design Process", pts: "4 points", tab: "GM & IP",
    intent: `Recognise measures beyond the rating.`, approach: [`Innovation points: {{IP1_PA|0}}; exemplary points: {{IP1_PB|0}}. [[Describe each]].`], evidence: [`Innovation narrative and calculations.`], result: `The project earns {{R_IP_1_PTS|0}} of 4 points.`, preempt: [] },
  { id: "IP CR2", name: "Water and Energy Performance", pts: "1 point (existing)", tab: "GM & IP",
    intent: `Plan efficiency improvements.`, approach: [`Plan: {{IP2_Plan|@}}; data commitment: {{IP2_Commit|@}}.`], evidence: [`Plan and commitment letter.`], result: `The project earns {{R_IP_2_PTS|0}} point(s).`, preempt: [] },
  { id: "IP CR3", name: "Green Measures Cost Analysis", pts: "1 point (new)", tab: "GM & IP",
    intent: `Show the cost and return of green features.`, approach: [`[[Cost matrix summary]].`], evidence: [`Cost matrix.`], result: `The project earns {{R_IP_3_PTS|0}} point(s).`, preempt: [] },
  { id: "IP CR4", name: "IGBC Accredited Professional", pts: "1 point", tab: "GM & IP",
    intent: `Involve an accredited professional.`, approach: [`{{IP4_AP|@}}.`], evidence: [`IGBC AP certificate.`], result: `The project earns {{R_IP_4_PTS|0}} of 1 point.`, preempt: [] },
  ]
},
];

module.exports = { SECTIONS };
