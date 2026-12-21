---
name: agy-agents
description: Delegate work to Google Antigravity agents by running the `agy` CLI from the terminal, and create or copy agents and skills into Antigravity. Use this skill whenever the user mentions agy, Antigravity, "agy worker", "agy agents", Antigravity subagents, Gemini/Antigravity workers, wants to hand a task to agy, run several agy tasks in parallel, get a second opinion from another model through agy, create a custom Antigravity agent, or copy/sync/replicate a Claude skill into Antigravity. Also use it when a coding, test, documentation or bulk file reading job is large enough to be worth delegating, even if agy is not mentioned. Trigger even if the user only says "manda pro agy", "usa o antigravity" or "cria um agente no agy".
---

# agy-agents

`agy` is the Antigravity CLI (Google). Besides Gemini (`helium`, and Gemini 4 `hydrogen`, `neon`, `carbon`) it can run Claude models (`sonnet-5-5`, `opus-5-5`), has its own subagents/swarm, and reads skills in the same `SKILL.md` format Claude uses. This skill makes agy a pool of workers you can drive from the terminal, and lets you create agents and install skills inside it.

## When delegating to agy pays off

Claude plans, decides and reviews; agy does the heavy lifting. Good candidates:

- **Large-context reads**: scanning a big repo or many files and returning a short summary, so those tokens never enter this conversation. Ask for a compact report (file:line, bullets), not a dump.
- **Bulk mechanical work**: renames, boilerplate, migrations, test scaffolding across many files, once you have decided the approach.
- **Second opinion / cross-model review**: run a reviewer on another model (`--model`) and compare with your own view.
- **Parallel investigations** that do not depend on each other.

Keep for yourself: the design decisions, anything ambiguous, and the final verification of what agy produced. A good loop is: you write the plan and the brief, agy executes, you check the diff and tests, then send a follow-up with `--conversation` if something is off.

## Which model and which effort

Checked in Dec 2026 against agy 1.6.1. Model ids change often: confirm with `agy models`.

| Model (`--model` prefix) | Use it for | Effort levels | Plan |
|---|---|---|---|
| Gemini Helium (`gemini-helium-*`, newest, 2026-12-18) | **Default for delegated work**: focused execution, frequent coding loops, parallel workers | low, medium, high (default), xhigh | all, including free |
| Gemini 4 Hydrogen (`gemini-4-hydrogen-*`) | Fast everyday tasks. Google says Helium at high matches its best score with 40% fewer output tokens | low, medium, high, xhigh | all |
| Gemini 4 Neon (`gemini-4-neon-*`) | Depth on every step: cross-file work, hard debugging, planning. Up to 512K context in Antigravity | low, medium (default), high, xhigh | paid (AI Pro, Ultra, Enterprise) |
| Gemini 4 Carbon (`gemini-4-carbon-*`) | The hardest, long-horizon problems | low, medium, high | paid |
| Claude Sonnet / Opus 5.5 (`claude-*-5-5-*`) | Second opinion from another model family | low, medium, high | paid, not on trial |

Effort (`--effort` or the id suffix) is how hard the model thinks, not how capable it is:

- `low`: lookups, syntax checks, classification, straightforward edits.
- `medium`: everyday engineering.
- `high`: architecture, subtle bugs, multi-file refactors.
- `xhigh`: only after `high` failed a real check; slower, costs more, can overthink simple prompts.
- `max`: only on models that publish it; none of the `agy models` ids above do.

Keep the lowest level that passes your verification. If it fails for skipping work, raise the effort; if it is confidently wrong twice with full context, raise the model.

### Orchestrator (a model choice inside agy)

`Orchestrator` is one entry in `/model` that pairs two models in one conversation: a **planner** (Neon by default; also Carbon or Claude Opus) plans read-only and reviews, and an **executor** (Hydrogen by default; also Helium, Neon or Claude Sonnet) edits and runs tests. It is not a router, not a swarm, not a custom agent, and not the `/orquestrador` Claude skill of this kit.

- Headless ids: `gemini-pro-orchestrator` (Carbon planner), `gemini-pro-orchestrator-neon`.
- `--effort` does not apply to it; set planner and executor effort in `/model` (Tab switches field).
- Paid plans only. Good for day-to-day features, fixes and refactors.

## Tooling

All helpers live in one script. Run it with `python` (`python3` on Linux):

```
python ~/.claude/skills/agy-agents/scripts/agy_tool.py <run|parallel|new-agent|sync-skill|list> ...
```

Use `python .../agy_tool.py <cmd> --help` for the full flags. First time on a machine, run `list` to see which agents, skills and model ids exist.

## 1. Delegate one task: `run`

```
python agy_tool.py run "<brief>" --cwd <project dir> [--agent NAME] [--model ID] [--effort low|medium|high|xhigh|max] [--mode plan|accept-edits|auto] [--timeout 600]
```

- It wraps `agy -p` (headless: one prompt in, answer on stdout, process exits). Never launch bare `agy` or `agy -i`: that opens a TUI and hangs the terminal.
- **Write the brief like you are briefing a stranger.** The agy agent starts with zero context: it has not seen this conversation. State the goal, the files/dirs it owns, what it must not touch, constraints, and what "done" looks like (e.g. "reply with a bullet list of findings, file:line each"). For long or multi-line briefs, write them to a file and pass `--prompt-file`.
- `--mode plan` makes a read-only analysis; use it for reviews and research. Use `--mode accept-edits` when the agent must edit files. Headless runs cannot answer permission prompts, so a task that needs an approval it does not have will stall or fail: pick the mode up front.
- `--format json` returns `{"conversation_id", "status", "response", "usage"...}`. Keep the `conversation_id` and pass `--conversation <id>` later for a follow-up that remembers the earlier work (or `--continue` for the most recent one), instead of re-briefing.
- Model ids come from `agy models` (shown by `list`), e.g. `gemini-helium-high`, `gemini-4-neon-high`, `claude-sonnet-5-5-medium`. See "Which model and which effort" above; omit `--model` to use the user's configured default.
- Run long tasks in the background (Bash `run_in_background`) and redirect with `--out file.md` so the result survives; you are notified when it exits.

**Name the agy skill you want used** in the brief (for example "Use a skill frontend-design"):

| Task | Skill to name in the prompt |
|---|---|
| UI / pages / components | `frontend-design`, `tailwind-patterns` |
| Browser E2E, screenshots, UI checks | `playwright-skill`, `webapp-testing`, `browser-testing-with-devtools` |
| Bugs, failing tests | `systematic-debugging`, `debugging-and-error-recovery` |
| New features / tests | `test-driven-development` |
| Before declaring done | `verification-before-completion` |
| Review, security, perf | `code-review-and-quality`, `security-and-hardening`, `api-security-best-practices`, `web-performance-optimization` |
| Data / infra | `database-design`, `docker-expert` |
| Planning | `brainstorming`, `writing-plans` |

## 2. Fan out: `parallel`

For independent pieces (review 5 modules, research 4 questions), write a JSON file and run them at once:

```json
[{"name": "auth-review",  "prompt": "Review src/auth for ...", "mode": "plan"},
 {"name": "api-review",   "prompt": "Review src/api for ...",  "agent": "code-reviewer"}]
```
```
python agy_tool.py parallel tasks.json --out-dir ./agy-out --jobs 4
```

It writes one `<name>.md` per task and prints a one-line status per task. Read the files you need rather than dumping everything into context. Give every task its own files: two workers editing the same file is how fan-outs corrupt work. Cost scales with the number of workers, so split only along real seams.

agy also has its own orchestration: a swarm of agents on a shared board, and a `run_workflow` tool that fans out subagents from a Python script. A swarm no longer starts on its own or from a phrase like "use a swarm": the prompt has to be `/swarm <task>` (not tested headless here). For `run_workflow`, ask for it in the brief. Both are quota-heavy, so prefer `parallel` unless the work truly needs workers talking to each other.

## 3. Create an agent: `new-agent`

```
python agy_tool.py new-agent security-reviewer \
  --description "Security audits: injection, authz gaps, secrets. Use for review of auth or input handling." \
  --tools research --model pro --scope global \
  "You are a security reviewer. Read code, never modify it. Report findings as file:line, severity, fix."
```

- Files go to `~/.gemini/config/agents/<name>.md` (`--scope global`, every project) or `<project>/.agents/agents/` (`--scope workspace`, commit it with the repo).
- The body after the frontmatter is the agent's system prompt; the `description` is what agy's planner reads to decide when to delegate, so say *when* to use it.
- `--tools` takes a preset (`readonly`, `research`, `dev`) or a comma list of agy tool names. Native names are `read_file` (read, list, search files), `write_file`, `edit_file`, `run_command`, `search_web`, `invoke_subagent`; the old `view_file` / `write_to_file` / `replace_file_content` still work as aliases. The script rejects unknown names, because a misspelled tool name can hang the agent. Give the least tools that do the job: `readonly` for reviewers, `dev` only if it must edit and run commands.
- Agents are created with `mainAgent: true`, which is required for `run --agent NAME` (that flag selects a *primary* agent). `--sub-only` makes a pure subagent that only other agy agents can delegate to.
- Workspace agents are only found when the project is a git repo root (or inside one); the script's `list --workspace .` shows what agy will see.

## 4. Put skills in agy: `sync-skill`

Claude skills and agy skills share the format (folder with `SKILL.md`, `name` + `description` frontmatter), so replicating is a copy:

```
python agy_tool.py sync-skill <skill-name-or-folder> [--scope global|workspace] [--rename new-name] [--force]
```

- Global target: `~/.gemini/config/skills/<name>/` (all projects). Workspace target: `<project>/.agents/skills/<name>/`.
- It refuses to overwrite without `--force`, and warns when the skill text mentions Claude-only tooling (Read/Edit/Bash tools, `Agent`, `TodoWrite`, `mcp__...`). agy's equivalents are `read_file` (also covers Glob/Grep), `write_file`, `edit_file`, `run_command`, `search_web`, `invoke_subagent`; reword those spots by hand, otherwise the agy agent will try to call tools it does not have.
- To write a brand-new skill for agy, create `<skills dir>/<name>/SKILL.md` directly (optional `scripts/`, `references/`). Descriptions are what agy's model reads to decide to load it, so make them say what the skill does and when to use it.
- Whole plugins can also be pulled over with `agy plugin import claude` (see `agy plugin --help`).

## Other ways into agy (for the user, not for headless delegation)

- `agy agentview`: full-screen list of every conversation and what is waiting on you.
- `agy --hub`: web UI on a local port (4400).
- `agy server`: shared local server, so sessions keep running after you detach.
- `agy agents`: just lists the available agents.

## Docs and built-in skills

Official docs:
- Models and Orchestrator: https://antigravity.google/docs/models/
- Effort: https://antigravity.google/docs/cli/commands/effort
- Skills: https://antigravity.google/docs/skills
- Custom agents and subagents: https://antigravity.google/docs/subagents
- CLI reference: https://antigravity.google/docs/cli/reference/
- Plugins: https://antigravity.google/docs/plugins/ | MCP: https://antigravity.google/docs/mcp/ | Hooks: https://antigravity.google/docs/hooks/ | Rules: https://antigravity.google/docs/rules/
- Open skill format: https://agentskills.io/home

Main skills that ship with agy, in `~/.gemini/antigravity-cli/builtin/skills/<name>/SKILL.md`:

| Skill | What it covers |
|---|---|
| `antigravity_guide` | how Antigravity works (CLI, app, SDK), with live docs |
| `agy-customizations` | skills, agents, rules, hooks: locations and load priority |
| `plugin` | creating and managing plugins |
| `migrate-agent-settings` | bringing Claude Code / Codex / Cursor setups into agy |
| `run-workflow` | Python scripts that orchestrate many agents |
| `native_swarm` | `/swarm` (preview, quota heavy) |
| `automation` | scheduled background tasks |
| `document_deliverables` | xlsx, docx, pptx, pdf |

## Rules of engagement

- **Permissions.** Do not add `--dangerously-skip-permissions` (or other approve-everything flags) on your own judgment: it lets the agy agent run anything unprompted. Only forward it if the user explicitly asked for it for this task; unknown flags given to `agy_tool.py` are passed straight to agy.
- **Treat the result as a report, not proof.** Whatever agy says it did, check: read the diff (`git diff`), run the tests, open the files. Tell the user plainly what was verified and what was not.
- **Scope the damage.** Point `--cwd` at the narrowest directory that works; use `--mode plan` when no edits are needed; for risky edits, make sure the work is in git first so it can be reverted.
- **Don't leak.** The brief goes to Google's models. Leave secrets, tokens and private personal data out of it.
- **Failures.** A non-zero exit prints agy's stderr. `unknown agent` means the agent is not `mainAgent: true`, is in a workspace that is not a git repo, or the name is wrong (`list` shows what exists). Timeouts exit 124: raise `--timeout` or split the task.
