# RNE-2027
Collaborative R&E research. Active track: **T2 — Spatial Traffic Dynamics**, finite storage, lane/pocket geometry, network delay, decision value of observation.
## Start here
| Need | Canonical entry |
| --- | --- |
| Current work and navigation | [Repository and Drive map](docs/REPOSITORY_MAP.md) |
| Today's experiments and decisions (2026-12-01) | [Daily index](research/t2/analysis/20261201/README.md) |
| Core traffic model | [T2 model entry](research/t2/README.md) |
| Efficiency and network experiments | [Efficiency loop](research/t2/efficiency_loop/README.md) |
| Exhibition prototypes | [Adaptive Resolution Lab](research/t2/exhibition/adaptive_resolution/README.md) · [RF-CURTAIN](research/t2/exhibition/rf_curtain/README.md) · [Receiver Observation Lab](research/t2/analysis/20261128/receiver_observation_lab.html) |
| Research reasoning | [Shared research log](https://drive.google.com/drive/folders/15HIj9OU7e63K2kuVnxGJY00nxGsmNODZ) |
| Original data / release evidence | [Data](https://drive.google.com/drive/folders/1s_n1K4_YzfZqxuBXRITN2l0CjJ4a-IyW) · [Bundles](https://drive.google.com/drive/folders/1oiCJy7Df2rzE_90jFeek15_is55VbqML) |
| Papers and missing works | [Research OS papers](https://drive.google.com/drive/folders/1D2M4LHcejREhlyp6vTd71xxLLx-6ldUP) · [single missing register](https://docs.google.com/document/d/163NnGfwurMuP8ihqBphrns2v3fWYw956yCLgPoDYGwY/edit) |
## Current evidence boundary
Receiver component parity and exact static observation decision trees are verified within synthetic models. A previously successful rule failed on a distinct simplified model. Restricted shared-link upstream implementation parity is verified; broader topology/physical reference, browser acceptance and student-independent testing are open. Dec 1 prospective selected observation policy tied fixed A on 256 holdout pairs. R3 adaptive schedules tied their strongest fixed-calendar comparator. No field improvement, actual RF measurement, live road control or K047 holdout claim.
## Working rules
- Canonical branch `main`; commit meaningful verified increments as WhoSia, no GitHub Actions. Rust migration excluded by current user decision.
- Keep executable paths stable until import/link/replay audits pass; one daily index, one active decision pointer. Avoid duplicate folder trees, results and competing registers. 
- GitHub is code/config/tests and concise receipts; shared Drive is original bytes and immutable reproducible evidence; dated Docs are reasoning. Notion is semantic knowledge/decisions.
- Keep originals immutable; paper PDFs only in Research OS. Check the central missing register, not local copies. Preserve other students' records. No identifying field data or actual road intervention.
- Pin historical claims to the tested commit. Full checkout and historical regression remain open.
## History
The detailed former README is preserved at [8f8ae127f5a3](https://github.com/WhoSia/RNE-2027/blob/8f8ae127f5a31d87578427f4008795aefa95f804/README.md). [Governance](docs/RESEARCH_GOVERNANCE_2026-10-30.md) · [Drive layout contract](docs/DRIVE_LAYOUT_CONTRACT_20261109.md).
