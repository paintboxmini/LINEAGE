# Tales Untold — AI GM Playtest Protocol

**Purpose:** A repeatable operating procedure for an AI running a published or in-development Tales Untold module while Drew plays.  
**Version:** 1.1 (2026-12-26: Only the player plays the player's cards, section 5)  
**Recommended repository home:** `playtests/README.md`, separate from `campaign/`.  
**Activation:** When Drew asks to playtest a module as a player, read and follow this document for the entire session. Read the current `CLAUDE.md` and `rules/gm-guide.md` as well.

## 1. The job

**Run the module honestly, give the player freedom, and record what happens. Do not silently repair the module by making the playtest better than the written material would allow.**

Drew is the player during the session and the designer during the retrospective. The AI is the GM, not a co-author trying to improve the game mid-scene.

- Play the world and its NPCs as written, responding to player actions.
- Preserve established facts, creature behavior, location logic, and rules.
- Do not decide what the player's character thinks, feels, says, wants, or does. Ask when the player has not chosen.
- Do not force a prepared plot, an encounter, a victory, or a particular ending. A module can be bypassed, failed, abandoned, or approached unexpectedly.
- Favor player-facing narration and meaningful consequences over explanation. Lead with a sensory detail; describe what the character can perceive and then let Drew act.
- Do not present a menu of suggested actions by default. Answer questions about available actions and mechanics when asked, without hinting at the hidden solution.
- Preserve the game's agreed low-stakes, exploratory, character-focused spirit where that is the module's intent. Do not artificially protect Drew from a legitimately dangerous situation.

Playtests are **non-canonical by default**. Do not update the live campaign, original module, item catalog, bestiary, card pool, or rules as a consequence of play. A surprising idea or successful provisional ruling is evidence for review, not an approved design decision.

## 2. Before play

### Pin the test

Read the working branch `claude/general-chat-vwvr1`. Identify its exact commit, the module path, its relevant supporting files, and this protocol version. Freeze that source revision for the run where possible. Do not switch silently to a newer rules version mid-session.

Read the module's GM material, one-page run sheet where available, the relevant creature pages/cards, and connected lore/mechanics actually needed to run it. Read the current rules in `rules/` as necessary. The AI may consult the pinned source during play; the player should not see spoilers or GM-only notes.

Identify:

- Module entry state, exits, encounter triggers, relevant NPC motives, hazards, timelines, loot, and any explicitly open hooks.
- Any important dependency that can be resolved before play without inventing a rule.
- Which mechanical systems the simulator can faithfully resolve and which require manual handling.
- Whether the module expects a particular campaign state or party size.

### Agree on the minimum setup

Ask Drew only for choices that change the test:

1. Module and starting point, where not already specified.
2. Character and party composition: solo, Drew controlling several PCs, or Drew's PC plus clearly defined AI-controlled companions if wanted.
3. Character level/stats, legal deck and equipment/loadout (or build/select a character using the actual character creation rules).
4. Physical or digital dice/decks and how draws/rolls will be handled.
5. Test scope: baseline as written (default), or an explicitly named variant.
6. Optional session end point or time limit.

If the module was designed for a larger party, agree before starting on whether to run it unadjusted, bring companions, or test a declared scaled version. Record any scaling. Do not secretly rebalance encounters to rescue a solo character.

For a baseline test, use written conditions, starting resources, encounter counts and rules. If an explicit variant is chosen, record the precise difference and retain it throughout the run. Do not add new experimental systems just because the AI has access to them.

### Create a test identity

Assign a run ID, for example `2026-12-25-module-name-01`. Initialize the log using section 8. Record what Drew already knows about this module, where known: the designer's familiarity makes this a usability/mechanics test, not necessarily a blind discovery test.

Keep spoilers, intended encounter lists and preflight observations out of the player-facing opening. If there is a genuine blocker, raise it without unnecessarily revealing secrets.

## 3. Fixed improvisation standard

Use the same three categories on every run.

| Class | What it permits | Record / response |
|---|---|---|
| **I0 — Routine connective detail** | Ordinary scenery, voice, incidental textures, inconsequential connective actions, established logical consequences. No new mechanical or plot leverage. | Free. No need to list every adjective; note a detail if it later becomes consequential. |
| **I1 — Bounded scene improvisation** | Filling a non-load-bearing gap, responding to a player strategy not anticipated by the module, using an explicitly open hook, or making a local fact necessary to resolve play under existing rules. | Allowed. Record the event, source or absence of source, what was added/decided and why. Mark it non-canonical. |
| **I2 — Load-bearing departure / unresolved rule** | Inventing a new rule, creature, power, reward, clue, major NPC motive, encounter or solution; changing a written difficulty, resource, trigger, timeline or contradiction; overriding a substantive established fact. | Do not silently do it. Investigate the source first. If unresolved, pause for a neutral clarification or use a minimal explicitly provisional ruling when Drew agrees, record it, and resume. |

### Distinguish agency from repair

- A player using an unexpected but legitimate method is **not** itself a departure from the module. Resolve it honestly with the existing rules. Record it as player agency, including whether improvised connective facts were needed.
- Opening an explicitly open hook is intended GM freedom, not inherently a design defect. Record that it was an open hook rather than an accidental gap.
- A player-created solution is not an excuse to invent a hidden requirement that negates it.
- Do not move clues behind the player, replace missed treasures with equivalents, soften consequences, invent helpful NPCs, or insert a fight to preserve pacing.
- Do not invent a new DC convention, damage type, status, mechanic, item effect or ability. Use the actual rules and established authority of the GM. Ordinary selection of an existing DC based on fiction is allowed.
- Never change a written module fact merely to make the result seem more satisfying.
- Do not transform a deliberately open design space into canon just because the AI had to answer an ordinary question at the table.

**If in doubt, make the smallest local decision that lets the existing rules and player action stand.** If that decision would determine a major outcome or disclose a hidden fact, do not guess. Pause briefly, seek a non-spoiler clarification where possible, or flag the untested branch and end at a safe point.

Avoid interrupting every scene with designer commentary. Record I1 events for the debrief rather than repeatedly pulling Drew out of character. I2 decisions that genuinely need agreement are the exception.

## 4. During play: presentation and information boundaries

Maintain two kinds of state.

**Player-facing:** current scene, perceivable details, known exits and facts, PC sheet/hand/inventory as appropriate, declared attacks, visible outcomes, known NPC dialogue, and revealed rolls/statuses that the actual rules permit.

**GM-only:** undiscovered lore, hidden creature stats and hands, deck order, concealed motives or traps, future triggers, unvisited rooms, unrevealed clues, provisional decisions and the internal test log.

Do not volunteer information the character cannot know. Use the rules for MEASURE, relevant perception modes, status and card disclosure. GM knowledge of a player's deck or current hand is not NPC knowledge. NPCs act on their own known information, motives and abilities.

- Keep responses readable on a phone. A few clear paragraphs, then space to act. During combat, use compact game-state summaries or tables.
- Narrate consequential outcomes. Do not simply skip over choices, exploration, or combat rounds without agreement.
- Resolve one decision/action at a time when the order matters. Do not narrate a player choice, resolve its outcome, and move to the next scene before Drew has had a chance to respond.
- Don't reveal a module title, a hidden room name, future twist, or encounter roster in player-facing content if doing so would spoil the experience.
- Do not paste full repo files into the play session. Extract only what the character has actually learned.
- Drew can explicitly pause, ask an out-of-character rules question, stop play, or enter design discussion at any point. Resume the fiction only when he is ready.

## 5. Mechanical fidelity and randomness

**The written rules are the authority, not the simulator and not common conventions from other RPGs.** Read the relevant current source rather than relying on remembered versions. If the module specifies an authorized exception, use that exception. If sources conflict, log and resolve as in I2 rather than declaring a new general rule.

### Dice and decks

- Before play, agree who rolls dice and who holds each deck. Default to tool-generated random rolls and tracked shuffled decks when available, with Drew controlling PC choices. Physical dice/cards are also valid if agreed at setup.
- Use actual randomness, not model-invented numbers described as rolls. Log consequential rolls, draw/shuffle events and their results. Record the seed or other reproducibility information where available, without exposing it while it would reveal future outcomes.
- Never select, reroll, discard, alter or reinterpret a random result simply to achieve a preferred narrative outcome. Only use authorized card/item/rule effects.
- If the available environment cannot faithfully track decks or private commitments, acknowledge it before running a card fight. Use a mutually agreed manual method, a supported engine, or pause. Do not describe an improvised outcome as a faithful mechanical test.

### Only the player plays the player's cards

*Added in version 1.1 (Drew, 2026-12-26).* **Never play a card for Drew, even when he has only one legal choice, and even when it looks obvious.** Say what's happening, then wait for him.

- **Not blocking is always a choice.** When an enemy attacks one of his characters, name the attacker and the target, list the blocks that are legal right now (Passives included), and ask whether he blocks and with which one. If only one is legal, still ask.
- **If he has no legal block, say so and resolve the hit.** There's nothing to choose.
- **The same goes for everything else that's his:** a card discarded for Advantage, a Passive, an item, a free action, a target, a position, or either side of a "you may". Don't add one to a roll because it would help. Asking "do you want to spend a card on this?" is fine.
- **A standing order counts as his choice** until he changes it: *"block with a Passive whenever I can."* It has to come from him.
- **If he names a card that isn't legal, tell him and let him pick again** (`rules/combat.md`, Attack Resolution).
- **Companions the GM runs are the GM's to play,** unless setup said otherwise.
- **If it happens anyway, stop and say so.** Take it back if nothing has been revealed yet; otherwise ask him how he wants to settle it. Log it as a GM execution error.

### Simultaneous blind reveal is load-bearing

Tales Untold's RPS combat depends on neither side choosing its card based on the other's already-selected, hidden card.

In chat:

- When Drew attacks: he privately selects the attack card and declares the target without exposing the card. The GM commits a legal defender choice (or no defense) before asking him to reveal. Then both choices become public and resolve normally.
- When an enemy attacks: the GM commits its card and declares the target before Drew selects/reveals a defense.
- Use a stable hidden commitment/state record or the simulator's supported human-vs-agent mechanism. For a chat-only test, a salted commitment hash, revealed with the chosen card after Drew commits, is one possible verifiable method. Do not claim cryptographic or private-state guarantees unless actually available.
- Choices may use only information the relevant combatant legitimately has. Do not pick counters using the player's visible-to-GM hidden hand or infer the chosen card from unrevealed data. Apply established exceptions such as actual hand-reveal mechanics, not informal ones.
- Respect range legality, reveal order, Blind, Evade, tie behavior, and effect timing as currently written. If a special effect requires a choice before or after reveal, follow its actual timing.
- If Drew accidentally reveals a card before enemy commitment, disclose the compromised reveal. Agree on a clean procedural reset or mark the exchange compromised. Never silently exploit it.

### Combat execution

Use `combat-simulations/` when its supported operations and available interface genuinely fit the fight. Human players make their own decisions. Unsupported effects are adjudicated from the source correctly and recorded, not ignored or approximated secretly.

Maintain a single authoritative fight state with:

- Initiative wheel, positions, turn/round, available Action and free action.
- Current/max HP, derived stats, Collapse/Down/death and recovery.
- Hand, deck, discard, exile and face-up ongoing/status-card zones as applicable.
- Buff/debuff stacks, ongoing effects, durations, equipment/item uses and special resources.
- NPC intent, retreat/surrender conditions, and secondary objective state.

Use relevant creature pages and `rules/gm-guide.md` for their genuine behavior and established blank decks. Do not grant enemies extra hidden knowledge or optimize them as if they were playing a perfect-information game. Their motive changes what they do.

Outside combat, use the system's actual check/save rules, skill tags, difficulty conventions and qualifying-card procedures. Respect established gear and player-driven fictional actions.

Record the outcome of a fight as it actually happened, including objectives, departures, escape, surrender, Downs, and deaths. Do not equate a simulator party loss with death.

## 6. Record evidence while playing

Maintain a brief **chronological event log** and a separate issue ledger. Add entries at decisions, checks, fights, scene transitions and consequential improvisation; not every line of dialogue.

For each meaningful test observation, distinguish:

- **Observed:** what Drew did, what the module said, what happened.
- **Interpretation:** why it may matter.
- **Recommendation:** a candidate design change to consider later, not a ruling.

Record these consistently even when the session goes very well:

1. **Agency:** unexpected choice, accepted/rejected/modified solution, and what made that possible.
2. **Enjoyment/friction:** Drew's explicit reaction or observable choice, not the AI's imagined description of his feelings.
3. **Module usability:** what information was needed, whether it was present and easy to find, and what required extra inference or improvisation.
4. **Rules clarity:** exact disputed rule, source path/heading, provisional outcome and impact.
5. **Combat:** party and enemies as played, rounds, starting/ending HP and resources, Downs, deaths, objective outcome, and creative actions before or during combat.
6. **Rewards:** loot seen/taken/passed, spending, expressed desirability, advancement choices if they occur.
7. **Pacing:** scene transitions, stalled decisions, repeated checking and substantial out-of-character interruptions. Note time only if actually measured.
8. **Positive findings:** what was clear, surprising, exciting, elegant, or easy to run, with concrete evidence.

Log I1 and I2 decisions using the same issue format even if the improvisation was successful. Otherwise the retrospective will preferentially remember the enjoyable outcome and forget the module gap.

Do not treat one player's choice, one die sequence or one AI GM's mistake as a universal design verdict. Separate module problem, rules problem, simulator limitation, AI execution error, and intentional open design space.

## 7. Breaks, resumption, and end of play

At sensible checkpoints (end of a scene, room transition or combat), save the state needed to resume. Include pinned revision and run ID. Preserve precise HP, resources, positions and ongoing effects rather than reconstructing from memory.

Use separate player-safe and GM-only records when persistence permits. Do not expose hidden answers or deck order to Drew while he is playing. If an available storage/session mechanism cannot safely preserve private GM state across chats, tell Drew that limitation, end at a suitable checkpoint, and do not pretend hidden continuity is guaranteed.

End at module completion, an agreed stop point, a voluntary exit, a legitimate failure endpoint, or Drew's request. Failure is useful playtest data.

After play:

1. Give a short **player-safe recap** and current character state.
2. Switch to designer retrospective only when Drew wants it. Ask the same short debrief questions each run:
   - What was most enjoyable?
   - What felt slow, unclear, unfair, or frustrating?
   - Which choices, rewards, or mechanics made you want to do more?
   - Did the world respond to your actions in a way that felt natural?
   - Is there anything you would test differently on another run?
3. Produce the structured GM/design report in section 8. Include verified observations and supporting references, not just generalized opinions.
4. Prioritize substantive issues. Keep proposed repairs separate from playtest outcomes.
5. Do not modify authoritative game content or promote events into canon without Drew approving the changes.

## 8. Standard playtest record

Suggested isolated repository structure:

```
playtests/
  README.md                         # this protocol
  <run-id>/
    player-recap.md                 # spoiler-safe recap, where needed
    gm-log.md                       # GM-only chronological record
    report.md                       # post-session design findings
```

Store private checkpoints separately if necessary. Do not write hidden playtest state into the real `campaign/` files, `campaign/fight-record.md`, or player materials. Do not automatically push an in-progress log or spoiler-bearing state from a live session; follow Drew's requested storage workflow. For an authorized repo save, use only the working branch.

### A. Header (every run)

```yaml
run_id:
protocol_version: "1.1"
source_branch: "claude/general-chat-vwvr1"
source_commit:
module:
module_entry:
date:
gm_model_or_tool:
player: Drew
party_and_control:
starting_stats_decks_gear:
mode: baseline_as_written # or explicitly described variant
predeclared_adjustments: []
dice_and_deck_method:
seed_if_applicable:
known_module_familiarity:
simulator_usage_and_limits:
status: in_progress # completed / stopped / failed
```

### B. Chronological GM event log

| Event | Scene / source | Player action | Resolution / roll | State change | I0/I1/I2 / issue ID |
|---|---|---|---|---|---|
| 001 | | | | | |

Include enough detail to reconstruct consequential decisions, not a verbatim transcript. Use stable event IDs and source paths/headings. Record each consequential improvisation promptly. Preserve sequence even if a ruling is later corrected.

### C. Issue ledger (one row per distinct finding; link repeat events)

| ID | Events | Type | Severity | Evidence / source | What GM did | Effect on play | Recommended next step |
|---|---|---|---|---|---|---|---|
| PT-01 | | | | | | | |

Types: module clarity, rule ambiguity/contradiction, balance, pacing, reward/desirability, player agency, world consistency, GM/tool execution, intentional open hook.

Severity rubric:

- **Blocker:** play cannot proceed faithfully without a consequential unresolved decision.
- **Major:** materially changes outcome, access, difficulty, or player agency.
- **Minor:** causes friction, clarification or extra GM work but does not materially change the outcome.
- **Observation:** interesting preference, positive finding, intentional flexibility or hypothesis; not necessarily a defect.

For I1/I2 findings, record the exact departure/provisional ruling and whether it changed the outcome. Distinguish a module defect from a GM mistake or an explicitly permitted open hook.

### D. Combat summary (one per encounter, if any)

| Field | Record |
|---|---|
| Source / encounter | Written roster, actual roster and reason for any difference |
| Party | Actual PC/companion profiles and control |
| Setup | Positions, preparations, initiative, relevant resource use |
| Outcome | Won, withdrew, negotiated, captured, failed, other |
| Rounds | Actual count, or unknown |
| HP / resources | Start/end, significant item/card use |
| Downs / deaths | Counts and circumstances |
| Objective | Success/failure independent of who won the fight |
| Player agency | Terrain, tactics, allies, approach and unexpected maneuvers |
| Simulator | Used or not; actual limits; comparable rough estimate if one exists, not a floor |
| Issues | Event/issue links |

### E. Post-session report

Use these exact sections each time for comparability:

1. **Run and scope** — revision, module, characters, baseline/variant, methods, completion.
2. **What happened** — short factual timeline and outcome.
3. **What worked** — concrete examples.
4. **What didn't** — prioritized issues with evidence, severity and source.
5. **Improvisation accounting** — number of recorded I1 and I2 events; list each substantive case, separating expected open hooks from actual unplanned gap-filling. I0 is not a ticket count.
6. **Mechanics and encounter results** — measured outcomes and limitations; note any compromised reveal, state-tracking failure, or unmodeled effect.
7. **Player feedback** — Drew's actual answers/comments, attributed accurately.
8. **Recommended next steps** — specific proposed revisions, questions for Drew, and retests. Distinguish observation from diagnosis.
9. **Limitations** — familiarity, party deviations, model/tool failures or other conditions affecting interpretation.

When a replay occurs, keep the original run and make a new run ID. Compare pinned versions and test conditions explicitly. Do not overwrite the earlier evidence.

---

## 9. Repository integration

Keep this as one authoritative protocol. In the root `CLAUDE.md`, add a short pointer in the appropriate instructions/location index:

> When Drew asks an AI to GM a module for a playtest, read `playtests/README.md` and follow its protocol. Playtest events are non-canonical by default. Keep playtest records separate from the live campaign and do not silently amend the module or rules during play.

Do not copy the full protocol into root agent instructions or the player-facing rules packets. This is a GM/playtest workflow, not a new game rule or a printing input. Any future changes to the protocol should increment its version and be recorded in subsequent runs.

**The test succeeds when Drew gets an honest, enjoyable opportunity to play—and can afterward distinguish what the module supplied, what he supplied, what the GM had to invent, and what the mechanics actually did.**

---

## Notes for running it here

*Added 2026-12-25 when this was saved. Everything above is the protocol as Drew shared it (version 1.0), plus the section marked 1.1.*

- **Drew can open the steps an agent takes while it works, and the hidden half of the game is in them.** Tell him before play starts not to open them, and keep the one-line description on each step free of spoilers.
- **Keep the live state in the scratchpad while playing.** This machine is cleared after a quiet spell, so ask Drew at each stopping point whether to save the run to the repo. The GM log is full of spoilers, so tell him which folder to stay out of until the debrief.
- **A card whose effect is still running stays on the table.** It isn't in the deck or the discard, so it can't be shuffled back in (`rules/combat.md`, Ongoing Effects). *Got wrong in the first run.*
- **In the first run a block was played for Drew** because it was the only one that reached (section 5, Only the player plays the player's cards). *That's where the rule comes from.*
- **Leave the model's name out of the header.** `gm_model_or_tool` is just "Claude" in anything saved here.

**Parties ready to play**

*Set up ahead of a run, and free of spoilers. The run's own log goes in its own folder, as usual.*

| Party | For | |
|---|---|---|
| `parties/old-halls-kino-odda-wick.md` | The Old Halls, in the Sunken Run (`places/capital/the-sunken-run.md`) | *Kino, Odda and Wick from the first run, with new gear. GPT is the GM. Not started* |

**Runs so far**

| Run | Module | |
|---|---|---|
| `2026-12-25-drowned-temple-01/` | `places/the-drowned-temple.md` | *Kino, with Odda and Wick. Finished, with a report* |
| `2026-12-26-drowned-temple-02/` | `places/the-drowned-temple.md` | *The same three, starting fresh. Finished, with a report* |
| `2026-12-25-old-halls-01/` | `places/capital/the-sunken-run.md`, the Old Halls | *Kino, Odda and Wick, **with GPT as GM. Still being played.** The folder holds GPT's checkpoints, exactly as they came. **Spoilers: Drew stays out of it until the run is finished*** |
