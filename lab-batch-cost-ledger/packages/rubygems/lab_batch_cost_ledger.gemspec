Gem::Specification.new do |spec|
  spec.name          = "lab_batch_cost_ledger"
  spec.version       = "1.0.0"
  spec.authors       = ["Peptides Costa Rica"]
  spec.summary       = "Laboratory multi-vial batch procurement and tiered cost-per-mg calculator."
  spec.description   = "Calculates tiered laboratory vial procurement totals (1-4 standard, 5-9 -15%, 10+ -20%), savings, and cost per mg. For laboratory research use only. Not medical advice."
  spec.homepage      = "https://peptidescostarica.net/bulk-discounts/"
  spec.license       = "MIT"
  spec.required_ruby_version = ">= 3.0.0"
  spec.metadata["homepage_uri"] = spec.homepage
  spec.metadata["source_code_uri"] = "https://github.com/nbkdevs/lab-batch-cost-ledger"
  spec.files         = ["lib/lab_batch_cost_ledger.rb", "README.md", "LICENSE"]
  spec.require_paths = ["lib"]
end
