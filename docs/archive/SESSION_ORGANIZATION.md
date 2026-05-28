# Session & Version Documentation — Organization Guide

**Established 2026-05-28.** Mirrors the Detroit Sports project's 3-tier archival system. The goal is to preserve every word of historical context without forcing every new session to re-read 500+ KB of accumulated narrative.

---

## The 3-tier system

**Tier 1 — Canonical (auto-loaded into every new session):**

- `CLAUDE.md` — project rules, current state, last 2 stable versions, file map, sprint queue pointer, recent activity. Target size: ~60 KB.
- `SESSION_SUMMARY.md` — last 5 sessions in detail, session table. Target size: ~25 KB.

Together these are ~85 KB / ~25 K tokens, down from ~516 KB / ~150 K tokens before the 2026-05-28 split.

**Tier 2 — Archive (searchable, not auto-loaded):**

- `docs/archive/VERSION_HISTORY.md` — every prior release paragraph from v1.0 onward. Used when an agent or human asks "what changed in v6.0?" Grep first, deep-read only the relevant section.
- `docs/archive/SESSION_ARCHIVE_YYYY-MM.md` — per-session prose for sessions older than 14 days, grouped by month. Used when reconstructing a specific decision or session arc.
- `docs/archive/SESSION_ORGANIZATION.md` — this file.

**Tier 3 — Git (deepest backstop):**

Every commit message, tag, release note, and prior version of every file lives in git. Use `git log`, `git show`, `git blame`, and the GitHub Releases page when archive prose is insufficient.

---

## Operational rules (added 2026-05-28)

These rules prevent the canonical files from re-bloating. Both rules are checklist items the agent confirms before sending the PP (push package) message.

**Rule R1 — Version migration on release.** When a new public version ships, the agent does two file moves in the same commit:

1. Add the new version's paragraph to `CLAUDE.md`'s "Recent releases" block (Tier 1).
2. Move the oldest paragraph it displaces from `CLAUDE.md` into `docs/archive/VERSION_HISTORY.md` under a new `### vX.Y` heading at the top of the file (Tier 2).

The "Recent releases" block holds exactly 2 paragraphs at any time: the current stable and the immediately-prior stable. Everything older lives in the archive.

**Rule R2 — Session migration during CP processing.** When the agent processes the CP (close package) step after a release pushes, the agent moves session paragraphs older than 14 days from `SESSION_SUMMARY.md` into the current month's archive file.

If the current month's archive file doesn't exist yet, the agent creates `docs/archive/SESSION_ARCHIVE_YYYY-MM.md` for the current month and appends the older session paragraphs there under `## Session N` headings.

`SESSION_SUMMARY.md` keeps exactly the 5 most recent sessions in detail plus the running session table. Everything older lives in the archive.

---

## What lives where, at a glance

| Content | Tier 1 (canonical) | Tier 2 (archive) | Tier 3 (git) |
|---|---|---|---|
| Project rules (RULE 0, network, conventions) | ✅ CLAUDE.md | — | — |
| File map | ✅ CLAUDE.md | — | — |
| Current stable version paragraph | ✅ CLAUDE.md | — | — |
| Previous stable version paragraph | ✅ CLAUDE.md | — | — |
| Earlier version paragraphs | — | ✅ VERSION_HISTORY.md | tag + release notes |
| Sprint queue summary + link to board | ✅ CLAUDE.md | — | — |
| Last 5 sessions in detail | — | — | — |
| ↳ Last 5 sessions detail | ✅ SESSION_SUMMARY.md | — | — |
| Older session paragraphs | — | ✅ SESSION_ARCHIVE_*.md | commit messages |
| Session table (all sessions, one-liners) | ✅ SESSION_SUMMARY.md | — | — |
| Detailed release narrative (rolling changelog) | — | ✅ VERSION_HISTORY.md | tag + release notes |
| Validation byte counts, brace pairs, etc. | — | ✅ VERSION_HISTORY.md | — |

---

## When an agent should consult the archive

The agent should grep `docs/archive/` (Tier 2) before searching the wider repo when:

- A user asks "what happened in vX.Y?" and the version isn't in CLAUDE.md's current+previous slots.
- A user asks "why did we make decision D in session N?" and session N is not in SESSION_SUMMARY.md's last-5.
- The agent needs implementation context for a past patch script or migration.

The agent should NOT consult the archive when:

- The user is asking about current state (CLAUDE.md is faster).
- The user is asking about active sprints (the sprint board artifact is canonical).
- The answer is in git (`git log -- <file>` or `git show <tag>:<file>` is usually faster than archive prose for raw code).

---

## Restoration procedure

If a future agent needs to undo the 2026-05-28 split for any reason, the pre-archive backups live in:

- `docs/archive/.CLAUDE.md.pre-archive-2026-05-28.bak`
- `docs/archive/.SESSION_SUMMARY.md.pre-archive-2026-05-28.bak`

The dot prefix keeps them hidden from normal `ls` and out of `git diff` views unless explicitly inspected. To roll back: copy each backup over its canonical counterpart. The archive files in `docs/archive/` can stay (they're additive content).

---

*Established 2026-05-28 as part of the doc bloat remediation. Mirrors `Detroit Sports Website/docs/archive/SESSION_ORGANIZATION.md` philosophy (~55% per-session context savings claimed).*
