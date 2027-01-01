<?php
declare(strict_types=1);

namespace PeptidesCostaRica\LabBatchCostLedger;

/**
 * Multi-vial laboratory batch cost and tier calculator.
 * For laboratory research use only. Not medical advice.
 */
final class BatchLedger
{
    public static function tierDiscountPct(int $vialCount): float
    {
        if ($vialCount >= 10) { return 20.0; }
        if ($vialCount >= 5) { return 15.0; }
        return 0.0;
    }

    public static function calculate(int $vialCount, float $unitPrice, float $vialMassMg = 10.0): array
    {
        if ($vialCount <= 0 || $unitPrice <= 0 || $vialMassMg <= 0) {
            throw new \InvalidArgumentException('vialCount, unitPrice, and vialMassMg must be positive');
        }
        $disc = self::tierDiscountPct($vialCount);
        $listTotal = $vialCount * $unitPrice;
        $netTotal = $listTotal * (1.0 - $disc / 100.0);
        $savings = $listTotal - $netTotal;
        $perVial = $netTotal / $vialCount;
        $perMg = $perVial / $vialMassMg;
        return [
            'vials' => $vialCount,
            'discount_pct' => $disc,
            'list_total' => round($listTotal, 2),
            'net_total' => round($netTotal, 2),
            'savings' => round($savings, 2),
            'per_vial' => round($perVial, 2),
            'per_mg' => round($perMg, 4),
        ];
    }
}
