# Character Creation

A character in Tales Untold is defined by three stats, a deck of nine cards, and what they carry. Everything else is fiction built on top of those foundations.

Once your character exists, `rules/combat.md` covers how a fight actually works, and `rules/resolution.md` covers checks, saves, and perception outside of one.

---

## Stats

All characters begin with:

| Stat | Starting Value |
|------|---------------|
| Body | 2 |
| Mind | 2 |
| Soul | 2 |

Distribute **3 additional points** among these stats. No single stat may exceed 5 at character creation. **That limit is for creation only; afterwards there is no ceiling** (Stat Increases, below).

---

## What Stats Do

**Each stat owns three things: one card colour, one derived resource, and one way of solving problems.**

| | **Body** | **Mind** | **Soul** |
|---|---|---|---|
| **Colour** | Red | Blue | Green |
| **Damage** | Body + die on Red | Mind + die on Blue | Soul + die on Green |
| **Derived** | **HP**, weighted 4× | **Hand size** (no minimum) | **Initiative**, 1d6 + Soul |
| **Also governs** | Physical speed and force | Reasoning and control | Reflexes |
| **Check** | Overcome a physical obstacle, impose physical control | Obtain or interpret information, solve, predict, argue | Create and hold bonds, resist spiritual pressure, enforce oaths |
| **Save** | Fatigue, falls, cold, pain, forced movement | Illusions, manipulation, memory interference | Fear, corruption, possession, despair |
| **Perception** | **Senses** — timing and physical signal | **Reason** — pattern and detail | **Read** — intent and weight |

**Maximum HP = (4 × Body) + Mind + Soul.** Body's share is weighted four times the other two.

**Deck size = Body + Mind + Soul.** That part is the rule, for players and creatures alike, so a character's deck is the same size as a creature of the same weight.

**Matching each colour's count to its stat is a heuristic, not a law** (`rules/cards.md`, Deck Building). It is a strong default — damage runs off the matching stat, so a matched deck has every card pulling at full strength — and a deck is still legal when it is off-ratio. **Making an off-ratio deck work is yours to figure out**, out of Traits, equipment and what particular cards do (`rules/cards.md`, Off-ratio decks).

---

### The three resources are three different currencies

That is the actual design, and it is worth understanding before you spend your three points.

- **Body buys durability.** How much you can absorb before it matters.
- **Mind buys options.** How many cards you are choosing between in each exchange.
- **Soul buys tempo.** Whether you are acting into their decision or they are acting into yours.

**Body is the only stat with no cleverness in it** — more damage and more HP, nothing else — which is exactly right for the colour whose whole identity is raw damage and the biggest dice.

**Mind is the only one that increases the number of decisions you make.** Cards are committed face down and revealed together (`rules/combat.md`, Attack Resolution), so hand size is the number of answers you get to compare before guessing. Mind 5 is not a bit better than Mind 4 at that. It is a different experience of the same fight.

---

### Speed is Body. Reflexes are Soul.

**This is the least intuitive part of the split and it is deliberate, so it is worth stating plainly.**

**Body is how fast you move.** Ground covered, force delivered, a door taken off its hinges. When the fiction asks how quickly somebody crossed a room, that is Body.

**Soul is how fast you *know*.** Initiative is not a footrace — it is who was already moving before the thing happened. **Reflex, here, is closer to a sixth sense than to a twitch**: the read, the prickle, the fact that you had turned around before you could have said why.

**Yes, real reflexes are physical, and Green therefore carries the tiniest crossover into Body's territory.** That is acknowledged rather than argued away. The game equates reflexes to intuition on purpose, for balance: **it keeps Body from owning both the damage ceiling and the turn order**, and it gives Soul — the stat of bonds, oaths and reading a room — something that matters in every single fight rather than only in the fights about people.

*A high-Body character gets there first. A high-Soul character was already going.*

---

### The consequence that drives deckbuilding

**A card's damage runs off its own colour's stat, not your best one.** A Mind 5 / Body 2 character playing a Red card deals Body damage — 2 and a die. That is why colour counts match stats: it keeps every card in your deck firing at full strength.

So **one point in a stat does three things at once**: bigger damage on that colour, one more card of that colour in your deck, and HP (four of it, if it is Body). A stat is a commitment, not a slider.

Your stat spread is a statement about how your character solves problems.

---

## Equipment

Every character has **5 equipment slots:**

- 1 **Weapon**
- 1 **Armor**
- 1 **Artifact**
- 2 **Accessories**

Only equipped items grant mechanical effects. Carrying something unequipped means carrying it — nothing more. **The slots are not a limit on what you own or carry**, only on how much is switched on at once; own six swords if you like, nobody is counting.

**Armor does not layer.** One body, one piece of armor doing the work. A mail shirt under a coat is a description of one armor, not two.

**Artifacts** are resonant objects closely aligned with a Seat's domain (`world/resonant-items.md`). They are not ordinary equipment. They carry weight — cosmological, narrative, and mechanical. Wearing one is a statement about what you're willing to be near.

**Accessories are the small stuff**, and they are deliberately the easiest category in the game to fill: a cloak that hides you, a ring that makes people listen, boots that hold a bank, a lens, a charm, a good pair of gloves.

- **An accessory modifies checks, saves and perception.** No damage, no Armour, no keywords, no card effects. The moment one of those touches a fight it is a Weapon, Armor or Artifact instead.
- **Initiative is the one exception, and it costs full price.** An accessory may add to your initiative roll — but initiative happens inside a fight, so it does not get the half-price discount, which was only ever the combat fraction (`rules/equipment.md`, Pricing Accessories). +1 at ~200 gold, +2 at ~800, and there is no +3.
- **Every accessory names a Skill tag and grants +1, +2 or +3 to it** — the same vocabulary as your own Skills (Skills, below): a specific trained action like Lockpicking or Persuasion, or one whole Perception mode, **which costs a tier more and stops at +2** (`rules/equipment.md`, Pricing Accessories). *Boots of +2 Climbing.* *A +1 Forgery lens.* Not "a ring that helps socially" — that is three tags in a coat.
- **They sit on the same tier ladder as weapons and armor, at half the price** — ~100, ~400, ~1,000 gold (`rules/equipment.md`). Half because half the table's time is a fight and an accessory is not in it. That makes a Tier 1 accessory the cheapest real purchase in the game, and usually the first.
- **A Skill and an accessory stack. Two accessories on the same tag do not.** Training and equipment are different sources, so Lockpicking plus a +2 lockpick charm is +4 — but a +1 and a +3 stealth item is +3, take the larger.

**Carried items** (potions, tools, objects picked up in the field) never needed a slot and still don't — using a consumable is a free action unless its own text says otherwise, and you can use your Action on one instead (`rules/combat.md`, Free Actions).

**Starting garb and weapon.** Every character chooses what they wear and carry at creation — a sword, a bow, a walking stick, a good coat, a set of tools, whatever fits the person you made. None of it has stats and none of it has a gold value: it grants no bonus, fills no slot, and can't be sold. Nobody is going to ask you what your sword's damage is; the cards are your damage, and **the gear is free precisely because it is not carrying anything.** Describe it, change it, lose it, replace it.

**Basic supplies are assumed, and there is no inventory list** *(Drew, 2026-09-27)*. Rope, torches, travelling rations, a waterskin, flint, a blanket — **a player says they have it and they have it**, within reason. Nobody writes it down, nobody tracks it, and nobody is asked to have bought it in advance.

***The limit is the person, not a list.*** The only reason a character would not have ordinary kit is that their own story says so, and that question answers itself off what is already written: **Code grew up in a dark vertical ruin where climbing is how you get anywhere, so rope and a light are second nature to him** (`places/abyssal-ruins.md`); **Kevin grew up in a temple that runs cargo boats** (`characters/ossian.md`); **Caine spent twenty years in an army.** *Two of the three fled somewhere in a hurry and it still does not bite, because they have been at the Nest two months and a port sells rope.*

**A specialist tool is a claim rather than an assumption** — lockpicks, a grappling hook, a disguise kit. Same test asked harder: *would this person have this, and why.* **A yes is fine and common**, because owning a thing was never the problem: **an object does not buy permission and does not buy success.** Having it is why the table might agree the attempt exists (What a discard buys, in `rules/resolution.md`); whether it works is still a check.

**And the check is where the GM holds the final say.** If an item would break a scene rather than solve a problem inside it, *the check does not work* — the item stays real and the attempt still happens. **That is a sparing tool with a stated cost**, and the rule for using it is in `rules/gm-guide.md`, When to Call for Rolls.

***Who the character is does not live here*** *(corrected 2026-09-27)*. It is in the stats, the cards, the Passives, a Trait, the Skills and the Price — and in Magic Expression, which puts what a card *looks like* in the player's hands rather than in an object's (Magic Expression, below). **A character holding nothing is not a character with something missing.** *This paragraph used to end "the gear is who you are," which took a true sentence about gear having no mechanical weight and turned it into a false one about gear carrying all the character weight. It also read as a demand — decide what you own before you are allowed to be somebody — which is the opposite of what the rule is for.*

<!-- print:skip-start -->
**And the first table to use this rule proved it in three directions at once** *(2026-09-27)*. Nobody coordinated it:

| | |
|---|---|
| **Caine** | **Chose no gear at all**, and asked for one object — a scrap of cloth with no bonus on it (`campaign/pat.md`, The scrap) |
| **Code** | **Gear is nearly incoherent for him.** He is a fixed quantity of metal that becomes other things; his one object is a book with no rules attached (`campaign/chris.md`) |
| **Kevin** | **Built entirely out of gear.** A grinder, a knife, a bandolier and three supply economies, and the character does not function without them (`campaign/kevin.md`) |

**A rule that supports both ends of that without a patch is priced correctly.** One character loses nothing by owning nothing and another is constructed out of what he carries, and neither needed an exception written for them.

**And none of the three reached for the obvious move**, which was worth noticing: an object grants no bonus but can still make an attempt *plausible*, so a packing list of quiet enablers was available to anybody who wanted one. **Nobody built one.** *Which is the good outcome and does not need a rule behind it — basic supplies are assumed anyway (above), so there was never anything to win by listing them, and* ***a list is not a person***: *"a man who left with a single object is a clearer character than a man with a packing list"* (`campaign/pat.md`).
<!-- print:skip-end -->

**Starting gold is set by the GM, once, and is capped at 40** (`rules/equipment.md`, Starting Gold). It is not a reward and it is not rolled — it is the one lever for levelling sheets that came out of creation holding very different amounts of *stuff*, since stats, cards and Passives are already even. **Nobody starts with enough to buy anything off the gear ladder**, which is deliberate: the cheapest real purchase is a Tier 1 accessory at ~100 gold and it is meant to arrive around session three, not session one.

**It still matters, constantly.** Not in a fight — out of one. What you happen to be carrying is a standing answer to problems the world puts in front of you, and the GM will take it seriously:

- A sword can dig. It can pry, wedge a door, cut a rope at arm's length, and reach something you'd rather not reach with your hand.
- A bow can shoot out a light across a room you don't want to cross.
- A heavy coat is a rope, a sack, a way to carry something too hot to hold, or the reason the cold doesn't get a check out of you.

So choose it as fiction, then use it as leverage. The character who thought about what they brought will find more doors open than the one who wrote "sword" and stopped thinking about it. That is the whole design: no numbers on it, real consequences from it.

See `rules/equipment.md` for the Weapon/Armor tier system and how to design new equipment, and `rules/items.md` for the full catalog of items already in the world.

---

## Starting Deck

Every character starts with **9 cards** drafted from the Oracle deck. *How* they get drafted is up to the table — what follows are two methods that work, not a required procedure. Any process that ends with nine cards chosen under real constraint is doing the job.

**Nine is not a constant — it is your total stats.** Maximum deck size equals Body + Mind + Soul, which is 9 for everyone at creation (2/2/2 plus the 3 you distributed) and moves only when a stat does. It is the same rule every creature in the world is built on (`rules/cards.md`, Deck Building), so a character's deck is the same size as a creature of the same weight.

### Method One — The Shared Offer

1. The GM presents **3 random cards** from the available pool.
2. Each player takes turns choosing **1** card.
3. Unchosen cards return to the pool.
4. Repeat, rotating pick order, until every player has **9 cards**.

Pick order alternates each round — if Player A picks first in round one, Player B picks first in round two. The pool is shared. Early picks shape what remains. A deck built alongside others is never identical to one built alone.

### Method Two — The Passing Piles

1. Split the Oracle deck into **piles as equal as they'll divide**, one per player.
2. Everyone looks at their own pile and takes **1 card** from it.
3. Pass the remaining pile **to the left**.
4. Repeat until every player has **9 cards**. Whatever is left in the piles returns to the Oracle.

This one plays differently. You see a whole pile at once, which means you also see what you are handing to the person next to you — and you will watch your own pile come back around, lighter, missing the card you were hoping would survive the trip. It rewards paying attention to what everyone else is building, and it makes denial a real option in a way the shared offer never does.

*Each pile has to survive nine passes, so this needs an Oracle of at least **9 cards per player** — the 63-card Oracle seats seven exactly, and the full 84 with the expansion seats nine. Past that the piles run dry before anyone finishes and the shared offer is the better method.*

### Method Three — The Packs

1. Shuffle the Oracle. Deal **one pack of 9** to each player and set the rest of the deck aside unseen.
2. Everyone looks at their own pack and takes **1 card**.
3. Pass the pack **to the left**, and repeat until every player has **9 cards total for their deck** — with three customs in hand that means **6 picks each**.
4. **Stop there. The packs are not emptied**, and what is left in them does not return to the Oracle.

**Closest to a trading-card draft, and the difference from Method Two is what stays hidden.** The Passing Piles divide the whole Oracle, so between them the table sees all of it. The Packs put a fixed 9 per player on the table and leave the rest face down — with three players that is 27 cards seen and **36 never looked at**. What is not drafted is not gone; it is unmet, and still in the deck for advancement and for whatever the advancement decks are built from afterwards.

*Needs exactly 9 cards per player, so the 63-card Oracle seats seven. Scales the same way Method Two does.*

**The remnant is the method's real output.** Stopping early leaves a few cards in every pack, and those cards are not leftovers — **they are the ones the whole table declined, repeatedly, with the pack in front of them.** Three players picking six from a nine-card pack means each pack passes each player **twice**, so a card still sitting there at the end was put in front of somebody and turned down **six times**. Set them aside. That is the strongest read on a card the table will ever hand you for free, and it costs nothing to collect (`cards/tiers/README.md` — when it matters, the answer is usually a tier move, not a rewrite).

---

### Declaring a Price

*(Price, the Second Cut.)*

At the close of character creation the player speaks one binding statement beginning with *I never*, *I must*, *I always*, *I cannot*, *Once I…*, or *Whenever…*.

**The adherence is the Price — not the statement.** Speaking the words costs nothing by itself; anyone can say a sentence. What's actually paid is everything that follows: every choice the pledge constrains, every situation where keeping it costs something real. No card is revealed at this step — there's nothing to reveal yet. The cost hasn't started accruing; it hasn't happened.

From that moment the statement is true at the table. When it is tested, the fiction treats it as binding. The player is expected to lean into it; the GM is expected to present situations that test it — the Price is being paid in exactly those moments, not at the moment of speaking.

Breaking the pledge incurs a higher cost — a curse, a forced card, a permanent mark, or another consequence the world exacts for the failure to keep what was named.

---

Examples

Once I have given my word before witnesses, I treat it as part of the structure of the world.
Whenever I am offered a safer path that requires me to look away, I refuse it.
I never abandon someone who has trusted me.
I cannot refuse a direct plea made in true need.
I must keep every promise I have spoken, no matter the cost.
I always finish what I start, even after its purpose has eroded.
I never leave a wound I have noticed unaddressed.
I cannot accept help that would place me in debt.
I must name what others refuse to name.
I always press against any constraint or oath until I know whether it holds.
I never look away from a reflection of my own past failure.
Once I have claimed someone as mine, I cannot leave them behind.
Whenever the edge of the Unheld is near, I move toward it.
I must settle every debt I carry, whether owed by me or to me.

---

## Hand Size

Your maximum hand size is **Mind**.

**Between scenes, everybody draws back up to it** *(Drew, 2026-12-26)*. So a card discarded for Advantage (`rules/resolution.md`) is gone for the scene, not for the day. Everybody also draws up to it when initiative is rolled (`rules/combat.md`, Turn Structure).

At the start of your turn, draw until you reach your hand size. If your deck is empty when you would draw, shuffle your discard pile into a new deck first, then draw.

---

## Skills

Pick **two** at creation — either a specific trained action (Lockpicking, Persuasion, Animal Handling, and the like) or a whole Perception mode (`rules/resolution.md`, Perception).

**Persuasion covers negotiating and bartering** *(Drew, 2026-12-24)*. A sheet that says Negotiation has the same Skill.

A Skill is a literal tag on the sheet, not a card. It either plainly covers what you're attempting or it doesn't — no table judgment call the way a card's name needs one. Mechanical effect: `rules/resolution.md`, Skills.

**A broad Skill bundles several tags into one, at +1 instead of +2** *(Drew, 2026-10-03)*. Persuasion, Deception and Intimidation as a single Skill is the example it was written for (`campaign/chris.md`, Skills). Agree the tags it covers with the GM when you take it and write them on the sheet — **it is still a literal tag, just a wider one**, and it covers exactly what it names. *Trading depth for reach is the whole deal: wider than any ordinary Skill, never as sharp as one.*

---

## Passives

Pick **two** at creation. Where a Skill is learned, a Passive is innate — something about what the character *is*, not something they were taught: liquid metal that reshapes into a weapon, a jaw built for a dogkin's bite. Not every character needs an exotic nature to have one, but the fiction has to actually support it — check it the same way a signature card gets checked, not granted by default.

Each Passive:

- Lives in its own zone, face up, separate from deck, hand, and discard — visible to the whole table at all times.
- Can be played as either an attack or a block. Playing one still spends your Action for the turn, the same as playing a card from hand — what's free is the resource, not the turn: no card is spent, and a Passive is never gone once used.
- Has a fixed shape, forever, chosen once at creation (or at Promotion) and never re-chosen after: one printed colour (locks the stat, same as any card — Red–Body, Green–Soul, Blue–Mind), a Range (Melee, Ranged, or Both — the fiction decides, same as any card), and a die. **d4 is the default.** A Passive that commits to Melee or Ranged only, instead of Both, can carry **d6** instead — the same trade the rest of the corpus already makes between a restriction and a bigger die.
- Carries no Effect and no Defense Effect. In their place: **Applies When**, the specific circumstance the fiction has to genuinely support for the Passive to be a legal play, this turn. A real gate, not a judgment call the way Advantage's name-check is — the same weight Range already carries. If the moment doesn't fit, the Passive isn't a worse option than a card in hand, it isn't an option at all. This is what keeps a card in hand the better choice whenever one actually fits, and keeps a card's own name a real design constraint rather than something a free fallback can always route around.
- No degradation, no growth on any of it — whatever shape it locks at creation is what it stays. A character's Stat Increases are the only thing that ever changes what it does.
- Grants Advantage on a check its printed name plausibly supports (`rules/resolution.md`, Advantage & Disadvantage) — the same judgment call a discarded card gets, except a Passive is never spent.
- Removes the effective floor a thin hand used to have. Hand and deck can both hit zero mid-fight; a Passive is always still there.

**Concealment.** Because a Passive's colour is fixed and printed, and the passives zone is visible to the whole table, whichever side is about to use one keeps that specific choice — which Passive, played as attack or block — concealed until simultaneous reveal, exactly like a hand card. A GM already running a screen for other reasons extends it to cover this; a table with no GM on one side (PvP) needs an equivalent for both.

Once concealment is resolved, a Passive plays exactly like any other card: `rules/combat.md`, Attack Resolution.

### Passives and Traits

**A Passive is a card. A Trait is a rule.**

A **Passive** is the card-shaped thing described above: printed colour, Range, die, an Applies When, sitting face up in its own zone. Playing one spends your Action exactly like playing a card from hand. What it saves you is the card, never the turn.

**A Passive can attack or block**, ruled 2026-09-19. It is a card, and a card defends — so it is a legal defence on any exchange its Range and its Applies When allow, exactly as it is a legal attack. It never leaves its zone either way.

*This is load-bearing and is easy to under-read.* **A character holding a Both-range Passive is never without a legal defence**, whatever is in their hand — measured at **0.0% no-legal-defence across all three stat spreads**, against 38.8%, 19.4% and 41.7% without one. It is the floor under every character, and it is most of what stops a low-Mind character from being punished for a small hand.

*When to reach for it is a question about cards, not about strength.* A Passive costs nothing — it never leaves its zone — and a card out of hand is gone until you draw back up at the start of your turn. So the question at any exchange is whether you can afford the card, and that is answerable: count the enemy turns before your own, divide by how many of you are standing, and if your hand covers that many more blocks the card is free to spend. **The Passive is for when it does not.** `combat-simulations/README.md`, What Passives are actually for.

A **Trait** is rules text that is simply true. It costs no Action, is never played, has no colour or die, and is never a choice — Armour 2, a bite that re-grants Rooted, a nose that can't be Blinded, a spirit's rolled HP. If a thing spends an Action, it is not a Trait; it is a card, and it should be written as one.

**Creatures have Traits, not Passives** (`bestiary/`). Every creature stat block uses that word now. The distinction matters because a creature's innate rules and a player's Passive were never the same object and shared a name for no reason: a Minotaur's Relentless has no die, no colour, and nothing to play it on.

**A player character can carry a Trait too**, and it doesn't cost them a Passive slot — it isn't one. Pat's Wild Magic Summoning is a Trait (`campaign/pat.md`): a line on the sheet, always true, rolling a spirit's HP when a card summons one, alongside his two actual Passives.

---

### Passives, Skills, and Ancestry

**Ancestry is where most Passives come from, and it is the only way ancestry touches the sheet.** There is no ancestry table, no stat modifier, and no list of granted abilities. What a character's people does is decide what they can justify here — STRONGJAW is a dogkin's bite, ADAPTIVE CAMOUFLAGE is Glasskin skin (`factions-and-races/README.md`) — and that constraint at creation is the entire mechanic. Ancestry isn't the only source; an innate nature that isn't a people works the same way (`campaign/passives.md`, AMALGAMOUS FORM).

**A Passive you can't justify becomes a Skill instead.** A human with a real natural ability takes the corresponding Passive like anybody else. A human without one isn't short a resource — they take an extra Skill in its place, and a character who can justify neither Passive takes four Skills. Trained breadth is what a body that doesn't do anything unusual has instead.

The exchange is **one Skill per unjustified Passive**, so every character leaves creation holding four of something.

**Nothing about this is a hard restriction list.** No file says which Passives a race may take, and none should. The check is the same one every signature card gets: does the fiction actually support this, for this character, from this people. A Glasskin taking something other than ADAPTIVE CAMOUFLAGE is fine if they can support it. A human taking a Passive is fine if they can support it.

---

Gaining a Passive beyond your starting two: see Promotion, under Advancement, below.

---

## The Oracle Deck

The Oracle is the living reward pool — the mechanism by which the world responds to what the party survives.

The Oracle Deck contains:
- All cards currently available as player rewards
- Unchosen cards from character creation
- Enemy signature cards recovered as loot

After each encounter, the GM may add new cards to the Oracle — ones fictionally relevant to what just happened, where the party is, or what they're becoming.

Players may also propose custom cards as the campaign develops. These enter the Oracle at GM discretion.

---

## Magic Expression

When you play a card, you choose what it looks like.

The card tells you the mechanical outcome — the stat, the damage die, the effect. What it doesn't tell you is how your character gets there. That part is yours.

A Body card might be a punch, a shove, a weapon strike, the ground shifting underfoot. A Mind card might be a precise observation, a feint, a command that lands exactly right. A Soul card might be a ward, a breath, a moment of held stillness that changes the room.

None of it is wrong as long as it fits your character. The cards are a frame. You're the one making it mean something.

You don't have to explain the metaphysics. Neither does your character.

### Working without a card

*(2026-09-27.)* **A character's deck is not the limit of what their magic is.** The section above says the card gives the outcome and the look is yours. The question underneath it is what happens when a player wants an outcome **no card in their hand covers** — Pat sending a spirit ahead to scout, when nothing in his nine says scout.

**The answer is yes, and it costs a Price.** *Nothing here is exempt from cost* (`rules/equipment.md`, The Price): the world permits the working and then answers it. **A card is a working that has already been paid for** — bought at creation or earned at advancement — which is why playing one costs an Action and nothing else. **Off-card there is nothing standing between the character and the world, so the world collects directly.**

**The Price is negotiated before the working happens**, and the negotiation is the player proposing and the GM deciding.

***That is not the character choosing their own Price, which stays barred*** (`rules/equipment.md`: nobody chooses their own Price, and skill shifts *where* a Price lands rather than whether it is paid or how much). **The player and the character are two different people.** The character reaches out and finds out what it costs; the table agrees what that was. *Exactly the split the game already runs when a table negotiates which stat a save uses* (`rules/resolution.md`, Core Resolution).

**Negotiating first is the point rather than a politeness.** A Price named afterwards is a punishment. **A Price named before is a decision** — the player hears the cost and can decline and do something else. *So the sequence is: say what you want, hear what it costs, then choose.*

**What a Price is made of.** Everything `rules/equipment.md` says about Artifact Prices holds here — it answers the shape of what was taken, it scales with magnitude, and it need not land only on whoever reached. The currencies this game has to hand: **HP; a card out of hand or off the top; an Exhaust or a Wound into the deck; time on whatever clock is running; control, where the thing arrives and is not yours; and being noticed by something that was not watching before.** *That last one is the most useful and the least mechanical.*

**A floor, so that negotiable does not drift to free: the Price has to cost something this session will notice.** A cost that lands only in some later session nobody has planned is not a Price, it is a promise.

**And a ceiling on how often.** Off-card working is for the thing a player wants that their deck cannot say — not a second way to take a turn. ***If it is happening every session then the card is missing, not the rule.*** Write the card and put it in that character's advancement deck (Advancement, below), where a working that keeps being wanted belongs.

<!-- print:skip-start -->
**Worked example, 2026-09-27 — the scouting spirit, and the Price is control.** Pat wants to send a spirit up the road ahead of the party. Nothing in his nine cards says scout, so it is off-card, and **the Price is that the spirit goes and what comes back is what it noticed** — not an answer to the question he asked. He wanted to know how many are at the gate. He learns there is meat somewhere past it, that two of them smell like the river, and that something under the cart did not like being looked at.

*Why control is the right currency here rather than HP or a card.* **The working succeeded** — charging HP for it would make the Price a tax on trying, which is the thing a flat cost always becomes. Control is instead **the shape of what was taken**: he asked the world for a creature to act on his behalf and got one, and a creature acting on your behalf is not you. **A spirit that reports exactly what was asked is a free card. A spirit that reports what it saw is a working with a cost inside it.**

*And it is the easy ruling to make at the table, which matters more than it sounds.* The GM does not have to price an exchange or invent a consequence — **they answer as the dog.** It also repeats without inflating: the cost does not climb the fifth time, it is the same shape every time, and a player who keeps paying it is learning to ask questions a dog can answer. *Which is a better skill than having the card.*
<!-- print:skip-end -->

---

## Advancement

### End of Session
The GM reveals **3 cards**; the player chooses **1** to add to their deck permanently.

### One Advancement Deck Per Player

*Set 2026-09-24.* **The shared Oracle deck splits into a separate deck per player**, and from that point it is simpler to call it the **advancement deck**. The split happens once character creation and deck building are done, **and after the first night's advancement** — so the table's first draft is still dealt from one pool, together, the way learning the game should be.

**The reason is custom cards.** Every character carries cards nobody else should ever draw: three signature customs each, Passives, and — where a player is building them — spotlight cards earned from that character's own scenes (`experimental/code-concept-cards.md`). **A single shared pool leaks them.** Kevin drawing SEED, or Pat drawing a card that is a memory of a night Code survived, is not a lucky draw; it is somebody else's life turning up in your hand.

**So a card a character earns goes into that character's advancement deck and nowhere else.** The pools diverge from the split onward, and they are meant to — after a long campaign, what a player is drawing from is a record of who their character has become rather than a pile everyone shares.

**What each deck holds at the split: the cards nobody ever saw.** Running Method Three (The Packs, above), the Oracle is only partly spent at creation — the drafted packs and the cards revealed at the first advancement are a fraction of it, and the rest was never turned face up. **That unseen remainder is what the advancement decks are built from, split by character rather than dealt at random**: the GM assigns each card to the player it suits. Nothing needs printing twice, and no card is in two decks at once.

**Permanently yours is not the same as in your deck.** Maximum deck size is your total stats (see Starting Deck, above), and a card that doesn't fit goes to your **card bank**: kept, permanent, and out of the shuffle. A long campaign doesn't thicken the deck — it deepens what's behind it.

**Advancement is when the bank opens.** Swap between deck and bank freely then, in either direction and as many cards as you like, as long as the deck ends at or under its maximum. Between advancements the deck is what it is.

### Stat Increases
**There is no ceiling on a stat after creation; it can keep rising for as long as the character earns it** *(Drew, 2026-12-22)*. The maximum of 5 applies only while making a character (Stats, above).

Stat increases are rare and are not tied to card count. They are earned by **pivotal character development** — a moment where something in the character genuinely and permanently changes — and what qualifies is the GM's call. **They are taken at advancement**, like everything else that changes a sheet permanently: the moment earns the increase, advancement is where it lands.

These moments should feel earned, not scheduled.

A stat increase raises maximum deck size by 1, since the maximum is the stat total. Because it happens at advancement, the new slot can be filled from the bank in the same sitting.

### Promotion

A card played enough, meaningfully, can become a Passive beyond your starting two — the Oracle's own way of recognizing what a character has already shown itself to be.

**Nothing converts.** A promoted Passive is authored fresh, in the fixed Passive shape (see Passives, above) — not a stat translation of the card that earned it. The old card's specific die, Effect, and Defense Effect don't survive; what survives is what the card meant. STRIKE promoted isn't a d4 version of STRIKE — it's a new Passive built around whatever STRIKE revealed about the character who kept playing it.

**Not every card clears that bar.** A card with a real fictional throughline about identity — not just a good trick — is what Promotion is for. A card that's purely a mechanical maneuver, with nothing to say about who the character *is*, doesn't become a Passive just because it got played a lot; that kind of heavy use is better rewarded another way — a Bonus Card, a Distance pick that leans into it.

The retiring card is out of circulation, same as any card leaving a deck permanently (Permanent Removal, below).

**Promotion isn't the only door.** A Passive can also be granted directly, GM's call, when the fiction earns it outright — a fusion, an awakening, a bond taking hold — with no card involved at all. That's the same authority that lets a character start with a Passive at creation with no play history behind it yet; Promotion is just the version of that authority that runs through a card already in play.

### Other Ways the Deck Changes

**Bonus Cards** — Exceptional fiction, clever play, or the right action at the right moment may occasionally earn an extra card outside the normal end-of-session reward. Rare. Entirely at GM discretion.

**Permanent Removal** — **A permanently removed card is out of circulation. It does not go back into an advancement deck** *(Drew, 2026-12-22)*. This can be a boon (cutting a weak card to tighten what remains) or a bane (losing something valuable as a consequence). A deck that has had things removed is not diminished — it is shaped.

This is a different thing from banking a card, and the difference is whether you still own it. A banked card is out of the deck and still yours; a removed card is gone, and a card removed as a consequence does not land safely in the bank on the way out.

**Curse & Status Cards** — Certain encounters, locations, or narrative consequences can force cards into a player's deck. These are not chosen. They represent something the character is carrying — a wound, a debt, a mark left by the world. They may be removable. They may not be.

**They sit outside the cap.** A curse does not evict one of your cards to make room for itself — it goes on top, and your deck is simply larger than your stats until you are rid of it. That is the shape of the cost: the deck you built is still in there whole, diluted, and every draw is a little less likely to find it.

<!-- print:skip-start -->
---

## Design notes

**This file had two open questions, and Drew settled both on 2026-12-22.**

- **Where a permanently removed card goes.** *Out of circulation* (Permanent Removal, above). **Promotion used to say its retiring card "returns to the GM/Oracle pool, same as any card leaving a deck permanently"**; it follows the same ruling now.
- **What pays for an off-ratio deck.** *Nothing has to. The player works it out* (`rules/cards.md`, Off-ratio decks).

**Negotiation and Persuasion were two names for one Skill.** The accessories and the examples here said Negotiation, Flint's sheet said Persuasion (`campaign/kevin.md`, Skills), and nothing said whether one helped the other. *Drew made them one on 2026-12-24.*

**The stat ceiling was never written down for after creation**, so the creation limit of 5 could be read as permanent. *It isn't* (Stat Increases, above).
<!-- print:skip-end -->
