import 'package:coa_purity_verifier/coa_purity_verifier.dart';
import 'package:test/test.dart';

void main() {
  test('verifies passing COA lot', () {
    final r = verifyCoa(
      lotId: 'CR-2026-01',
      hplcPurityPct: 99.3,
      theoreticalMwDa: 1419.53,
      observedMwDa: 1419.61,
      labeledMassMg: 10.0,
      measuredMassMg: 10.2,
    );
    expect(r.verdict, 'PASS');
    expect(r.purityPass, isTrue);
  });

  test('flags failing purity', () {
    final r = verifyCoa(
      lotId: 'CR-2026-02',
      hplcPurityPct: 94.0,
      theoreticalMwDa: 1000.0,
      observedMwDa: 1000.1,
      labeledMassMg: 5.0,
      measuredMassMg: 5.0,
    );
    expect(r.verdict, 'FAIL');
  });
}
