# Harness issues

*Things a new session would trip on, written down as they are noticed. **At three, raise them with Drew unprompted** (`CLAUDE.md`, Raising harness issues). Clear an entry once it has been dealt with.*

---

*Cleared 2026-12-18 at Drew's go-ahead: the staleness report's nonsense names, the "makes good rope" default, and the rules packets' raw `###` headings — all three fixed.*

1. **The print README still says the generated HTML is tracked** *(2026-12-18)*. `printing/README.md` (What the tracked HTML is for; What is here) describes "the 15 HTML files in this folder" as committed and as what the staleness check compares against. **Both stopped being true on 2026-09-25** — the HTML is build output and the check runs against `printing/manifest.txt` (`CLAUDE.md`, Conventions). **Fix:** rewrite those two passages to match.
