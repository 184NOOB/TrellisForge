const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const python = process.env.FORGE_VALIDATION_PYTHON;
const payload = Buffer.from('中文\r\n\tbytes\n');
const output = execFileSync(python, ['-c', 'import sys; sys.stdout.buffer.write(sys.stdin.buffer.read()); sys.stderr.buffer.write(b"diagnostic")'], { input: payload, timeout: 5000 });
assert.deepEqual(output, payload);
try {
  execFileSync(python, ['-c', 'import sys; sys.stdout.buffer.write(b"partial"); sys.stderr.buffer.write(b"failure"); sys.exit(7)'], { timeout: 5000 });
  assert.fail('nonzero exit must throw');
} catch (error) {
  assert.equal(error.status, 7);
  assert.deepEqual(error.stdout, Buffer.from('partial'));
  assert.deepEqual(error.stderr, Buffer.from('failure'));
  assert.equal(error.signal, null);
}
try {
  execFileSync(python, ['-c', 'import time; time.sleep(10)'], { timeout: 100 });
  assert.fail('timeout must throw');
} catch (error) { assert.equal(error.code, 'ETIMEDOUT'); }
console.log('FD transport probe PASS: exact stdin/stdout bytes, stderr, nonzero exit and timeout');
