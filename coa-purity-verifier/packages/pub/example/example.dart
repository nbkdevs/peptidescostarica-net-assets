import 'package:coa_purity_verifier/coa_purity_verifier.dart';

void main() {
  final r = verifyCoa(
    lotId: 'CR-2026-01',
    hplcPurityPct: 99.4,
    theoreticalMwDa: 1419.53,
    observedMwDa: 1419.60,
    labeledMassMg: 10.0,
    measuredMassMg: 10.2,
  );
  print('${r.lotId}: ${r.verdict} (delta=${r.mwDeltaDa} Da, ppm=${r.mwErrorPpm})');
}
