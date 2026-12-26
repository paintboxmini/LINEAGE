# Combat

Combat in Tales Untold is fast, positional, and decisive. Turns are short. Mistakes compound. The goal is not to outlast — it's to outread.

<!-- print:skip-start -->
*(A Mason would read the whole fight through their own creed — playing a card is Name, spending it is Price, holding a position is Distance. It is a genuinely good reading and it is one order's, not the world's: `factions-and-races/the-masons-three-cuts.md`.)*
<!-- print:skip-end -->

---

## Core Combat Philosophy

Three things decide a fight, and a build's stance toward all three, together, is what actually gets read:

- **Balance between the three stats** — Mind, Body, and Soul (`rules/character-creation.md`). Every color answers another: red overwhelms green, green outlasts blue, blue unmakes red. No stat is strongest on its own; a deck built around one alone is legible, countered risk, not a winning strategy. Mechanically, this is what **RPS** means throughout this document — the color triangle, resolved through stat balance.
- **Control distance.** Frontline and Backline. Some things only work up close; some only work at range. Moving between them costs the action you'd have spent doing something else. Shorthand: **Position.**
- **Act before your opponent does.** The initiative wheel, not a fixed turn order — shifting where you sit in it is one of the few ways to act again before the table would otherwise expect you to. Shorthand: **Initiative.**

**RPS / Initiative / Position** is the shorthand used throughout this ruleset for the three above. **A build that ignores one entirely takes on real, legible risk — fine, as long as it's intentional, not accidental.** Most real builds carry at least one tool against at least one of the three; a card or engine that looks unanswerable in a given test needs to be checked against whether that specific build had a tool for the pillar it's actually being asked to answer, before it's read as overtuned rather than matchup-specific.

**Default to telegraphed effects over hidden ones.** A hidden delayed payoff is just a surprise; a visible one is a real bet the opponent gets a turn to answer it. When a new mechanic could go either way on visibility, give the other side a chance to react — don't default to concealment for its own sake.

---

## Stealth & Ambush

**If somebody is keeping watch, they roll to notice the ambush. If nobody is, the ambusher rolls to pull it off.** One roll or the other, never both. The DC is 10 + the highest Soul stat on the other side.

- **Somebody is keeping watch:** the lookout rolls, usually Senses (`rules/resolution.md`, Senses). **They notice:** no ambush, roll initiative. **They miss it:** the ambush succeeds.
- **Nobody is:** the ambusher rolls 2d10 + Soul.
- **Keeping watch means a player said so before it happened.** Saying it is enough. With several lookouts, one of them rolls.

**When the party is the one sneaking up, they roll**, 2d10 + Soul against the same DC.

**If the ambush succeeds:** The ambusher's first attack auto-hits — no RPS, no defense. After it resolves, roll initiative for everyone involved, including the ambusher. They take their place in order normally. Combat begins.

**If it fails:** Roll initiative. No advantage.

---

## Chase

When a character flees and the pursuer gives chase, set up a two-marker track instead of repeating checks.

**Set up:** Estimate how many exchanges of movement currently separate them — that's the fleeing party's starting position. The pursuer starts at 0. Standard track is 5 steps past the fleeing party's start; extend it if the head start is larger.

*Example: right on your heels = both at 0, track runs to 5. A full corridor away = fleeing party at 3, pursuer at 0, track runs to 8.*

**Each exchange (6 seconds):** Contested Soul roll (2d10 + Soul). The winner advances their marker 1 step. Discard a card whose name fits the action → Advantage.

**Caught** — The pursuer's marker reaches the fleeing party's marker.

**Escaped** — The fleeing party's marker reaches the end of the track. They've maintained enough distance to lose sight. The pursuer may attempt to follow the trail afterward (Reason check, DC set by GM based on terrain and time elapsed).

---

## Fleeing Combat

Exiting combat mid-fight is an action: **2d10 + Soul vs DC = 10 + the highest Soul stat among enemy combatants** — the ambush formula, run from the other side. Soul gets you into fights unseen and gets you out of them alive.

The formula is the baseline, not the answer. The GM adjusts it for the factors it can't see:

- **Terrain** — open road vs briar walls vs a corridor with one door
- **What stands between you and out** — an enemy in your path is not an abstraction
- **Position** — Backline is closer to gone than Frontline
- **Whether the enemy cares** — a territorial creature that just wants you off its ground may make the check trivial, or unnecessary; a hunter in its own territory pushes it up

**Success:** you leave the combat area and your participation ends. If the enemy gives chase, that's the Chase system above.

**Failure:** the action is spent and you're still in the fight, exactly where everyone can see you.

Enemies don't roll to flee — enemy disengagement is a GM call made from behavior, not a check.

---

## Initiative

At the start of combat, each participant rolls:

**1d6 + Soul**

Turn order resolves highest to lowest.

**Soul and not Body, on purpose.** Body is physical speed — ground covered and force delivered. **Soul is reflex**, and reflex here means the read rather than the twitch: who was already moving before the thing happened (`rules/character-creation.md`, What Stats Do). A high-Body character gets there first. A high-Soul character was already going.

**Ties:**
- Higher Soul goes first.
- If still tied between players, they choose order among themselves.
- If still tied between a player and an enemy, the player goes first.

**The Wheel.** Tokens are placed clockwise around the wheel in initiative order — whoever goes first sits at 12 o'clock. A turn marker starts at 12 o'clock. Each turn, the marker moves to the next token in line.

The wheel always has exactly as many slots as there are combatants — no empty slots. When a token shifts, each token it passes through slides over one slot toward the gap the moving token leaves behind.

**Two on the wheel: turns just alternate** *(Drew, 2026-10-03)*. Whenever only two tokens are on the wheel — a one-on-one, or a fight that has come down to two — **nothing changes the turn order.** Initiative Shift, swapping places and moving yourself in the order all do nothing; the rest of the card still resolves. With two people the only way to go sooner is to go twice in a row, so every shift that did anything was a whole free turn — FOCUS's block bought one. The moment a third token joins, the wheel works normally again.

**Joining and leaving.** A summoned combatant's token enters the wheel directly after the token of whoever summoned it. A GM-introduced combatant enters when the fiction calls for it — usually at the end of a full lap. Either way, the wheel gains a slot. A combatant who leaves the fight entirely removes their slot, and the wheel closes around it.

---

## Turn Structure

When initiative is rolled, every combatant draws to their maximum hand size — nobody enters the wheel empty-handed.

At the start of your turn, draw until you reach your maximum hand size. If your deck is empty, shuffle your discard pile into a new deck before drawing.

On your turn, you may take one Action, plus one free action if you have one available (see below).

| Action | Description |
|--------|-------------|
| Play a Card | Make an attack using a card from your hand |
| Move Position | Shift between Frontline and Backline — or, if you're already Frontline, close the distance on a Backline enemy yourself instead (Rushdown: you move to them, not the reverse). See Positioning → Rushdown. |
| Use an Item | Use a consumable or your own gear with your Action. Anything you could do with your free action, you can do with your Action instead — see Free Actions, below |
| Take Cover | Backline only; the fiction must justify it. Gain Cover Evade — a dodge roll that persists instead of being spent. See Positioning → Cover. |
| Interact | Any noncombat action — talk, examine, activate, manipulate, or anything the fiction allows |
| Flee | Attempt to exit combat — 2d10 + Soul vs DC 10 + highest enemy Soul, GM-adjusted. See Fleeing Combat above. |

**Free Actions.** Once per turn, on top of your Action above, you get one free action — it costs nothing from your turn, so you still take your normal Action as well. Spending a banked Quick to Move Position (Rushdown included), activating a piece of your own gear (turning something on, and similar minor personal gestures — not the world around you; that's still Interact), and eating or drinking all count. Capped at one per turn regardless of how many you'd otherwise have available — a second banked Quick just waits for next turn.

**Anything that uses a free action can be done with your Action instead** *(Drew, 2026-12-22)*. So a turn can hold two of them, one with each, if you give up everything else your Action could have done.

**One card breaks that cap and says so on its face:** ON THE FLY (`cards/kevin.md`) grants a free action *in addition* to the one for the turn. A card is allowed to be an exception to a rule when it states the exception; what it is not allowed to do is be a quiet one. On a Defense Effect it is more than an extra — a free action otherwise exists only on your own turn, so taking one while somebody else is attacking you is a thing no other card does.

**Using a consumable is a free action, every consumable, unless the item's own text says otherwise.** **A consumable is gone once it's used, unless its own text says otherwise** *(both Drew, 2026-12-22)*. Eating, drinking, loading a round, throwing one of Kevin's oranges, taking back one of Chris's seeds — all the same one free action, and all competing for it.

**One consumable effect at a time** *(Drew, 2026-10-05 for drinks; every consumable since 2026-12-22)*. A combatant can have **one consumable's effect active** at once. **A drink is a kind of consumable and follows the same rules as the rest.** A consumable is active while anything it gave you is still unspent — a held Quick, a Ward, a stack of Resist; healing, a draw or an Initiative Shift happen on the spot and leave nothing behind. **Using another that leaves something behind replaces it:** whatever the old one left you that is still unspent is gone, and the new one takes its place. **Replacing one ends its benefit, never its drawback** *(Drew, 2026-12-22)*: a Terrormite Capsule still puts its two Wounds in your deck after the fight (`items/consumables.md`). *Kevin's Trait, Gluttony, is the exception that says so: he can have two active at once* (`campaign/kevin.md`, From session 0).

**An item that costs an Action says so on itself.** Nothing does today. That is the exception written where somebody using the item will actually read it, rather than a category they have to remember.

---

## Reading a Card

Every card carries: **Name / Color + Stat / Attack (Stat + die) / Effect / Defense Effect / Range / Flavor text.**

The die tells you the card's philosophy:

| Die | Personality |
|-----|-------------|
| d8 | Raw power — high ceiling, less control |
| d6 | Utility — moderate damage, strong effects |
| d4 | Precision — low damage, high control and information |

(d10 shows up on a handful of cards as a genuine outlier above this scale — rare, and usually paired with an extra cost or condition.)

Some cards carry a **Special Rule** line instead of — or alongside — an Effect and a Defense Effect. It overrides normal resolution exactly as printed.

**"Attacker"/"Defender" vs. "Target"** — two different things on card text:
- **Attacker/Defender** means whoever you're resolving *this specific exchange* against. No choice involved.
- **Target** means you genuinely choose — an ally among several, or a specific enemy when more than one is present.
- **"Any target" includes yourself** *(Drew, 2026-10-04)*. It is not ally or enemy wording, so the rule below does not reach it: CALCULATE can move you, FORESEE can give you Evade.

**The targeting words** *(Drew, 2026-10-05)*. Card text names who it reaches with these, and only these:

| On the card | Means |
|---|---|
| **you** / **yourself** | You, and only you |
| **target ally** | One ally you choose — never you |
| **target enemy** | One enemy you choose |
| **any target** | Anyone on the field you choose, you included |
| **all allies** | Every ally — never you. *"You and all allies"* when the card means you too |
| **all enemies** | Every enemy |
| **the attacker** / **the defender** | Whoever this exchange is against — no choice |

**A position narrows any of them**: *all enemies in the defender's position*, *target ally in your position*. Nothing else needs a word of its own.

<!-- print:skip-start -->
*Swept 2026-10-05: 64 cards that said these things in other words — "an ally", "your party", "every enemy", "each enemy", a bare "target" for the defender — were reworded to the table above, with no change to what any of them does. **Two kinds of wording were left alone on purpose:** a trigger that is not a choice ("whenever an ally passes through your position", "any enemy who takes their turn there"), and a count ("for each ally in your position"). Neither names who an effect reaches. **"Defender gains X" is shorthand for "the defender gains X"** and reads the same.*
<!-- print:skip-end -->

### An Example — STRIKE

```
STRIKE
RED — BODY
Attack: Body + d10
Effect: None
Defense Effect: Deal 3 damage to attacker, unpreventable.
Range: Melee
"Sometimes the direct path is the wisest path."
```

- **Name** — STRIKE.
- **Color + Stat** — Red, Body. A Red card beats Green and loses to Blue in RPS, and its damage comes off your Body stat.
- **Attack: Body + d10** — your Body stat plus a d10 roll. The fourth tier, and the rarest: Red alone holds it, on cards that pay for it somewhere else on the card (STRIKE has no Effect at all, REPAY costs 3 HP up front, OVERCOMMIT hands you Vulnerable for the privilege, RETALIATE gives only Thorns 2).
- **Effect: None** — nothing happens beyond the damage when you win as the attacker. This is what STRIKE actually trades for that big die: every other d10 card in the game still does something extra — bonus damage under a condition, a reposition, a resource interaction — STRIKE's whole design is spent on the number alone.
- **Defense Effect: Deal 3 damage to attacker, unpreventable** — win *or tie* as the defender and you deal a flat 3 back (STRIKE's own Effect is None, so it never cancels the Defense Effect on a tie). On a tie you take the attacker's hit as well, so the two of you trade. "Unpreventable" means it skips the Damage Pipeline entirely — Resist, Protect, none of it applies.
- **Range: Melee** — you and your target must both be in the Frontline to play this card.
- **Flavor text** — *"Sometimes the direct path is the wisest path."* Not a rule. Just the world's own read on a card built with nothing to hide.

Full canonical wording for every keyword and status card: `rules/card-glossary.md`.

A Passive resolves exactly like a card from hand once concealment is settled — what it is, its fixed shape, and how it's concealed beforehand: `rules/character-creation.md`, Passives.

---

## Attack Resolution

**Both cards go down hidden and turn over together, and colour decides it. A win or a tie lands the hit and the Effect; a loss does nothing.**

1. **Attacker declares a target** and plays 1 card, face down — committed, not yet public. **If one of the target's allies holds Protect, they step in now and are the defender from here on** (`rules/card-glossary.md`, Protect).
2. Defender may choose 1 card to defend with, face down — **The chosen card must satisfy its own Range requirement for the current positions, exactly as if the defender were attacking the attacker** — a Melee card cannot defend unless both combatants are Frontline; Ranged and Both are unaffected.
**A mistaken illegal pick** (wrong Range for the current positions) is fixed differently depending on when it's caught. Caught before the attacker's card is known: swap freely, no penalty — nothing about the attacker's choice has leaked, so the pick is still genuinely blind. Caught only after the attacker's card is already revealed: too late for a free redo, since that knowledge can't be un-known and picking again now would mean picking with information blind defense is supposed to deny you. Resolve it as no legal defense — but the illegal card itself returns to hand, not the discard pile, since it was never actually, legally played. The attacker still learns what it was (a real cost, already paid), but the mistake doesn't also cost a card on top of the auto-loss.

3. **Both cards reveal simultaneously** — only now do they become public and move to their owners' discard piles. With no defence, only the attacker's card turns over.
4. **Blind and Evade resolve now — after the reveal, before Rock-Paper-Scissors, and before any Special Rule on either card** *(2026-09-28)*. Every check that applies actually rolls — being attacked is what triggers a defender's Evade and Blind, not whether the attack would land, so a stack gets spent, or a defender's own block-miss gets rolled, even when it turns out not to have mattered:
   - **Attacker's Blind:** roll 1d2 if the attacker holds it. The roll uses it up.
   - **Defender's Evade:** roll 1d2 if the defender holds it.
   - **Defender's Blind:** roll 1d2 if the defender holds it and is actually defending. The roll uses it up.

   **Resolving the rolls, in this order:**
   1. **Defender's Evade succeeds** → the defender auto-wins the resolution (step 6's Defender wins outcome). A clean dodge — nothing else in this step changes that.
   2. **Otherwise, attacker's Blind misses *and* defender's Blind misses** → **Mutual Miss** (see step 6): the attack failed and the block attempted against it also failed. Not a win for either side, and not a Tie — a Tie still needs two cards that actually did something; this is two that didn't.
   3. **Otherwise, attacker's Blind misses alone** (the defender's own block, if any, didn't also miss) → the defender auto-wins the resolution.
   4. **Otherwise, defender's Blind misses alone** (the attacker's own attack, above, didn't also miss) → the attacker wins automatically, exactly like no legal defense, below.
   5. **Otherwise** (none of the above fired) → go on to step 5.

5. If the defender cannot or chose not to defend, the attacker wins automatically — same outcome as a defender Blind-miss, above.
6. Otherwise, resolve using Rock-Paper-Scissors:

```
Blue (Mind)   beats  Red   (Body)
Red  (Body)   beats  Green (Soul)
Green (Soul)  beats  Blue  (Mind)
```

**Attacker wins** → deal damage, then apply the card's Effect  
**Defender wins** → no damage + defender triggers Defense Effect  
**Tie** → deal damage, then apply the card's Effect — exactly as if the attacker had won — and then the Defender's Defense Effect triggers as well. If the attacker's Effect cancels the Defense Effect, the Defense Effect does not trigger.  
**Mutual Miss** → no damage, no Effect, no Defense Effect. Both cards are still discarded as normal — they were played, they just both failed. Only reachable via the attacker's Blind and the defender's Blind both missing in the same exchange (step 4, above); it never comes up in a normal colour comparison.

**A tie lands the hit** *(Drew, 2026-10-03)*. Matching the attacker's colour does not stop the attack; it only earns the defender their Defense Effect on the way through. **So the defender is playing to win the reveal, and the attacker is playing not to lose it** — two colours in three connect. The defender's Defense Effect still fires if the tie's damage drops them, because a Down combatant still defends (Collapse & Death, below).

**A blocked attack does nothing** *(Drew, 2026-12-26)*. **When the attacker loses or misses, the card's Effect doesn't happen, whatever it is:** no extra damage, no status, no shift, no movement. A win and a tie both give the attacker the Effect (the outcomes above). **A price on the Attack line is still paid** (`rules/cards.md`, The Attack line). **"Only on a clean win" still means a win and not a tie** — that clause is what a card uses to keep its Effect off the tie.

A standing bonus or penalty like "your next attack deals +X" is consumed by a miss.

---

## Damage Pipeline

The base roll is **Stat + die, with Deadly/Weak folded in** — a Deadly stack adds a d6, a Weak stack subtracts one, and one of each cancels before either applies. That total is what enters the pipeline below.

When *attack* damage is dealt, it passes through this pipeline in fixed order:

**reassignment** (the damage lands on someone else instead, in full, before anything reduces it — TURN sends an attack you're defending against at a target of your choice) → **Immunity** (held by whoever is actually receiving the damage — reduces it to 0, leaving the rest of the pipeline nothing to act on) → **Armour** (flat reduction) → **Resist / Vulnerable** (one stack of each cancels the other first; otherwise Resist halves or Vulnerable multiplies by 1.5, rounded down) → **temporary HP**, which absorbs what's left until it runs out (`rules/card-glossary.md`, Temporary HP) → apply to HP.

Nothing pushes a *standing* combatant below 0 HP, attack or not (clamped to 0 = Collapse; see Collapse & Death below).

### An attack that hits twice

**It's one attack with two hits, and Armour comes off each hit** *(Drew, 2026-12-24)*. TWIN STRIKE is the card that does it. Everything else counts it as one attack:

- **Each hit rolls its own die.**
- **Deadly or Weak changes one of the two rolls**, one stack as usual.
- **Take Armour off each hit, then add the two together.** Neither hit goes below 0.
- **One stack of Resist or Vulnerable covers that total**, and one Immunity stops both hits.
- **Thorns bites once.**

### Damage that skips the pipeline

**Unpreventable damage bypasses this pipeline entirely** — not as an exception carved out of it, but because the pipeline only ever governed *attack* damage in the first place. Thorns, status damage, and HP costs are not attacks, so none of the steps above apply: they cannot be reduced (Resist), and nobody can step in for them (Protect). They land on the original target, in full. **Temporary HP is not a reduction, so it still absorbs them** before regular HP does — **except an HP cost, which is always paid from regular HP** (`rules/card-glossary.md`, Temporary HP). Thorns specifically retaliates against a melee attacker after the hit lands, and is itself unpreventable.

---

## Range

Every card lists a range requirement. If you don't meet it, you cannot play that card as an attack this turn.

| Term | Meaning |
|------|---------|
| Melee | You and the target must be in the Frontline |
| Ranged | Works only while not in Melee range with the target |
| Both | Either position is valid |

---

## Positioning

Every combatant occupies one of two positions: **Frontline** or **Backline**.

Frontline isn't a fixed place on the field — it's wherever two sides have actually closed the distance and are fighting face to face. Whoever's caught up in that is Frontline, on both sides of it, for as long as it's happening there; that contact point is where Melee range exists. Backline is everyone else: still in the fight, just not closed with anyone yet. Nothing pins the Frontline to one spot — it's wherever the fighting actually is, and it moves when the fighting does.

Both positions are abstract zones, and any number of characters may occupy either one. What occupying the same position *means* depends on which side of the fight you're on.

**Same position, same side — together.** Everyone sharing a position with their own side is beside each other: close enough to hand something over, step in front of each other, pass a drink. This is equally true of a group of enemies. Opponents sharing a position are bunched together on their own side of the field, which is what lets an effect that hits *every enemy in a position* land on all of them at once.

**Same position, opposite sides — only the Frontline puts you in reach.** The Frontline is the contact point, so everyone there is closed with everyone there, on both sides of it. The Backline is not a place; it's the state of not being closed with the enemy, and each side has its own. Two opponents who are both in the Backline are across the field from each other, which is why Backline-to-Backline is not Melee range.

So a card can pass a drink to an ally in your position while a Melee card cannot reach an enemy in yours — and an orange thrown into the enemy Backline still catches everyone standing in it.

**A position is a designation, not a patch of ground.** Anything placed at a position — a glyph, a seed, a lingering hazard — catches whoever occupies that position, not whoever steps on one particular spot.

Moving costs your action for the turn. Position provides no automatic protection. The Frontline does not shield the Backline from being targeted.

### Range Matrix

Position determines which cards can be played. Use this table to resolve any targeting question:

| Attacker | Target | Melee | Ranged | Both |
|----------|--------|-------|--------|------|
| Frontline | Frontline | ✓ | ✗ | ✓ |
| Frontline | Backline | ✗ | ✓ | ✓ |
| Backline | Frontline | ✗ | ✓ | ✓ |
| Backline | Backline | ✗ | ✓ | ✓ |

Melee requires both characters to be in the Frontline. Any other combination is not Melee range.

### Rushdown

The Move Position action's other shape, not a separate action of its own: closing the distance on a Backline **enemy** yourself, instead of shifting between Frontline and Backline — not moving them, moving toward them. Wherever you land, that's Frontline now, for both of you: the fighting bent to include them, not a teleport. Cannot target allies. You must already be in the Frontline yourself — Rushdown extends a fight you're already inside, not a first step into one from nothing. See Move Position in the action table, above.

**Rooted and Rushdown.** Rooted cancels a Rushdown you make, the same as any other movement of your own, and is spent doing it (`rules/card-glossary.md`, Rooted). It does **not** save the target from being caught up in one: they did not change position, the line did. Their Rooted is still there and still unspent afterward. Being reached is not the same as being moved.

### Interact & Position

Position determines what's within reach. A character can only interact with objects that the fiction places near them. The GM calls it based on where things are — a lever at the center of the room favors Frontline characters, a mechanism on the back wall favors Backline. Neither position has a blanket advantage; the environment decides.

### Cover

Taking cover is an action. You must be in the Backline, and the fiction must justify it — there must be something to take cover behind.

While in cover you have **Cover Evade** — its own thing, not the Evade keyword, though it rolls identically. The same 1d2 dodge at the same point in Attack Resolution (step 3), succeeding the same way, with the one difference that matters: **it is not a stack and is never spent.** Every attack against you rolls it, however many come, for as long as you hold cover.

Cover ends the instant you attack. It also ends if you leave the Backline, or if the fiction takes the cover away — a wall comes down, the thing you were behind moves. Cover Evade goes with it.

**Cover Evade and held Evade stacks are separate.** Only one dodge roll happens per attack, so if you have both, the cover roll is the one that happens and your stacks stay banked for after cover breaks. That is the point of paying an Action for cover rather than a card: the stacks you were holding survive it.

### Confined Spaces

In tight environments (narrow tunnels, low passages, cramped rooms), the GM may limit how many characters fit in either position. If a creature physically blocks a passage, characters behind them cannot be targeted unless the fiction clearly allows it (e.g., ranged attack with line of sight). Rushdown in confined spaces may represent forcing an enemy into unstable terrain rather than a clean positional shift.

---

## Ongoing Effects

Some cards produce **Ongoing Effects.** These cards remain face up in front of the player after use. The effect persists until its stated condition is met, at which point the card is discarded.

Multiple ongoing effects can be active simultaneously unless a card specifies otherwise.

### Setting one up before the fight

**A character who has time and a reason may set up one Ongoing Effect before initiative is rolled. One, not two.** They play the card, it goes face up in front of them, and the fight starts with it already running.

**An Evade counts as that one** *(Drew, 2026-12-26)*, on yourself or on an ally if the card allows it. So does any other Positive Status Effect: its card sits face up until it's used, the same as an Ongoing Effect does (`rules/card-glossary.md`, status-effect tokens). **Thorns counts too** *(Drew, 2026-12-26)*: its card stays face up for the whole fight.

**What "time and a reason" means** is the ordinary table judgement: they knew something was coming, they were not surprised, and they said so before the GM called for initiative. A party that has smelled a Foulhaul on the wind (`bestiary/foulhaul.md`), watched a light refuse to move, or spent the evening deciding to kick a door has all three. A party walking round a corner into something has none of them.

**The cap is the whole rule.** Preparation should be worth doing and should never turn into a stacking exercise where the fight is decided before anyone rolls. One card, set before initiative, and everything after that is paid for in Actions like normal.

*This also rewards the exploration layer directly: warnings are worth having because a warning is worth exactly one Ongoing Effect.*

---

## Objects

**Some things stand on the field without being combatants.** A summoned spirit, a totem, a wall somebody made out of themselves, a seed. They are on the table and they can be destroyed, but they are not people taking turns.

**An Object:**

- **Holds HP and nothing else.** No stats, no deck, no hand, no Passives.
- **Takes no turn and gets no token on the initiative wheel.** The rule that puts a summoned combatant into the wheel (Initiative, above) does not apply, because an Object is not a combatant.
- **Never acts or decides anything**, including on the turn it arrives.
- **Occupies a position** and is caught by anything that catches a position.
- **Can be attacked directly.** An enemy may target it instead of a person.
- **Is auto-hit when attacked.** It holds no cards, so it cannot choose a defence, and an attack on a target that cannot or will not defend already resolves without an RPS reveal (Attack Resolution, above). This is that rule, not a new one.
- **Does not Collapse and is never Down.** At 0 HP it is simply gone, and anything it was holding up goes with it.
- **Does not count for whether a side is still standing.** A party is not still in the fight because its totem is.

**Where an Object's HP comes from is the card's business.** A spirit rolls for it (`campaign/pat.md`, Wild Magic Summoning). A structure or a seed made out of a character is paid for out of that character's own HP pool and holds exactly what they paid (`campaign/passives.md`, AMALGAMOUS FORM; `campaign/chris.md`, Seeds) — which is what makes destroying one a real loss rather than a nuisance.

**Track an Object with the card that made it**, face up in front of its owner, the same technique Ongoing Effects and status tokens already use. One card, one Object: the card is what says the thing is there, and it goes to the discard when the thing does.

*Written 2026-09-20, off three examples rather than one — Pat's spirits, AMALGAMOUS FORM's walls, and Chris's seeds. Both of the first two sheets said in as many words that the category was worth generalising once there was more than a single case of it, and declined to do it early.*

---

## Simultaneous Effects

When two or more effects would resolve at the same moment — several "start of your turn" triggers, two tokens landing at once — the **controller of those effects chooses the order** they resolve in. If the simultaneous effects have different controllers, the player whose turn it is decides the order.

Order can matter: two ticks that commute end at the same number, but a heal that arrives after a lethal tick arrives too late. If two effects would each reduce a combatant to death at the same instant and neither is clearly first, the exchange is a **mutual result** — resolve it as a tie.

**This does not apply to Attack Resolution.** An attacker's Effect and a defender's Defense Effect are not a controller's choice to order — Attack Resolution (above) already fixes it: Effect before Defense Effect, always, on every tie. Nobody, including the attacker, chooses that order.

---

## You Are Not Your Own Ally

Card effects that say "allies" or "enemies" never include yourself. You can't target yourself with an ally effect, and you can't accidentally trigger an enemy effect on yourself. "All allies in your position" means everyone else sharing it — not you. The only exceptions are a card that explicitly names *yourself* as the target, and **"any target"**, which is open to everyone on the field, you included (Reading a Card, above).

---

## Collapse & Death

**If you reach 0 HP, you Collapse, whatever took you there** *(Drew, 2026-12-22)*: an attack, Thorns, status damage, or an HP cost you paid yourself.

- **While you're standing, nothing takes you below 0** *(Drew, 2026-12-22)*. An attack, Thorns and status damage all stop there.
- **You can't pay HP you don't have** *(Drew, 2026-12-22)*. With 2 HP, you can't pay 3 (`rules/card-glossary.md`, Paying HP).
- Additional damage taken while Collapsed *can* reduce you below 0.
- If you reach **negative half your Max HP (rounded up)**, you die.

You are on the ground. That is literal, and it stays true until you spend an action getting up.

### While Down

You are Down from the moment you Collapse until you stand. Healing above 0 HP ends the Collapse — it does not stand you up.

**Down is not unconscious.** You are on the ground and finished as an attacker, but you are awake, aware, and still covering yourself.

- You cannot attack.
- You cannot change position.
- **You defend normally.** Choose a card face down and resolve the exchange exactly as a standing combatant would, Defense Effect and all. Attack Resolution runs against you in full — including the attacker's Blind check — so an attack on a Down character can still miss.
- **You keep your one free action each turn** (Free Actions, above). Eating, drinking, and activating your own gear all work from the ground. Moving does not: a banked Quick has no Move Position to spend itself on while you're Down, so it simply holds.
- Your Action is unavailable while you're Down, with one exception — standing up, once you have the HP for it (Standing Up, below).
- You may be healed back into combat.
- Every **3 in-game hours** spent Collapsed, recover **1d4 HP**.

### Standing Up

Once you are above 0 HP, **standing costs your action** on your turn. You are Down until you spend it, and you act normally from your next turn onward.

A revived ally is not immediately back on offense. They were covering themselves the whole time they were down, but they are still on the ground and one turn away from being useful — which is the real cost of going down, and the reason healing someone before they Collapse is worth more than healing them after.

### If the Entire Party Collapses

The enemy determines the outcome based on their intent, nature, and what the fiction demands. Death is possible — but it is not automatic. Captivity, humiliation, forced retreat, and stranger fates are all on the table.

The world does not guarantee fairness. It only guarantees consequence.

### GM Override

The GM may declare instant death at any point if the fiction demands it — a beheading, a fall into the void, a creature that does not leave survivors. The collapse rules exist to create dramatic space, not to protect players from a world that can genuinely kill them. Use this power with intention, not frequency.

<!-- print:skip-start -->
---

## Design notes

### Stealth & Ambush — who rolls

*Until 2026-12-26 this section gave the party a roll to perceive an ambush, and the Flower Snake's page gave the snake a roll against its target. Nothing said which one happened. The first playtest ran into it* (issue PT-04 in `playtests/2026-12-25-drowned-temple-01/report.md`). ***Settled with Drew: a lookout gets the party its roll, and no lookout leaves it to the ambusher,*** *so thinking to look is worth something.*

### Turn Structure — consumables as a free action

*The earlier wording said the reverse — that using a consumable for its mechanical effect is never free, with the orange named as the example. It was written before Kevin's kit existed and did not survive it: a character whose whole build is prepared consumables cannot be charged an Action for each one and still have a turn. The cap is what balances them, not the price of admission — one per turn, so his reload, his drink and his grenade are all bidding for the same slot.*

*Luminova Leaves and Luminova Powder were named here as items that cost an Action until 2026-12-22. That was an error; both cost a free action* (Drew; `items/hollow-and-weald-items.md`, `items/turnroot-weald-items.md`). *A dose of FourthEye was the last one left, and Drew made it free the same day* (`items/fourtheye.md`).

*Until 2026-12-22 the cap was absolute: one free action a turn and no way to buy a second. Now the second costs your Action. The one-at-a-time rule was also written for drinks only, which left open whether an eaten or applied consumable counted. It does.*

*The rule that replacing a consumable never ends its drawback had a second example until 2026-12-24: a Chewfat Ration, which cost a card every turn. Drew dropped that drawback* (`items/vultures-nest-items.md`)*; the rule stands.*

### Attack Resolution — why Blind and Evade wait for the reveal

*Why after the reveal, 2026-09-28.* **Both cards always get played and flipped, and the checks come first once they're face up** — the simplest order to run at a table. The cost is accepted on purpose: **an attack that misses to its own Blind still hands the defender their Defense Effect**, because the defender won. Checking before the defender commits would stop that, and would let the defender keep the card in hand — but it adds a branch every exchange has to walk. *Drew's call: keep it streamlined.* Nothing about the outcomes changed from the earlier wording, which ran the same checks just before the flip; only the moment moved.

### Attack Resolution — why Blind is used up by one roll

*Until 2026-12-24 the rules gave Blind a duration and never said whether the first roll used it up.* **Drew ruled that it does**: rolling for every attack and block until the end of your next turn would make Blind far stronger, and it's more to keep track of at the table.

### Attack Resolution — why a tie lands the hit

*Why, 2026-10-03.* Drew's call after the first practice duels at the table. Until then a tie dealt no damage, and **players felt not enough was happening turn to turn with attacks landing only about a third of the time.** The fights themselves were not too long. Measured over 1,200 simulated one-on-ones between starting characters: damage landed on 40% of turns before and 61% after, and the first character reached 0 HP after about five turns each before and about four after. Most cards already read correctly under the new rule, because almost nothing was written to depend on a tie being harmless. What it does move is collected under the tie-winning family (`cards/tiers/middle.md`).

### Attack Resolution — a blocked attack does nothing

*Until 2026-12-26 this passage said that an Effect which only adds to the attack's damage does nothing when the attacker loses, and that "Effects that do something independent of attack damage — apply a status, shift a stat, move a card — still trigger normally."* **That second half contradicted the outcome list right above it**, which gives the attacker's Effect on a win or a tie and not on a loss. *The outcome list is how it had been played. The second playtest noticed* (issue PT-15 in `playtests/2026-12-26-drowned-temple-02/report.md`), *and Drew settled it.*

### Damage Pipeline — an attack that hits twice

*TWIN STRIKE read `(Soul + d4) x 2` until 2026-12-24, which could mean one hit doubled or two hits. It now reads `Soul + d4, twice`* (`cards/green-soul.md`). **Drew ruled two hits, with Armour taken off each, to fit what the card is meant to be** (2026-12-24). *Against Armour 2 with Soul 3 it does 4 to 10, where one doubled hit would do 6 to 12. The rest of the ruling keeps it to one attack, so everything else is only counted once.*
<!-- print:skip-end -->
