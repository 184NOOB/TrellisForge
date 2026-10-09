
import { mkdtempSync, writeFileSync, readFileSync, mkdirSync, cpSync } from "fs"
import { join } from "path"
import { tmpdir } from "os"
import { pathToFileURL } from "url"
import process from "process"

delete process.env.TRELLIS_CONTEXT_ID
delete process.env.OPENCODE_SESSION_ID
delete process.env.OPENCODE_SESSIONID
delete process.env.OPENCODE_RUN_ID

const TPL = process.argv[2]
let failures = 0
function check(name, cond, extra = "") {
  if (!cond) { failures++; console.log(`FAIL ${name} :: ${String(extra).slice(0, 220)}`) }
}
function ok(name) { console.log(`OK ${name}`) }

const mod = await import(pathToFileURL(join(TPL, ".opencode/lib/trellis-context.js")).href)
const su = await import(pathToFileURL(join(TPL, ".opencode/lib/session-utils.js")).href)
const subagentPlugin = (await import(pathToFileURL(join(TPL, ".opencode/plugins/inject-subagent-context.js")).href)).default
const wfPlugin = (await import(pathToFileURL(join(TPL, ".opencode/plugins/inject-workflow-state.js")).href)).default
const ssPlugin = (await import(pathToFileURL(join(TPL, ".opencode/plugins/session-start.js")).href)).default

// ---- temp Trellis project ----
const repo = mkdtempSync(join(tmpdir(), "octpl-"))
mkdirSync(join(repo, ".trellis"), { recursive: true })
cpSync(join(TPL, ".trellis/scripts"), join(repo, ".trellis/scripts"), { recursive: true })
writeFileSync(join(repo, ".trellis/config.yaml"), "context_injection:\n  max_file_bytes: 32768\n  max_artifact_bytes: 65536\n  max_total_bytes: 131072\n\nprompt_injection:\n  skip_keyword: \"no-trellis\"\n")
writeFileSync(join(repo, ".trellis/workflow.md"), "## Phase Index\n[workflow-state:no_task]\nOPENCODE-FIXTURE-NOTASK-BODY\n[/workflow-state:no_task]\n[workflow-state:in_progress]\nOPENCODE-FIXTURE-INPROG-BODY\n[/workflow-state:in_progress]\n## Phase 1: Plan\n")
const task = join(repo, ".trellis/tasks/t1")
mkdirSync(join(task, "research"), { recursive: true })
writeFileSync(join(task, "task.json"), JSON.stringify({ id: "t1", status: "in_progress" }))
writeFileSync(join(task, "prd.md"), "# PRD marker body")
writeFileSync(join(task, "design.md"), "# Design marker body")
writeFileSync(join(task, "implement.md"), "# Plan marker body")
mkdirSync(join(repo, ".trellis/spec/main"), { recursive: true })
writeFileSync(join(repo, ".trellis/spec/main/index.md"), "# main spec index marker")
writeFileSync(join(task, "implement.jsonl"), JSON.stringify({ file: ".trellis/spec/main/index.md", reason: "spec" }) + "\n")
writeFileSync(join(task, "check.jsonl"), JSON.stringify({ file: ".trellis/spec/main/index.md", reason: "spec" }) + "\n")
mkdirSync(join(repo, ".trellis/.runtime/sessions"), { recursive: true })
writeFileSync(join(repo, ".trellis/.runtime/sessions/opencode_ses_main.json"), JSON.stringify({ current_task: ".trellis/tasks/t1" }))

const hooks = await subagentPlugin({ directory: repo, platform: "linux", env: {} })
const before = hooks["tool.execute.before"]

// context ordering: jsonl -> prd -> design -> implement -> plan protocol
const implArgs = { subagent_type: "trellis-implement", prompt: "Active task: .trellis/tasks/t1\n目标: 完成 X。\n执行策略: 每个符号逐个 grep。\n验收条件: python run_tests.py" }
await before({ tool: "task", sessionID: "ses_main" }, { args: implArgs })
const p = implArgs.prompt
const order = ["=== .trellis/spec/main/index.md ===", "=== .trellis/tasks/t1/prd.md (Requirements) ===", "=== .trellis/tasks/t1/design.md (Technical Design) ===", "=== .trellis/tasks/t1/implement.md (Execution Plan) ===", "## Trellis execution plan protocol"]
let pos = -1
for (const needle of order) {
  const idx = p.indexOf(needle)
  check("order-" + needle.slice(0, 20), idx > pos, `idx=${idx} pos=${pos}`)
  pos = idx
}
check("impl-normalized", p.includes("[Trellis dispatch policy normalized]") && !p.includes("逐个 grep"), p.slice(0, 120))
check("impl-acceptance-verbatim", p.includes("python run_tests.py"))
ok("implement-order-normalize")

// check context: jsonl + artifacts but NO plan protocol block (template parity)
const chkArgs = { subagent_type: "trellis-check", prompt: "Active task: .trellis/tasks/t1\nreview" }
await before({ tool: "task", sessionID: "ses_main" }, { args: chkArgs })
check("check-has-artifacts", chkArgs.prompt.includes("=== .trellis/tasks/t1/prd.md (Requirements) ==="))
check("check-no-planproto", !chkArgs.prompt.includes("## Trellis execution plan protocol"))
check("check-finding-handling", chkArgs.prompt.includes("## Finding handling") && chkArgs.prompt.includes("mechanical, small, and determinate"))
ok("check-shape")

// fail-closed: two parallel sessions, dispatch without session or hint
writeFileSync(join(repo, ".trellis/.runtime/sessions/opencode_ses_two.json"), JSON.stringify({ current_task: ".trellis/tasks/t1" }))
const blocked = { subagent_type: "trellis-implement", prompt: "work without binding" }
await before({ tool: "task" }, { args: blocked })
check("blocked-fail-closed", blocked.prompt.startsWith("<!-- trellis-hook-note: context injection blocked -->") && blocked.prompt.includes("work without binding"))
// hint rescues even with two sessions
const rescued = { subagent_type: "trellis-implement", prompt: "Active task: .trellis/tasks/t1\n继续" }
await before({ tool: "task" }, { args: rescued })
check("hint-rescues", rescued.prompt.includes("# Implement Agent Task"))
const outside = { subagent_type: "trellis-implement", prompt: "Active task: C:\\Windows\\not-a-task\n继续" }
await before({ tool: "task" }, { args: outside })
check("outside-workspace-blocked", outside.prompt.includes("context injection blocked"))
ok("fail-closed")
writeFileSync(join(repo, ".trellis/.runtime/sessions/opencode_ses_two.json"), "{}")

// shell bridge powershell + posix + no-double
const winOut = { args: { command: "python ./.trellis/scripts/task.py current" } }
su.injectTrellisContextIntoShell(new mod.TrellisContext(repo), { sessionID: "ses_main" }, winOut, "win32", {})
check("pwsh-prefix", winOut.args.command.startsWith("$env:TRELLIS_CONTEXT_ID = 'opencode_ses_main'; "), winOut.args.command)
const gbOut = { args: { cmd: "task.py current" } }
su.injectTrellisContextIntoShell(new mod.TrellisContext(repo), { sessionID: "ses_main" }, gbOut, "win32", { MSYSTEM: "MINGW64" })
check("gitbash-cmd-field", gbOut.args.cmd.startsWith("export TRELLIS_CONTEXT_ID='opencode_ses_main'; "), gbOut.args.cmd)
const dbl = { args: { command: "export TRELLIS_CONTEXT_ID='keep'; python x.py" } }
check("no-double-inject", su.injectTrellisContextIntoShell(new mod.TrellisContext(repo), { sessionID: "ses_main" }, dbl, "linux", {}) === false)
ok("shell-bridge")

// per-turn workflow-state must come from workflow.md tag blocks (unique fixture bodies)
const wfHooks = await wfPlugin({ directory: repo })
const wfOut = { parts: [{ type: "text", text: "user ask" }] }
await wfHooks["chat.message"]({ sessionID: "ses_main", agent: "build" }, wfOut)
check("wf-body-from-tags", wfOut.parts[0].text.includes("OPENCODE-FIXTURE-INPROG-BODY"))
const wfNoTask = { parts: [{ type: "text", text: "hello" }] }
const repoNoTask = mkdtempSync(join(tmpdir(), "ocnt-"))
mkdirSync(join(repoNoTask, ".trellis"), { recursive: true })
cpSync(join(repo, ".trellis/scripts"), join(repoNoTask, ".trellis/scripts"), { recursive: true })
cpSync(join(repo, ".trellis/workflow.md"), join(repoNoTask, ".trellis/workflow.md"))
const wfHooks2 = await wfPlugin({ directory: repoNoTask })
await wfHooks2["chat.message"]({ sessionID: "ses_x" }, wfNoTask)
check("wf-no-task-tag", wfNoTask.parts[0].text.includes("OPENCODE-FIXTURE-NOTASK-BODY"))
const wfMissing = { parts: [{ type: "text", text: "hi" }] }
const repoBroken = mkdtempSync(join(tmpdir(), "ocbr-"))
mkdirSync(join(repoBroken, ".trellis"), { recursive: true })
writeFileSync(join(repoBroken, ".trellis/workflow.md"), "no tags at all\n")
const wfHooks3 = await wfPlugin({ directory: repoBroken })
await wfHooks3["chat.message"]({ sessionID: "ses_y" }, wfMissing)
check("wf-missing-tag-degrades", wfMissing.parts[0].text.includes("Refer to workflow.md for current step."))
const wfSubTurn = { parts: [{ type: "text", text: "child turn" }] }
await wfHooks["chat.message"]({ sessionID: "ses_main", agent: "trellis-check" }, wfSubTurn)
check("wf-subagent-no-breadcrumb", wfSubTurn.parts[0].text === "child turn")
ok("workflow-state")

// session-start: persistent one-shot + compaction reset
const seen = []
const fakeClient = { session: { messages: async () => ({ data: seen }) } }
const ssHooks = await ssPlugin({ directory: repo, client: fakeClient })
const ssOut = { parts: [{ type: "text", text: "turn one" }] }
await ssHooks["chat.message"]({ sessionID: "ses_s1", agent: "build" }, ssOut)
check("ss-injects", ssOut.parts[0].text.includes("<session-context>") && ssOut.parts[0].metadata.trellis.sessionStart === true)
seen.push({ info: { role: "user" }, parts: [{ type: "text", text: "x", metadata: { trellis: { sessionStart: true } } }] })
ssHooks.event({ event: { type: "session.compacted", properties: { sessionID: "ses_s1" } } })
const ssOut2 = { parts: [{ type: "text", text: "after compact" }] }
await ssHooks["chat.message"]({ sessionID: "ses_s1", agent: "build" }, ssOut2)
check("ss-history-dedup", ssOut2.parts[0].text === "after compact")
ok("session-start")

// normalization parity: the JS plugin's Python bridge output must equal the
// expected values computed by the Python import API (passed in via argv[3]).
const expected = JSON.parse(readFileSync(process.argv[3], "utf-8"))
for (const [idx, sample] of expected.samples.entries()) {
  const jsBridge = su.normalizePromptViaPython(repo, sample, "ctx")
  check(`bridge-strings-${idx}`, typeof jsBridge.normalized_prompt === "string" && jsBridge.policy_marker.length > 0)
  check(`normalize-parity-${idx}`, jsBridge.normalized_prompt === expected.normalized[idx],
        "JS bridge differs from the Python normalize_implement_prompt output")
  check(`contract-parity-${idx}`, jsBridge.execution_contract === expected.contract)
}
check("static-contract-parity", su.STATIC_EXECUTION_CONTRACT === expected.contract && su.STATIC_POLICY_MARKER === expected.marker)
ok("normalization-parity")

// budget notices identical wording
const tiny = new mod.ContextBudget(500)
writeFileSync(join(repo, "bigfile.md"), "字".repeat(100))
const block = mod.materializeFile(repo, "bigfile.md", "why", { max_file_bytes: 10, max_artifact_bytes: 20, max_total_bytes: 40 }, new mod.ContextBudget(500))
check("utf8-truncate-notice", block.includes("[Trellis: truncated at 10 bytes — read bigfile.md for the full content]"), block.slice(-90))
const exhausted = mod.materializeFile(repo, "bigfile.md", "why", { max_file_bytes: 10, max_artifact_bytes: 20, max_total_bytes: 40 }, new mod.ContextBudget(10))
check("budget-index-notice", exhausted.startsWith("[Trellis: not inlined (total context limit reached) — bigfile.md"), exhausted.slice(0, 80))
ok("budget-notices")

console.log(failures === 0 ? "NODE-HARNESS-OK" : `NODE-FAILURES=${failures}`)
process.exit(failures === 0 ? 0 : 1)
