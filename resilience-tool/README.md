# Climate Resilience Assessor

A standalone tool for climate risk and adaptation assessment. It is separate from the LCA tool in the parent folder.

- **Site & scenario**: asset, design life, climate scenario (SSP) and assessment horizon.
- **Risk assessment**: 11 hazards (heat, wildfire, water scarcity, river / urban / coastal flood, sea-level rise, cyclone, earthquake, landslide, tsunami). Likelihood today and at the horizon, impact on the asset, and a check against external evidence.
- **Adaptation plan**: measures per hazard with delivery status (planned, in design, implemented), cost band and nature-based flag. Residual risk is calculated from the measures.
- **External studies**: record ThinkHazard levels, other hazard studies and resilience indices (BRIC or your own). They are compared with your ratings and flagged when they differ by two levels or more.
- **Rating systems**: progress tracker for EU Taxonomy adaptation criteria, ISO 14090/14091, TCFD / IFRS S2, LEED, RELi and BREEAM, plus your own requirements (IGBC, GRIHA, client lists).
- **Report & export**: printable report, risk register CSV, project JSON save/load.

## Run

    cd resilience-tool
    npm install
    npm run dev      # http://localhost:3001

Data is stored in the browser (localStorage). Use "Save project" to keep a file copy.

## Limits

Ratings are the assessor's judgement; measure effects are indicative; framework items are paraphrases that must be checked against the current text of each framework. The tool does not fetch data from ThinkHazard or any other service: copy results from the service into a study record. The "Load sample" data is illustrative, not real study output.
