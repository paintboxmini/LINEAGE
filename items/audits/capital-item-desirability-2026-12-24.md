# Tales Untold — Capital Item Desirability Audit

**Branch:** `claude/general-chat-vwvr1`  
**Reviewed commit:** `d1bd6454610266861b5d2ace3338dd95fa369014`  
**Date:** 2026-12-24  
**Purpose:** Independent design review and prioritized recommendations for Claude Code. This is not a set of approved mechanical revisions. Drew retains final design authority.

## 1. The design shift

Tales Untold was initially conceived as low-stakes, low-magic survival horror with grindy gameplay. Its original items rewarded enduring adversity, managing scarce resources, and accepting compromises. The current table is much more interested in expressing character identity, experimenting with capabilities, and discovering possibilities.

The test for an item is not merely whether it is balanced or useful. Ask:

- Would a player voluntarily spend money or another meaningful resource on this?
- Does the payoff justify the cost, drawbacks, equipment slot, and bookkeeping?
- Can the player immediately imagine a situation in which they would enjoy using it?
- Does it complement a recognizable character fantasy or open a new playstyle?
- Is it ordinary practical stock, or is it intended to be an exciting discovery?

Not every item needs to be magical, powerful, or mechanically distinctive. Mundane merchandise and plain numerical upgrades provide useful world texture and balance benchmarks. The objective is to increase the number of genuinely desirable choices, not to inflate power across the entire catalog.

**An item that solves a problem is useful. An item that makes a player imagine possibilities is desirable.**

## 2. Evidence from the table

Source: `campaign/card-picks.md`.

- Nine offers of ally-only protection/support cards were passed; including the two offers of INTERCEPT, eleven offers produced zero picks.
- STIR and SENTRY'S CALL were taken: both offer benefits to the acting player as well as allies.
- Character-specific custom/refill cards were taken in eight of fourteen offers; all six passes lost to another character-specific card.
- Debuff cards such as ENFEEBLE, CALLED SHOT, CORNER, BLINDSIDE, DISTRACT, and FALSE EDGE were passed.

The sample is small and reflects card choices rather than purchases, but suggests a coherent preference for agency, self-expression, and personal capability over pure ally support or enemy debuffs.

The party has not yet had a substantial shopping scene in which the GM describes desirable mechanical wares. Earlier visits were predominantly specific errands and bulk ship provisioning. The post-Sunken Run shopping opportunity is therefore an important chance to expose the players to the game's item system.

## 3. Temple of the Forge — full permanent equipment review

Source: `items/capital-items.md`; compare pricing and slots in `rules/equipment.md`.

| Item | Price | Current effect | Assessment |
|---|---:|---|---|
| Temple Edge | 200g | +1 attack damage | **Keep.** Dependable baseline; Code already has the same mechanical benefit from the Filigree Dagger. |
| First Glance | 200g | Evade on first attack declared against wearer | **Review — weak.** One 50% dodge chance per combat competes with permanent offensive benefits for the weapon slot. Not necessarily weak in every build, but a difficult sell. |
| Opening Mark | 200g | Scry 1 on first attack each combat | **High-priority rework.** A single Scry 1 is an extremely modest reward for a permanent weapon slot. |
| Holdfast Head | 250g | Landed melee attack inflicts Rooted if target is not already Rooted | **Keep.** Distinct positional-control identity. More niche for this party, but valuable in the wider game; recurring application warrants attention in balance testing. |
| Temple Plate | 200g | Armour 1 | **Keep.** Dependable baseline. |
| Whetstone Blade | 200g | Whenever you Reshuffle, gain Armour 1 and +1 attack damage for the rest of combat | **Keep concept; balance-check.** A compelling deck-cycling build enabler. Check cumulative stacking and the payoff at short versus long combat lengths. Its delayed trigger is a real constraint. |
| First Blood | 200g | Start combat with Resist 1 | **Review.** Competes with persistent Armour 1. May excel against a single large hit, but less attractive in repeated-hit encounters. |
| Rebuke Mail | 200g | First successful hit against wearer inflicts Staggered on attacker | **Keep.** Interesting retaliation/tempo mechanic. |
| Warding Harness | 200g | Start combat with Evade and Protect 1 | **Poor table fit; review.** Protect is unlikely to appeal strongly to the current party; pairing it with Evade follows the existing budget. Not inherently a bad item. |
| Blind Edge | 800g | +1 attack damage; once per fight on clean win inflict Blind | **Review.** Large price premium over Temple Edge for one gated Blind application. Use the current Blind ruling when evaluating its value. |
| Thorned Cuirass | 800g | Armour 1 and Thorns 1 at combat start | **Keep.** Strong retaliation synergy. Thorns lasts throughout combat and stacks additively. |
| Counterweight Maul | 800g | +2 attack damage | **Keep.** Plain Tier 2 offensive benchmark. |
| Second Skin | 800g | Armour 2 | **Keep.** Plain Tier 2 defensive benchmark. |
| The Long Argument | 2,000g | +1 Mind | **Desirable.** Extra hand capacity, plus the other benefits of a stat increase. Check compatibility with character appearance/use. |
| Anvil Coat | 2,000g | Armour 3 | **Keep.** Plain Tier 3 defensive benchmark. |

Opening Mark is the clearest weak permanent item. The Whetstone Blade is among the most interesting because it gives the player a reason to reconsider deck composition, rather than merely increasing a number.

The forge's broader limitation is its narrow range of playstyle fantasies. Fifteen pieces include many solid numerical upgrades, but relatively few that make a player imagine fighting in a new way. Preserve the simple benchmarks while adding alternatives.

## 4. Consumables and regional resale

Sources: `items/capital-items.md`, `items/vultures-nest-items.md`, `items/turnroot-weald-items.md`, `items/hollow-and-weald-items.md`, `items/briarwatch-items.md`, `items/consumables.md`.

Nessa Coil resells regional merchandise at a capital markup. The exact individual dock-food stock is not explicitly enumerated; the dock goods/food below are included for review as regional resale candidates rather than guaranteed stock. Prices are source-region anchors, not verified capital prices.

| Item | Source price | Assessment |
|---|---:|---|
| Chewfat Ration | 8g | **High-priority rework.** Resist 1 is consumed on a single successful attack, while discarding one card at the end of every turn persists throughout combat. Even replacing the consumable does not end the drawback. This sacrifices interesting card choices for a modest defensive benefit. |
| Dock Broth | 7g | **Review — weak.** Removing one status card at the cost of Weak on the next damage roll is situational and unattractive to this table. |
| Sap Vial | 17g | **High-priority rework.** Heal 4 or gain +2 next melee attack damage, then suffer Rooted. Its flexibility is not particularly compelling against cheap healing and other offensive options, especially at resale markup. The current glossary defines Rooted as a movement-cancelling charge; the older wording in this item needs checking. |
| Echothorn Seed | 20g | **High-priority rework.** One +2 damage or healing modifier for 20g; little excitement or distinctive gameplay. |
| Salted Strip | 5g | **Background stock.** Heal 2; ordinary inexpensive food. |
| Luminova Leaves/Powder | 10g/20g | **Keep.** Free-action healing with meaningful crafting relationship. |
| Barbed Wrap | 10g | **Desirable.** Persistent Thorns 1, attractive for retaliation builds. |
| Dockhook Line | 10g | **Keep.** Pulls self or enemy to Frontline; a tactical option rather than a numerical bonus. |
| Low Lantern | 10g | **Keep.** Obscure for one fight; niche protection against hand/deck/stat information manipulation. |
| Universal Pin | 10g | **Keep.** Situational tactical position lock. |

### General consumables: desirable, but check implementation and price

These are listed as potential stock at Nessa Coil, when available.

| Item | Source price | Current hook | Assessment |
|---|---:|---|---|
| Echo Shell | 20g | Repeat last action this turn by replaying the card from discard as a fresh attack | Exciting and potentially very powerful. Clarify timing/action cost and interactions. |
| Blood Phial | 20g | Add the target's own most recent card Effect to your attack | Distinctive interaction. Clarify effects and targeting edge cases. |
| Imprint Sigil | 20g | Target follows one simple command on their next turn | Strong fantasy and agency; clarify scope against the existing rules. |
| Phase Draught | 20g | Revert your own position and state after a turn, preserving outcomes for everyone else | Rich possibilities; clarify exactly which state reverts, including cards, HP, status, and consumption. Avoid unintended duplication or loops. |
| Terrormite Capsule | 17g | Armour 1 and +1d6 attack damage for the rest of the fight, then add two Wounds to deck | Very desirable. Already explicitly flagged in catalog as underpriced; test benefit/drawback balance rather than assuming a price. |

The existence of Terrormite Capsule shows that drawbacks aren't the problem. A meaningful drawback can enhance an interesting decision when the reward is worth accepting. The problem with Chewfat is sacrificing gameplay agency for a modest payoff.

## 5. Brother Alden — Resonant Goods

Source: `items/capital-items.md`.

| Item | Price | Assessment |
|---|---:|---|
| Mile-Marker Ring | 60g | **Keep.** Reusable mobility option; once-per-combat Move Position may include Rushdown. |
| Ledger Weight | 45g | **Keep concept.** Unusual reveal manipulation. The defender chooses the replacement with full information, so use requires an intelligent tactical read. Preserve the existing simultaneous-reveal invariant. |
| The Quiet Index | 400g + true secret | **Excellent.** Scry 1 at combat start plus once-per-session ability to read true intent behind writing/carving. An object that actively invites investigative play. |
| Cord of the Held | 250g + real vow | **Keep concept; weak table fit.** Prevent an ally's Collapse; compelling binding theme, but ally-only effects have been unpopular with this group. Once-per-combat language combined with long-rest inertness should be clarified. |

Alden may be the strongest target for expansion. The Quiet Index is a useful design model: an artifact can grant a new way to interact with the world, not merely a bonus during combat.

## 6. Character fantasy coverage

Sources: `campaign/chris.md`, `campaign/pat.md`, `campaign/kevin.md`, `campaign/card-picks.md`, `items/accessories.md`.

### Code — identity manipulation, living silver, infiltration

- Existing attractions: Quiet Index, Pitchdark Cloak, Coldhand Picks, Sense of the Room, The Long Argument, memory tattoos.
- Code currently equips the Filigree Dagger inside his body so that he can retain the fiction of Mimetic Blade. Direct evidence that the appearance and method of equipping an object matter independently of its statistical benefit.
- Missing opportunities: unusual artifacts, information manipulation, and gear whose benefits do not require visibly wielding a conventional weapon.
- Avoid assuming he needs an ordinary sword because it is a mechanical upgrade.

### Caine — military combatant, retaliation, canine companions

- Existing attractions: Thorned Cuirass, Rebuke Mail, Barbed Wrap, Holdfast Head.
- His barbed-wire gauntlets already grant Thorns 1; an emerging retaliation build is visible.
- Missing opportunities: equipment that interacts with companions, rewards holding ground, or reinforces close-quarters fighting while allowing him to retain his gauntlet identity.
- Do not assume his protective character fantasy translates directly into preferring ally-only effects; the advancement record suggests otherwise.

### Flint — combat chef, improvisation, ingredient experimentation

- Existing attractions: Senshi's ingredient trading, exotic consumables, the Honest Coat if its skill tag actually covers his Persuasion.
- His vibro knife and pepper grinder are integrated into his character identity. He specifically has Cooking +2 and Persuasion +2, and his Gluttony trait allows two active consumable effects rather than one.
- Missing opportunities: culinary tools, crafting accessories, unusual ingredients, and equipment that changes how a consumable is prepared or employed.
- Check whether Negotiation (used in accessories) and Persuasion (Flint's skill) are intended to be the same or different tags before suggesting a purchase or bonus.

Design these as broader fantasy categories, not as equipment tailor-made exclusively for the current party. Future characters should also be able to benefit from this variety.

## 7. Other capital commerce

Sources: `places/capital/gilded-tusk.md`, `places/capital/underground-bazaar.md`, `items/capital-items.md`, `items/accessories.md`.

### Already compelling

- Cards purchased with memories, secrets, or other cards.
- Tattoos that preserve experiences.
- Maps that vary depending on their reader.
- Fairy dragons that assist scribes.
- Senshi's willingness to trade rare ingredients instead of accepting gold for his reserved ingredients.
- FourthEye's true vision in exchange for a permanent curse card.

These aren't all mechanically optimal; their desirability comes from the opportunities and identities they invite. FourthEye's serious cost is intentional and should not be automatically removed in pursuit of desirability.

### Review the Gilded Tusk menu

Gene-Thief Tartare describes temporary resistance to one damage type without clearly defining its duration or mapping it to Tales Untold's current damage/status vocabulary. Review it for system compatibility. Future-Lock Fricassee and Death-Ball Delight are vivid culinary concepts; consider whether their exotic properties create interesting ingredient or crafting possibilities for players. Do not force every meal to have a mechanical effect.

There is considerable untapped potential in the bestiary as a source of desirable merchandise.

### Keep mundane merchandise mundane

Layered Scarves' healing draughts, Iron & Twine's practical tools, the Salt Pot's ordinary food, Quill & Measure's writing supplies/maps/courier services, and Odds & Ends' used goods provide useful ordinary commerce.

They should not all be buffed, nor should their inventories dominate the shopping scene. Feature the most exciting wares and leave routine supplies easily available for players who request them.

## 8. Economic context

Source: `campaign/session-7-log.md`.

Barracuda's gems were distributed unevenly. The session's nominal estimate was around 17 gold per gem.

| Player | Held gems | Estimated gross value |
|---|---:|---:|
| Code | 155 | 2,635g |
| Caine | 13 | 221g |
| Flint | 1 | 17g |

These are estimates of gem value, not verified current cash holdings or guaranteed liquidation proceeds. Other possessions and money are excluded.

The implication is that Code could potentially reach Tier 3 in the capital already, while Caine and Flint have substantially smaller shares of this windfall. Do not redesign the entire economy around a single atypical payout; instead, make sure desirable merchandise exists at multiple price points. Cheap consumables, reusable tools, trades, and meaningful nonmonetary exchanges matter as much as expensive permanent equipment.

## 9. Recommended execution order

### Step 1 — Legacy consumable pass (highest priority)

Start with Chewfat Ration, Sap Vial, and Echothorn Seed, then Dock Broth.

- Identify what each item is meant to enable.
- Evaluate whether it has an attractive payoff under the current rules and table preferences.
- Propose changes that retain distinctive source flavor where useful.
- Use comparable catalog items and the current single-active-consumable rule as anchors. Remember Flint's exception.
- Distinguish mundane background stock from items that are intended to be exciting.
- Present proposed effects and prices for Drew's review before treating them as new rulings.

### Step 2 — Permanent equipment pass

Start with Opening Mark, First Glance, Blind Edge, First Blood, and Warding Harness.

- Compare each item against the same-slot, same-tier plain benchmark.
- Consider the likely duration of fights, number of successful attacks, and probability/timing of triggers, not just keyword equivalence.
- Preserve plain numerical upgrades.
- Balance-check Whetstone Blade's reshuffle-based scaling without losing its build-enabling identity.
- Review recurring Holdfast Head control and retaliation mechanics as relevant.

### Step 3 — Expand artifacts and diversify equipment fantasies

- Give the player more ways to act, investigate, improvise, position, or interact with the world.
- Use The Quiet Index and memorable Bazaar goods as design references.
- Explore companion-oriented, retaliation, information-oriented, culinary, and crafting-oriented options.
- Avoid building every item specifically for Code, Caine, or Flint.
- Preserve the existing equipment slot/tier constraints and keep effects concise; do not silently broaden accessory rules to support combat effects.

### Step 4 — Resolve mechanical clarity and balance issues

- General consumables: Echo Shell, Blood Phial, Imprint Sigil, Phase Draught, Terrormite Capsule (already flagged for price).
- Cord of the Held duration/use limit.
- Sap Vial's Rooted wording and Gene-Thief Tartare's damage resistance terminology.
- Confirm Negotiation/Persuasion skill-tag treatment.
- Verify that Nessa's referenced capital markup/prices are actually documented; the current capital item file refers to a capital column not visibly present.
- Respect current keyword rulings, and update all cross-references if Drew approves changes.

### Step 5 — Merchant inventory pass

- Check that each major merchant has enough distinct choices to invite browsing.
- Ensure that players with different budgets and fantasies have attractive options, especially after the Sunken Run.
- Preserve inventory scarcity, trade conditions, lore, and shop identity.
- Keep ordinary gear available in the background rather than making the GM describe every mundane item.
- Once implementation is approved, propagate changes to the source files, consolidated catalog, relevant rules, and simulator/tests where applicable. Do not introduce simulator architecture changes just for this audit.

## 10. Scope and limitations

This was a read-only audit of the working branch. No repository files or mechanics have been changed. Ratings are qualitative design judgments informed by recorded card choices and current character builds, not measured shopping behavior or new simulation results. A mechanically sound niche item may still be a poor fit for this particular party; that fact alone does not justify removing it from the larger game.

The immediate goal is to make their first full capital shopping scene memorable: a market full of objects that tempt players to imagine what they could do, not merely what supplies they need to survive.
