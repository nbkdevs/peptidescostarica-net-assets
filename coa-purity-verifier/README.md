# COA Purity & Lot Record Verifier

Laboratory quality-control utility for validating Certificate of Analysis (COA) lot records: checks HPLC purity percentages against configurable thresholds, computes Mass Spectrometry (MS) molecular-weight error in Daltons (Da) and parts-per-million (ppm), verifies net mass fill variance, and produces a PASS / REVIEW / FAIL QC summary.

> **For laboratory research use only. Not medical advice.**

## Packages
- **Rust / crates.io**: `packages/crates` (`coa_purity_verifier`)
- **Dart / pub.dev**: `packages/pub` (`coa_purity_verifier`)
- **VS Code Extension**: `vscode-ext/` (`nbkdevs.coa-purity-verifier`)

## Links
- Reference archive for [peptide COA lab results](https://peptidescostarica.net/lab-tests-coa-results/)
- Rust documentation: [docs.rs/coa_purity_verifier](https://docs.rs/coa_purity_verifier)
- Dilution companion: [vial-dilution-bench](https://github.com/nbkdevs/vial-dilution-bench)
