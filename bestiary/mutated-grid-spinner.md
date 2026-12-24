# Mutated Grid Spinner

*The mini boss of the Spinner Loft in the Sunken Run (`places/capital/the-sunken-run.md`, 14. The Spinner Loft) — **one Grid Spinner the node has changed far more than the rest, and the mother of the brood.** **Drew's, 2026-12-21**: the red spider mini was too big to stand for an ordinary Spinner, so it became a single, rare thing of its own. **The name is a placeholder** — rename freely.*

**Cards:** `cards/wrack-spinner.md` — **the same three cards as a Wrack Spinner or a Grid Spinner** *(Drew, 2026-12-21: kept the same for simplicity).*

**Mini:** **Drew's red spider** (`bestiary/minis/README.md`, `red-spider.jpg`) — *it towers over the party's minis, which is the point.*

**Mind 4 / Body 7 / Soul 5 — HP 50** *(custom boss pool; the formula gives 37)*
**Creature Threat Rating:** 16

**Deck (16 — 4 Blue / 7 Red / 5 Green), run from blanks only:** every Blue is WEB LINE, every Red is SPINE LEG, every Green is CEILING WALK (`cards/wrack-spinner.md`). *Hand of 4.*

*Seven SPINE LEGs at Body 7 is the thing to fear* — **a melee hit of 7 + d4.** *It starts high in the web in the Backline, spitting; CEILING WALK is how it comes down.*

---

## Traits

**Trait — Live Web.** **While it or any of its brood is up, anyone Rooted takes 2 at the start of each of their turns — unpreventable.** *One Spinner or ten, it's 2.* **Rubber stops it** — *anyone in Weaver's gloves or Custodian waders isn't hurt* (`items/sunken-run-items.md`, Gear without a slot). *The same Trait as a Grid Spinner's* (`bestiary/grid-spinner.md`).

**Trait — The Egg Sac.** **A sac the size of a barrel hangs at the front of its web, low over the floor — an Object in the Frontline with 20 HP** (`rules/combat.md`, Objects): *no turn, no cards, hit automatically.*

- **The fight starts with one hatchling out.**
- **At the start of every round after the first, another hatches** — *its token goes in right after the Spinner's* (`rules/combat.md`, Initiative, Joining and leaving).
- **Break the sac and nothing more hatches.** *No cap, and no timer — the sac is the clock.*
- **The sac doesn't keep the fight going.** *An Object never counts for whether a side is still standing* — **once the Spinner and every hatchling are down, the fight is over**, and the sac is just a thing to break.
- **Left whole, it hatches anyway, slowly**, *and the brood grows into Grid Spinners out in the Run* (`bestiary/grid-spinner.md`) — **what comes back to punish the party later** *(Drew, 2026-12-21).* *Where and when they turn up is the GM's.*

*All Traits, not Passives — no Action, never played, no die* (`rules/character-creation.md`, Passives and Traits).

### A hatchling

**Mind 1 / Body 1 / Soul 1 — HP 6** · **Creature Threat Rating:** 3
**Deck (3 — 1 Blue / 1 Red / 1 Green):** WEB LINE *(blue)* · SPINE LEG *(red)* · CEILING WALK *(green)*

*From `cards/wrack-spinner.md`. Hand of 1.* **Joins in the Backline.**

*Fresh out of the sac — pale, wet, the size of a cat, and already spitting.* **Hatchlings are tiny on purpose** *(Drew, 2026-12-21)*: **the ones that get away grow into Grid Spinners**, and that's the regular sheet. *Use the Grid Spinner marker cards for them, or any small token.*

---

## What It Looks Like

**A Grid Spinner the size of a pony.** *Rust-red gone to dark blood, a spined back, white hooked claws at the end of every leg, and purple bruising up the joints where the current has got in.* **A cluster of yellow eyes** — *the brood's went violet; its didn't, and nobody knows why.* **The web around it hums lower than the rest**, *a note in the chest rather than the teeth.*

**It sits over the node like a hen.** *The sac hangs below it, swollen and veined with the same purple, and it twitches.*

**Why it's this big is the node** — *suggested, not set: it took the current for longer than any of the others, or it was the first.* **It is rare** *(Drew, 2026-12-21)* — **one, here, at a node; not something the party meets again in every web.**

## How It Fights

- **It spits from the web and lets the brood do the work.** *WEB LINE roots and counts toward the water; Live Web turns every Rooted into 2 a turn.*
- **Get it to the Frontline and it's worse, not better.** *SPINE LEG at Body 7 hits as hard as a Hauler's BREAKER CLAW* (`cards/wrack-hauler.md`), **and leaves you Vulnerable.**
- **The sac is the fight.** **Break it first and it's a hard mini boss; leave it and it's a swarm.** *A party that goes for it once the first one hatches is in good shape. A party that goes for the big one first, or never touches the sac, loses about one fight in three* — **see How Hard.**
- **The current feeds it, as it does the brood** *(Drew, 2026-12-20)*. **Drag a live cable into the web and it heals 1d6** — *and so does every hatchling.*
- **Tearing the web off the cables** *(anyone in rubber, an Action)* **stops Live Web** (`places/capital/the-sunken-run.md`, 14). *It's worth about four points to a party that breaks the sac after the first hatch, and about twelve to one that goes for the Spinner first. The sac still matters more.*

## How Hard

*Tested against the party as it stands now — their own cards, Passives and gear, 1,000 fights a row (re-measured 2026-12-24, after the simulator's repairs; `combat-simulations/fights.py`). **A rough guide. This table usually beats these numbers, but anything the page says wasn't tested could make the fight harder.***

| How they play it | Party wins | Party HP left, of 63 | Downs | Hatchlings out, all told |
|---|---|---|---|---|
| **Break the sac at once** | ~99% | ~45 | 0.5 | ~1 |
| **Hit the Spinner in round 1, then the sac once one hatches** — *the likely table* | ~94% | ~37 | 0.9 | ~2 |
| **Kill the Spinner first, then the sac** | ~70% | ~23 | 1.8 | ~5 |
| **Never touch the sac** | ~64% | ~28 | 1.7 | ~6 |

**The Spinner alone is easy** *(~100%, ~52 HP left)* — **it's a big pile of HP that mostly spits.** **The brood is the threat, and the sac is the answer.** *Make the sac obvious: describe the first hatching loudly.*

**Code and Caine alone** *(if Kevin can't come)*: **~60% breaking the sac at once, ~40% if they switch to it after the first hatch, ~10% if they kill the Spinner first, and ~6% if they never touch it.** *A 50-HP boss is a fight for three.*

*Three generic characters on random cards: ~88%, ~69%, ~42% and ~37%.*

## For Kevin's kitchen — hints, not effects

- **The egg sac** — *a broken sac is a mass of pale eggs the size of peas, a violet speck at the heart of each.* **They stay warm for hours and buzz faintly against the teeth.** *Whatever's in them hasn't decided what it is yet.*
- **Its silk** — *as the brood's, but heavier: it hums low, and a strand of it holds a charge long enough to make a hand jump.*

---

## Related Documents

- `bestiary/grid-spinner.md` — the brood, grown
- `bestiary/wrack-spinner.md` — what they all were
- `places/capital/the-sunken-run.md` — the Spinner Loft and the Weaver node
- `rules/combat.md` — Objects; Joining and leaving
- `items/sunken-run-items.md` — the gloves, the waders, Runner's vinegar
