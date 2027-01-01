---
name: amino-buffer-prep-skill
description: Laboratory workflow checklist for lyophilized research sample handling, neutral buffer selection, gravimetric stock verification, and 2–8 °C cold-chain documentation.
homepage: https://peptidescostarica.net/
license: MIT
---

# Amino & Buffer Lab Prep Skill

> **For laboratory research use only. Not medical advice.**

## Purpose
Provide AI assistants with a structured, lab-neutral standard operating checklist for preparing and documenting lyophilized amino-acid and short-chain research compounds in an analytical laboratory.

## When to use
- Planning solvent/buffer volume for a target analytical stock concentration (mg/mL or mM)
- Verifying COA fields (HPLC purity %, MS molecular weight in Da, lot number, storage band) before starting an assay
- Recording 2–8 °C refrigerator or −20 °C freezer storage logs and thermal excursion notes

## Inputs
1. Compound lot ID and COA summary (HPLC purity %, theoretical vs observed MW in Da)
2. Labeled net mass per vial (mg) and target stock concentration (mg/mL or mM)
3. Selected analytical solvent or neutral buffer and storage temperature band (2–8 °C or −20 °C)

## Procedure
1. **Verify COA documentation**: Confirm lot ID matches the vial label, HPLC purity meets lab threshold (≥98.0%), and observed MS molecular weight is within ±1.0 Da of theoretical MW.
2. **Equilibrate before opening**: Allow sealed lyophilized vials removed from −20 °C storage to equilibrate to room temperature in a desiccator before opening to prevent moisture condensation.
3. **Compute stock concentration**: Calculate `mg/mL = vial_mass_mg / solvent_volume_ml` and `mM = (mg/mL / MW_Da) * 1000`. Cross-check with `vial-dilution-bench`.
4. **Gentle dissolution**: Add solvent slowly down the inner glass wall; swirl gently rather than vortexing aggressively to minimize foaming or shear stress.
5. **Aliquot & label**: Split into single-assay microtubes to avoid repeated freeze-thaw cycles. Label each tube with lot ID, concentration, solvent, and date.
6. **Cold-chain log**: Record initial storage band (2–8 °C for short-term solution, −20 °C for long-term aliquots) and log any temperature excursions.

## Outputs
- Verified COA checklist (PASS / REVIEW / FAIL)
- Reconstitution & aliquot worksheet (mg/mL, µg/mL, mM, tube count)
- Cold-chain storage label block

## Reference
- Research catalog for [peptides in Costa Rica](https://peptidescostarica.net/)
- Source repository: [github.com/nbkdevs/amino-buffer-prep-skill](https://github.com/nbkdevs/amino-buffer-prep-skill)
