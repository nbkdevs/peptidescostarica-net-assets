/// Laboratory Certificate of Analysis (COA) purity and molecular-weight verifier.
/// For laboratory research use only. Not medical advice.
library coa_purity_verifier;

/// Structured QC verification result for a COA lot record.
class CoaQcReport {
  final String lotId;
  final String verdict;
  final double mwDeltaDa;
  final double mwErrorPpm;
  final double massVariancePct;
  final bool purityPass;
  final bool mwPass;
  final bool massPass;

  const CoaQcReport({
    required this.lotId,
    required this.verdict,
    required this.mwDeltaDa,
    required this.mwErrorPpm,
    required this.massVariancePct,
    required this.purityPass,
    required this.mwPass,
    required this.massPass,
  });
}

double _r4(double v) => (v * 10000).roundToDouble() / 10000;

/// Evaluates a COA record against configurable laboratory QC tolerances.
CoaQcReport verifyCoa({
  required String lotId,
  required double hplcPurityPct,
  required double theoreticalMwDa,
  required double observedMwDa,
  required double labeledMassMg,
  required double measuredMassMg,
  double minPurityPct = 98.0,
  double maxMwDeltaDa = 1.0,
  double maxMassVarPct = 10.0,
}) {
  final mwDelta = (observedMwDa - theoreticalMwDa).abs();
  final mwPpm = theoreticalMwDa > 0 ? (mwDelta / theoreticalMwDa) * 1000000.0 : 0.0;
  final massVar = labeledMassMg > 0 ? ((measuredMassMg - labeledMassMg) / labeledMassMg) * 100.0 : 0.0;
  final purityPass = hplcPurityPct >= minPurityPct;
  final mwPass = mwDelta <= maxMwDeltaDa;
  final massPass = massVar.abs() <= maxMassVarPct;
  final verdict = (purityPass && mwPass && massPass) ? 'PASS' : ((purityPass && mwPass) ? 'REVIEW' : 'FAIL');
  return CoaQcReport(
    lotId: lotId,
    verdict: verdict,
    mwDeltaDa: _r4(mwDelta),
    mwErrorPpm: _r4(mwPpm),
    massVariancePct: _r4(massVar),
    purityPass: purityPass,
    mwPass: mwPass,
    massPass: massPass,
  );
}
