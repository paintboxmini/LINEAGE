# Harness issues

*Things a new session would trip on, written down as they are noticed. **At three, raise them with Drew unprompted** (`CLAUDE.md`, Raising harness issues). Clear an entry once it has been dealt with.*

---

1. **The print build's staleness report lists nonsense names** *(2026-12-06)*. After a card-count change, `printing/generate-all.sh` reported `three.html`, `core.html`, `of.html`, `cleared,.html` and `every.html` as stale — it is reading words out of the manifest's card-count summary as if they were sheet names. *The real stale sheets were listed too, so nothing was missed; the report is just noisy.* **Fix:** have the staleness diff read only the lines under the "Print artifacts" heading.
