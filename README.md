# IQM Compiler Sweep (6Q-11Q), Equal Packing & Chemistry Validation

*Portfolio Hub: [Prometheus Quantum Overview](https://github.com/PrometheusDynamicsCanada/prometheus-quantum-overview) · [172-Job Chemistry Cost Study](https://github.com/PrometheusDynamicsCanada/prometheus-quantum-chemistry) · [Detailed Technical Report](DETAILED_TECHNICAL_REPORT.md) · [Data Dictionary](DATA_DICTIONARY.md) · [Public Disclosure](PUBLIC_DISCLOSURE.md)*

We tested whether Prometheus could improve quantum calculation quality and make better use of IQM hardware across 54-qubit IQM Emerald and 20-qubit IQM Garnet.

In an 84-job comparison spanning seven circuit families and sizes from 6 to 11 qubits on IQM Garnet, Prometheus achieved the highest overall average output agreement (0.7609 vs. 0.7546 for IQM-supported Qiskit and 0.7267 for Qiskit VF2 and SABRE) and led five of seven family averages, including average QAOA MaxCut value at every tested width and 17% more intended peak probability on forward QFT.

Separate equal-access packing tests on IQM Emerald reduced Prometheus's billed credits on tested 6-qubit workloads by 75% versus separate execution (3.00 vs. 12.00 credits) while delivering the highest packed average output agreement (0.8863 vs. 0.8707 IQM-supported Qiskit, 0.8702 VF2, and 0.8692 SABRE; 8 of 8 passes each) and tying VF2 for lowest billed cost (3.00 credits vs. 4.50 IQM-supported Qiskit and 7.50 SABRE). Full-Hamiltonian chemistry runs on Emerald also produced the only dual-wave symmetry-filtered 4-qubit H2 pass (4.016 mHa at 3.00 credits, 5-way packed) and 27.4% lower raw 6-qubit LiH error (88.996 mHa vs. IQM-supported Qiskit), complementing our [172-job chemistry cost campaign](https://github.com/PrometheusDynamicsCanada/prometheus-quantum-chemistry) (58.9% to 60.0% fewer IQM credits per confirmed result). Other configurations led specific workloads - including IQM-supported Qiskit on inverse QFT and an eight-compiler promotion test, VF2 on zero-SWAP 1D spin chains, and SABRE on 8-qubit packed average agreement - and Prometheus averaged 4.87 seconds of classical compile time per circuit versus 17 to 34 milliseconds for baselines.

This repository contains the results, raw measurements, and offline verification tools from 212 completed hardware jobs (214 total IQM Resonance provider records, 1.87 million measurement shots).

![Prometheus IQM Validation Campaign and 6Q-11Q Seven-Family Sweep Overview](assets/fig0_iqm_campaign_overview.png)
*Summary figure: (A) Average output agreement across seven circuit families on 20-qubit IQM Garnet (84 shared jobs, 6 to 11 qubits); (B1-B2) Separated quality and billed-credit charts for two-window equal-access 4-way 6-qubit packing on 54-qubit IQM Emerald (0.8863 packed agreement, 8 of 8 passes, and tied-lowest 3.00 credits vs. 12.00 credits unpacked).*

**[Read the detailed results](#detailed-results) · [Verify the data](#verify-the-data) · [Evaluate Prometheus on your workloads](https://prometheusdynamics.ca/connect/) · [Scope a joint IQM pilot](mailto:william@prometheusdynamics.ca?subject=IQM%20Joint%20Chemistry%20or%20Compiler%20Pilot)**

---

<a id="detailed-results"></a>
## Executive Summary Tables (`212` Executed QPU Jobs + `2` Unbilled Operational Records = `214` IQM UUIDs, `1,865,728` Physical Shots)

*Hardware & Two-Point Credit Reconciliation (`0.0000` Discrepancy):* IQM Resonance account `01a1ee34-60c9-7015-b9a1-3cc601de5f0f` (`iqm_emerald` `54Q` Crystal-54 & `iqm_garnet` `20Q` Crystal-20; Job UUIDs `01a210f4..`..`01a21839..`).
- **Point 1 (`v4.2` Campaign Close, Stages `0-5`):** `128` executed QPU jobs (`116` workload + `12` `ZZ+XX` probes, `656` PUBs, `1,177,600` physical shots) moved balance from **`657.00 -> 203.50` credits** (`453.50 cr` confirmed receipts), leaving **`63.50` unused experimental credits** plus the **`140.00`-credit reserve intact**.
- **Point 2 (`ext_v1.0` Sweep Close):** `84` shared `4`-PUB jobs on `iqm_garnet` (`EXT-G-J01`..`EXT-G-J84`, `336` PUBs, `688,128` physical shots) moved balance from **`203.50 -> 52.00` credits** (`151.50 cr` confirmed receipts, drawing `63.50` unused experimental + `88.00` from the former reserve, leaving **`52.00` credits today**; `605.00 cr` total, `0.0000` discrepancy).

### Table 1A: Preregistered `84`-Job `6Q-11Q` Seven-Family Sweep on `IQM Garnet` (`84` Executions / `172,032` Shots per Compiler; Shared Job Spend = `151.50 cr`)

| Compiler (`Frozen Lock`) | Total / Mean `CZ` `(↓)` | Mean Depth `(↓)` | Compile `[ms]` *(mean / med)* `(↓)` | Agreement $F_B$ *(mean / med)* `(↑)` | Squared Hellinger $F_H$ *(mean / med)* `(↑)` | `TVD` *(mean / med)* `(↓)` | `% Mean TVD vs. Best Baseline` `(↓)` | `HOP` / `XEB` *(mean)* `(↑)` | Entropy `[bits]` *(mean)* `(↓)` | Observed `#1` Cell Rankings (`/ 42`) `(↑)` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Prometheus** | **`4,335` / `51.61`** | **`62.06`** | `4,870.1` / `4,641.6` | **`0.7609` / `0.8341`** | **`0.6249` / `0.6958`** | **`0.4415` / `0.3729`** | **`-3.58%` (vs. IQM)** | **`0.7151`** / `46.20` | **`6.2661`** | **`23 / 42` (`54.8%`)** |
| **IQM-Supported Qiskit** | `4,763` / `56.70` | `198.18` | `34.0` / `28.1` | `0.7546` / `0.8072` | `0.6113` / `0.6516` | `0.4579` / `0.4012` | `0.00%` (best base) | `0.7029` / **`46.88`** | `6.3647` | `10 / 42` (`23.8%`) |
| **Qiskit VF2 O3** | `4,574` / `54.45` | `72.26` | `17.9` / `17.0` | `0.7267` / `0.8328` | `0.5912` / `0.6935` | `0.4710` / `0.3935` | `+2.87%` (vs. IQM) | `0.6905` / `41.56` | `6.3873` | `9 / 42` (`21.4%`) |
| **Qiskit SABRE O3** | `4,574` / `54.45` | `72.63` | **`16.9` / `11.8`** | `0.7267` / `0.8140` | `0.5872` / `0.6626` | `0.4784` / `0.4088` | `+4.48%` (vs. IQM) | `0.6900` / `39.01` | `6.4495` | `0 / 42` (`0.0%`) |

### Table 1B: Campaign-Wide Capability Summary Across `ext_v1.0` & `v4.2` Stages `0-5` (`212` Completed Jobs, `992` PUBs, `1,865,728` Shots)

| Campaign Stage & Capability | Processors & Scope (`Jobs` / `PUBs` / `Shots`) | Prometheus Principal Result `(↑ / ↓)` | Best Baseline Result | Billed IQM Credits & Operational Boundary |
| :--- | :---: | :--- | :--- | :--- |
| **`ext_v1.0`:** `6Q-11Q` `7`-Family Sweep | `iqm_garnet` (`84` jobs, `336` PUBs, `688,128` shots) | **`#1` $F_B = 0.7609$ (`+0.83%` vs. IQM, `+4.71%` vs. VF2/S), `23/42` cells, `5/7` families, `+17.0%` QFT peaks, `#1` QAOA `<C>` across `6Q-11Q`** | `IQM Qiskit` `#1` Inverse QFT (`0.4289`); `VF2 O3` `#1` `0`-SWAP `1D` Chain (`0.9438`) | `151.50 cr` shared `4`-PUB jobs (`~4.87 s` vs. `17-34 ms` compile; no per-compiler cost claim) |
| **`Stage 2`:** Equal `4-Way` Spatial Packing | `iqm_emerald` (`28` jobs + `2` aux, `128` PUBs, `262,144` phys. / `458,752` log. shots) | **`6Q` `4-Way`: `#1` $F_B = 0.8863$ (`-8.99%` `TVD`), `8/8` passes, tied `#1` `3.00 cr` (`-75.0%` vs. `12.00 cr` unpacked); `#1` `14/16` `LCB95` passes** | `8Q` `4-Way`: `SABRE` **`#1` $F_B = 0.7470$**; `VF2` **lowest cost (`2.25 cr` `8Q`, `5.25 cr` all)** | `84.75 cr` total (`6.00 cr` Prom packed vs. `5.25` VF2 / `7.50` IQM / `12.75` SABRE; `2/4` full batches on all arms) |
| **`Stage 3`:** Full-Hamiltonian `H2` & `LiH` | `iqm_emerald`, `iqm_garnet` (`12` jobs, `218` PUBs, `446,464` phys. / `540,672` log. shots) | **Emerald `H2` `5-Way`: only `2/2` dual-wave filtered pass (`4.016 mHa` at `3.00 cr`, `-76.5%` to `-77.8%`); `#1` raw `LiH` (`88.996 mHa`, `-27.4%`)** | Garnet `H2` raw: `SABRE` **`64.26 mHa`**; Emerald `LiH` filtered pt.: `IQM` **`14.54 mHa`** (`8.25 cr` SABRE) | `195.50 cr` (`0/12` raw `<= 20-25 mHa` passes; `S3-Sub3` runtime overlap under IQM review; `S3-Sub4` deferred) |
| **`Stage 1`:** Williams `4`-Compiler Suite | `iqm_garnet`, `iqm_emerald` (`24` jobs, `96` PUBs, `196,608` shots) | **`#1` Mean $F_B = 0.6473$ (`+4.30%`), `#1` `CZ` (`284` vs. `300-331`), `+3.26%` Garnet `12Q` MaxCut `<C>` (`11.3224`)** | `VF2 O3`: $F_B = 0.6206$, **`16/24` `LCB95` waves** (vs. `15/24` Prom); `SABRE` **`0.7417`** rep. | `65.50 cr` shared `4`-PUB jobs (`5,428 ms` Prom compile vs. `11-26 ms`) |
| **`Stage 4`:** Pre-Dispatch `ZZ+XX` Probing | `iqm_emerald`, `iqm_garnet` (`41` jobs: `31` wkld + `10` probes, `162` PUBs, `178,176` shots) | **`#1` Matched Mean $F_B = 0.7063$** (vs. `0.6876` unprobed) & **`4/4` (`100%`) wins on `11Q` Star** across both chips | Unprobed `IQM Qiskit` (`9.25 cr`) & unprobed `Prom` (`15.25 cr`) tied `2/8` passes at lower cost | `63.25 cr` (`1/3` on `12Q` QAOA + `1` `TTL` unexecuted slot; default `active_avoidance` kept **`disabled`**) |
| **`Stage 5`:** `8`-Compiler Promotion Check | `iqm_emerald` (`16` jobs, `32` PUBs, `65,536` shots) | **`#2` Mean $F_B = 0.6966$ (`#1` fewest `CZ = 129`, lowest depth `76.0`), `21.51%` exact `10Q` IQFT (`2.79x` SABRE, `3.61x` VF2)** | **`IQM Qiskit` `#1` $F_B = 0.7063$** (`23.36%` `10Q` IQFT, `3.75 cr`); `SABRE` lowest cost (`2.25 cr`) | `36.00 cr` (`11.25 cr` Prom highest spend [`9.00 + 2.25 cr`]; `4` screened adapters `0.4927-0.5005`; `PyZX` `6Q` fallback) |
| **`Stage 0`:** Operational Calibration | `iqm_emerald`, `iqm_garnet` (`7` jobs: `5` wkld + `2` probes, `20` PUBs, `28,672` shots) | **`5/5` (`100%`) diagonal `5-Way` `H2` marginalization match** (`F_B = 0.9617`), `0.0000` exporter/receipt diff | Matched noiseless & hardware baselines verified prior to `Stage 1-5` spend | `8.50 cr` (`100%` within `12.00 cr` Stage 0 ceiling) |

*Metric Key:* Output-distribution agreement is Classical Bhattacharyya Overlap $F_B = \sum_x \sqrt{P_{\text{ideal}}(x)P_{\text{meas}}(x)}$ (which legacy Studio UI screenshots label `"State Fidelity"`, distinct from $4^n$ quantum state tomography); Squared Hellinger Fidelity is $F_H = F_B^2$. `(↑)` higher is better, `(↓)` lower is better; **bold** marks row winners.

---

<a id="verify-the-data"></a>
## Inspect the Evidence & Reproduce Supported Checks Offline

- **Command:** `python scripts/verify_iqm_validation_campaign.py`
- **Dependencies & measured runtime:** Python 3 + `numpy` (`0` cloud credentials, **`~0.68 s`** measured runtime; verifies `214/214` unique IQM Job UUIDs, `992` PUBs, `1,865,728` shots, two-point `657.00 -> 203.50 -> 52.00 cr` accounting, raw-histogram recomputation of all `336` `6Q-11Q` sweep executions + `7` useful-answer observables, and SHA-256 digests).
- **Request an evaluation or book a demonstration:** [prometheusdynamics.ca/connect](https://prometheusdynamics.ca/connect/) | [william@prometheusdynamics.ca](mailto:william@prometheusdynamics.ca?subject=Prometheus%20Evaluation)

---

## Seven-Panel Width-Scaling Figures & Family-by-Family Breakdown

<details>
<summary><strong>1. Seven-Family Sweep Breakdown (Structure, Agreement & Domain Useful Answer) + Width-Scaling Figures - Click to expand</strong></summary>

![Hardware Output Agreement vs. Qubit Count Across Seven Circuit Families](assets/ext_v1_quality_vs_width_7panel.png)

![Domain-Specific Useful Answer vs. Qubit Count Across Seven Circuit Families](assets/ext_v1_useful_answer_vs_width_7panel.png)

![Compiled CZ Gate Overhead and Classical Compile Time vs. Qubit Count](assets/ext_v1_structure_and_compile_vs_width_7panel.png)

| Circuit Family (`6Q-11Q`, `12` Execs/Arm) | Prometheus $F_B$ / `CZ` `(↑ / ↓)` | IQM Qiskit $F_B$ / `CZ` | VF2 O3 $F_B$ / `CZ` | SABRE O3 $F_B$ / `CZ` | Domain Useful-Answer Metric `(↑)` | Useful Answer *(mean)*: Prom · IQM · VF2 · SABRE (`Ideal`) |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: |
| **`F1` Forward QFT** | **`0.5997`** / **`97.7`** | `0.5832` / `104.7` | `0.5036` / `102.0` | `0.5350` / `102.0` | Top-`4` Spectral Peak Mass | **`0.1908`** · `0.1630` · `0.1282` · `0.1529` (`0.7446`) |
| **`F2` Inverse QFT** | `0.4059` / **`93.5`** | **`0.4289`** / `101.0` | `0.2984` / `98.3` | `0.3217` / `98.3` | Exact Target Prob. `P(target)` | `0.1924` · **`0.2106`** · `0.1111` · `0.1375` (`1.0000`) |
| **`F3` Dense All-to-All** | **`0.8820`** / **`67.0`** | `0.8599` / `76.8` | `0.8664` / `71.6` | `0.8582` / `71.6` | Heavy-Output Probability `HOP` | **`0.8037`** · `0.7588` · `0.7911` · `0.7851` (`0.9573`) |
| **`F4` Star / Hub** | **`0.8842`** / **`12.4`** | `0.8622` / `15.2` | `0.8764` / `15.2` | `0.8561` / `15.2` | Hub-Correlated Pair Mass | **`0.6643`** · `0.6157` · `0.6478` · `0.6197` (`0.9574`) |
| **`F5` Chem StatePrep** *(stateprep only)* | **`0.7083`** / **`28.2`** | `0.7047` / `29.8` | `0.6915` / `28.3` | `0.6804` / `28.3` | Particle-Sector Retention `P(N_p)` | **`0.5638`** · `0.5496` · `0.5398` · `0.5273` (`1.0000`) |
| **`F6` Harary QAOA MaxCut** *(6/6 widths)* | **`0.9225`** / **`32.5`** | `0.9066` / `35.8` | `0.9066` / `35.8` | `0.9089` / `35.8` | Expected MaxCut Value `<C>` | **`8.1074`** · `7.9511` · `8.0498` · `8.0152` (`8.5577`) |
| **`F7` `1D` Spin Chain** *(`0`-SWAP control)* | `0.9235` / **`30.0`** | `0.9365` / `33.5` | **`0.9438`** / **`30.0`** | `0.9263` / **`30.0`** | Staggered Mag. `1 - |dM_stag|/2` | `0.9455` · `0.9491` · **`0.9742`** · `0.9484` (`1.0000`) |

</details>

<details>
<summary><strong>2. Width-by-Width QAOA Cut Values (`6Q-11Q`), Stage 2 Equal-Packing Matrix & Stage 5 Eight-Compiler Screening - Click to expand</strong></summary>

- **QAOA MaxCut Expected Cut Value `<C>` Across Every Tested Width (`6/6` Widths Led by Prometheus):**
  - `6Q` (`Ideal 6.0799`): **`5.7778` Prometheus** vs. `5.7659` VF2 · `5.7588` SABRE · `5.6519` IQM Qiskit
  - `7Q` (`Ideal 6.8763`): **`6.5703` Prometheus** vs. `6.5601` VF2 · `6.4988` IQM Qiskit · `6.4482` SABRE
  - `8Q` (`Ideal 8.1486`): **`7.7588` Prometheus** vs. `7.6245` SABRE · `7.6191` VF2 · `7.5308` IQM Qiskit
  - `9Q` (`Ideal 8.9464`): **`8.5349` Prometheus** vs. `8.4075` VF2 · `8.3462` IQM Qiskit · `8.3391` SABRE
  - `10Q` (`Ideal 10.2854`): **`9.6912` Prometheus** vs. `9.6750` SABRE · `9.6477` VF2 · `9.5959` IQM Qiskit
  - `11Q` (`Ideal 11.0095`): **`10.3113` Prometheus** vs. `10.2986` VF2 · `10.2456` SABRE · `10.0828` IQM Qiskit
- **Complete `42`-Cell Matrix, `84`-Job Sweep Ledger & `128`-Job `v4.2` Stage Reports:** See [`DETAILED_TECHNICAL_REPORT.md`](DETAILED_TECHNICAL_REPORT.md) and [`data/`](data/).

</details>
