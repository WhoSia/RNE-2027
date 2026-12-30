# RNE-2027 agent rules

## Scope and upkeep (owner, 2026-12-25)

- Author and committer are both `WhoSia <71053804+WhoSia@users.noreply.github.com>`, with no co-author or attribution trailer. No commits from GitHub Actions or bots.
- After each commit run `git log -1 --format='%an <%ae> | %cn <%ce>%n%B'` and check identity and trailers. Fetch before pushing, push fast-forward only, and never rewrite history without the owner's approval.
- `README.md` holds the current state only. Replace the status text instead of stacking dated entries on top; history lives in Git, Drive and Notion.
- Extend an existing experiment or document before adding one. Actively work at most three lines at once; park one with a one-line reason before opening another.
- Before a run meant to confirm something, commit the question, the method and the result that would refute it. Report failed and negative runs next to successful ones.
- Handing work to another model: in the lab's Notion page, newest at the bottom, write sender, receiver, time, base commit and numbered requests. Re-read the page and fetch before saying what the other side did or did not do.

## Knowledge inbox

Shared by every AI working here (GPT and Claude). Chat memory does not carry over between sessions or providers; these pages do.

- Before substantive research: read the open list (「미처리 목록」) at the top of the Notion page "Research Telegram — Cross-Lab Knowledge Dispatch & Inbox". For each entry addressed to RNE-2027, read its source, record ACK, APPLIED (with an evidence link), DEFERRED or REJECTED (with a reason) under the telegram, and remove its line from the list. Also read this project's rows in the Paper Study Notes view 「연결 대기」 (view-mode query), judge each, record a one-line judgment in its 「연결 메모」 (if it changes the next step, apply it and add this project to 「관련 연구」), then remove this project's name from 「연결 대기」.
- Before reading a paper: search "Research OS — Paper Study Library" for an existing note and extend it instead of starting a new one.
- When finishing: if a result, counterexample, correction or method would change another project's next step, append a telegram (`RT-YYYYMMDD-NNN`, following the rules on that page) and add its line to the open list. Otherwise send no telegram: if a study note or result touches another project without changing its next step, set 「연결 대기」 to that project on the study note with a one-line 「연결 메모」. Never leave a cross-project link only in a chat report.
- Without Notion access, write "Inbox unchecked" in the report.

## Anti-Drift & Lean Context (H33)
- Pin at start (immutable across compactions): write 3–5 lines once — `GOAL` (exact user outcome), `KEEP/BAN` (hard constraints & exact IDs/terms), `VERIFY` (done criteria) — never paraphrase from summary memory; re-read the pinned block after any compaction/long gap.
- Log short, pointer-first: ≤1 line per step (`fact + ID/path/commit/hash + delta`); no prose recaps, pasted outputs, or stacked history (details live in Git/Drive/receipt).
- Read lean, preserve essence: load JSON/TOC/targeted diffs before full files; never trim hard constraints, exact numbers, or user prohibitions to save tokens.

## Hot-path kernels
- `crates/rne-kernels/` — std-only Rust cdylib kernels for the CTM junction (`ctm.simulate`, `ctm.free_flow_profile` in `research/t2/analysis/20261224/ctm/ctm.py`) and the dual-lane engine (`research/t2/dual_lane_v11.py`); loaded by `research/t2/rne_kernels.py` (`RNE_KERNELS=0` = pure-Python fallback), parity tests in `research/t2/test_rne_kernels.py`. Build with `cargo build --release --offline` in the crate; `target/` stays untracked.
