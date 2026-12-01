# Phases

## 1. Which phases run

| Request | Phases |
|---|---|
| Requirement analysis, RA, gaps, BA questions | RA |
| Test cases, no RA given | TD (standalone - never require an RA first) |
| Test cases with an RA package or workbook given | TD with that RA |
| Full QA, "analyze and write the tests" | RA, stop, then TD on that RA |
| "continue <run folder>" | the next phase listed in its `qa-run.md` |
| BA answers returned | the answered phase's BA-answer flow (RA first if both exist), stopping after each |
| A new version of a source | RA new-version flow if an RA exists, stop, then TD new-version flow if tests exist |

## 2. Phase table

| Phase | Skill (Skill tool name) | Works in | Needs | Produces |
|---|---|---|---|---|
| RA | `qa-agent:qa-requirements-analysis` (bundled) | `ra/` | sources, scope | Analysis Package (JSON), RA workbook |
| TD | `qa-agent:business-requirements-test-cases-generator` (bundled) | `td/` | sources, scope; with an RA: its package **and** workbook (the copies in `ra/`) | test-case workbook, `work/tests.json` |

**RA to TD in one run folder.** Before TD starts, copy `ra/work/source.md`,
`structure.json`, `source_ids.json`, `map_report.txt`, `map_fingerprint.txt`,
`images/` and `embedded/` (those present) to `td/work/`, when the sources are the
same files and both bundled skills' `scripts/map_source.py` are byte-identical
(compare them). `map_source.py` then reuses the map when the generator runs it with the
same options (pass the RA's `--pattern` options if it used any).

**Future phases (not enabled).** A new phase is one row here plus its handoff.
Planned: Execution - `scripts/to_agentex.py` (in the generator) turns the tests
into agentex specs, then `agentex:test-execution` runs them; Bug report -
`agentex:bug-report-azure`.

## 3. `qa-run.md`

```
# QA run: <project> - <scope>
Request: <the user's words>
Sources: in/<file> (sha1 <first 12>)
Skills: qa-requirements-analysis 4722fd2abecd · generator 761900a6cece
| Phase | Status | Artifacts | Validator |
| RA | done 2026-12-01 | ra/<package>.json, ra/<workbook>.xlsx | {"errors": 0 ...} |
| TD | next | - | - |
(Status: running / done <date> / stopped <reason> / next)
Open for the BA: <n> (RA findings) / <n> (new TD clarifications, TCQ-)
(after the last enabled phase - Next: "run complete; BA answers: return the workbook and say continue")
Next: TD with the RA - say "continue" (here or "qa-agent: continue <this folder>")
```
