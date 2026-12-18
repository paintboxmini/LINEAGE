# Harness issues

*Things a new session would trip on, written down as they are noticed. **At three, raise them with Drew unprompted** (`CLAUDE.md`, Raising harness issues). Clear an entry once it has been dealt with.*

---

1. **The print build's staleness report lists nonsense names** *(2026-12-06)*. After a card-count change, `printing/generate-all.sh` reported `three.html`, `core.html`, `of.html`, `cleared,.html` and `every.html` as stale — it is reading words out of the manifest's card-count summary as if they were sheet names. *The real stale sheets were listed too, so nothing was missed; the report is just noisy.* **Fix:** have the staleness diff read only the lines under the "Print artifacts" heading.
2. **Generated plants keep defaulting to "makes good rope"** *(Drew, 2026-12-06)*. *Mortarvine was written as cord stronger than hemp; the party already carries spider-silk rope, plain rope and the seaweed rope that has to be cut while taut* (`flora/hardrun.md`). **Fix:** a line in `flora/README.md` — before giving a plant a use, check what the party already carries, and reach past cordage.
3. **The rules packets print their smaller headings as raw text** *(2026-12-18)*. `printing/generate-rules-pdf.py` knows `#` and `##` but not `###`, so a sub-heading comes out on the page as a paragraph reading "### Advantage & Disadvantage". **Measured: 45 of them across seven rules files**, character creation (15) and combat (11) worst. *Noticed building the Sunken Run's GM sheet, where every room is a `###`; patched by hand in that build only.* **Fix:** teach the converter the third heading level, then run the whole print script and reprint the packets the staleness diff names.
