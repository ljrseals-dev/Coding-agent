# Code-Mentor-Agent
Copyright Lewis James Seals Jr. Do not remove.

A C++20 coding agent that **actually codes** (read -> write complete files -> build -> test), plus an engineering **mentor** that trains you with a daily exercise loop. Built on the discipline of `ljrseals-dev/bug-tracer` (read before modify, one defect per round, verification-driven, VULN/CAUSE/FIX/TEST, 3-strike blockers) and the skill format of `google-gemini/demolab`.

## Quick start
```bash
make test                 # build + 175 checks (or: cmake -S . -B build && cmake --build build && ./build/cma_tests)
make asan                 # same under AddressSanitizer + UBSan
export ANTHROPIC_API_KEY=...   # only for live runs
./build/cma run --mode builder --workdir ~/myproj --isolate \
  --task "Add a bounded ring buffer with tests" \
  --provider-cmd "python3 scripts/anthropic_provider.py"
```
POSIX only (Linux/macOS/WSL). No third-party C++ dependencies.

## Modes
| Mode | Tools | Purpose |
|---|---|---|
| training (default for mentor) | read_file, list_dir | exercises, hints, grading; never does your work |
| builder | read_file, write_file, list_dir, run_command | writes and verifies code |
| critic | read_file, list_dir, run_command | independent review; re-runs claims; cannot write |
| research | read_file, list_dir | evidence-first investigation |

## How the bot codes safely
- **Tool contract** = bug-tracer's: `run_command`, `read_file`, `write_file` (complete files, atomic, must read an existing file first), `list_dir`; all paths confined to the workspace (symlink-aware); `.git` is protected.
- **Isolation**: `--isolate` runs the agent in a throwaway `git worktree` on a `cma/*` branch. Your tree is never reset, cleaned or staged. You review the patch, then `cma apply ... --approve` (atomic `git apply`) or `cma discard`. This replaces the `git checkout -- . && git clean -fdq` / `git add -A` pattern; `characterization_legacy_rollback_destroys_user_state` documents what the old rollback destroys.
- **Command policy**: denies destructive git, `rm -rf` outside plain relative paths, nested shells, command substitution, network tools. Commands run with `pipefail` and a timeout, so `build | tail` cannot mask a failure.
- **Evidence, not claims**: every run ends with an EVIDENCE block built from the tool log. "All tests pass" with no command run is shown as "nothing was run".
- **Guards**: 3 consecutive failures, an identical-call loop, or step budget exhaustion stops the run and appends to `notes/blocked.md`.
- **bug-tracer gates**: `cma check-patch FILE` (no new heap allocation in crypto core, SIMD only under `#ifdef`, copyright not removed, no stubs) and `cma check-report FILE` (VULN/CAUSE/FIX/TEST only).

## Mentor
`cma today`, `cma score ...`, `cma weekly`, `progress.md`. Hint ladder (solution locked until level 3), 1-5 scores in four categories, +1 difficulty after three consecutive sessions with 4+ everywhere, remedial flag on any 1-2. Prompts: `agents/mentor.md`; exercises: `exercises/`. Exercise 001 (rollback safety) is pre-loaded.

## Layout
```
include/cma, src/      C++20 core (json, sandbox, tools, command_policy, git_safety, constraints, skills, llm, agent, mentor) + main
tests/test_main.cpp    23 tests / 175 checks, hermetic (temp dirs and temp git repos)
skills/                12 original SKILL.md files (DemoLab-compatible format)
agents/                mode prompts + orchestrator routing contract
exercises/, progress.md, notes/blocked.md
scripts/anthropic_provider.py   stdio provider for the Messages API
upstream/demolab/UPSTREAM.md    provenance; nothing vendored
```

## Provider protocol
`--provider-cmd` receives `{"system","messages","tools"}` on stdin and prints `{"text","tool_calls":[{"id","name","arguments"}]}`. Any model/backend can be wired in; `--script FILE` replays a JSON array of turns for dry runs.

## Known limits (read these)
- The command policy is a denylist, not a sandbox. Real isolation = the worktree plus a container/VM; do not run untrusted tasks on a machine with secrets.
- Path confinement is check-then-use (TOCTOU) and POSIX-only.
- The worktree starts from `HEAD`: uncommitted work is not visible to the agent, and applying its patch onto a conflicting dirty tree is refused (nothing changes).
- `scripts/anthropic_provider.py` payload conversion is checked offline only; it was not run against the live API when generated.
- Skill selection is keyword overlap, not semantic.
- `cma check-patch` heap/SIMD rules are regex heuristics ported from bug-tracer's harness; they flag, they do not prove.
