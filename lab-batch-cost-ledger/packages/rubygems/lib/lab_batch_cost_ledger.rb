# frozen_string_literal: true

# Laboratory multi-vial batch procurement and tiered cost-per-mg calculator.
# For laboratory research use only. Not medical advice.
# Reference: https://peptidescostarica.net/bulk-discounts/
module LabBatchCostLedger
  VERSION = "1.0.0"

  def self.tier_discount_pct(vials)
    return 20.0 if vials >= 10
    return 15.0 if vials >= 5
    0.0
  end

  def self.calculate(vials:, unit_price:, vial_mass_mg: 10.0)
    raise ArgumentError, "vials, unit_price, and vial_mass_mg must be positive" unless vials > 0 && unit_price > 0 && vial_mass_mg > 0

    disc = tier_discount_pct(vials)
    list_total = vials * unit_price.to_f
    net_total = list_total * (1.0 - disc / 100.0)
    savings = list_total - net_total
    per_vial = net_total / vials
    per_mg = per_vial / vial_mass_mg.to_f
    {
      vials: vials,
      discount_pct: disc,
      list_total: list_total.round(2),
      net_total: net_total.round(2),
      savings: savings.round(2),
      per_vial: per_vial.round(2),
      per_mg: per_mg.round(4)
    }
  end
end
