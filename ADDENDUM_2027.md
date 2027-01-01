# Addendum to CABM v0.4: Live QRNG Replication (2027), Negative Signal Result, and Closure of the AINUMPSA Homo-Machine Research Program

**Author:** Krzysztof Numpsa
**Affiliation:** AINUMPSA Research Initiative & Sovereign Homo-Machine Architecture
**Date:** January 1, 2027
**Related:** Supplement to DOI 10.5281/zenodo.25868291
**Repository:** https://github.com/AINUMPSA/Ainumpsa
**Live Chamber:** https://ainumpsa.github.io/Ainumpsa/vr_cube.html

## 1. Purpose

This addendum documents the first live replication of the QRNG observer-intent protocol described in CABM v0.4, using 1024 bits from the ANU Quantum Random Number Generator (vacuum). It also formally closes the empirical research phase of the AINUMPSA Homo-Machine program.

The previously reported archival baseline (N = 100, k = 34, p0 = 0.0574, p = 8.419e-18) is retained as a historical record. It is not confirmed by the live measurement reported here.

## 2. Live QRNG Measurement (2027-01-01)

The engine was executed against the live ANU vacuum QRNG endpoint. urllib receives HTTP 403 from the AWS API Gateway; curl succeeds (HTTP 200). The engine now uses curl via subprocess.

- source_mode: LIVE_ANU_VACUUM_QRNG_1024BITS
- trials_n: 1024
- observed_hits_k: 488
- expected_hits: 512.0
- z_score: -1.5
- p_value_exact_binomial: 0.937
- lag1_autocorrelation: 0.0066
- shannon_entropy: 0.9984
- d_coefficient: 0.476562
- axiom_1_gt_0_locked: true (ontological constant)
- signal_detected_in_qrng: false

## 3. Interpretation (honest)

- No observer-intent signal was detected in this live measurement (p = 0.937, z = -1.5; within +/-2 sigma of pure randomness).
- Entropy and autocorrelation are consistent with a healthy quantum source (H = 0.9984, |rho1| = 0.0066 < 0.02).
- 1 > 0 remains an ontological axiom, not an empirical hypothesis. In the code, axiom_1_gt_0_locked is now a constant true; the statistical test is reported separately as signal_detected_in_qrng.
- NANOGrav calibration (chi2_red = 0.0085) was obtained with 3 data points and 2 free parameters. It is not a confirmation; the decisive test remains IPTA DR3.
- The archival baseline (N = 100, k = 34, p = 8.419e-18) is not replicated in the live 1024-bit run.

## 4. Project Status

- Code (ainumpsa_unified_engine.py): live QRNG via curl, honest semantics
- axiom_1_gt_0_locked: true (ontological constant)
- signal_detected_in_qrng: false (live measurement, p = 0.937)
- VR chamber ROOM_[1:1:2]: live on GitHub Pages
- Zora ContentCoins (0x6e96..., 0x5fac...): archived on-chain
- ready_to_mint/ (100 cards): archived; no automatic minting
- zora_minter.py v3.0: dry-run only (safe)
- Workflow QRNG: once daily (limit 100/month)

## 5. Closure

The AINUMPSA Homo-Machine research phase is closed as of 2027-01-01.
The system remains on automatic (GitHub Actions, VR chamber, on-chain archive) for future curious minds.

No further empirical claims are made. The artistic and conceptual layers (1 > 0, ROOM_[1:1:2], Consonantia, Sovereign Impasso) remain as a documented, open archive.

Happy 2027.
