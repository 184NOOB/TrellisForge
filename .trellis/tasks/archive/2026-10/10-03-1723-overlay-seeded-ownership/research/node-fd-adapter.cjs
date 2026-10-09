// Verification-only transport adapter for restricted Windows synchronous pipes.
// No product code or harness assertions are replaced. Real Python executes with
// the original arguments, bytes, cwd, env, timeout and exit/signal behavior.
const cp = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const { syncBuiltinESMExports } = require('node:module');
const native = cp.execFileSync;
const root = path.resolve(__dirname, 'fd-transport');
fs.mkdirSync(root, { recursive: true });
const python = process.env.FORGE_VALIDATION_PYTHON;
if (!python || !fs.existsSync(python)) throw new Error('Known validation Python required');
function allowed(file, args) {
  if (file !== 'python' && path.resolve(file).toLowerCase() !== path.resolve(python).toLowerCase()) return false;
  if (path.basename(process.argv[1] || '') === 'node-fd-probe.cjs' && args[0] === '-c') return true;
  if (args[0] === '-W' && args[1] === 'ignore' && args[2] === '-c') return true;
  return /[\\/]\.trellis[\\/]scripts[\\/](common[\\/]subagent_prompt_policy\.py|get_context\.py)$/.test(args[0] || '');
}
cp.execFileSync = function(file, args = [], options = {}) {
  if (!allowed(file, args) || options.stdio === 'inherit') return native(file, args, options);
  const id = crypto.randomUUID();
  const input = path.join(root, id + '.in');
  const output = path.join(root, id + '.out');
  const errors = path.join(root, id + '.err');
  const payload = options.input === undefined ? Buffer.alloc(0) :
    Buffer.isBuffer(options.input) ? options.input : Buffer.from(options.input, options.encoding || 'utf8');
  fs.writeFileSync(input, payload);
  const fds = [fs.openSync(input, 'r'), fs.openSync(output, 'w'), fs.openSync(errors, 'w')];
  let failure;
  try {
    const changed = { ...options, stdio: fds };
    delete changed.input;
    try { native(file, args, changed); } catch (error) { failure = error; }
    const stdoutBytes = fs.readFileSync(output);
    const stderrBytes = fs.readFileSync(errors);
    const stdout = options.encoding && options.encoding !== 'buffer' ? stdoutBytes.toString(options.encoding) : stdoutBytes;
    const stderr = options.encoding && options.encoding !== 'buffer' ? stderrBytes.toString(options.encoding) : stderrBytes;
    if (stdoutBytes.length > (options.maxBuffer || 1024 * 1024) || stderrBytes.length > (options.maxBuffer || 1024 * 1024)) {
      failure = failure || Object.assign(new Error('spawnSync maxBuffer exceeded'), { code: 'ENOBUFS', status: null, signal: null });
    }
    fs.appendFileSync(path.join(root, 'calls.jsonl'), JSON.stringify({ file, args, input_sha256: crypto.createHash('sha256').update(payload).digest('hex'), status: failure ? failure.status : 0, signal: failure?.signal || null, stdout_bytes: stdoutBytes.length, stderr_bytes: stderrBytes.length }) + '\n');
    if (failure) {
      failure.stdout = stdout;
      failure.stderr = stderr;
      failure.output = [null, stdout, stderr];
      if (stderrBytes.length) failure.message += '\n' + stderrBytes.toString('utf8');
      throw failure;
    }
    return stdout;
  } finally {
    for (const fd of fds) fs.closeSync(fd);
    for (const filePath of [input, output, errors]) fs.unlinkSync(filePath);
  }
};
syncBuiltinESMExports();
