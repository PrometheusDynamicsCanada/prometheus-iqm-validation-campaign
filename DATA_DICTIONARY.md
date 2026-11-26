# Data Dictionary (`prometheus-iqm-validation-campaign`)

## 1. `data/ALL_214_IQM_CAMPAIGN_JOBS_LEDGER.csv`
- `record_index`: Sequential record index (`1..214`).
- `hardware_job_id`: Verifiable IQM Resonance Job UUID (`0` duplicates across all `15` quantum repositories).
- `campaign_phase` / `schedule_id`: Stage identifier (`v4.2_Stage0` .. `v4.2_Stage5`, `ext_v1.0_Garnet_Sweep`) and preregistered schedule slot.
- `processor` / `calibration_set_id`: Target IQM Crystal processor (`iqm_emerald` `54Q` or `iqm_garnet` `20Q`) and active provider calibration UUID.
- `record_role`: `benchmark` (`212` completed hardware executions returning shots) or `auxiliary` (`2` unbilled `0.00`-credit Stage 2 operational records with `0` shots).
- `pack_way` / `physical_pubs` / `physical_shots` / `logical_samples`: Spatial packing factor (`1`, `3`, `4`, or `5`), physical PUBs executed (`992` total), physical hardware shots (`1,865,728` total), and logical circuit samples (`2,172,928` total).
- `execution_seconds` / `billed_seconds` / `confirmed_credits`: Provider GraphQL receipt runtime and confirmed PAYG credits (`605.00 cr` total = `453.50 cr` `v4.2` + `151.50 cr` `ext_v1.0`).

## 2. `data/EXT_V1_GARNET_84JOB_SWEEP_RESULTS.csv` & `data/EXT_V1_LOGICAL_CIRCUITS_AND_HISTOGRAMS.json`
- Full `336`-execution (`84` jobs x `4` compilers) observable, structural, classical compile-time, and domain useful-answer table plus all `84` unrouted OpenQASM 2.0 circuits (`qasm_str`), `ideal_probs`, and raw `2,048`-shot bitstring histograms (`raw_pub_histograms`), verified offline in `~0.68 s` by `scripts/verify_iqm_validation_campaign.py`.

## 3. `data/V42_STAGES_0_TO_5_SANITIZED_SUMMARY_AND_HISTOGRAMS.json`
- Sanitized stage-by-stage ledgers, raw PUB histograms, chemistry bootstrap evaluations (`4Q H2` and `6Q LiH`), Williams repeatability blocks, and GraphQL billing receipts across Stages `0` through `5` (`128` completed jobs, `453.50` confirmed credits).
