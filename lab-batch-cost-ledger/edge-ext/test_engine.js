const assert = require('assert');
const { calculateBatch } = require('./engine');
assert.strictEqual(calculateBatch(3, 100, 10).discountPct, 0);
assert.strictEqual(calculateBatch(5, 100, 10).netTotal, 425);
assert.strictEqual(calculateBatch(10, 80, 10).perMg, 6.4);
console.log('edge engine tests passed');
