# Card Keyword Glossary

Canonical definitions for all keywords and status cards used in Tales Untold. When a card uses a keyword, this is the ruling. Card text that contradicts this file should be treated as an error.

**Special Rule** — some cards carry a Special Rule line instead of, or alongside, an Effect and a Defense Effect. It overrides normal resolution exactly as printed on that card.

---

## Keywords

<!-- print:skip-start -->
*The number before each keyword is how many **core** cards use it — the four lists a deck actually builds from (`cards/red-body.md`, `cards/blue-mind.md`, `cards/green-soul.md`, `cards/colorless.md`), **counted 2026-09-09 and a snapshot of that day** — `printing/manifest.txt` holds the current size of those lists. Creature signature cards are deliberately excluded: they are one-offs written for a single stat block, so counting them tells you nothing about how common a keyword is in play. These counts are stripped from the printed packet (`printing/generate-rules-pdf.py`), so they exist for maintenance here and nowhere else.*

*A keyword counts when a card names it in an Attack, Effect, Defense Effect, or Special Rule line, once per card however many times it appears. Conditional references ("if the defender is Rooted") and negations ("cannot be Evaded, Resisted, or affected by Blind" — CERTAIN STRIKE, the only live example) don't count toward the keyword being referenced; those cards are counted under whatever they actually grant instead. CERTAIN STRIKE is the sharp case: since 2026-09-17 its defence half grants Ward rather than Resist, so it counts under Ward and nothing else. Resist, Evade and Blind all appear on the card and none of them count. Case and inflection don't matter — several cards write "unpreventable" in lower case mid-sentence, STEAL says "Exiled" rather than "Exile", and three cards write "Positive Status Effect" singular. Match the word stem, not the glossary header. Debuff sits at 0 on purpose: no card names it, and it exists for Ward's definition to point at.*

*To recount: `python3 combat-simulations/cards.py` loads every card, `core_pool()` in that module is exactly the four lists above, and a word-boundary case-insensitive search of the four text lines reproduces these numbers once the two exclusions above are taken out by hand.*

<!-- print:skip-end -->

**At the table — status-effect tokens.** A card that grants a temporary status — a Debuff or a Positive Status Effect, landing on you, an ally, or a foe — doesn't need a separate physical token. The card *is* the token: set it face-up in front of whoever it's affecting instead of sending it straight to the discard pile, and discard it for real once the effect resolves, triggers, or expires. Same physical technique Ongoing Effects already use (`rules/combat.md`). Not just a bookkeeping convenience: the card is out of its owner's rotation the whole time it's serving as a token — it isn't in their discard pile, so it isn't coming back on a reshuffle either. That's a real cost on whoever cast it, whether the card debuffed a foe or buffed an ally.

**Every status effect ends when the fight ends** *(Drew, 2026-12-26)*. Debuffs and Positive Status Effects both, on anybody, used or not. The cards holding them go to their owners' discard piles. **Status cards stay:** a Wound or an Exhaust is still in your deck until you deal with it (Status Cards, below).

**(6) Counter Attack**
Deal this card's Attack damage back to the attacker, works with effects like deadly.

**(0) Debuff**
Weak, Blind, Vulnerable, Staggered, Rooted, and stat reductions — the six effects Ward can prevent.

**(5) Positive Status Effects**
Evade, Resist, Deadly, Protect, Anchored, Quick, and Immunity. A card that references this term by name (rather than listing them out) means all of these at once.

**(16) Deadly**
The next time you roll attack damage, add an additional d6 to the result. Stacks: each stack applies to one future damage roll, not extra dice on the same roll. 1 stack of Deadly and 1 stack of Weak held at the same time cancel each other out.

**(10) Weak**
The next time you roll attack damage, subtract an additional d6 from the result. Stacks the same way Deadly does: each stack applies to one future damage roll, not extra dice on the same roll. Cancels 1-for-1 with Deadly (above).

**(11) Anchored**
A specific benefit persists as long as you do not change positions, triggering at the start of each of your turns. The card states who it targets — not always yourself: PATIENCE OF STONE heals its own caster, ROOTED OATH buffs a named ally, GRAPPLE holds the defender Rooted. Anchored is about what holding position sustains, not about who it's aimed at. If you move — voluntarily or by an enemy effect — Anchored ends immediately. It also ends immediately if you Collapse.

**Anchored is worth less than it looks, and it should be priced as a discount on an effect rather than a tax on one.** It does not pay on the turn you play it — the first trigger is the start of your *next* turn. Two triggers is roughly what one plain grant of the same effect is worth; three is where it starts being a good deal, and three triggers means the fight has already run four turns or more.

**The cost that gets missed is your own movement, not the enemy's.** Forced movement breaking Anchored is obvious. The quieter one: sit in the Backline playing Ranged and Both cards for a couple of turns and the Melee cards pile up in hand as dead weight — a Melee card can't even be played as a defence unless both combatants are Frontline. Getting any value out of them means moving, which ends the Anchored. Holding position instead means playing around a shrinking set of live options, and if you're leaning on passive cards to stay put, you aren't gaining an extra effect during the turns you're holding either.

*Written down because Anchored reads stronger than it plays, and reviewers keep arriving at "this needs a restriction." It already has three: the delay, the movement, and the hand it strands.*

**(8) Blind**
**Your next attack or block has a 50% chance to miss, and that one roll uses the Blind up** *(Drew, 2026-12-24)*. Whichever you make first — attacking or defending, not attacker-only. Checked once both cards are face up, before Rock-Paper-Scissors and before any Special Rule (`rules/combat.md`, Attack Resolution): roll 1d2, and on a 1, whoever holds it misses. The check always happens if it applies, even when another check in the same exchange already decided the outcome — see the resolution order in `rules/combat.md`.

**An attacker's miss alone** ends the exchange in the defender's favor — the defender auto-wins the resolution, exactly as if the RPS reveal had gone their way, and the attacker's card is discarded. **A defender's miss alone** on their own block resolves exactly like having no legal defense: the attacker wins automatically. **Both missing in the same exchange** is neither of those — it's a Mutual Miss (`rules/combat.md`, Attack Resolution): the attack failed and the attempted block against it also failed, so nobody wins and no Effect or Defense Effect triggers. A defender's Evade succeeding overrides all of this — a clean dodge wins the exchange outright regardless of what either Blind roll says.

**If you never attack or block, it still ends** at the end of your next turn, unless the card specifies otherwise. Taking a hit without blocking doesn't use it up. Blind and Evade are separate checks, and a single exchange rolls every one that applies.

**(13) Evade**
50% chance to dodge an attack declared against you. Checked once the cards are face up — after you've chosen your defense or declined to — before Rock-Paper-Scissors and before any Special Rule (`rules/combat.md`, Attack Resolution) — triggered by being attacked, not by whether the attack would actually land, so it rolls (and a stack is spent) even when the attacker already missed to their own Blind. Roll 1d2 — on a 1, you auto-win the resolution exactly as if the RPS reveal had gone your way: the attacker's card is discarded and its own Effect does not trigger.

Evade stacks. Each stack protects against one attack. Only one Evade triggers per attack — you cannot roll multiple times against the same attack.

**Cover Evade is not this keyword.** Taking cover grants a dodge that rolls the same way but persists instead of being spent, and it takes the place of your stacks while it lasts rather than adding to them (`rules/combat.md`, Positioning → Cover).

**(9) Exile**
Remove a card from play for the rest of combat. It does not go to the discard pile and cannot be retrieved. When combat ends, exiled cards return to their owner's discard.

**A status card that is exiled is destroyed instead** — it never comes back. Exile is the one way to answer a Wound, an Exhaust, or a curse permanently in the middle of a fight.

**(5) Protect**
The next time an ally is attacked, you step in as the defender. You play the block, and the attack resolves against you. *(Drew, 2026-12-26)*

- **Everything on the defending side is yours:** your card, your Evade and Blind, your Armour, Resist and Vulnerable, and your Defense Effect. Whatever the attack does to the defender, it does to you. **The ally plays nothing and uses nothing up.**
- **Your block has to be legal from where you're standing** (`rules/combat.md`, Attack Resolution).
- **Stepping in uses Protect up**, whether or not your block wins.
- **Splash doesn't set it off.** An ally caught by an attack aimed at somebody else, CLEAVE's for example, hasn't been attacked.

**(13) Initiative Shift X**
A positive shift moves the target's token X positions counterclockwise around the wheel (see `rules/combat.md`); a negative shift moves it X positions clockwise.

**With only two tokens on the wheel, it does nothing** — turns simply alternate (`rules/combat.md`, Two on the wheel). The same goes for anything else that rewrites the order, PRIORITY's swap included.

**Sooner and later are measured against when that token's own next turn would have arrived** — not by where it ends up sitting in the ring. Going last is not the same as acting later: a token that has already acted this lap sits exactly where a token that has already acted sits, and waiting a full lap from there is the ordinary cost of having gone.

**Onto the marker's slot is not across it.** A positive shift that lands exactly on the marker's own slot simply lands there — the token moves, everything it passed slides, and no chip is placed. Only a shift with **further to travel than the distance to the marker** has actually crossed, and crossing is what earns the extra turn below.

Initiative Shift always moves the token the full requested distance. Where a shift would run past the end of what the wheel can express, place a chip instead of changing the movement.

**Tracking skips and bonus turns.** Place a skip chip on a token that needs to be skipped; when the marker reaches it, skip its turn and remove the chip. Place a bonus chip on a token that's earned an immediate extra turn instead; take that turn, then remove the chip.

Multiple shifts applied to the same token at once sum into one net shift before it applies. **A combatant shifting itself on its own turn is the exception, and it is not a small one.** They are standing on the marker's slot, so the distance to it is zero and every positive shift would read as a crossing — QUICKEN would be a free extra turn, every time. It is not: nothing carries you past a point you are standing on. Measure it the way this section says to, against when their own next turn would have arrived. Having just acted, that is after everyone else; a shift of X makes it X sooner than that, down to a floor of acting next. No chip, no skip. The mirror case is the one that reads backwards if you are not careful. A combatant on the marker's slot is at position 0, but their **next** turn is a full table away — they have just acted, so everyone else goes before they come round again. Read their slot as their place in the queue and every shift on them comes out inverted.

So measure from where their next turn actually was. **A negative shift of X puts X more turns in front of theirs**, whoever cast it. At a table of four, where a turn normally comes round after three others: -1 is after four, -2 after five, -3 after six. The ring says it in two parts — the token sits X slots along and is passed over once when the marker first reaches it — but what a player needs to know is the first sentence. One more person goes before you for each point.

**It is a later turn, not a lost one**, which is what keeps this clear of the Oracle content rule's ban on costing an enemy a whole attack (`rules/cards.md`). The turn arrives, and the wheel shows exactly when.

At the table this is two motions and they are easy to do by hand: slide the token along, and pass it over the first time the marker reaches it. A big delay at a small table passes it over more than once — at a table of three, a -3 is skipped the first time it comes round and acts again after five others. Every delay is reachable at every table size; there is no case the ring cannot say.

For everyone else, the crossing rule stands. If a positive shift's distance is **greater than the distance to the marker's own slot** — so the token would be carried past the point where it must act now — the target instead receives an immediate extra turn, taken as soon as the currently-resolving turn finishes. The combatant already acting when this happens is not shorted a turn, but doesn't get a second one either: the slide moves them to a new slot, and the marker skips that slot when it reaches it, since they already acted this lap. That skip is specifically compensation for the bonus turn just granted — an ordinary bystander displaced by sliding, with no bonus turn triggering it, simply acts normally when the marker reaches wherever it landed. A negative shift is the mirror case: if its math would let the target act sooner than the marker's normal progression allows, the shift still moves the target's token and slides the wheel in full, but the target's turn is skipped the first time the marker reaches its new slot — it acts normally starting the next lap. Reshifting a token that already carries a pending skip or bonus chip removes the pending chip — the token then resolves normally under the new shift, whatever slot it lands on.

For worked cases covering all of the above, see `rules/initiative-shift-examples.md`.

**(4) Lifesteal**
Heal for half the damage this attack actually dealt to HP, rounded down — after Resist and any other reduction, since that's the amount that landed.

**(24) Resist**
The next time an enemy successfully attacks you, take half damage rounded down. Expires after the next successful attack against you.

Resist stacks. Each stack halves one successful attack; only one stack applies to a given attack. "Resist X" grants X stacks. 1 stack of Resist and 1 stack of Vulnerable (below) held at the same time cancel each other out, checked before either applies.

**(0) Armour X**
Reduce all incoming attack damage by X. It applies to every attack, for the whole fight — it is not consumed and does not expire.

Armour applies **before** Resist and Vulnerable, so a creature with both takes the flat reduction first and the halving second. Unpreventable damage ignores Armour entirely, the same way it ignores every other attack-damage defense. **An attack that hits twice loses X from each hit** (`rules/combat.md`, An attack that hits twice). An attack reduced to 0 still landed: the attacker's Effect resolves normally, it simply has no damage to work with.

**Armour stacks additively into a single value.** Armour 2 and Armour 1 held at once are Armour 3, reducing every attack by 3 for the rest of the fight. This is a different shape of stacking from Resist and Vulnerable: those stack as charges, each spent on one attack. Armour is never spent, so its stacks add up instead of queuing up.

Armour is the system's general-purpose flat damage reduction: it shows up as a creature passive, as the Armor equipment tier's own effect, and on consumables. Anything that says "reduce damage by X" is Armour X.

**(8) Vulnerable**
The next time an enemy successfully attacks you, take 50% more damage, rounded down. Expires after the next successful attack against you — same shape as Resist, opposite direction. A Debuff, removable by Ward. Stacks the same way Resist does: each stack applies to one future successful attack, not a running multiplier. Cancels 1-for-1 with Resist (above) rather than ever applying alongside it.

**(5) Rooted**
The next time you would change position, that movement is cancelled and the Rooted is spent. It is a charge, not a timer — it waits as long as it has to, and it is used up by the first movement it stops, whenever that comes.

**It stops forced movement too, and is spent doing it.** A Pull, a compelled Rushdown, a card that shoves you to the other position — Rooted cancels that just as it cancels your own Move Position, and then it is gone. This is the trade: Rooted is harder to wait out than a timer, and an enemy can strip it by making you move.

Rooted stacks. Each stack cancels one movement.

**Anchored + Rooted.** When an Anchored effect re-applies Rooted to a fixed original target (GRAPPLE — see Anchored, above), that target gains a fresh Rooted charge at the start of each of your turns for as long as you remain Anchored. Moving ends your own Anchored and stops further re-application; it does not spend a Rooted charge the target is already holding.

**Card text.** A card that grants Rooted should say only "gains Rooted" — the rule lives here, not restated on the card.

**(5) Quick**
A banked free Move Position, Rushdown included — spending it is your one free action for the turn (`rules/combat.md`, Turn Structure) and costs nothing from your Action. Holds until spent, however many turns that takes. Stacks: hold as many as you've been granted, spend one per turn.

**(9) Scry X**
Look at the top X cards of a deck. If no target is specified, this applies to your own deck. For each card, choose to place it on top, on the bottom, or into the discard pile — in any order.

**(5) Staggered**
The next time you would attack or defend, that one instance is skipped instead — either you skip attacking on your turn, or an incoming attack goes undefended — whichever comes first. Staggered ends the instant that happens.

**(7) Thorns X**
Deal X damage to any enemy that successfully hits you with a melee attack. Applies after the attack resolves. Persists until end of combat unless the card states otherwise.

**Thorns stacks additively into a single value**, the same way Armour does — Thorns 2 and Thorns 1 held at once are Thorns 3, dealt to every melee attacker for the rest of the fight. Not consumed, so stacks add rather than queue.

**(5) Unpreventable**
Damage that cannot be defended against. It ignores every defense that applies to attack damage — Armour, Resist, and an ally stepping in (Protect) — because those defend only against attacks. Thorns, status damage, and HP costs are unpreventable: they land on their target in full and cannot be reduced or reassigned. The one limit is that nothing takes a standing combatant below 0 HP (`rules/combat.md`, Collapse & Death). Temporary HP still absorbs it, except for HP costs (Temporary HP, below).

**(9) Ward**
Prevent the next Debuff (above) applied to you. Triggers automatically the instant a qualifying Debuff would apply — no declaration required. Expires on use.

**(1) Reveal stats**
**"Reveals their stats" means everything on their sheet except their deck**: Mind, Body, Soul and HP, **and their Skills, Traits and Passives** *(Drew, 2026-10-08)*. **It also reveals the creature's signature cards** *(Drew, 2026-10-09)*: for a simple creature run from a blank deck, the one card it plays for each colour; for anything with its own deck, its signature cards and not the ordinary cards around them. **Obscure blocks all of it** (Obscure, above). *At the table, this is when the GM hands over that creature's Measured page for the party's notes.* STUDY is the core card that does it (`cards/blue-mind.md`); MEASURE does it on Flow (`cards/chris.md`).

**(0) Obscure**
**Nobody can read you.** Enemies cannot look at or manipulate your hand or deck, **and anything that would reveal your stats reveals nothing** *(Drew, 2026-10-09)*. Does not stop status cards being added to your deck. Lasts until the end of combat unless the source says otherwise. *A Duskwick is Obscure permanently, which is why its Measured page in the binder is blank. Granted by NOTHING TO READ (`cards/corrupted-bather.md`) and the Low Lantern (`items/vultures-nest-items.md`); no core card uses it.*

**(0) Flow**
**Flow: X** means: **if the colour of the last card you revealed is different from this card's colour, X.** Attacking or defending, a Passive included — any card you turned face up counts. A turn spent moving reveals nothing and changes nothing; Flow looks at the last card you actually showed. *Defined 2026-10-05 (Drew) so the condition lives here once and each card only says what Flow gets it. **Flow is the name — Chris prefers it** (Drew, 2026-11-08); it went back and forth with Cadence before that.*

**Flow is not FLOW.** There is also a core card named FLOW (`cards/green-soul.md`), and Code holds it. **Whenever card text says Flow, it means this keyword, never that card** — the keyword is written *Flow*, the card's name always *FLOW*. It is a signature keyword for now — Chris's cards are the ones that use it (`cards/chris.md`), which is why the core count is zero.

**(2) Reshuffle** *(Drew, 2026-12-06)*
**When your deck is empty and you would draw, you shuffle your discard pile into a new deck. That is a Reshuffle, and nothing else is.** A Wound or any other card shuffled into your deck does not count, and neither does an effect that tells you to shuffle. *It counts whichever draw empties the deck — the start-of-turn draw, or a card that says "draw" — so drawing is how you get there faster.*

**Cards and gear reward it**: *"whenever you Reshuffle…"*, or *"for each time you have Reshuffled this combat…"* **At the table, keep a die by your deck and turn it up one each time you Reshuffle** — *that is the count.*

**How often it happens without trying:** *at Drew's table, in about half of fights* (Drew, 2026-12-06); *in the simulator, about one fight in three, usually once and late* (2026-12-06). **So a Reshuffle reward is mostly useless taken on its own. It is something to build toward** — *drawing, discarding, and Exiling cards out of your own deck all speed it up.* **Wounds slow it down**: *every one is another card to draw through before the payoff.*

**Keep it to players for now.** *A creature's deck is small — a Wrackclaw holds four cards — so a creature with a Reshuffle reward would trigger it constantly. One that ever gets one wants a much smaller payoff.*

**(4) Immunity**
The next attack damage you would take is reduced to 0. Nothing else about the exchange changes: cards are chosen and revealed as normal, the RPS outcome stands, and the attacker's Effect and any Defense Effect trigger exactly as they otherwise would. Only the damage is negated.

It applies inside the Damage Pipeline (`rules/combat.md`), which has two consequences worth knowing. It protects whoever actually receives the damage, so an attack reassigned onto someone else meets *their* Immunity, not yours. And it does nothing against unpreventable damage — Thorns, status damage, and HP costs were never attack damage to begin with.

One use, spent the moment it actually negates something. An exchange that deals you no damage anyway — you won the reveal — leaves it untouched for the next one. A tie is not one of those: it lands the hit (`rules/combat.md`, Attack Resolution), so it spends the stack.

---

## Stat Change

Not a keyword — a shared mechanic. Some cards change one of your stats for a combat (Sunder drains Mind, Wither drains Body, Erode drains Soul; other cards may raise a stat). A changed stat uses its new value for everything it governs, in real time:

- **Body** — Red-card damage, and max HP at **4 points per point of Body** (down when lost, up when gained) — the heaviest of the three shares by a wide margin, matching the HP formula's own weighting: (4 × Body) + Soul + Mind.
- **Mind** — Blue-card damage; hand size (equal to Mind, **with no minimum** *(2026-09-28)* — a Mind of 0 is a hand of 0, and a combatant holding no cards can neither attack nor defend with one, though a player's Passives still play; changes the moment the stat does, and a hand already above the new, lower size is not discarded down, it simply can't draw back up until it naturally falls below the cap); and max HP at **1 point per point of Mind**.
- **Soul** — Green-card damage; initiative (1d6 + Soul, applied to rolls made after the change); and max HP at **1 point per point of Soul**.

**All three stats touch max HP** *(changed 2026-08-06 to match the HP formula's own three-stat shape — Body at 4×, Mind and Soul at 1× each; previously Body was the only stat that did. Body's multiplier went from 3× to 4× on 2026-09-06, widening the HP spread so Body carries more of it.)*. If a loss puts your current HP above the new maximum, current HP falls to the maximum; if your maximum reaches 0 you Collapse. Increasing max HP does not increase current HP.

A stat change lasts for the combat unless a card says otherwise, then the stat — and any max HP, hand size, or initiative it moved — returns to normal. This applies to every current and future stat-changing card; the card only states the stat and amount.

---

## Temporary HP

**Temporary HP absorbs damage before your regular HP does** *(Drew, 2026-12-22)*. Not a keyword — a shared mechanic, granted by things like Rusted Armor (`items/turnroot-weald-items.md`).

- **Armour comes first.** Armour and every other reduction apply to an attack before the damage reaches temporary HP (`rules/combat.md`, Damage Pipeline).
- **Unpreventable damage uses it up** like any other damage: Thorns and status damage included.
- **It can't pay an HP cost.** Those come out of your regular HP (Paying HP, below).
- **Once it's gone, it's gone.** It can't be healed or replenished.
- **It stacks.** 5 temporary HP and 1 more is 6.

---

## Paying HP

**You can't pay HP you don't have** *(Drew, 2026-12-22)*. With 2 HP, you can't pay 3. Not a keyword — a shared mechanic, for anything that says *Pay X HP*.

- **If you can't pay, you don't get what it buys.** A card with the cost on its Attack line can't be played as an attack, and an Effect or Defense Effect that starts with one does nothing.
- **If you choose the amount**, as on SHARED BURDEN, you can only choose what you have.
- **It comes out of regular HP**, never temporary HP.
- **Paying your last HP is allowed**, and you Collapse (`rules/combat.md`, Collapse & Death).

---

## Status Cards

Status cards are placed into decks as consequences. They cannot be played. They must be managed.

**Once a status card leaves you, it never comes back to you** *(Drew, 2026-12-06)*. **Removed is removed, even when the removal was meant to be temporary.** *Most cards come back — an Exiled card returns to its owner's discard when combat ends, and a card swapped to an opponent goes home at the end of the fight. A status card does neither.* **Exile already worked this way** (Exile, above: an exiled status card is destroyed), **and this extends it to every way a status card can leave**: *swapped, stolen, passed on.* **If it went to someone else, it is theirs now; if it went nowhere, it is gone.**

---

### WOUND
*Status — Colorless*
Cannot be played. It stays in your hand and occupies a card slot — a Wound does not leave on its own.
In combat, use your action to destroy 1 Wound from your hand.
Once per short rest, destroy 1 Wound from your hand, discard pile, or deck. Short rests chain (`rules/resting.md`), so clearing several Wounds in one sitting costs time, not repetition.
On a long rest, all Wounds are destroyed.

---

### EXHAUST
*Status — Colorless*
Cannot be played. It occupies a card slot while in your hand, and an Exhaust does not leave on its own.
Where it enters is whatever the source card says — hand or deck. A card that adds Exhaust to your hand costs you the slot immediately; a card that shuffles Exhaust into your deck costs you nothing until you draw it.
Use your action to rest in place: every Exhaust card in your hand is destroyed.
A short or long rest removes every copy of Exhaust from your hand, deck, and discard pile.

**Exhaust always clears in bulk; a Wound comes off one at a time.** That is the difference between them. Rest once and every Exhaust you are carrying is gone at once, wherever it sits. Wounds have to be answered individually — one per action, one per short rest.

<!-- print:skip-start -->
---

### A ROOTED HEART
*Status — Curse*
Cannot be played. At the end of your turn, discard it if it is in your hand.
It costs you the draw and the hand slot for one turn, then cycles back through your deck on the next reshuffle — it does not clog your hand the way a Wound does, it simply keeps coming back.
Removal: story dependent. Exiling it destroys it (see Exile).
*"Something of the Weald is in you now. It is patient about it."*

*Source: the Root Heart's GRAFT. See `cards/root-heart-weald.md`.*

---

### FOGLUST
*Status — Curse*
When drawn: Gain Blind until end of your turn.
Removal: Story dependent.
*"The fog remembered somewhere beautiful. You went with it."*

*Source: Fog Goggles. See `items/fog-basin-items.md`.*

---

### FOURTHEYE
*Status — Curse*
Cannot be played.
When drawn: Scry 1 on any one deck in the combat, including an enemy's — you are looking somewhere nobody is guarding. Then discard one other card from your hand, if you have one, having lost the thread of whatever you were about to do here.
Discard this card at the end of your turn if it is in your hand.
Removal: story dependent. Resting does not clear it. Exiling it destroys it (see Exile).
*"Somebody had just walked out of it. You are almost certain of that."*

*Source: a dose of FourthEye. See `items/fourtheye.md`.*

---

## Design notes

**Protect used to move the damage after the reveal.** The ally played the block, and whoever held Protect took the hit if it landed. *Nothing said whose Vulnerable that used up, which the first playtest ran into* (issue PT-07 in `playtests/2026-12-25-drowned-temple-01/report.md`). **Drew's table has the protector play the block card, and since 2026-12-26 that is the rule.** It answers the Vulnerable question too: there is only one defender.

### Status effects — why they end with the fight

*Until 2026-12-26 nothing said whether an unspent status lasted past the end of a fight. It came up in the first Old Halls playtest: FORESEE had put an Evade on an ally with the killing blow, and the GM had to ask. Drew ruled that they all end.*
<!-- print:skip-end -->
