"""LEED v4.1 credit data for the documentation workbooks.

Credit lists and maximum points: from the official USGBC scorecards
  BD+C: LEED_v4.1_for_Building_Design_and_Construction_Checklist_Updated_4.26.xlsx (New Construction sheet)
  O+M : LEED_O_M_v4_1___scorecard_190213.xlsx (Existing Buildings sheet)
downloaded from build.usgbc.org/bdc41scorecard and build.usgbc.org/om41scorecard.
Document lists are the usual LEED Online submittals, written as a checklist; check them against the current form.
No threshold tables are included: points come from LEED Online, the energy model or Arc and are entered by you.

Each credit: (id, name, max points or 'Required', stage, [documents], [inputs]).
Stage for BD+C: D = design review, C = construction review. O+M: P = performance period.
Inputs: (label, unit, defined name or None).
"""

BDC_TITLE = "LEED v4.1 BD+C: New Construction"
BDC_LEVELS = [(40, "Certified"), (50, "Silver"), (60, "Gold"), (80, "Platinum")]
BDC = [
    ("Integrative Process", "IP", [
        ("IP c1", "Integrative Process", 1, "D", ["Integrative process narrative: energy-related and water-related analyses done in schematic design and how they changed the design",
                                                 "Owner's Project Requirements reflecting the analyses; meeting notes or workshop records"],
         [("Energy-related systems analysed", "", None), ("Water-related systems analysed", "", None)]),
    ]),
    ("Location and Transportation", "LT", [
        ("LT c1", "LEED for Neighborhood Development Location", 16, "D", ["LEED ND certificate or plan showing the project inside a certified LEED ND boundary"], []),
        ("LT c2", "Sensitive Land Protection", 1, "D", ["Site plan and survey showing the project footprint against sensitive land (prime farmland, flood zone, habitat, wetland, water bodies)", "Statement on previously developed land, with aerial photographs"], []),
        ("LT c3", "High Priority Site and Equitable Development", 2, "D", ["Map or certificate showing the high-priority site (historic district, priority designation, brownfield) or equitable development measures"], []),
        ("LT c4", "Surrounding Density and Diverse Uses", 5, "D", ["Density calculation (residential and non-residential within 400 m)", "Vicinity map with diverse uses within 800 m walking distance and a list of uses by category"],
         [("Combined density (sq ft per acre of buildable land)", "", "LT4_Density"), ("Diverse uses within walking distance", "nos", "LT4_Uses")]),
        ("LT c5", "Access to Quality Transit", 5, "D", ["Map of transit stops within walking distance (400 m bus / 800 m rail) with walking routes", "Transit schedules showing weekday and weekend trips"],
         [("Weekday trips", "nos", "LT5_Weekday"), ("Weekend trips", "nos", "LT5_Weekend")]),
        ("LT c6", "Bicycle Facilities", 1, "D", ["Site plan with short-term and long-term bicycle storage and showers", "Map of the bicycle network and destinations within cycling distance", "Calculation of storage and showers against occupants"],
         [("Short-term bicycle spaces", "nos", "LT6_Short"), ("Long-term bicycle spaces", "nos", "LT6_Long"), ("Showers with changing facilities", "nos", "LT6_Showers")]),
        ("LT c7", "Reduced Parking Footprint", 1, "D", ["Parking calculation against the base ratio; site plan with preferred parking for carpools"], [("Parking spaces provided", "nos", "LT7_Spaces")]),
        ("LT c8", "Electric Vehicles", 1, "D", ["Parking plan with EV charging spaces and EV-ready spaces; charger cut-sheets", "Calculation of EV spaces as a share of total parking"],
         [("EV charging spaces", "nos", "LT8_EVSE"), ("EV-ready spaces", "nos", "LT8_Ready")]),
    ]),
    ("Sustainable Sites", "SS", [
        ("SS p1", "Construction Activity Pollution Prevention", "Required", "C", ["Erosion and sedimentation control plan and drawings (local code or EPA CGP)", "Inspection log with dated photographs during construction"], []),
        ("SS c1", "Site Assessment", 1, "D", ["Site survey or assessment: topography, hydrology, climate, vegetation, soils, human use and health effects"], []),
        ("SS c2", "Protect or Restore Habitat", 2, "D", ["Site plan showing greenfield area protected or restored with native / adapted vegetation", "Plant list and calculation of restored area, or financial support letter"], [("Area protected or restored", "m2", "SS2_Area")]),
        ("SS c3", "Open Space", 1, "D", ["Site plan with outdoor space and the vegetated share; calculation against site area"], [("Outdoor space", "m2", "SS3_Open"), ("Of which vegetated", "m2", "SS3_Veg")]),
        ("SS c4", "Rainwater Management", 3, "D", ["Rainwater management calculation for the chosen percentile storm (or natural land cover hydrology)", "Drawings of green infrastructure / LID measures with capacities"], [("Percentile rainfall event managed on site (e.g. 85)", "percentile", "SS4_Pct")]),
        ("SS c5", "Heat Island Reduction", 2, "D", ["Site and roof plans marking each strategy (vegetation, shade, high-SRI paving, high-SRI roof, vegetated roof, covered parking)", "SRI / SR values from manufacturers; area calculation"],
         [("Nonroof measures area", "m2", "SS5_NonRoof"), ("High-reflectance roof area", "m2", "SS5_Roof"), ("Vegetated roof area", "m2", "SS5_VegRoof")]),
        ("SS c6", "Light Pollution Reduction", 1, "D", ["Exterior lighting plan and luminaire schedule with BUG ratings (or calculation method)", "Cut-sheets of exterior luminaires"], []),
    ]),
    ("Water Efficiency", "WE", [
        ("WE p1", "Outdoor Water Use Reduction", "Required", "D", ["Landscape plan and plant list; irrigation design or no-irrigation statement", "Outdoor water use calculation against the baseline (EPA WaterSense Water Budget Tool)"], [("Outdoor water use reduction", "%", "WE_OutPct")]),
        ("WE p2", "Indoor Water Use Reduction", "Required", "D", ["Indoor water use calculator with baseline and design fixture flow and flush rates; occupancy (FTE, visitors, residents)", "Fixture cut-sheets showing flow / flush rates; WaterSense labels where required", "Appliance and process water compliance (ENERGY STAR, cooling towers)"],
         [("Baseline annual indoor water use (from the LEED calculator)", "kL/yr", "WE_InBase"), ("Design annual indoor water use (from the LEED calculator)", "kL/yr", "WE_InDesign")]),
        ("WE p3", "Building-Level Water Metering", "Required", "D", ["Plumbing drawings or meter schedule showing the whole-building potable water meter", "Commitment to share five years of water data"], []),
        ("WE c1", "Outdoor Water Use Reduction", 2, "D", ["As for the prerequisite, showing the further reduction (or no irrigation)"], []),
        ("WE c2", "Indoor Water Use Reduction", 6, "D", ["As for the prerequisite, showing the further reduction"], []),
        ("WE c3", "Optimize Process Water Use", 2, "D", ["Cooling tower water analysis (cycles of concentration) and make-up water", "Process water reuse or recycled-water sources; meter schedule"], []),
        ("WE c4", "Water Metering", 1, "D", ["Meter schedule for two or more subsystems (irrigation, indoor fixtures, hot water, reclaimed water, process water)"], [("Water subsystems metered", "nos", "WE4_Meters")]),
    ]),
    ("Energy and Atmosphere", "EA", [
        ("EA p1", "Fundamental Commissioning and Verification", "Required", "C", ["Owner's Project Requirements and Basis of Design", "Commissioning plan, Cx requirements in construction documents, Cx report", "Current facilities requirements and O&M plan"], []),
        ("EA p2", "Minimum Energy Performance", "Required", "D", ["Energy model reports (ASHRAE 90.1-2016 Appendix G or the prescriptive path): baseline and proposed inputs and outputs, energy cost and GHG", "Mandatory provisions checklist; unmet load hours; utility rates and emission factors used"],
         [("Baseline energy cost", "per year", "EA_BaseCost"), ("Proposed energy cost", "per year", "EA_PropCost"), ("Baseline GHG emissions", "t CO2e/yr", "EA_BaseGHG"), ("Proposed GHG emissions", "t CO2e/yr", "EA_PropGHG"),
          ("Cost metric: percent PCI below PCIt (Appendix G report)", "%", "EA_CostImp"), ("GHG metric: percent PCI below PCIt (Appendix G report)", "%", "EA_GHGImp")]),
        ("EA p3", "Building-Level Energy Metering", "Required", "D", ["Meter schedule / single-line diagram showing whole-building energy meters", "Commitment to share five years of energy data"], []),
        ("EA p4", "Fundamental Refrigerant Management", "Required", "D", ["HVAC&R equipment schedule with refrigerant types (no CFCs); CFC phase-out plan for existing equipment"], []),
        ("EA c1", "Enhanced Commissioning", 6, "C", ["Enhanced Cx: design review, submittal review, systems manual, training verification, seasonal testing, 10-month review", "Monitoring-based Cx plan and/or envelope Cx documents"], []),
        ("EA c2", "Optimize Energy Performance", 18, "D", ["Energy model reports with cost and GHG savings over the Appendix G baseline (or prescriptive path compliance)", "Narrative of energy efficiency measures"], []),
        ("EA c3", "Advanced Energy Metering", 1, "D", ["Advanced meter schedule for whole-building sources and end uses of 10% or more; data storage and remote access description"], []),
        ("EA c4", "Grid Harmonization", 2, "D", ["Demand response programme participation or DR-capable system description; load shedding strategy"], []),
        ("EA c5", "Renewable Energy", 5, "C", ["On-site renewable system drawings, capacity and estimated generation", "Off-site renewable contracts / RECs / green power with tier and term"], [("Tier 1 – on-site renewable energy, share of annual energy use", "%", "EA5_T1"), ("Tier 2 – new off-site renewable energy, share", "%", "EA5_T2"), ("Tier 3 – off-site renewable energy (Green-e or equivalent), share", "%", "EA5_T3")]),
        ("EA c6", "Enhanced Refrigerant Management", 1, "D", ["Refrigerant impact calculation (LCGWP + LCODP) for all HVAC&R equipment, or no-refrigerant statement"], []),
    ]),
    ("Materials and Resources", "MR", [
        ("MR p1", "Storage and Collection of Recyclables", "Required", "D", ["Floor plans with recycling collection and storage areas; plan for batteries, mercury lamps and e-waste"], []),
        ("MR c1", "Building Life-Cycle Impact Reduction", 5, "D", ["Whole-building LCA report with baseline and proposed (A1-A4, B, C) and percent reductions in GWP and other impacts", "Or: historic / abandoned building reuse documentation"], [("GWP reduction against the baseline building", "%", "MR1_GWP")]),
        ("MR c2", "Environmental Product Declarations", 2, "C", ["List of permanently installed products with EPDs (product-specific, industry-wide) and their types", "EPD copies; embodied carbon / LCA optimisation where claimed"], [("Products with EPDs", "nos", "MR2_EPDs")]),
        ("MR c3", "Sourcing of Raw Materials", 2, "C", ["List of products meeting responsible sourcing criteria (extended producer responsibility, FSC, recycled content, bio-based) with cost", "Material cost calculation and supporting certificates"], []),
        ("MR c4", "Material Ingredients", 2, "C", ["List of products with ingredient reporting (HPD, Declare, C2C) and their tier", "Copies of HPDs / Declare labels / certificates"], [("Products with ingredient reporting", "nos", "MR4_Products")]),
        ("MR c5", "Construction and Demolition Waste Management", 2, "C", ["C&D waste management plan", "Waste tracking log by stream with haulers' receipts; diversion calculation (or total waste per floor area)"],
         [("Total C&D waste generated", "t", "MR5_Total"), ("Waste diverted from landfill", "t", "MR5_Diverted"), ("Material streams diverted", "nos", "MR5_Streams"),
          ("Option 2: waste generated by new construction", "t", "MR5_NewWaste"), ("Option 2: share of demolition waste diverted (100% if no demolition)", "%", "MR5_DemoPct")]),
    ]),
    ("Indoor Environmental Quality", "EQ", [
        ("EQ p1", "Minimum Indoor Air Quality Performance", "Required", "D", ["Ventilation rate procedure calculation (ASHRAE 62.1-2016) for each zone; outdoor air monitoring", "Mechanical drawings and schedules; for natural ventilation, opening calculation"], []),
        ("EQ p2", "Environmental Tobacco Smoke Control", "Required", "D", ["No-smoking policy and signage locations; for residential, compartmentalisation test"], []),
        ("EQ c1", "Enhanced Indoor Air Quality Strategies", 2, "D", ["Entryway systems, interior cross-contamination prevention, filtration (MERV 13) drawings and specs", "Additional strategy evidence (CO2 / contaminant monitoring, increased ventilation...)"], []),
        ("EQ c2", "Low-Emitting Materials", 3, "C", ["Product list by category (paints and coatings, adhesives and sealants, flooring, composite wood, ceiling / wall / thermal insulation, furniture) with VOC content and emissions testing", "Manufacturer data / test certificates"], []),
        ("EQ c3", "Construction Indoor Air Quality Management Plan", 1, "C", ["Construction IAQ management plan (SMACNA control measures)", "Dated photographs of each control measure; filter replacement records; no-smoking during construction"], []),
        ("EQ c4", "Indoor Air Quality Assessment", 2, "C", ["Flush-out records (volume and dates) or IAQ test report from an accredited lab with sampling locations"], []),
        ("EQ c5", "Thermal Comfort", 1, "D", ["Thermal comfort design calculation (ASHRAE 55) and thermal comfort controls for occupant spaces"], []),
        ("EQ c6", "Interior Lighting", 2, "D", ["Lighting controls layout (multi-level / individual controls) and lighting quality strategies"], []),
        ("EQ c7", "Daylight", 3, "D", ["Daylight simulation (sDA300/50% and ASE1000,250) or illuminance calculations / measurements, with floor plans", "Glare control devices for regularly occupied spaces"], [("sDA – regularly occupied floor area", "%", "EQ7_sDA")]),
        ("EQ c8", "Quality Views", 1, "D", ["Floor plans with view lines and qualifying views; calculation of regularly occupied area with views"], [("Regularly occupied area with quality views", "%", "EQ8_Pct")]),
        ("EQ c9", "Acoustic Performance", 1, "D", ["Acoustic report: HVAC background noise, sound isolation, reverberation time; drawings and specifications"], []),
    ]),
    ("Innovation and Regional Priority", "IN", [
        ("IN c1", "Innovation", 5, "C", ["Innovation / pilot / exemplary performance narratives with calculations and evidence"], []),
        ("IN c2", "LEED Accredited Professional", 1, "C", ["LEED AP with specialty credential of a principal participant"], []),
        ("RP c1", "Regional Priority: Specific Credit", 1, "D", ["Regional priority credit achieved (from the USGBC regional priority lookup for the project location)"], []),
        ("RP c2", "Regional Priority: Specific Credit", 1, "D", ["As above"], []),
        ("RP c3", "Regional Priority: Specific Credit", 1, "D", ["As above"], []),
        ("RP c4", "Regional Priority: Specific Credit", 1, "D", ["As above"], []),
    ]),
]

OM_TITLE = "LEED v4.1 O+M: Existing Buildings"
OM_LEVELS = [(40, "Certified"), (50, "Silver"), (60, "Gold"), (80, "Platinum")]
OM = [
    ("Location and Transportation", "LT", [
        ("LT p1", "Transportation Performance", 14, "P", ["Occupant transportation survey (Arc) with response rate; commuting modes and distances", "Transportation performance score from Arc"], [("Transportation performance score (Arc)", "score", "LT_Score")]),
    ]),
    ("Sustainable Sites", "SS", [
        ("SS c1", "Rainwater Management", 1, "P", ["Rainwater management assessment or calculation; site plan with green infrastructure"], []),
        ("SS c2", "Heat Island Reduction", 1, "P", ["Site and roof plans with heat island strategies; SRI values; area calculation"], []),
        ("SS c3", "Light Pollution Reduction", 1, "P", ["Exterior lighting inventory with shielding / BUG ratings; controls and schedules"], []),
        ("SS c4", "Site Management", 1, "P", ["Site management policy and records (snow / ice, landscape waste, chemicals, irrigation)"], []),
    ]),
    ("Water Efficiency", "WE", [
        ("WE p1", "Water Performance", 15, "P", ["Water meter readings / utility bills for the performance period entered in Arc", "Water performance score from Arc"], [("Water performance score (Arc)", "score", "WE_Score")]),
    ]),
    ("Energy and Atmosphere", "EA", [
        ("EA p1", "Energy Efficiency Best Management Practices", "Required", "P", ["Energy audit (ASHRAE Level 1 or equivalent); current facilities requirements and O&M plan", "Building systems inventory"], []),
        ("EA p2", "Fundamental Refrigerant Management", "Required", "P", ["Refrigerant inventory of HVAC&R equipment; CFC phase-out plan where applicable"], []),
        ("EA p3", "Energy Performance", 33, "P", ["Energy meter readings / utility bills for the performance period entered in Arc", "Energy performance score from Arc"], [("Energy performance score (Arc)", "score", "EA_Score")]),
        ("EA c1", "Enhanced Refrigerant Management", 1, "P", ["Refrigerant impact calculation or low-GWP refrigerant inventory"], []),
        ("EA c2", "Grid Harmonization", 1, "P", ["Demand response programme participation or capability documentation"], []),
    ]),
    ("Materials and Resources", "MR", [
        ("MR p1", "Purchasing Policy", "Required", "P", ["Environmentally preferable purchasing policy covering ongoing consumables"], []),
        ("MR p2", "Facility Maintenance and Renovations Policy", "Required", "P", ["Facility maintenance and renovation policy (waste, materials, IAQ during renovation)"], []),
        ("MR p3", "Waste Performance", 8, "P", ["Waste audit / hauler data for the performance period entered in Arc", "Waste performance score from Arc"], [("Waste performance score (Arc)", "score", "MR_Score")]),
        ("MR c1", "Purchasing", 1, "P", ["Purchasing records for lamps (or other qualifying products) against the purchasing criteria"], []),
    ]),
    ("Indoor Environmental Quality", "EQ", [
        ("EQ p1", "Minimum Indoor Air Quality", "Required", "P", ["Outdoor air measurements against ASHRAE 62.1 (or natural ventilation assessment); HVAC inspection and maintenance records"], []),
        ("EQ p2", "Environmental Tobacco Smoke Control", "Required", "P", ["No-smoking policy and signage; communication to occupants"], []),
        ("EQ p3", "Green Cleaning Policy", "Required", "P", ["Green cleaning policy covering products, equipment, procedures and staff training"], []),
        ("EQ p4", "Indoor Environmental Quality Performance", 20, "P", ["Occupant satisfaction survey (Arc) with response rate", "Indoor air quality measurements (CO2, TVOC; PM2.5 / ozone where required) entered in Arc", "Human experience score from Arc"], [("Human experience score (Arc)", "score", "EQ_Score")]),
        ("EQ c1", "Green Cleaning", 1, "P", ["Green cleaning products purchasing records, equipment inventory or cleaning effectiveness assessment"], []),
        ("EQ c2", "Integrated Pest Management", 1, "P", ["Integrated pest management plan and records"], []),
    ]),
    ("Innovation", "IN", [
        ("IN c1", "Innovation", 1, "P", ["Innovation / pilot credit narrative with evidence"], []),
    ]),
]
