const assert = require('assert');
const { evaluateColdChain } = require('./engine');
assert.strictEqual(evaluateColdChain('fridge', [3.5, 4.2, 5.1, 6.8], 2).status, 'IN_SPEC');
assert.strictEqual(evaluateColdChain('fridge', [4.0, 9.2, 5.0], 2).status, 'MINOR_EXCURSION');
assert.strictEqual(evaluateColdChain('fridge', [9.5, 10.1, 11.2, 9.8], 2).status, 'MAJOR_EXCURSION');
console.log('firefox engine tests passed');
