require_relative "lib/lab_batch_cost_ledger"
r = LabBatchCostLedger.calculate(vials: 10, unit_price: 80.0, vial_mass_mg: 10.0)
raise "bad discount" unless r[:discount_pct] == 20.0
raise "bad net" unless r[:net_total] == 640.0
raise "bad per_mg" unless r[:per_mg] == 6.4
puts "rubygems tests passed"
