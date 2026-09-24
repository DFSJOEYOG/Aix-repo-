const assert = require('node:assert/strict');
const {parseCommand} = require('../studio/static/commands.js');
assert.deepEqual(parseCommand('enhance 4k'), {tool:'enhance',target:3840});
assert.deepEqual(parseCommand('crop square'), {tool:'crop',ratio:'1:1'});
assert.equal(parseCommand('make a unicorn'), null);
assert.equal(parseCommand('resize 9999'), null);
assert.equal(parseCommand('hair red').tool, 'color');
console.log('5 command-parser checks passed');
