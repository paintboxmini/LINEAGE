# Cards

Cards are the primary language of Tales Untold.

In combat, you don't declare an action and roll — you play a card. The card tells you what you're attempting, how hard it hits, and what happens when it lands or fails. Your hand is your tactical options. Your deck is your character in motion.

What each field on a card means, "Attacker"/"Defender" vs. "Target," and a full worked example: `rules/combat.md`, Reading a Card.

---

## The Die Is the Card's Personality

When you look at a hand of cards, the dice tell you who you are right now.

A hand full of d8s is a brawler who hits hard and moves with purpose.
A d10 is a fourth tier and a Red one — four cards in the game carry it, and each pays for it somewhere else on its own text.
A hand full of d4s is a strategist watching for the moment everything opens up.
A hand full of d6s is someone threading the gap between the two.

Your deck is not just mechanics. It's how your character thinks.

---

## What Each Colour Tends Toward

General conventions, not laws. A card that breaks one for a good reason is fine; a colour that breaks its own convention constantly has stopped meaning anything.

- **Red — self-buffs and raw damage.** The biggest dice live here.
- **Blue — enemy control.** Debuffs, repositioning them, taking their options away.
- **Green — flexibility and support.** Healing, allies, movement, adaptability.

### Why Red has the biggest dice — range pays for them

**The die is bought with range, and each colour spends its range budget differently.** That is the whole of it, and it means the damage spread between colours is a *consequence* of their range identity rather than a thumb on the scale for Red.

- **Red is the most restricted**, so it is paid the most.
- **Blue sits in the middle** — Ranged is a real restriction, but a softer one than Melee.
- **Green is the most flexible**, so it is paid the least. Both-range is the default, and the default die is small.

*Re-measured 2026-12-26 across all 166 colour-list cards.*

| Colour | Melee | Ranged | Both | mean die |
|---|---|---|---|---|
| **Red** | 52% | 16% | 31% | **6.30** |
| **Blue** | 27% | 61% | 12% | **5.29** |
| **Green** | 15% | 30% | 56% | **5.00** |

**And restriction really is the driver, not colour.** Ignore colour entirely and sort the same cards by range alone: **Melee d6.48, Ranged d5.33, Both d4.91.** The ordering is the same one, and it holds *inside* each colour as well — Red runs d7.06 Melee against d5.16 Both, Blue d5.57 against d4.33, Green d5.75 against d4.87.

<!-- print:skip-start -->
*Six days on from the first measurement, three numbers moved and all three are Green: Both 56% → 55%, Green's mean die 5.04 → 5.02, and Green Both d4.93 → d4.90. **That is one card.** SEED was Green, Both, d6 and left the core pool on 2026-09-20 to become Chris's (`cards/chris.md`), which drops a card from the band and pulls its mean down. Everything else is identical to the digit.*

*And on 2026-10-05 three moved again, all Green, all one card: **QUICKEN dropped from d6 to d4** (Drew). Green's mean die 5.02 → 4.98, Green Both d4.90 → d4.83, and Both across every colour d4.91 → d4.87.* ***Undone 2026-11-05: QUICKEN is d6 again** (Drew) — the printed card at the table was never changed — so all three numbers are back where they were.*

*Re-measured 2026-12-23, when **CLOSE IN went from Melee to Both** (Drew). As Melee its Effect could never fire: Melee only reaches someone already in the Frontline, and a Rushdown only closes on someone in the Backline (`rules/combat.md`, Rushdown). The other small moves are three cards that joined the lists since November.*

*Re-measured 2026-12-26, when **RETALIATE went from d8 and Thorns 4 to d10 and Thorns 2** (Drew: Thorns 4 was too much). Red's mean die 6.26 → 6.30, Red Melee d7.00 → d7.06, and Melee across every colour d6.44 → d6.48.*

***This table cannot be cited from elsewhere, because it prints.*** It is in the play reference players read at the table (`printing/generate-rules-pdf.py`), so a pointer to a regenerated file would be a pointer to nothing on paper. **It is the one set of measured numbers in this repo that has to be re-measured by hand when the pool moves** — the card counts do not, and live in `printing/manifest.txt`. Re-measure it whenever a card enters or leaves the core lists.*
<!-- print:skip-end -->

**What this is for.** It tells you what a new card should cost before you argue about it: a Both-range card wants a small die whatever colour it is, and a Melee card has already paid for a big one. It also tells a player something real at character creation — **a Mind- or Soul-primary character drafts from a smaller-dice pool than a Body-primary one**, by roughly half a point of expected damage per card, and is being paid for it in reach and flexibility rather than shortchanged.

**Red Melee runs a full die step above Blue Melee and Green Melee** — 7.06 against 5.57 and 5.75 — and that part is deliberate rather than drift. **Each colour's stat is paid in a different currency**, and Red's is damage: Body buys the damage *and* the HP, Mind buys hand size, Soul buys initiative. Red buys a little more with range than the other two because damage is the thing Red is for.

*That premium was set when Body was a ×3 multiplier on HP rather than ×4, so it is fair to ask whether the damage gap should have closed when the HP weight went up. **It was measured on 2026-09-19 and the answer is no.** With Passives in play the three colours finish within 1.4 points of each other over 750 duels — the economy is already balanced, the ×3 → ×4 change moved the colours under two points against each other, and softening Red's dice moves nothing at all. `combat-simulations/README.md`, What Passives are actually for.*

### Why Green has the broadest names — initiative decays

**Green's names cover far more ground than Red's.** Read each seated name as an *aim* rather than a subject (`rules/resolution.md`, Advantage & Disadvantage) and count how many attempts could share it. Across the 84 seated cards, 28 in each colour:

| Colour | wide aim | moderate | narrow |
|---|---|---|---|
| **Red** | **1** | 15 | 12 |
| **Blue** | **7** | 10 | 11 |
| **Green** | **14** | 6 | 8 |

<!-- print:skip-start -->
*Read by hand on 2026-09-27. Where an individual name sits is a judgment call and a different reader would move a card or two between bands — the size of the gap is not in question.*

*And two cards moved the same day.* **UNBROKEN and WEATHERED were read as moderate until states were confirmed as bringable names** (The Name Is Half the Card, below: the test is whether the character can bring it). *A state travels to any attempt where it is what you have*, so both are wide and **Red's count is 3 rather than 1**, with Green's 15 once UNTOUCHED moves with them. The table above is left at the first reading with this note under it rather than rewritten, because the correction is the more useful thing to keep. **The spread is unchanged in character.**
<!-- print:skip-end -->

**Part of it is vocabulary.** Red's names are physical actions — PUSH, PULL, GRAPPLE, SHATTER, SLIP THE BLADE — and a physical action is exactly what it says and nothing more. Green's are states and intentions — RELEASE, INSTINCT, PATIENCE, OPENING, FLOW — and an intention is an aim by construction. **Soul concepts mostly do not have narrow names available.**

**But the reason to keep it is initiative.** Soul buys initiative (above), and **initiative is worth the most in a short fight and very little in a long one** — going first decides things when everybody gets two turns and barely registers when everybody gets six. *So Soul's headline payment is front-loaded, and it decays exactly as the campaign's fights get longer.*

**Name breadth is what Green still holds when its speed stops paying**, and unlike initiative it does not decay: a wide name is worth the same in session forty as in session one, because the discard is spent outside combat where turn order does not exist. **So the spread above is a curve, not a gap** — Green is paid early in initiative and late in reach, and the two hand over somewhere in the middle of a campaign.

**What that means when writing a Green card.** A broad Green name is not an accident waiting to be corrected. **It is the colour's late half, and narrowing it takes away something the dice were never paying for.** Use a narrow name when the card's fiction genuinely is narrow — don't reach for one to make a Green card feel priced.

<!-- print:skip-start -->
*Drew's read, 2026-09-27, and it answered a question no sweep could: **nothing that counts damage or win rates can see the value of a name**, so every measurement this repo runs will report this spread as free. It is the clearest case so far of the balance living somewhere the engine cannot look.*
<!-- print:skip-end -->

**Some keywords scale by colour rather than by die and range.** Thorns is the clearest: it is retaliation damage, so it belongs to Body, and the number is set by the card's colour — **Green 2, Blue 3, Red 4** — regardless of die or range. This is a game-wide rule, not a core-set one: creature signature cards follow the same ladder.

Two cards sit off that on purpose. **BRISTLE** is Green at 3: both its halves do nothing but grant Thorns, and it is Melee-only, so it buys the extra point with the range restriction and with having no second effect — CONFRONT, the other Green melee Thorns card, sits at the base 2 because it spends its defence half on Counter Attack instead. **PAIN IS FUEL** is Red at 2: it re-grants every time you are damaged, for the whole combat, and Thorns stacks additively, so a flat 4 there would be a different card. *It was Anchored until 2026-10-05; Drew took that off, since being hit first is already the condition it pays on.*

**The ladder is retired as of 2026-09-17.** Drew called it that morning: a rule described as game-wide, already carrying two named exceptions out of the handful of cards using it, is on its way to not being a rule. By the end of the day it had failed in both directions.

| Colour | Ladder said | What the cards actually do |
|--------|-------------|----------------------------|
| Green | 2 | CONFRONT 2 — and BRISTLE at 3 |
| Blue | 3 | **nothing.** RETORT was Blue's only Thorns card, and it dropped Thorns entirely |
| Red | 4 | RETALIATE 2 *(4 until 2026-12-26)*, SHATTER 3, PAIN IS FUEL 2 |

Red was the colour the ladder anchored, and not one of the three sits on its number. Blue has none at all, and BRAMBLE — the card that existed to be Green's rung and did nothing else — was cut on 2026-09-18 once the ladder stopped justifying it — which is the outcome the colour conventions above should have predicted from the start: **Thorns is retaliation damage, so it belongs to Body, and Blue was only ever holding it because a ladder said every colour needed a rung.** Price Thorns per card, on the die and the range, the way everything else is priced.

BRISTLE at 3 was once a strict dominance against RETORT, which read "Gain Thorns 3" at a smaller die and a freer range. RETORT's defence half became Weak on 2026-09-08, and on 2026-09-17 its attack half dropped Thorns for Vulnerable — the card does what Blue does now, taking an enemy's options away rather than mirroring a Green card in another colour. That is the lesson worth keeping: two cards can share a keyword and a number as long as they aren't the same card, and a card that has to be argued into its colour probably belongs in a different one.

The crossovers are deliberate and worth keeping: Red still body-blocks for the party, Blue still helps allies, Green can still focus damage down. A colour with no exceptions is a colour nobody has to think about.

**Effect strength is paid for in the die, and in Range.** Where the same effect appears in more than one colour, the pool prices it: OPEN GUARD, MARKED, and OPENING all apply Vulnerable, at d8/Melee, d6/Ranged, and d4/Both. UNBROKEN, LAST RESORT, and UNTOUCHED are the same trade on Immunity. Read those ladders before setting a new card's die — the pool has already decided what that effect costs.

### The Attack line

**The Attack line can carry more than the die.** Most cards read `Body + d8` and stop there, but the line legitimately holds anything that changes the roll or is paid to make it: a conditional bonus die (RHYTHM BREAK's `+1d6` against someone who moved, TRACE's `+2d6`, PIECE TOGETHER's discard-for-`+1d6`), a second hit (TWIN STRIKE's `Soul + d4, twice`; `rules/combat.md`, An attack that hits twice), or an HP cost (REPAY's `Pay 3 HP`). OVERCOMMIT puts a whole status there — `Gain Vulnerable` — which stretches the convention furthest.

**REPAY's HP and OVERCOMMIT's Vulnerable are both prices, and you pay them when the card is revealed, whether the attack wins or loses** *(OVERCOMMIT: Drew, 2026-12-24)*.

This matters when reviewing: a card's power is not readable from its Effect lines alone, and a summary that lists only die, range and effects will show TWIN STRIKE as a plain d4 and RHYTHM BREAK as a d8 with nothing on offence. Both readings are wrong. Read the Attack line.

---

## The Oracle Deck

The starting Oracle deck is where a player learns what the game is, so it is deliberately narrower than the card pool it draws from. **Nothing in it reaches into an enemy's hand, deck, or stats directly.** Specifically, no Oracle card may:

- reveal or look at an enemy's hand
- force an enemy to discard
- insert status cards into an enemy's hand, deck, or discard
- manipulate an enemy's deck
- reduce an enemy's stats
- apply Sealed
- cost an enemy a whole attack or a whole defence, however it is worded, with one exception (below)

**Losing a whole attack or a whole defence is the one near-total ban, and it is written against the effect, not the keyword.** That swing is bigger than anything else on this list and not something a starting deck should hand out four times over. Red keeps exactly one card that reaches it — OFF BALANCE, which applies Staggered on a clean win only, so it has to be earned rather than traded for.

**Initiative Shift is not this, and the difference is the whole reason it is a separate mechanic.** A negative shift puts more people in front of you; it does not take your turn away. The turn still arrives, later, and everyone can see exactly when by looking at the wheel. Staggered deletes an instance outright, silently, and there is nothing to read off the table about when it stops mattering. So a card that pushes an enemy back in the order is board control like positioning or targeting, and belongs in a starting deck; a card that costs them the attack itself does not. Carved out deliberately on 2026-09-18 — RETALIATE, DOUBLE DOWN and INTERRUPT are all seated and all push the attacker back, and reading the ban to cover them would have cut three cards for doing the thing initiative is for.

**Staggered is the usual wording, and it is not the only one.** "Cannot defend until your next turn," "the attacker cannot defend next time you attack them," "skip your next attack" — all of it lands in the same place and all of it is barred. This was written against the keyword until 2026-09-17, and ABANDON sat in the gap for eleven days doing exactly what Staggered does with the word left off (`experimental/archives/cut-cards.md`). When you are checking a card against this rule, ask what the target loses, not which word the card used.

Acting on **your own** hand and deck is fine — drawing, discarding to pay a cost, Scry on your own deck. So is control that operates on the board rather than on someone's resources: statuses, positioning, initiative, targeting restrictions, removing buffs an enemy already has. The line is between changing the situation and going through their possessions.

**Exiling an enemy's card is deck manipulation, not board control.** This one is easy to seat by mistake, and was: a card they have played looks like it is already spent, but it is on its way to their discard, and their discard reshuffles into their deck. Exiling it shrinks what they draw from for the rest of the fight. FORGET and FRACTURE both do this and both are barred — FORGET was seated in the expansion for nine days before anyone caught it, and the rewrite that was supposed to make it legal only copied the illegal half onto the other side.

Cards excluded by this rule are still perfectly good cards; they belong in creature decks, character decks, and later Oracle additions. The list lives in `printing/generate-cards.py`'s `SETS`, with the same rule restated above it.

**Legal is not the same as early.** This rule bars what a starting deck may never do; it does not settle whether a legal card is right for players still learning the reveal. The cards cleared for a first campaign, the screen they were cleared against, and the ones that failed it are in `rules/early-campaign-cards.md`.

### A card that needs terrain belongs to whoever picks it

*Added 2026-09-26, off CORNER.* **A card whose fiction only makes sense in a particular kind of place is not a starting card, however clean its mechanics are.** You cannot corner somebody in a field. CORNER read `Neither you nor the defender may change position until your next turn` — nothing in that text mentions a wall, and it needs one anyway, because the *fantasy* is a wall and without one the card is a player asserting an architecture the fight does not have.

**The test is who chooses the ground, and the party never does.** A player drafts a deck and then gets handed a dock, a clearing, a market, a corridor — whatever the session is about. **A creature is written into its own habitat**, so a card that needs a corridor is always on for the thing that lives in the corridor and picks its fights there. CORNER is the Minotaur's now (`cards/minotaur-coil.md`, `bestiary/minotaur.md`) — same text, same die, a creature that fights in corridors by choice and never in chambers.

**This is a bar on the fiction, not on the mechanics**, which makes it the one screen a reading of the card text alone will miss. *Checked across all three colour lists and the colourless three on 2026-09-26: CORNER was the only card that failed it.* CLIMB comes closest and passes — the name and the flavour are about high ground, but the card is `Move to the Backline. Anchored` and asks nothing of the room.

**The disposition is different from a tier move, and that matters.** The middle tier means *later* — a card a table meets when it is ready (`cards/tiers/README.md`). This says *not a player card at all*, and it sends the card to a stat block instead of to a list. **SEED was the first one out on these terms** and went to a character rather than a creature (`cards/chris.md`); CORNER is the second, and the first to go to the bestiary.

**The deck comes in two sets, 63 cards then 21.** The original prints as `oracle`; the expansion prints separately as `oracle-expansion`, so a review pass over the newer cards doesn't mean re-reading the older ones. They are one deck — the split is for reading, not for play. The expansion holds each colour's range identity at the same ratio (4/2/1 against the first set's 12/6/3), and the content rule above applies to both without exception.

<!-- print:skip-start -->
**The expansion was drawn from the core lists, not written fresh.** Anything the deck is short of should be answered from the bench first — the pool holds well over a hundred cards nobody has seated, and a card that already exists has already been priced against its neighbours. Where a bench card was barred by the content rule but was otherwise the right answer, the fix was to rebalance that card rather than invent around it: four were reworked for it, which is recorded above the set in `printing/generate-cards.py` — and one of the four, FORGET, turned out not to be qualifiable, because the half it was rewritten to copy broke the rule too. Writing new cards is the last resort, for a gap the pool genuinely cannot fill.
<!-- print:skip-end -->

<!-- print:skip-start -->
Twenty-one cards were written on 2026-09-08 as an expansion, before the bench-first rule above existed, and they were kept because they are good cards, not because the deck needed them. **Ten of the twenty-one are now seated** — PROVOKE moved Green → Red on 2026-09-09 and took a Red slot in the expansion; CHANNEL, CONFRONT and CORNER followed on 2026-09-17; and when seven cards left the Oracle 63 later that same day the replacements came out of this batch too, HAMMER into Red ranged (renamed SHATTER the same day), DISSECT into Blue ranged, and HARMONIZE, STIR and SHELTER into Green. HARMONIZE lasted a day; ALIGN and SEED hold those Green seats now. CLEAVE took CHARGE's place on 2026-12-23. That is the bench-first rule doing its job: the pool had already priced these against their neighbours, so filling seven seats took no new cards at all.
<!-- print:skip-end -->

<!-- print:skip-start -->
Eight more still sit as bench — MAUL, SKEWER, SHOULDER, EXPEND and ANCHOR in Red; DECODE and REDIRECT in Blue; ENTREAT in Green — and three failed the early-campaign screen (UNRAVEL, PROBE and INVERT, in `cards/tiers/middle.md`). Of the shapes the batch carried that the pool had never held, INVERT's Effect-cancelling is the one now barred from a starting deck; CHANNEL's three-way choice and CONFRONT's Green Counter Attack are both seated. **CORNER's mutual position lock held a seat for nine days and left the player pool entirely on 2026-09-26** — it is the Minotaur's card now (A card that needs terrain belongs to whoever picks it, above), and **THINK TWICE** was written for the Blue melee seat it vacated.
<!-- print:skip-end -->

---

## The Name Is Half the Card

A card's name carries as much weight as its Effect line, because the name is what a player spends outside combat. Discarding a card for Advantage asks the table whether its *name* plausibly supports what you're attempting (`rules/resolution.md`, Advantage & Disadvantage) — so a name is a promise about the kinds of noncombat problems that card can help solve.

Two consequences when writing or reworking a card:

- **A broad name is a stronger card**, whatever its Effect line says, because it applies to more attempts. FOCUS supports nearly anything requiring concentration; CARD TRICK supports card tricks. Breadth is real power, so weigh it the way you weigh a die size — a wide name on top of a strong Effect is a card that does two jobs. That cuts the other way too: a deliberately narrow name is a fair place to pay for an unusually good Effect.
- **Wide is not the same as unbounded, and the difference is whether the name can be argued with.** A good broad name covers a whole category of attempt *and still says plainly when it does not apply.* FOCUS supports anything needing concentration and nothing needing charm — that second half is what makes it a card rather than a blank cheque. **THINK TWICE** *(2026-09-26)* is the same shape: it carries any attempt that turns on hesitating, reconsidering, checking yourself before you commit — a held tongue, a second read of a contract, a step not taken — and it carries none of the rest, because *"I thought twice"* is not an argument for lifting a portcullis. **The test is whether a player can stretch the name over an attempt the table would not otherwise have granted.** A name that stretches isn't broad, it is unpriced, and the Effect line has stopped paying for anything.

  *And breadth is measured in aims, not in subjects.* **A name is read as the thing a character is trying to make happen**, so its reach is every attempt that shares that intent rather than every attempt about that topic (`rules/resolution.md`, Advantage & Disadvantage). THINK TWICE covers any attempt to make somebody reconsider — a threat, a bluff, a silence held too long — whether or not the words are ever said. **That is a wide card, and the die and the Effect are what pay for it**: if it turns out too good, the lever is the Effect line, never the name (Name breadth in `rules/early-campaign-cards.md`: do not rename a card into disguise). *A speakable name is a useful tell that a name is an aim rather than a subject* — WAIT, GUARD and RELEASE all are, which is why each reaches further than it looks.

- **The test is whether the character can bring it** *(2026-09-27)*. A name works on a discard when it is something the character **has, is, or does** — an act, an intention, a habit, a faculty, or **a state they are in.** *States and experiences are entirely valid names, and often the best ones, because a state travels.* **UNBROKEN, discarded to hold a boulder off an old woman, is exactly right**: the character has not broken yet, so they do not break now. INSTINCT for a call made on the gut, WEATHERED for a march that should have finished them — all of it lands, because each one is something carried into the attempt.

  **What fails is a name nobody possesses.** GAMBLER'S RUIN was the theorem — bet long enough against a deeper purse and you go broke — *a verdict on how a sequence resolves, held by nobody and performed by nobody.* There is no version of a character bringing eventual insolvency to a boulder. It is **GAMBLER'S FOLLY** now: a folly is a choice, and a choice is something a person makes. Same card, same exploding dice, and the name is attached to somebody at last.

  <!-- print:skip-start -->
  *An earlier pass the same day called this act-versus-outcome and flagged UNBROKEN, WEATHERED and UNTOUCHED as leaning the wrong way. **They do not, and the rule was the thing that was wrong.** A state is not an outcome — it is what the character walks in carrying. Corrected on Drew's boulder case, which is a cleaner test than the rule it replaced.*
  <!-- print:skip-end -->

- **Two words beat one more often than they look like they should.** 26 of the 84 seated names are phrases rather than single words. A phrase carries **an act and a stance at once** — THINK TWICE, DOUBLE DOWN, PIECE TOGETHER, LEVEL THE FIELD — so it hands a player a picture to point at *and* a line to say, where a single verb hands them only a category to argue from. *It is not about breadth: SLIP THE BLADE and FIELD MEDICINE are phrases and both are narrow.* **It is that a phrase is easier to play**, and that is where the interesting table results come from (`rules/resolution.md`, Advantage & Disadvantage). **Reach for two words when one is doing the job but doing it flatly.**

- **Renaming a card changes what it can do out of combat**, not just how it reads. Check that the new name still covers the same ground, and that nothing else already holds it — duplicate names break the print pipeline's by-name lookups, which is exactly how the Red and Green BRACE collided (`experimental/archives/cut-cards.md`).

<!-- print:skip-start -->
**Worked example, 2026-09-17.** A card named ALIGN did Scry 2 and checked whether the two matched — nothing about that is alignment, so the word was doing no work where it sat. That card is MATCHED PAIR now, which is what it always was, and ALIGN names a new Green bench card about allies lined up two ways at once, by position and by the initiative order. Freeing a name is worth doing when the name is better than the card wearing it.
<!-- print:skip-end -->

A working vocabulary to name from, sorted by colour and by mechanic, with names already used by a card struck out of it: `experimental/card-name-verbs.md`.

---

## Card Glossary

Short versions for reading cards. `rules/card-glossary.md` is canonical for keywords like the one below; `rules/combat.md` is canonical for Range and Ongoing Effects.

**Scry X** — Look at the top X cards of a deck (your own unless the card targets another). Place each on top, on the bottom, or into the discard pile, in any order.

---

## Deck Building

**Deck size is total stats, for everyone.** Body + Mind + Soul, player and creature alike — 9 for a starting character, and it moves only when a stat does. A player's cards past that maximum sit in their card bank and swap in at advancement (`rules/character-creation.md`, Advancement); a creature simply never has more than its stats allow.

**Player decks — the stat-matching heuristic.** A solid default: the number of cards of each color matches the corresponding stat. Mind 4 / Body 2 / Soul 3 → 4 Blue, 2 Red, 3 Green. The deck's color weight mirrors who the character is — and since damage runs off the matching stat, it keeps every card in the deck pulling at full strength. A heuristic, not a law: drafting through the Oracle (see `rules/character-creation.md`, Advancement) can and should bend it.

### Off-ratio decks

**Making an off-ratio deck work is the player's to figure out** *(Drew, 2026-12-22)*. **Traits, equipment and what particular cards do can all be played together** to make up for an unusual mix of colours. **Nothing compensates you automatically, and an off-ratio deck isn't promised to be as strong as a matched one.** *Finding the combination that works is part of the strategy.*

**What it has to overcome:** damage runs off the matching stat, so a card in a colour you're weak in hits for less.

**Trading cards.** Cards change hands at the Underground Bazaar and effectively nowhere else (`places/capital/underground-bazaar.md`, The Card Economy). Selling is always possible and permanent; buying is rare, is paid for in cards, memories, or secrets rather than coin, and adds to what you hold rather than swapping into the deck — at the size cap that means the bought card lands in the bank until an advancement makes room for it. Everywhere else in the world a card is earned — from the Oracle, or from whatever taught it.

**Signature cards follow the core set's conventions.** They are written for one stat block, but they are the same object as a core card and are read by the same players: same fields, same keyword vocabulary (numbered where the glossary numbers it), same Thorns ladder, and the same treatment of Range as a real cost. Range especially — a creature whose cards are all Both is a creature that never has to think about position, in a game that spends a third of the Oracle's design space teaching it. Signature cards ran 51% Both until 2026-09-09; they now sit at roughly a third each, leaning Melee because most things that attack you have to reach you first.

**Enemy decks.** Deck size equals the creature's **total stats** — that part is fixed — the same number the player rule caps at, except a creature has no bank and no advancement, so its deck is simply built to that size once and stays there (a few bosses are deliberately built under it; `bestiary/hullback.md` and `bestiary/fermata.md` say so on their own entries) — with each color's count equal to the matching stat (signature cards count toward their color). Build 3 themed signature cards, then fill from the core lists (`cards/red-body.md`, `cards/blue-mind.md`, `cards/green-soul.md`) to reach the stat counts, leaning picks toward the creature's temperament. Enemies draw to hand size (Mind, no minimum) like everyone else.

---

"Allies"/"enemies" in card text never include yourself: `rules/combat.md`, You Are Not Your Own Ally.

<!-- print:skip-start -->
---

## Design notes

### Off-ratio decks

*What pays for an off-ratio deck was listed as an open question in `rules/character-creation.md` until 2026-12-22, when Drew ruled that it's a decision and not a gap: the player works it out from the systems already there.*

**Below is the earlier account, and it's about building creatures.** *It's how a designer can answer an imbalance inside one stat block, not a requirement on a player's deck.*

**The match is optimal because it is static.** Damage runs off the matching stat, so every card off-colour is a card firing at less than full strength — and with nothing else going on, matching is simply the best available answer. *That is exactly what makes it a heuristic worth breaking on purpose.*

**An imbalance has to be bought.** A creature with Body 3 / Mind 3 / Soul 3 running 4 Red / 3 Blue / 2 Green is a worse creature than a matched one unless something in its stat block answers the shape. The interesting versions answer it with a **curve**: the off-ratio deck starts behind and ends ahead, which turns a flat stats question into a tempo one.

*Worked example.* A creature with **Soul 2 and 4 Green cards** carries four cards firing off its worst stat. Give it a trait — **every exchange it wins with a Green card grants +1 Soul for the rest of the combat** — and the deck it could not afford on turn one is the deck it is built around by turn four. The cost is real, it is paid up front, and the creature has to survive long enough to collect.

**The reason to reach for it is not variety.** Everything in the bestiary is currently built to the match, which means every creature in the world is colour-optimal. *A party is not going to be* — players draft under constraint, trade cards, take what a scene gave them. An off-ratio creature with a mechanic paying for it is the only kind whose difficulty comes from what it does rather than from being better-built than the people fighting it.

**Measuring one.** `build_deck` in `combat-simulations/play.py` and `make` in `combat-simulations/encounter_budget.py` both take an explicit `colors` argument for this; without it the stats decide, as before. **A mechanic that is supposed to pay for an imbalance has to be measured against the matched version of the same creature**, or there is no way to know whether it paid.

**Nothing in the bestiary does this yet**, and the first one should be small enough to be wrong cheaply.
<!-- print:skip-end -->
