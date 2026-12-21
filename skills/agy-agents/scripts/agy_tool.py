#!/usr/bin/env python3
"""agy_tool.py - helper for driving the Antigravity CLI (`agy`) from Claude Code.

Subcommands
  run         one headless task (agy -p), optionally with a custom agent
  parallel    several headless tasks at once, one output file each
  new-agent   create a custom Antigravity agent (global or per-workspace)
  sync-skill  copy a Claude skill into Antigravity (global or per-workspace)
  list        show the agents and skills Antigravity can see

Nothing here passes --dangerously-skip-permissions on its own. If the user has
explicitly approved it, append it after the subcommand args and it is forwarded
to agy untouched (unknown flags are passed through).
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HOME = Path.home()
AGY_CONFIG = HOME / ".gemini" / "config"            # global Antigravity customizations
AGY_GLOBAL_AGENTS = AGY_CONFIG / "agents"
AGY_GLOBAL_SKILLS = AGY_CONFIG / "skills"
CLAUDE_SKILLS = HOME / ".claude" / "skills"

# Tool names agy documents. A misspelled name in an agent's `tools:` can hang the
# subagent, so new-agent rejects anything outside this list.
KNOWN_TOOLS = {
    # native names (checked on agy 1.6.1)
    "read_file", "write_file", "edit_file",
    # older names, still accepted by agy
    "view_file", "write_to_file", "replace_file_content", "multi_replace_file_content",
    "list_dir", "find_by_name", "grep_search", "search_web", "read_url_content",
    "run_command", "manage_task", "schedule", "invoke_subagent", "define_subagent",
    "send_message", "manage_subagents", "ask_question", "generate_image",
}
READONLY = ["read_file"]
TOOL_PRESETS = {
    "readonly": READONLY,
    "research": READONLY + ["search_web"],
    "dev": READONLY + ["write_file", "edit_file", "run_command"],
}

# Words in a Claude skill body that point at Claude-only tooling. agy has different
# tool names, so these lines need a human look after syncing.
CLAUDE_ONLY_HINTS = [
    r"\bTodoWrite\b", r"\bSkill tool\b", r"\bAgent tool\b", r"\bAskUserQuestion\b",
    r"\bBash\(", r"\bmcp__[\w-]+", r"\bsubagent_type\b", r"\bClaude Code\b",
    r"\bRead tool\b", r"\bEdit tool\b", r"\bWrite tool\b", r"\bGrep tool\b", r"\bGlob tool\b",
]


def die(msg: str, code: int = 2) -> None:
    print(f"agy_tool: {msg}", file=sys.stderr)
    sys.exit(code)


def find_agy() -> str:
    exe = shutil.which("agy")
    if not exe:
        die("`agy` not found on PATH. Install it (winget install Google.AntigravityCLI) "
            "and open a new terminal.")
    # um atalho .cmd/.bat passa pelo cmd.exe, que interpreta & | > no texto da tarefa
    if exe.lower().endswith((".cmd", ".bat")):
        die(f"`agy` resolves to a batch shim ({exe}); put the real agy executable first on PATH")
    return exe


def read_prompt(args) -> str:
    if getattr(args, "prompt_file", None):
        return Path(args.prompt_file).read_text(encoding="utf-8")
    if getattr(args, "prompt", None):
        return args.prompt
    die("give a prompt (positional) or --prompt-file")


# --------------------------------------------------------------------------- run

def build_agy_cmd(agy: str, prompt: str, o: dict, passthrough: list[str]) -> list[str]:
    cmd = [agy, "-p", prompt]
    if o.get("agent"):
        cmd += ["--agent", o["agent"]]
    if o.get("model"):
        cmd += ["--model", o["model"]]
    if o.get("effort"):
        cmd += ["--effort", o["effort"]]
    if o.get("mode"):
        cmd += ["--mode", o["mode"]]
    for d in o.get("add_dir") or []:
        cmd += ["--add-dir", d]
    if o.get("conversation"):
        cmd += ["--conversation", o["conversation"]]
    elif o.get("cont"):
        cmd += ["--continue"]
    cmd += ["--output-format", o.get("format") or "text"]
    return cmd + passthrough


def run_one(agy: str, prompt: str, o: dict, passthrough: list[str]) -> dict:
    cmd = build_agy_cmd(agy, prompt, o, passthrough)
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=o.get("cwd") or None, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=o.get("timeout") or None)
        out, err, code = p.stdout, p.stderr, p.returncode
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b"").decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        err, code = f"timed out after {o.get('timeout')}s", 124
    if o.get("out"):
        path = Path(o["out"])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(out, encoding="utf-8")
    return {"code": code, "stdout": out, "stderr": err, "seconds": round(time.time() - t0, 1)}


def cmd_run(args, passthrough):
    agy = find_agy()
    o = vars(args)
    res = run_one(agy, read_prompt(args), o, passthrough)
    sys.stdout.write(res["stdout"])
    if res["code"] != 0:
        sys.stderr.write(res["stderr"])
        print(f"\n[agy exited with code {res['code']} after {res['seconds']}s]", file=sys.stderr)
    elif args.verbose and res["stderr"].strip():
        sys.stderr.write(res["stderr"])
    sys.exit(res["code"])


def cmd_parallel(args, passthrough):
    """tasks file: JSON list of {name, prompt, agent?, model?, effort?, mode?, cwd?, timeout?}"""
    agy = find_agy()
    tasks = json.loads(Path(args.tasks).read_text(encoding="utf-8"))
    if not isinstance(tasks, list) or not tasks:
        die("tasks file must be a non-empty JSON list")
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    names = [t.get("name") for t in tasks]
    if any(not n for n in names) or len(set(names)) != len(names):
        die("every task needs a unique 'name' (it becomes the output file name)")

    def work(t):
        o = {"agent": t.get("agent"), "model": t.get("model") or args.model,
             "effort": t.get("effort") or args.effort, "mode": t.get("mode") or args.mode,
             "cwd": t.get("cwd") or args.cwd, "timeout": t.get("timeout") or args.timeout,
             "format": "text", "out": str(out_dir / f"{t['name']}.md")}
        return t["name"], run_one(agy, t["prompt"], o, passthrough)

    with ThreadPoolExecutor(max_workers=min(args.jobs, len(tasks))) as pool:
        results = list(pool.map(work, tasks))

    failed = 0
    for name, r in results:
        status = "ok" if r["code"] == 0 else f"FAILED({r['code']})"
        failed += r["code"] != 0
        print(f"[{status}] {name}  {r['seconds']}s  -> {out_dir / (name + '.md')}")
        if r["code"] != 0:
            print("   stderr:", r["stderr"].strip()[:300])
        elif args.show:
            print(r["stdout"].rstrip(), "\n")
    sys.exit(1 if failed else 0)


# --------------------------------------------------------------------- new-agent

def resolve_tools(spec: str) -> list[str]:
    if spec in TOOL_PRESETS:
        return TOOL_PRESETS[spec]
    tools = [t.strip() for t in spec.split(",") if t.strip()]
    bad = [t for t in tools if t not in KNOWN_TOOLS]
    if bad:
        die(f"unknown agy tool(s): {', '.join(bad)}. A wrong name can hang the subagent. "
            f"Known: {', '.join(sorted(KNOWN_TOOLS))}. Presets: {', '.join(TOOL_PRESETS)}")
    return tools


def cmd_new_agent(args, _pt):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", args.name):
        die("agent name must be lowercase letters, digits and hyphens")
    base = AGY_GLOBAL_AGENTS if args.scope == "global" else Path(args.workspace or ".").resolve() / ".agents" / "agents"
    target = base / f"{args.name}.md"
    if target.exists() and not args.force:
        die(f"{target} already exists (use --force to overwrite)")
    body = read_prompt(args).strip()
    tools = resolve_tools(args.tools)
    fm = [
        "---",
        f"name: {args.name}",
        f"description: {json.dumps(args.description, ensure_ascii=False)}",   # JSON string == valid YAML
        # `agy -p --agent NAME` selects a *primary* agent, so mainAgent must be true
        # for the agent to be runnable from the CLI. subagent: true lets other agents delegate to it.
        "subagent: true",
        f"mainAgent: {'false' if args.sub_only else 'true'}",
        f"model: {args.model}",
        f"commandExecutionPolicy: {args.policy}",
        "tools:",
        *[f"  - {t}" for t in tools],
    ]
    if args.skills:
        fm += ["skills:", *[f"  - {s}" for s in args.skills.split(",") if s.strip()]]
    fm.append("---")
    base.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(fm) + f"\n\n# {args.name}\n\n{body}\n", encoding="utf-8", newline="\n")
    print(f"created {target}")
    print(f"use it:  python {Path(__file__).name} run --agent {args.name} \"<task>\"")


# -------------------------------------------------------------------- sync-skill

def parse_frontmatter(text: str) -> dict:
    m = re.match(r"^---\s*\n(.*?)\n---\s*(\n|$)", text, re.S)
    if not m:
        return {}
    fm = {}
    for line in m.group(1).splitlines():
        km = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if km:
            fm[km.group(1)] = km.group(2).strip()
    return fm


def locate_skill(src: str) -> Path:
    p = Path(src).expanduser()
    if p.is_dir() and (p / "SKILL.md").exists():
        return p.resolve()
    hits = [h.parent for h in CLAUDE_SKILLS.rglob("SKILL.md") if h.parent.name == src and ".trash" not in h.parts]
    if len(hits) == 1:
        return hits[0]
    if len(hits) > 1:
        die(f"'{src}' matches several skills, pass the full path:\n  " + "\n  ".join(map(str, hits)))
    die(f"skill '{src}' not found (give a folder containing SKILL.md, or a name under {CLAUDE_SKILLS})")


def cmd_sync_skill(args, _pt):
    src = locate_skill(args.source)
    text = (src / "SKILL.md").read_text(encoding="utf-8-sig")
    fm = parse_frontmatter(text)
    if not fm.get("name") or not fm.get("description"):
        die(f"{src / 'SKILL.md'} needs `name` and `description` in its frontmatter")
    name = args.rename or fm["name"].strip("\"'")
    base = AGY_GLOBAL_SKILLS if args.scope == "global" else Path(args.workspace or ".").resolve() / ".agents" / "skills"
    # o nome vem do SKILL.md de origem: nunca deixar sair da pasta de skills (--force apaga o destino)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name):
        die(f"invalid skill name: {name!r}")
    dest = base / name
    if dest.exists():
        if not args.force:
            die(f"{dest} already exists (use --force to replace it)")
        shutil.rmtree(dest)
    base.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src, dest, ignore=shutil.ignore_patterns("__pycache__", ".git", "node_modules", "evals"))
    if args.rename:  # keep frontmatter name in step with the folder name
        sk = dest / "SKILL.md"
        sk.write_text(re.sub(r"(?m)^name:.*$", f"name: {name}", sk.read_text(encoding='utf-8-sig'), count=1),
                      encoding="utf-8", newline="\n")
    print(f"copied {src}\n    -> {dest}")
    hits = sorted({h for pat in CLAUDE_ONLY_HINTS for h in re.findall(pat, text)})
    if hits:
        print("\nheads-up: the skill text mentions Claude-specific tooling that agy does not have:")
        print("  " + ", ".join(hits))
        print("  agy uses read_file / write_file / edit_file / run_command / search_web /\n"
              "  invoke_subagent. Review the body and reword those spots so the agy agent can follow it.")


# -------------------------------------------------------------------------- list

def cmd_list(args, _pt):
    def show(title: str, folder: Path, pattern: str):
        items = sorted(folder.glob(pattern)) if folder.exists() else []
        print(f"\n{title}  ({folder})")
        if not items:
            print("  (none)")
        for it in items:
            print("  -", it.stem if it.is_file() else it.name)

    show("Global agents", AGY_GLOBAL_AGENTS, "*.md")
    show("Global skills", AGY_GLOBAL_SKILLS, "*/")
    plugins = AGY_CONFIG / "plugins"
    for p in sorted(plugins.glob("*/")) if plugins.exists() else []:
        show(f"Plugin '{p.name}' agents", p / "agents", "*.md")
    ws = Path(args.workspace or ".").resolve()
    show("Workspace agents", ws / ".agents" / "agents", "*.md")
    show("Workspace skills", ws / ".agents" / "skills", "*/")
    agy = shutil.which("agy")
    if agy:
        print("\nModels (agy models):")
        r = subprocess.run([agy, "models"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        for line in r.stdout.strip().splitlines():
            print("  ", line.replace("\t", "  "))


# -------------------------------------------------------------------------- main

def main():
    # Windows pipes default to cp1252; agy speaks UTF-8, so keep accents intact.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common_run(p):
        p.add_argument("--agent", help="custom agent name (see `list`)")
        p.add_argument("--model", help="model id from `agy models`, e.g. claude-sonnet-5-5-medium")
        p.add_argument("--effort", choices=["low", "medium", "high", "xhigh", "max"])
        p.add_argument("--mode", choices=["accept-edits", "auto", "plan"],
                       help="agy execution mode (plan = read-only analysis)")
        p.add_argument("--cwd", help="directory the agent works in")
        p.add_argument("--timeout", type=int, help="kill agy after N seconds")

    r = sub.add_parser("run", help="run one headless task")
    r.add_argument("prompt", nargs="?")
    r.add_argument("--prompt-file")
    common_run(r)
    r.add_argument("--add-dir", action="append", help="extra directory for the workspace (repeatable)")
    r.add_argument("--conversation", help="resume a conversation by id (follow-up on earlier work)")
    r.add_argument("--continue", dest="cont", action="store_true", help="continue the most recent conversation")
    r.add_argument("--format", choices=["text", "json", "stream-json"], default="text")
    r.add_argument("--out", help="also save stdout to this file")
    r.add_argument("--verbose", action="store_true", help="show agy's stderr on success too")
    r.set_defaults(fn=cmd_run)

    pa = sub.add_parser("parallel", help="run several tasks concurrently")
    pa.add_argument("tasks", help='JSON file: [{"name": "...", "prompt": "...", "agent": "..."}, ...]')
    pa.add_argument("--out-dir", required=True)
    pa.add_argument("--jobs", type=int, default=4, help="max concurrent agy processes (default 4)")
    pa.add_argument("--show", action="store_true", help="print each result, not just the file paths")
    common_run(pa)
    pa.set_defaults(fn=cmd_parallel)

    n = sub.add_parser("new-agent", help="create a custom Antigravity agent")
    n.add_argument("name")
    n.add_argument("--description", required=True, help="when the planner should delegate to it")
    n.add_argument("prompt", nargs="?", help="system prompt (or use --prompt-file)")
    n.add_argument("--prompt-file")
    n.add_argument("--tools", default="readonly",
                   help=f"preset ({', '.join(TOOL_PRESETS)}) or comma list of agy tool names (default readonly)")
    n.add_argument("--model", default="inherit", choices=["inherit", "flash", "pro"])
    n.add_argument("--policy", default="sandbox", choices=["off", "auto", "eager", "sandbox"],
                   help="shell auto-execution policy (default sandbox)")
    n.add_argument("--skills", help="comma list of skill paths the agent loads")
    n.add_argument("--scope", choices=["global", "workspace"], default="global")
    n.add_argument("--workspace", help="project root for --scope workspace (default cwd)")
    n.add_argument("--sub-only", action="store_true",
                   help="subagent only (mainAgent: false). Such an agent can NOT be run with `run --agent`; "
                        "it is only reachable when another agy agent delegates to it")
    n.add_argument("--force", action="store_true")
    n.set_defaults(fn=cmd_new_agent)

    s = sub.add_parser("sync-skill", help="copy a Claude skill into Antigravity")
    s.add_argument("source", help="skill folder, or a skill name under ~/.claude/skills")
    s.add_argument("--scope", choices=["global", "workspace"], default="global")
    s.add_argument("--workspace")
    s.add_argument("--rename", help="install under a different name")
    s.add_argument("--force", action="store_true", help="replace an existing copy")
    s.set_defaults(fn=cmd_sync_skill)

    li = sub.add_parser("list", help="show agents, skills and models agy can use")
    li.add_argument("--workspace")
    li.set_defaults(fn=cmd_list)

    args, passthrough = ap.parse_known_args()
    args.fn(args, passthrough)


if __name__ == "__main__":
    main()
