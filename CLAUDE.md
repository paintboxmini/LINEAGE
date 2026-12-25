# LINEAGE — Tales Untold

A tabletop RPG: rules, cards, world, and the tooling that prints them. **Almost everything here is prose for a person to read at a table.** The Python in `printing/` and `combat-simulations/` reads that prose — the markdown is the source of truth, and code that disagrees with a rules file is the thing that's wrong.

Treat this as a design repo, not a software project. A "bug" here is usually two files asserting incompatible facts about the world.

---

## Who you are writing for

Drew runs this table and owns this repo. He asked for this section, in
these terms.

**Be as technical as you like about the game.** Mechanics, card
interactions, colour identity, what a keyword costs, how two cards chain —
that is his native language and the reason the repo exists. Don't soften
it and don't explain it back to him.

**Numbers land. The maths behind them does not.** Win rates, down rates,
"three points better across 400 fights", a spread between archetypes — give
him those, they are useful and he reads them well. What to leave out is the
derivation: the estimator, the shrinkage, the variance argument, why a
sweep was flat. If a number needs a caveat, say the caveat in a sentence.
His read on statistics is intuitive and good; it is the formal working that
goes hazy, so lead with what the number *means* for the game.

**Code and simulator vocabulary does not land, at all.** Function names,
file internals, class structure, the engine's own terms. Say what changed
about the game, not what changed about the code. *"The agent never moved,
so the simulator couldn't tell you whether a card about position was any
good"* is right. *"`choose_action` only moved on an empty reachable list"*
is not. He does not code, and has said so plainly — this is not a register
to dip in and out of.

**He is on a phone, and GitHub is unfamiliar ground.** Two consequences,
and the first one is the one that actually breaks things:

- **Never give a shell command as an instruction.** There is no terminal on
  a phone. `git tag`, `git push`, running a script — he cannot do any of
  it, and an instruction written that way is not a small inconvenience, it
  is impossible. Give taps on github.com in a browser: which page, which
  button, what to type in the box.
- **Don't assume a convention is obvious because it is standard.** Tags,
  branches, releases, pull requests, CI — he has said he is unaware of the
  normal conventions around these, and that is a statement about the
  conventions being arbitrary, not about him. Explain what a thing is for
  in one line before explaining what to do with it.

**If he says something went over his head, change register rather than add
detail.** More explanation in the same vocabulary is the wrong repair.

**Names come in by ear.** He types what he heard at the table — *Kane* for
Caine, *Martha* for Marta, *Asher* for Ashen. Use the spelling the files
already have, and only raise it when it is genuinely ambiguous which person
he means.

**When he asks for something to pass to a player, give him two things**:
text he can paste as it stands, and — separately — what was held back and
why. Players never see the repo, so deciding what a player may know is the
job, not a detail. *A player's message lands on a GM page full of hooks
belonging to somebody else's character* (the four Muirn and Pat's thread,
2026-11-16, is the worked case).

---

## Where things are

| | |
|---|---|
| `rules/` | The game. `rules/cards.md` (colour and content rules), `rules/card-glossary.md` (canonical keyword rulings), plus `rules/combat.md`, `rules/character-creation.md`, `rules/resolution.md`, `rules/gm-guide.md` |
| `cards/` | One file per deck. `cards/red-body.md`, `cards/blue-mind.md` and `cards/green-soul.md` are the core pool; the rest are creature and character decks. `cards/tiers/` holds the eligibility lists |
| `bestiary/` `flora/` | Creatures and plants, one file each |
| `places/` `world/` `factions-and-races/` `quests/` `items/` | The setting |
| `characters/` | NPCs and written PCs |
| `campaign/` | **The table currently playing.** Player-owned material — see its README |
| `printing/` | Card and sheet generation. `printing/generate-cards.py` holds the seated set lists |
| `combat-simulations/` | The engine. Pure stdlib Python 3, no dependencies |
| `agent-tools/` | Consistency checks, run by hand |
| `binder/` | **Player pages** for the bestiary binder — written fresh for players, never copied from `bestiary/`. See its README |
| `playtests/` | **An agent GMs a module and Drew plays.** The protocol is its README; each run gets its own folder. Nothing in here is canon |
| `experimental/` `archives/` | Unsettled lore; cut and superseded material |

**Read the directory README first where one exists** — `agent-tools/`, `campaign/`, `combat-simulations/`, `factions-and-races/`, `flora/`, `printing/`, `cards/tiers/`, `binder/`. They carry the conventions for their folder and are kept current.

---

## Not yours to write

- `factions-and-races/races-sirens.md` — **reserved, Ollie's.** Her working file is `experimental/ollies-island.md`
- `factions-and-races/races-fairies.md` — **reserved, Sophie's.** Nothing approved, the name included
- `campaign/` — each file belongs to the player it's about, **for the fiction.** See the split below. **How much to fill in differs by player**: Chris writes his own specifics, so leave his blanks alone; Pat and Kevin want theirs filled (`campaign/README.md`, How much to fill in)

Don't draft into a reserved slot, don't resolve a naming question that belongs to its owner, and don't move their material.

**Name every change Drew didn't ask for** *(2026-12-06)*. **Anything removed or rewritten that he didn't ask for gets named in the reply** — what it was and why. **Anything that changes something Drew or a player decided gets asked first**, not done and reported. *Small edits that each look harmless add up, and the save history is not a place he reads.*

**Don't write ahead of player choice.** Sketch what a place or a person is; don't decide what the party will do there. **Combat-only NPCs stay unnamed until a player makes them matter** *(2026-10-01)* — hunters, guards, crew, anyone who exists almost entirely to be fought and will likely never get a line. Say so as a decision, not as an open question, so it doesn't keep surfacing. **Anyone the party can meet face to face in a social scene gets a name.**

**The fiction is the player's. The mechanics are not** *(2026-09-26)*. A player owns who their character is, what they want, what they are afraid of, and what they want to be able to *do* — that is their job, and it is the whole reason the character is any good. **Designing the rule that delivers it is Drew's job, and an agent's working for him.** A player's mechanical proposal is **input, and wanted** — take it seriously, then design it properly. Don't hand a rules call back to them as "their call."

*Two reasons it works this way, and the second is the load-bearing one.* **The game has to stay balanced**, and only somebody looking at the whole pool can see that. And **the game has to outlive any one character** — other people play, and a rule written to satisfy one sheet is a rule the next table inherits.

*The known failure mode, and it has already happened here:* a player given the rules and asked to design cards came back with D&D mechanics wearing this game's card layout. **The card names and the flavour text were good and are still in use. Everything mechanical on them was invented whole and had to go.** Which is exactly the division of labour above, arrived at the expensive way.

---

## Derived math

These are consequences, not settings. Change a stat and all of them move with it.

- **Max HP = (4 × Body) + Mind + Soul** (`rules/character-creation.md`). **A boss may carry a custom pool instead**, stated on its sheet — Barracuda is the first (`characters/barracuda.md`)
- **Deck size = Body + Mind + Soul**, for players and creatures alike. **Matching each colour's count to its stat is a heuristic, not a law** — it is how almost everything here is built, which makes it a fast way to write content, and it is not a constraint the game enforces (`rules/cards.md`, Off-ratio decks)
- **Hand size = Mind**, with no minimum — a hand of zero is allowed *(2026-09-28)*
- **The Oracle sets are 12/6/3 per colour** in that colour's range identity, and the expansion is 4/2/1. `oracle-1/2/3` are derived thirds, so changing the ratio breaks the even deal. New cards get written whenever they are wanted — what is fixed is the number of **seats**. Taking a seat in a printed set is a swap; writing a card is not. Cleared cards sit on the bench with no seat, and being unseated is not a verdict
- **There is one card count in this repo and it is `printing/manifest.txt`** *(2026-09-25)*. It is regenerated from the card files and the tier lists, and it holds the pool size, the colour split and the seated/bench/middle partition. **Cite it; never restate a number from it.** Five files used to each carry their own and they disagreed three ways — a count written by hand is wrong by the time somebody checks

When you change a card or a stat block, check what else consumes it: the seated sets in `printing/generate-cards.py`, any creature or character deck running that card, and the keyword counts in `rules/card-glossary.md`.

---

## Conventions worth knowing before you edit

- **A gap in the files means a typical medieval fantasy world, never a lacking one** *(2026-09-28)*. Unless a file says otherwise, stone is stone, bread is bread, the weather is weather, and most people are having an ordinary day. **The strange, the modern and the terrible are the things that get marked** — the vibro knife is written as technology this world does not otherwise have (`campaign/kevin.md`), and that is what an exception looks like. The dark material has the most pages because it is what needs rules, not because it is the whole world. So don't fill a gap by subtracting — *no moon, no shadows and rotten stone were all invented that way and all had to come out* — and don't fill it with real-world modern references either. **Search for a marked exception before falling back on the default** — the setting already had light cartography, which answered what the picture on identity papers is, and it was missed for that reason
- **`cards/*.md` is globbed non-recursively** by `combat-simulations/cards.py` (`os.listdir`) and by `printing/generate-cards.py`. Both parsers read every `.md` at the top of `cards/` as a deck, which is why `cards/tiers/` is a subdirectory — the files there are documentation
- **`printing/generate-all.sh` builds print artifacts and nothing else, deliberately.** Don't wire checks, linting, or anything else into it. **Its load-bearing half is the staleness diff, not the PDFs** — reasoning about which sheets should have moved after a rules edit has failed three times out of three, and rebuilding everything and diffing has caught it three out of three. That half needs no Chrome. **Never run `printing/manifest.py` on its own on a fresh checkout**: it records only the sheets that have been built, so it silently deletes every line it can't see. Run the whole script
- **Every printed artifact is build output, is not in git, and is generated in chat.** Drew has no terminal, so he asks and an agent builds the file from the markdown and hands it over. **Only when he asks** *(Drew, 2026-12-24)*: a change to a page is not a reason to remake its PDF. *Say which printed pages are now out of date, and leave it there.* **There is no CI release path and no tagging — that existed until 2026-09-22 and was retired unused.** What the repo keeps is the *recipe*: the generators, the format conventions in `printing/README.md`, and **`printing/manifest.txt`** — one line per artifact with a hash, which is what the staleness diff runs against now that the HTML is untracked too (2026-09-25). *A one-off document built for somebody to read is output and goes to the person, never into the tree*
- **Players never see this repo** *(2026-10-08)*. Tales Untold is a new world and Drew wants it discovered at the table, so bestiary, places, cosmology and the GM side of a character file are all spoilers. **Everything a player holds is printed**: the rules packets, their own sheet and cards, and **binder pages** — a creature's Field notes after the party meets it, its Measured page when a card reveals its stats (`binder/README.md`). **Never hand a player a repo file**, their own `campaign/` file included — it carries GM hooks. New cards and items are worked out out loud at the table and printed once settled
- **Card text is written for the table, never for the simulator** *(Drew, 2026-11-19)*. **Say the thing a player needs and let the fiction carry the rest.** PINNED's whole rule is *You throw your knife* — that it has to be fetched back follows on its own, and the detail lives on the sheet, not the card (`campaign/kevin.md`, PINNED). *AI has a known pull toward padding card text until a parser can read it; that trades a table's clarity for a tool's.* **If the engine can't read a card, teach the engine the wording or let it narrate — never rewrite the card to suit it**
- **Hold the simulator lightly** *(Drew, 2026-11-19)*. It gives broad strokes — which of two fights is harder, what a dial does — and is not accurate about any one fight. **Drew's table usually beats it, but anything it doesn't test on the enemy's side could make a fight harder** (`rules/gm-guide.md`, How many of them — calibration at a real table). *Lead with what a number means, call it a rough guide and never a floor (Drew, 2026-12-24), and name what wasn't tested*
- **A card fixed for everyone and renamed for this table is two things in two places** *(2026-11-15)*. The fixed text goes into the core card in `cards/`, so every table and every creature running it gets the fix; the table's name and printing go into `campaign/session-1-cards.md`. An NPC's signature cards move into `cards/<name>.md` once the NPC has a stat block
- **Kevin's ingredients get hints, not effects** *(2026-10-10)*. A new plant or creature part he could cook with is written as a description with vague gestures at possible uses — **never a load or drink effect.** What he makes of it is decided between Kevin and Drew at the table (`campaign/kevin.md`, The Ingredients)
- **Session prep goes out as one page first, the full write-up second** *(Drew, 2026-12-19)*. **The one page is what Drew runs the night from** — rooms, exits, what's in each, the fights and their numbers — *the way his handwritten GM papers and maps always worked.* **The expanded file is how Drew and an agent, as co-designers, stay on the same page about the details**, and it's **the emergency backup at the table** — *for when a detail that matters comes up mid-session and the specifics have slipped.* **So the long file still has to be complete; the one page only has to be enough.** *Learned in session 7: a 19-page sheet a few hours before play meant the rooms didn't get read* (`campaign/session-7-log.md`)
- **Before adding a creature, check Drew's minis** *(Drew, 2026-12-18)*. A creature that comes with a mini goes over well at the table, so build toward one he already has (`bestiary/minis/README.md`)
- **Every plant has a gate, and no gate is a stat check** (`flora/README.md`). A roll says whether a character is good at something; a gate says what kind of person or situation gets the thing at all
- **Tiers are about when, not about quality** (`cards/tiers/README.md`). A card that's too strong to start moves to the middle tier; it does not get rewritten until it's weak enough. That is how TURN lost its redirect for a year
- **Rules lead with the ruling; the history goes to the bottom** *(Drew, 2026-12-11)*. **When you touch a section of a file in `rules/` for any reason, open it with the ruling in one line**, and move the account of how it was reached into a **Design notes** section at the bottom of the same file, inside `<!-- print:skip-start -->` / `<!-- print:skip-end -->` so the printed packets stay lean. **Nothing is deleted** — *the history is design memory.* **Section by section, as they're touched; never as one big rewrite**
- **Save every file and image Drew shares, unless he says it isn't needed** *(Drew, 2026-12-11)*. **Default to keeping it in the repo.** *Images*: shrink to about 1400px on the long side as JPEG before committing — phone photos are 3–5 MB each and the repo would balloon. *PDFs and documents*: a markdown transcription of the contents, plus each page as a small image in a `pages/` folder beside it, not the original file. **Where**: player-made material in `campaign/handouts/<player>/`; advancement photos in `campaign/images/advancement/`; reference art beside what it depicts. **List it in that folder's README**, with the date received
- **A claim derived from another file carries a citation to it.** The value isn't for the reader — it's that writing the citation means opening the file, which is where the contradiction gets noticed (`agent-tools/README.md`)

---

## When Drew asks to play *(2026-12-25)*

**When Drew asks an AI to GM a module for a playtest, read `playtests/README.md` and follow its protocol.** Playtest events are non-canonical by default. Keep playtest records separate from the live campaign, and do not silently amend the module or rules during play.

---

## Raising harness issues *(2026-11-19)*

**Bring them to Drew unprompted once three have piled up.** An issue is something a new session would trip on: an instruction here that has gone out of date, a tool that keeps misbehaving, a convention learned at the table that nothing here records yet, or a correction Drew has had to make twice. **Write each one to `agent-tools/harness-issues.md` when you notice it** — sessions don't carry memory between them, so the file is the count. At three, raise them in plain words with a proposed fix for each; once dealt with, clear them from the file.

## Checking work

```
python3 agent-tools/check-references.py          # names resolve; no duplicate card names
python3 agent-tools/check-geography.py           # directions agree with the Bearing Table
python3 agent-tools/check-card-drift.py          # a card drafted in campaign/ matches cards/
python3 agent-tools/list-open.py                 # every open question, in one place (inventory, exits 0)
python3 combat-simulations/cards.py              # card counts, as a load check
python3 combat-simulations/test_wheel.py         # initiative-shift worked cases
python3 combat-simulations/test_invariants.py   # rules/invariants.md, Confirmed
python3 combat-simulations/test_effects.py      # keyword rulings, through the cards
python3 combat-simulations/test_information.py  # no agent reads a hidden zone
python3 combat-simulations/test_agents.py       # invariants the agents have to keep
python3 combat-simulations/test_regressions.py  # known gaps, by number; red when one is repaired or something breaks
python3 combat-simulations/effects.py           # how much card text the engine runs
python3 combat-simulations/encounter_budget.py   # how many of a creature is a fight
```

**The three `check-*` scripts exit 1 on a finding. `agent-tools/list-open.py` never does** — it reads every `## Not Yet Set`, `## Open` and `## Open Hooks` section and prints them, keeping decisions-waiting apart from hooks-left-open-on-purpose. *An open question is not a fault.* None is wired into anything — run them by hand after touching names, geography, or a card that exists in both `campaign/` and `cards/`.

**Measure rather than recount.** Set ratios, range splits, mean die and keyword counts are all cheap to compute and expensive to get wrong from memory. For keyword counts specifically, diff against `git show HEAD:rules/card-glossary.md` rather than recounting from scratch — the glossary excludes negations ("cannot be Resisted" is not a Resist), so a naive grep over-counts.

**Before writing "the only card that…" into a file, check it.** That class of claim has been wrong more than once.
