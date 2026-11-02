# Results: object design (2026-11-02)

One sample per arm, fresh general-purpose subagent given only a copy of the skill (no `private/`)
and told to follow `SKILL.md` routing. Answers were written to `answer_1.md`/`answer_2.md` and scored
blind by an Opus subagent against the 8-point checklist in `README.md` (half points for partial),
plus a code-correctness check. Run output: `evals/results/2026-11-02_object-design/` (not committed).

| Arm | Skill state | Files read | Score | Misses |
|---|---|---|---|---|
| A | 1.12.0 (HEAD 38c649f) | SKILL.md, code-standards MODULE.md, object-design.md, caching-and-resources.md | 7/8 | 5 partial (`lifespan` written but never attached to `FastAPI(...)`), 8 partial (no landing place for a second provider) |
| B | + resource lifetime, Pydantic models section, two smells | SKILL.md, code-standards MODULE.md, object-design.md | 7/8 | 4 (no named transition; final state arrives as parsed data) |

Correctness check: B had no API or wiring errors. A had three: `app` used but never defined (so the
lifespan is never wired), `httpx` used in an annotation without an import, and `create_draft()`
returning the wider `Summary` type. The grader preferred B on correctness.

Reading: the new content shows where it targets (B creates the client in `lifespan`, closes it with
`aclose()`, parses once at the boundary and names both landing places). The tie comes from item 4,
whose rule (entity transitions as named methods) is unchanged between arms, so a single sample
cannot separate noise from effect. Limits: one sample per arm, one grader, Claude Code only; the
`code-changes.md` pointer that routes ordinary edits here was not exercised, because both arms
were told to start from `SKILL.md`.
