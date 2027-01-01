//! Laboratory Certificate of Analysis (COA) purity, molecular-weight, and mass-fill QC verifier.
//!
//! For laboratory research use only. Not medical advice.
//!
//! Reference archive: [peptide COA lab results](https://peptidescostarica.net/lab-tests-coa-results/)

/// Input fields from a third-party laboratory Certificate of Analysis.
#[derive(Debug, Clone)]
pub struct CoaRecord {
    pub lot_id: String,
    pub hplc_purity_pct: f64,
    pub theoretical_mw_da: f64,
    pub observed_mw_da: f64,
    pub labeled_mass_mg: f64,
    pub measured_mass_mg: f64,
}

/// Structured QC audit output for a COA lot record.
#[derive(Debug, Clone, PartialEq)]
pub struct QcReport {
    pub lot_id: String,
    pub verdict: String,
    pub mw_delta_da: f64,
    pub mw_error_ppm: f64,
    pub mass_variance_pct: f64,
    pub purity_pass: bool,
    pub mw_pass: bool,
    pub mass_pass: bool,
}

fn r4(v: f64) -> f64 {
    (v * 10000.0).round() / 10000.0
}

/// Verifies a [`CoaRecord`] against acceptance tolerances.
pub fn verify_coa(
    rec: &CoaRecord,
    min_purity_pct: f64,
    max_mw_delta_da: f64,
    max_mass_var_pct: f64,
) -> QcReport {
    let mw_delta = (rec.observed_mw_da - rec.theoretical_mw_da).abs();
    let mw_ppm = if rec.theoretical_mw_da > 0.0 {
        (mw_delta / rec.theoretical_mw_da) * 1_000_000.0
    } else {
        0.0
    };
    let mass_var = if rec.labeled_mass_mg > 0.0 {
        ((rec.measured_mass_mg - rec.labeled_mass_mg) / rec.labeled_mass_mg) * 100.0
    } else {
        0.0
    };
    let purity_pass = rec.hplc_purity_pct >= min_purity_pct;
    let mw_pass = mw_delta <= max_mw_delta_da;
    let mass_pass = mass_var.abs() <= max_mass_var_pct;
    let verdict = if purity_pass && mw_pass && mass_pass {
        "PASS"
    } else if purity_pass && mw_pass {
        "REVIEW"
    } else {
        "FAIL"
    };
    QcReport {
        lot_id: rec.lot_id.clone(),
        verdict: verdict.to_string(),
        mw_delta_da: r4(mw_delta),
        mw_error_ppm: r4(mw_ppm),
        mass_variance_pct: r4(mass_var),
        purity_pass,
        mw_pass,
        mass_pass,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_pass_record() {
        let rec = CoaRecord {
            lot_id: "CR-2026-01".into(),
            hplc_purity_pct: 99.4,
            theoretical_mw_da: 1419.53,
            observed_mw_da: 1419.60,
            labeled_mass_mg: 10.0,
            measured_mass_mg: 10.3,
        };
        let rep = verify_coa(&rec, 98.0, 1.0, 10.0);
        assert_eq!(rep.verdict, "PASS");
        assert!(rep.purity_pass && rep.mw_pass && rep.mass_pass);
    }

    #[test]
    fn test_fail_low_purity() {
        let rec = CoaRecord {
            lot_id: "CR-2026-02".into(),
            hplc_purity_pct: 94.1,
            theoretical_mw_da: 1000.0,
            observed_mw_da: 1000.1,
            labeled_mass_mg: 5.0,
            measured_mass_mg: 5.0,
        };
        let rep = verify_coa(&rec, 98.0, 1.0, 10.0);
        assert_eq!(rep.verdict, "FAIL");
    }
}
