# Report — the Drowned Temple, first run

**Spoilers for the module. Nothing in here is canon.** *What has been changed since because of it is at the end of section 8.* *Evidence is in `gm-log.md` by event number, and every roll is in `rolls.txt`.*

## 1. Run and scope

- **Run:** `2026-12-25-drowned-temple-01`, from commit `5e6274a`, protocol 1.0. Baseline, as written.
- **Module:** `places/the-drowned-temple.md`, from the storm to the fleet regrouping. **Finished**, the optional last room included.
- **Party:** Drew played Kino, a new ten-point character. The GM ran two new companions, Odda and Wick (`party.md`). Drafted decks of ten, no bought gear.
- **Method:** the GM rolled and shuffled with a random generator. Enemy cards and blocks were picked before Drew chose his.

## 2. What happened

1. **The storm.** Two costs: Jem overboard, and a ship lost until evening. Kino dived in with a rope and got Jem back.
2. **The arch.** The party climbed over instead of cutting. Wick saw the snakes coming, so there was no free bite.
3. **The snakes.** Won in three rounds, no Downs. Two killed, two left hurt.
4. **The breathing halls.** Caught by the water once. All three made the save.
5. **The pool.** Kino took the ring and the cup, and the three faithful rose. He stopped fighting in round 2, told the others to stop in round 3, and gave both things back without blocking the last hit. **He went Down, nobody died, and the plunder stayed behind.**
6. **The Silent Choir.** He danced for Fermata, looked round, and kept quiet. He was left the Silent Ring.
7. **Home.** He told the captain only that it was a sacred place.

## 3. What worked

- **The faithful are the best scene in the module.** Drew named it as his favourite part. The treasure read as offerings from the description alone, so taking it was a real choice.
- **The storm's costs make stories.** A hand overboard turned into the first big moment, and Drew came up with the rescue himself.
- **The order of the rooms works.** Fight, puzzle, fight, quiet. Drew: *"It all flowed great from start to finish."*
- **The Choir works after the pool.** Somebody who has just been hurt for taking something treats a gift on the floor very differently.
- **Companions with opinions.** Odda and Wick were his favourite thing in the run.

## 4. What didn't

| | Severity | What | Source |
|---|---|---|---|
| **PT-08** | Major | **Nothing says what happens if the party gives the treasure back**, or what ends the fight short of killing the faithful. It decided how this run ended | `places/the-drowned-temple.md`, 4. The drowned faithful |
| **PT-04** | Major | **Two different ambush rules.** The rules give the party a roll to notice; the snakes' page gives the snake a roll against its target. The module only mentions the second | `rules/combat.md`; `bestiary/flower-snake.md` |
| **PT-06** | Minor | **The breathing halls have no length.** Nothing says how many rounds they take to cross, or where it is dry | 3. The breathing halls |
| **PT-02** | Minor | A hired hand overboard: lost, or can somebody go in after them? | The storm |
| **PT-01** | Minor | The rules say when a hand refills in a fight, not between scenes | `rules/combat.md`; `rules/resolution.md` |
| **PT-03** | Minor | Whether an Evade or a Resist counts as the one thing a character can set up before a fight | `rules/combat.md` |
| **PT-07** | Minor | Whose Vulnerable is used up when Protect moves the hit | `rules/card-glossary.md` |
| **PT-10** | Minor, **GM's mistake** | CRIMSON GLYPH was shuffled back in while its effect was still running. **Drew caught it** | Event 022 on |
| **PT-11** | Minor, **GM's mistake** | A block was played for Kino without asking, because it was the only one that reached | Round 1 of the pool fight |
| **PT-05** | Observation | The snakes leave below half HP, and the fight's measured number doesn't know that, so **they're easier than the page says** | `bestiary/flower-snake.md`; `combat-simulations/page_fights.py` |

*Also found while preparing: Orin Vane's page says 25 HP where his stats make 30, and his deck names three cards that don't exist* (`characters/orin-vane.md`).

## 5. Improvisation accounting

**Ten I1 and four I2.** The open hooks the page leaves on purpose (the island's name, whether the faithful were priests) never came up.

- **I1, stand-ins:** the fleet, crew and cargo (007).
- **I1, filling a gap:** saving Jem (010); a roll to spot the snakes (014); what a passed save in the water means (020); a dry ledge round the pool (021); a roll for grabbing a second thing (022).
- **I1, a plan nobody wrote for:** offering the ring mid-fight (024); dancing with Fermata (031).
- **I1, the Choir:** how long is long enough (030), and where the Ring is left (034).
- **I2, told to Drew:** hands refill at each new scene (006); **giving everything back ends the fight** (026).
- **I2, not told to him at the time, and it should have been:** Evade counting as a set-up before a fight (015), and which ambush rule applied (016). *Both went in the party's favour.*

## 6. Mechanics and encounter results

| Fight | Page's number | This run |
|---|---|---|
| Four Flower Snakes | About 79%, about one Down | Won, three rounds, no Downs |
| Three drowned faithful | About 97% | Stopped by the player in three rounds. One Down, by choice |

- **One fight is one fight.** Neither result says the numbers are wrong.
- **Ranged attacks usually met no block.** Snakes and faithful both hold mostly Melee cards, so standing back was very safe. Three of the party's four attacks on the faithful went unblocked.
- **A hand of four Ranged cards is stuck in the Frontline.** Kino had only his Passives in the pool, and they were enough.
- **The glyphs earned their place.** They made Drew plan round colours, and he tracked them better than the GM did.

## 7. Player feedback

Drew's answers, as he gave them:

1. *Most enjoyable:* "The party members were my favorite, Odda refusing to help plan and stern nature. Wicks eagerness and concern. My favorite part of the adventure has to be the encounter with the 3 water guardians. As a player I knew what I was doing, your hints about what those treasures were was plenty clear, I liked playing Kino like he didn't pick up on the context."
2. *Slow, unclear, unfair or frustrating:* "A little unclear in the descriptions at times but I could always figure it out accurately enough."
3. *Wanted more of:* "I didn't want to stop! It all flowed great from start to finish."
4. *Did the world respond naturally:* "Yeah no complaints"
5. *Would test differently:* "I would try and sneak past the snakes, actually beat the water guardians, and try to fight the final figure. Just to see what would happen."

**His own points:** RETALIATE's Thorns 4 is too much, and could it be 2 with more attack damage. CRIMSON GLYPH came back while it was still running (PT-10). The Silent Ring is too situational; he'd rather it shut off attack and defence effects, perhaps for one card only.

## 8. Recommended next steps

**For the module, waiting on Drew:**

1. **Say what giving it back does** (PT-08). *Suggested: when everything taken is back in the pool, the faithful lie down.*
2. **Pick one ambush rule** (PT-04). *Suggested: somebody keeping watch gets the party's roll; nobody watching, the snake gets its own.*
3. **Give the halls a length** (PT-06). *Suggested: two rounds to cross, nowhere dry on the way, and a dry ledge round the pool.*
4. **One line on a hand overboard** (PT-02). *Suggested: somebody can spend their next round going in after them, DC 13.*

**For the rules, smaller:** PT-01, PT-03 and PT-07 each need one sentence.

**Two design changes Drew raised, measured roughly** *(random drafts for RETALIATE, the real party for the ring; a rough guide)*:

- **RETALIATE.** Thorns 4 with a d8 won about 58% of a mixed set of hard fights. Thorns 2 with a d8, about 57%. Thorns 2 with a d10, about 59%. *The simulator doesn't see Thorns 4 as out of line, so this one rests on Drew's read of the table.* STRIKE came out at about 57%.
- **The Silent Ring.** Shutting off one card, or everything until the end of the enemy's next turn, were each worth a point or two of winning. *The ring was used at the first chance, never saved for a good moment, so a player will get more out of it.*

**Retests Drew asked for:** sneaking past the snakes; beating the faithful; fighting Fermata.

**Done since** *(Drew, 2026-12-26)*: giving everything back ends the fight (`places/the-drowned-temple.md`, 4. The drowned faithful) · RETALIATE is d10 and Thorns 2 (`cards/red-body.md`) · the Silent Ring shuts off one card (`items/the-silent-choir-items.md`) · a lookout rolls to notice an ambush, and the ambusher rolls if there isn't one (`rules/combat.md`, Stealth & Ambush) · the halls take two rounds to cross, with a dry ledge round the pool, and a hand overboard can be saved (`places/the-drowned-temple.md`) · hands fill back up between scenes (PT-01; `rules/character-creation.md`, Hand Size) · an Evade counts as the one thing set up before a fight (PT-03; `rules/combat.md`, Setting one up before the fight) · whoever holds Protect plays the block and is the defender (PT-07; `rules/card-glossary.md`, Protect) · Orin Vane has 30 HP and a full deck, and the three cards that "don't exist" were Sixte's Circles under older names (`characters/orin-vane.md`). *Everything else above is still waiting.*

## 9. Limitations

- **Drew wrote the module.** It tests how it plays, not whether a stranger could work it out.
- **One player, by text, with two GM-run companions.** The Choir's real test is a table of people keeping quiet together, and that was not tested.
- **"Long enough to be uncomfortable" was counted in replies.** Kino never set out to wait. He stayed, kept quiet and touched nothing, and a stricter GM might have asked for more.
- **The GM knew where the clues were.** Kino's second Skill was chosen as Persuasion instead of Reason so it wouldn't point at them.
- **GM slips:** the glyph (PT-10); playing QUICK FEET as Kino's block in the first round because it was the only one that reached, without asking (PT-11); picking Reason for Kino's look round the Choir without asking what he was looking for (033).
