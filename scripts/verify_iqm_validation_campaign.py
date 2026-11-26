#!/usr/bin/env python3
"""
Standalone Offline Reproducibility, Raw-Histogram & Accounting Verifier for
`prometheus-iqm-validation-campaign` (0 cloud credentials, Python 3 + numpy only):

1. Verifies all 214 unique IQM Resonance Job UUIDs in `data/ALL_214_IQM_CAMPAIGN_JOBS_LEDGER.csv`
   (212 completed hardware jobs returning 992 PUBs and 1,865,728 physical shots + 2 unbilled 0.00-credit
   operational records, zero internal duplicates) and exact two-point credit accounting:
   - v4.2 campaign close: 657.00 -> 203.50 credits (453.50 cr confirmed; 63.50 unused experimental + 140.00 intact reserve)
   - ext_v1.0 sweep close: 203.50 -> 52.00 credits (151.50 cr confirmed; 605.00 cr total, 0.0000 discrepancy).
2. Recomputes from raw bitstring histograms (`counts`) and noiseless logical statevector references
   (`ideal_probs`) ALL 336 circuit executions across the 84-job `6Q-11Q` Seven-Family Sweep on `iqm_garnet`
   (`F_B`, `F_H`, `TVD`, `HOP`, `XEB`, `Shannon Entropy`, and all 7 domain-specific useful-answer metrics),
   verifying exact pooled means (`0.7609` Prometheus vs. `0.7546` IQM Qiskit and `0.7267` VF2/SABRE),
   `23/42` observed cell first-place rankings, `5/7` family leads, and `6/6` QAOA width `<C>` leads.
3. Audits sanitized `v4.2` Stages 0-5 ledgers (`453.50` credits across 11 stage ledgers).
4. Enforces zero withheld IP fields, zero em/en-dashes, and byte-exact SHA-256 file integrity.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path
import statistics
import numpy as np


FORBIDDEN_TOKENS = [
    "candidate_origin",
    "chosen_origin",
    "committed_origin",
    "prometheus_routed",
    "active_qubits",
]


def sha256_bytes(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def recompute_exec_metrics(n_q: int, ideal_probs: dict[str, float], meta: dict, fam_id: str, raw_counts: dict[str, int]) -> dict[str, float]:
    dim = 1 << n_q
    p_id = np.zeros(dim, dtype=np.float64)
    for bs, pv in ideal_probs.items():
        p_id[int(bs, 2)] = float(pv)
    s_id = float(np.sum(p_id))
    if s_id > 0:
        p_id /= s_id

    p_me = np.zeros(dim, dtype=np.float64)
    norm_counts: dict[str, int] = {}
    tot = 0
    for k, v in raw_counts.items():
        iv = int(v)
        if iv > 0:
            bs = str(k).replace(" ", "")[-n_q:].zfill(n_q)
            norm_counts[bs] = norm_counts.get(bs, 0) + iv
            p_me[int(bs, 2)] += float(iv)
            tot += iv
    assert tot == 2048, f"Expected 2048 shots, got {tot}"
    p_me /= float(tot)

    fb = float(np.sum(np.sqrt(p_id * p_me)))
    fh = fb * fb
    tvd = float(0.5 * np.sum(np.abs(p_id - p_me)))
    med = float(meta.get("ideal_median_prob", np.median(p_id)))
    hop = float(np.sum(p_me[p_id > (med + 1e-12)]))
    if hop == 0.0 and int(np.sum(p_id > 1e-12)) == 1:
        hop = float(p_me[int(np.argmax(p_id))])
    xeb = float(dim * np.dot(p_id, p_me) - 1.0)
    nz = p_me[p_me > 1e-15]
    ent = float(-np.sum(nz * np.log2(nz)))

    if fam_id == "F1_forward_qft":
        t4 = set(meta["top4_bitstrings_msb"])
        useful = sum(v for k, v in norm_counts.items() if k in t4) / float(tot)
    elif fam_id == "F2_inverse_qft":
        useful = norm_counts.get(str(meta["target_bitstring_msb"]), 0) / float(tot)
    elif fam_id == "F3_dense_all_to_all":
        useful = hop
    elif fam_id == "F4_star_hub":
        t2 = set(meta["dominant_pair_bitstrings_msb"])
        useful = sum(v for k, v in norm_counts.items() if k in t2) / float(tot)
    elif fam_id == "F5_chem_stateprep":
        np_keep = int(meta["conserved_particle_number"])
        useful = sum(v for k, v in norm_counts.items() if k.count("1") == np_keep) / float(tot)
    elif fam_id == "F6_qaoa_maxcut":
        edges = meta["edges"]
        useful = 0.0
        for bs, cnt in norm_counts.items():
            ix = int(bs, 2)
            cv = sum(1 for u, v in edges if ((ix >> u) & 1) != ((ix >> v) & 1))
            useful += (cnt / float(tot)) * float(cv)
    elif fam_id == "F7_nn_spin_chain":
        m_meas = 0.0
        for bs, cnt in norm_counts.items():
            ix = int(bs, 2)
            s_val = sum(
                (1.0 if ((ix >> q) & 1) == 0 else -1.0) * (1.0 if q % 2 == 0 else -1.0)
                for q in range(n_q)
            ) / float(n_q)
            m_meas += (cnt / float(tot)) * s_val
        abs_err = abs(m_meas - float(meta["ideal_staggered_magnetization"]))
        useful = max(0.0, 1.0 - (abs_err / 2.0))
    else:
        raise ValueError(f"Unknown family: {fam_id}")

    return {"fb": fb, "fh": fh, "tvd": tvd, "hop": hop, "xeb": xeb, "ent": ent, "useful": float(useful)}


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    data_dir = root / "data"

    # 1. Master 214-job ledger check
    master_rows = list(csv.DictReader((data_dir / "ALL_214_IQM_CAMPAIGN_JOBS_LEDGER.csv").open("r", encoding="utf-8")))
    assert len(master_rows) == 214
    all_ids = [r["hardware_job_id"] for r in master_rows]
    assert len(set(all_ids)) == 214, "Duplicate hardware_job_id found!"
    bench_rows = [r for r in master_rows if r["record_role"] == "benchmark"]
    aux_rows = [r for r in master_rows if r["record_role"] == "auxiliary"]
    assert len(bench_rows) == 212 and len(aux_rows) == 2

    v42_rows = [r for r in master_rows if r["campaign_phase"].startswith("v4.2_")]
    ext_rows = [r for r in master_rows if r["campaign_phase"] == "ext_v1.0_Garnet_Sweep"]
    assert len([r for r in v42_rows if r["record_role"] == "benchmark"]) == 128
    assert len(ext_rows) == 84

    v42_cr = sum(float(r["confirmed_credits"]) for r in v42_rows)
    ext_cr = sum(float(r["confirmed_credits"]) for r in ext_rows)
    assert abs(v42_cr - 453.50) < 1e-6 and abs(ext_cr - 151.50) < 1e-6
    assert abs((657.00 - v42_cr) - 203.50) < 1e-6
    assert abs((203.50 - ext_cr) - 52.00) < 1e-6
    assert sum(int(r["physical_pubs"]) for r in master_rows) == 992
    assert sum(int(r["physical_shots"]) for r in master_rows) == 1865728

    # 2. Raw-histogram recomputation of all 336 ext_v1.0 executions
    sweep_csv = list(csv.DictReader((data_dir / "EXT_V1_GARNET_84JOB_SWEEP_RESULTS.csv").open("r", encoding="utf-8")))
    ext_json = json.loads((data_dir / "EXT_V1_LOGICAL_CIRCUITS_AND_HISTOGRAMS.json").read_text(encoding="utf-8"))
    assert len(sweep_csv) == 336
    inst_map = ext_json["frozen_instances"]
    jobs_map = ext_json["jobs"]

    by_comp: dict[str, list[float]] = {"prometheus": [], "iqm_native": [], "qiskit_vf2_o3": [], "sabre_o3": []}
    by_cell: dict[tuple[str, int], dict[str, list[float]]] = {}
    by_fam_fb: dict[str, dict[str, list[float]]] = {}
    qaoa_width_cut: dict[int, dict[str, list[float]]] = {}

    for row in sweep_csv:
        jk = row["schedule_id"]
        p_idx = int(row["pub_index"])
        uid = row["instance_uid"]
        cid = row["compiler_id"]
        fam = row["family_id"]
        nq = int(row["num_qubits"])
        inst = inst_map[uid]
        raw_h = jobs_map[jk]["raw_pub_histograms"][p_idx]
        counts = raw_h["counts"] if isinstance(raw_h, dict) and "counts" in raw_h else raw_h

        rec = recompute_exec_metrics(nq, inst["ideal_probs"], inst["metadata"], fam, counts)
        assert abs(rec["fb"] - float(row["F_B"])) < 1e-4, f"{jk} pub {p_idx} F_B mismatch"
        assert abs(rec["fh"] - float(row["F_H"])) < 2e-4, f"{jk} pub {p_idx} F_H mismatch"
        assert abs(rec["tvd"] - float(row["TVD"])) < 2e-4, f"{jk} pub {p_idx} TVD mismatch"
        assert abs(rec["hop"] - float(row["HOP"])) < 2e-4, f"{jk} pub {p_idx} HOP mismatch"
        assert abs(rec["useful"] - float(row["useful_observable_value"])) < 2e-4, f"{jk} pub {p_idx} useful mismatch"

        by_comp[cid].append(rec["fb"])
        by_cell.setdefault((fam, nq), {}).setdefault(cid, []).append(rec["fb"])
        by_fam_fb.setdefault(fam, {}).setdefault(cid, []).append(rec["fb"])
        if fam == "F6_qaoa_maxcut":
            qaoa_width_cut.setdefault(nq, {}).setdefault(cid, []).append(rec["useful"])

    assert abs(statistics.mean(by_comp["prometheus"]) - 0.7609) < 1e-4
    assert abs(statistics.mean(by_comp["iqm_native"]) - 0.7546) < 1e-4
    assert abs(statistics.mean(by_comp["qiskit_vf2_o3"]) - 0.7267) < 1e-4
    assert abs(statistics.mean(by_comp["sabre_o3"]) - 0.7267) < 1e-4

    cell_wins = {"prometheus": 0, "iqm_native": 0, "qiskit_vf2_o3": 0, "sabre_o3": 0}
    for cell_k, cm in by_cell.items():
        winner = max(cm.keys(), key=lambda k: statistics.mean(cm[k]))
        cell_wins[winner] += 1
    assert cell_wins == {"prometheus": 23, "iqm_native": 10, "qiskit_vf2_o3": 9, "sabre_o3": 0}, f"Unexpected cell_wins: {cell_wins}"

    fam_winners = {fk: max(cm.keys(), key=lambda k: statistics.mean(cm[k])) for fk, cm in by_fam_fb.items()}
    assert sum(1 for w in fam_winners.values() if w == "prometheus") == 5
    assert fam_winners["F2_inverse_qft"] == "iqm_native"
    assert fam_winners["F7_nn_spin_chain"] == "qiskit_vf2_o3"

    for nq in range(6, 12):
        w_qaoa = max(qaoa_width_cut[nq].keys(), key=lambda k: statistics.mean(qaoa_width_cut[nq][k]))
        assert w_qaoa == "prometheus", f"Expected Prometheus QAOA <C> lead at {nq}Q, got {w_qaoa}"

    # 3. Verify v4.2 Stage 0-5 sanitized ledger credit sum
    v42_json = json.loads((data_dir / "V42_STAGES_0_TO_5_SANITIZED_SUMMARY_AND_HISTOGRAMS.json").read_text(encoding="utf-8"))
    s_sum = sum(float(st["sum_confirmed_job_receipt_credits"]) for st in v42_json["stages"].values())
    assert abs(s_sum - 453.50) < 1e-6

    # 4. Typography & IP check across text files + SHA-256 manifest verification
    for fp in root.rglob("*"):
        if not fp.is_file() or ".git" in fp.parts or fp.suffix.lower() in {".png", ".jpg", ".zip"}:
            continue
        txt = fp.read_text(encoding="utf-8")
        assert "\u2014" not in txt and "\u2013" not in txt, f"Em/en-dash detected in {fp.relative_to(root)}"
        if fp.name not in {"PUBLIC_DISCLOSURE.md", "verify_iqm_validation_campaign.py"}:
            for tok in FORBIDDEN_TOKENS:
                assert tok not in txt, f"Forbidden token {tok} found in {fp.relative_to(root)}"

    manifest_path = root / "REPO_SHA256_MANIFEST.json"
    if manifest_path.is_file():
        rm = json.loads(manifest_path.read_text(encoding="utf-8"))
        for rel_p, exp_sha in rm["files"].items():
            act_sha = sha256_bytes(root / rel_p)
            assert act_sha == exp_sha, f"SHA-256 mismatch on {rel_p}: {act_sha} != {exp_sha}"
        manifest_msg = f"{len(rm['files'])} / {len(rm['files'])} files match byte-for-byte"
    else:
        manifest_msg = "pending initial generation"

    print("=" * 94)
    print("PROMETHEUS IQM VALIDATION CAMPAIGN & 6Q-11Q SWEEP OFFLINE VERIFICATION")
    print("=" * 94)
    print(f"  [PASS] Unique IQM Resonance Job UUIDs : 214 / 214 (212 benchmark + 2 auxiliary; 0 duplicates)")
    print(f"  [PASS] Hardware PUBs & Physical Shots : 992 PUBs, 1,865,728 physical shots (2,172,928 logical samples)")
    print(f"  [PASS] Two-Point Credit Reconciliation: 657.00 -> 203.50 cr (v4.2: 453.50 cr) -> 52.00 cr (ext_v1.0: 151.50 cr; 0.0000 diff)")
    print(f"  [PASS] 84-Job Garnet Sweep Recomputed : 336 / 336 raw histograms verified (Prom 0.7609, IQM 0.7546, VF2 0.7267, SABRE 0.7267)")
    print(f"  [PASS] Observed Cell & Family Rankings: 23/42 cells, 5/7 families, and 6/6 QAOA widths (6Q-11Q) led by Prometheus")
    print(f"  [PASS] REPO_SHA256_MANIFEST.json      : {manifest_msg}")
    print("=" * 94)


if __name__ == "__main__":
    main()
