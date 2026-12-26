# Old Halls — GM log checkpoint 02 (GM-only spoilers, non-canonical)

> **For Claude / the GM:** This is an incremental checkpoint, not a replacement for checkpoint 01. Contains unrevealed combat choices, exact draw piles, and module spoilers. Drew should leave it unopened until the run review.

## Header

- **run_id:** "2026-12-25-old-halls-01"
- **source_commit:** "c486e5270d086720a9d25dabb0ffd697721f751c"
- **source_branch:** "claude/general-chat-vwvr1"
- **protocol_version:** "1.1"
- **module:** "places/capital/the-sunken-run.md"
- **module_entry:** "Hall of Pillars, Old Halls"
- **date:** "2026-12-25 (America/Chicago)"
- **gm_model_or_tool:** "ChatGPT"
- **player:** "Drew"
- **party_and_control:** "Kino (Drew); Odda and Wick (GM)"
- **starting_stats_decks_gear:** "playtests/parties/old-halls-kino-odda-wick.md"
- **mode:** "baseline as written, declared fresh Old Halls entry, independent exploration, no encounter scaling"
- **predeclared_adjustments:** ["Two advancements each carried over", "Kino wears Silent Ring", "One Luminova Powder and two random consumables each", "Odda wears Tier 1 Armour 1", "Wick has FIELD MEDIC test trait", "Independent survey party hopelessly lost; fresh at Room 9; Ebb step 1; preceding stretch outside scope; no cargo"]
- **dice_and_deck_method:** "Python random.Random seeded with 128 bits from secrets; Fisher-Yates shuffle via random.shuffle; state persisted; salted manual blind card commitments when needed"
- **seed_if_applicable:** "209743820957205816810776658704774874085"
- **known_module_familiarity:** "Drew is designer; exact prior familiarity with this area not established"
- **simulator_usage_and_limits:** "Manual tracked state using pinned source; no claim of simulator fidelity for custom environmental effects or human commitments"
- **status:** "paused (in progress)"
- **rules_clarifications:** ["Drew: All status effects expire at the end of combat."]

- Prior checkpoint: `old-halls-gm-log-checkpoint-01.md` (events 1–62, issues 1–5); SHA-256: `caef0380f298bc45dc17a8a2f478ae53765e89f3ed391ddc0b7b5d98e6626ab1`.
- This checkpoint: events 63–132, issues 6–7.
- Status: paused before Kino chooses a defense; no pending attack has been revealed or resolved.
- Source: working branch, pinned revision in header. No canonical changes or repository edits made.

## Session continuation — overview

- **Black crystal room:** Odda opened the crate; Kino salvaged insulating gloves and experimented with the power cable and sword ruby. Multiple checks and practical attempts eventually produced a temporary closed-loop residual charge, which dissipated. No permanent weapon bonus, new item power, or combat rule was granted.
- **Counting Stair / open hand:** Kino investigated an unusual marked stone at the fortieth step and recovered items. The party distributed the potions and investigated the white die; Kino later spent its reroll.
- **Waterworks:** Inspection of the float and a transition in the water cycle opened the way, but the party encountered five Wrackclaws. A two-round combat followed. The GM corrected scene draw and status bookkeeping; Drew clarified that all status effects expire when combat ends.
- **Escape:** Another set of Wrackclaws appeared. Kino spent Luminova Powder and used Quick Feet in a successful attempt to move the party through without another fight.
- **Bowl passage:** The group found the previously drained cistern and elected to fight its occupant while it was disadvantaged. Kino prepared Crimson Glyph, and initiative began. The encounter is still in progress.

## Chronological log (increment only)

63. {"type": "exploration / loot", "room": 14, "player_action": "Kino asks Odda to smash open the crate; says he will try to get the rubber gear off the corpse, has an experiment in mind.", "outcome": "Odda pried apart boards (cooper; preserves contents), revealing wrapped packets of thumbnail-sized doses of grey-iridescent grit, as described by items/fourtheye.md; no identity or use supplied to Kino. Kino freed the intact Weaver gloves from the body with exposed gloves; other body still wears waders. Gloves carried, not equipped. No check for ordinary cutting and removal, brood Down.", "source": "Sunken Run Room 14; campaign/voyage-to-the-capital.md How FourthEye gets in; items/fourtheye.md; items/sunken-run-items.md", "improvisation": "I1 minor crate packaging assumed wrapped portions (no dose count, monetary value, or extra rewards invented)."}
64. {"type": "equipment / declared check", "player_action": "Kino puts on the Weaver gloves and examines cable connections to the crystal, asks if disconnecting intact is feasible.", "outcome": "Gloves equipped, protection from the current as written. Observation before manipulating, no actual cable disconnected. Reason check pending player choice.", "notes": "Node connections show ceramic bushings around cradle, woven Grid cord; no documented reversible connector/isolator, so any unprovided details must be bounded and not change established lore."}
65. {"type": "check resolved", "room": 14, "check": {"character": "Kino", "goal": "examine how the cables join the crystal; determine whether one can be disconnected intact before touching or cutting it", "stat": "Mind", "mode": "Reason", "dc": 11, "skill_bonus": 0, "potential_advantage": "Three Moves Ahead for anticipating mechanical consequences; player chooses", "roll_status": "pending choice", "source": "the-sunken-run.md Room 14; factions-and-races/the-weavers.md How the Grid Works and Tools; gm-guide.md When to Call for Rolls"}, "player_choice": "Discard RELEASE for Advantage, trying to release an intact cable connection. Name shares aim; no combat card effect.", "dice": [4, 5, 7], "kept": [7, 5], "total": 16, "success": true}
66. {"type": "discovery", "room": 14, "outcome": "Mind 16 success. Establishes an intact mechanical disconnection is physically possible by releasing retaining collar at ceramic bushing, no wire cutting. No connection disturbed yet; electrical/remote consequences not determined.", "improvisation": "I1 bounded physical fitting detail consistent with existing ceramic bushings and maintenance workers. Does not change node function, power source, or introduce a portable power mechanic."}
67. {"type": "environment interaction", "room": 14, "player_action": "Kino carefully disconnects one cable while wearing insulating gloves to see what happens.", "outcome": "Retaining collar released; intact end lifted clear. Brief local purple flicker, hum in detached end stops; node and other lines remain live. No injury and no damage to gear or machinery. No roll for executing a method already established by successful inspection, conditions unchanged.", "source": "the-sunken-run.md Room 14; rules/gm-guide.md When to Call for Rolls; the-weavers.md How the Grid Works and Tools; sunken-run-items.md Weaver gloves", "improvisation": "I1 local non-destructive isolation consistent with cable/transformer fiction. Neither full node destruction nor loss of district lights is asserted; downstream dependencies and electrical use of detached cable remain unresolved."}
68. {"type": "environment interaction", "room": 14, "player_action": "Kino presses ruby in sword hilt into the exposed node fitting.", "outcome": "Purple node light refracts inside ruby; no sustained vibration, new glow or obvious change to weapon. No mechanical benefit, no damage. Node and remaining connections remain intact.", "source": "the-weavers.md How the Grid Works: nodes, threads, purpose-built woven cords; current item and prepared sheet do not establish ruby as a conduit, power storage, or magical weapon.", "improvisation": "I1: accepts ordinary hilt ornament newly described by player, local visual effect only. No invented rule, artifact, reward, or general claim about whether gemstones can ever couple to Grid."}
69. {"type": "environment experiment", "room": 14, "player_action": "Kino tests sword tip in node fitting hoping to store power. Explicitly invokes Three Moves Ahead (called three steps ahead).", "check": "Mind/Reason DC 11, Advantage; careful observation of reaction and whether any charge persists; not a roll to create a magical storage ability.", "outcome": {"contact": "foil blade tip against exposed node fitting, insulated gloves worn", "roll": {"dice": [10, 8, 2], "kept": [10, 8], "total": 22, "success": true}, "result": "Blade vibrates faintly in contact with vibrating exposed fitting; when removed the vibration dies. No evidence weapon can hold power; the contact does not recreate a woven wire connection; no mechanical benefit.", "node_damage": false, "player_damage": 0}, "source": "rules/resolution.md, names and Advantage; the-weavers.md node and wire construction; items/sunken-run-items.md insulation; preparing sheet has ordinary foil, no charge storage mechanic.", "improvisation": "I1 limited observable physical response to contact, neither establishes general electrical conductivity nor adds an item effect; experimental failure to demonstrate storage does not rule out other methods."}
70. {"type": "declared check", "room": 14, "player_action": "Kino wants to weave several strands around ruby, then put it into connection.", "check": "Hard Mind DC16 + Sleight of Hand +2, pending player advantage.", "notes": "Intent is not just observation: manipulating woven cord risks fraying some strands. Success enables attempted arrangement, not a guaranteed new weapon power. No manipulation yet."}
71. {"type": "check resolved", "room": 14, "check": {"character": "Kino", "goal": "separate and weave a few individual strands from disconnected cable around ruby without breaking them, then see whether the hilt can couple to fitting", "stat": "Mind", "mode": "fine manipulation/technical reasoning", "dc": 16, "skill_bonus": 2, "skill": "Sleight of Hand", "potential_consequence": "fraying or snapping the attempted strands if unsuccessful; no guaranteed power storage even on success", "source": "the-weavers.md How the Grid Works and Tools (threads are thin, spun into stable wires at twist frames; ripple hooks lift individual threads); rules/resolution.md checks and skill tags", "roll_status": "pending confirmation/advantage"}, "player_choice": "Three Moves Ahead to plan the weave before handling strands, Advantage; Sleight of Hand +2", "dice": [8, 3, 2], "kept": [8, 3], "total": 17, "success": true}
72. {"type": "environment experiment", "room": 14, "outcome": {"success": true, "description": "A few strands from the physically intact, disconnected cable were separated and wound around the ruby. Hilt and strands held to exposed ceramic fitting, purple light travels along the woven strands surrounding ruby; the cable near the hilt vibrates again, ruby appears to pulse from surrounding strands. Sword remains physically tethered to the cable and in contact with node. No evidence yet of stored power when disconnected. No strand break or damage.", "independent_charge_tested": false, "mechanical_ability": null}, "source": "the-weavers.md How the Grid Works: threads are woven into cord and carry movement; successful fine manipulation check; no written storage mechanism in ordinary sword/ruby.", "improvisation": "I1 current visibly travels through a temporary, externally powered experimental weave; no new item ability or lasting power is granted. Test storage separately if player desires."}
73. {"type": "environment experiment", "room": 14, "player_action": "Kino withdraws the sword from the crystal while preserving the woven strands around the ruby, tests retained energy.", "outcome": "After withdrawing the hilt from the fitting, the small woven strands retain a faint moving shimmer and vibration for several breaths, then go quiet. The ruby’s light fades with the weave; no evidence the gemstone holds a lasting independent charge. Cable and sword remain unharmed; woven strands remain around ruby, tethered to cable unless deliberately separated.", "source": "the-weavers.md How the Grid Works; the-sunken-run.md Room 14 mutated silk can hold charge briefly; no source defining power storage in ordinary gemstone or weapon.", "improvisation": "I1 ephemeral residual movement in the improvised strands, consistent with local current-holding web precedent but not a new general rule. No lasting charge, weapon effect, injury, or permanent damage declared; sword still attached to existing strands in cable."}
74. {"type": "declared check", "room": 14, "player_action": "Kino proposes detached closed loop woven around ruby, seeking to keep energy circulating instead of dissipating.", "check": "Extreme Mind DC19 + Sleight of Hand 2; pending explicit advantage choice.", "notes": "Previous residual energy has faded. Success at manipulatory check means forming a physical ring, not proof that a closed circuit is stable or that it retains power indefinitely. Can test at node afterward. No new item mechanics presumed."}
75. {"type": "check resolved", "room": 14, "check": {"character": "Kino", "goal": "try detaching individual strands from cable and forming a closed physical weave around sword hilt ruby, then reintroduce to node for test", "stat": "Mind", "mode": "technical fine manipulation", "dc": 19, "skill_bonus": 2, "skill": "Sleight of Hand", "potential_consequence": "some strands may fray or lose their integrity when detaching or joining; no guaranteed self-sustaining circuit or power storage granted by check", "source": "the-weavers.md How the Grid Works and Tools: threaded wires are spun into stable cord; specialist tools for handling, separating and cutting; rules/resolution.md Hard/Extreme checks.", "roll_status": "pending choice"}, "player_choice": "Three Moves Ahead to plan loop before attempting, Advantage; Sleight of Hand +2", "dice": [7, 7, 2], "kept": [7, 7], "total": 20, "success": true}
76. {"type": "environment experiment", "room": 14, "outcome": {"formed": true, "description": "Detached a small group of strands from cable and interlaced their ends in a closed physical loop around ruby. No node or main cable damaged beyond loss of a few individual threads at exposed end. Touched loop back to fitting, charged it, then drew sword away fully independent of cable and node. A faint circulating purple pulse persists visibly for about a minute, gradually diminishing; flicker at rough join. No evidence of lasting charge or usable mechanical effect; current source of residual movement is observed in loop rather than established as ruby storage.", "charged": true, "persistent_independent_power": false, "mechanical_effect": null}, "source": "the-weavers.md How the Grid Works (threads are movement, spun into stable wires); the-sunken-run.md Room 14 (silk retains current temporarily); successful Extreme manipulation check.", "improvisation": "I1 physical loop and briefly circulating, fading residual motion; specific local observation only; no perpetual power, general rule, Artifact, combat stat, or lasting reward added. If player later attempts a meaningful mechanical application, adjudicate against pinned source or seek explicit provisional ruling."}
77. {"type": "scene transition", "from": 14, "to": 13, "player_action": "Kino says he hopes residual charge lasts long enough to be useful; asks Odda/Wick to get out of here.", "outcome": "Party leaves via the sole unobstructed known doorway, retraces to machinery gallery. The improvised weave remains around sword ruby, pulse faint and diminishing; no new rule or equipment benefit. Other items and crate remain uncollected, hatch unexamined, node intact with one disconnected cable.", "water_step": 3, "clock_notes": "Room 14 counted as explored on departure; previously explored Room 13 is revisited, not counted anew by the current interpretation."}
78. {"type": "scene transition", "from": 13, "via": 9, "to": 10, "player_action": "Kino retraces to pillared hall and follows Open Hand arch; mapping continues.", "outcome": "Described spiral with engraved step numbers, seven-notched hook at arch, visible enclosed hook at 40th step (not automatically opened or deciphered), stone door without handle, low float visible through grille in dry sump, cable through bored hole. Loop’s remaining light has faded during travel; still intact.", "source": "the-sunken-run.md Room 10 and Marks", "water_step": 3, "clock_notes": "Revisited rooms do not count twice; new Room 10 just entered, not yet counted as explored."}
79. {"type": "exploration", "room": 10, "player_action": "Kino specifically inspects the ringed fishhook on the fortieth step and surrounding stone.", "outcome": "Notices fine seam along riser, subtly misaligned removable face; other steps tightly fitted. Identifies it as a loose stone deliberately marked without disclosing contents. No roll: explicit cache mark and loose riser, directly inspected, no stated DC or uncertain meaningful consequence.", "source": "the-sunken-run.md Room 10 waiting cache; Marks; GM guide When to Call for Rolls"}
80. {"type": "loot discovery", "room": 10, "player_action": "Kino pulls loose riser free carefully and looks behind it.", "outcome": "Cache contents visible: two Long Breath, Runner’s Vinegar, Sanctuary Green, a few candle stubs, cup with five dice (one bone-white worn smooth, four wooden). Item effects offered for identifiable potions; unusual die only described visually, actual magic not yet disclosed. Nothing taken or allocated. No roll needed for explicitly loose stone.", "source": "the-sunken-run.md Room 10; items/sunken-run-items.md"}
81. {"type": "loot distribution / inspection", "room": 10, "player_action": "Kino gives Sanctuary Green to Odda, one Long Breath to Wick, then inspects the white die.", "outcome": "Both potions added to respective inventory, 1 Long Breath and Runner’s Vinegar remain in cache. Kino handles unusual bone-white die: worn smooth, warmer than wooden dice and surroundings. No rolls of die made, no magic property or association named yet, no invented markings.", "source": "the-sunken-run.md Room 10, items/sunken-run-items.md"}
82. {"type": "item experiment", "room": 10, "player_action": "Kino rolls the bone-white die a few times to see if it behaves unusually.", "rolls": [6, 5, 6, 6, 3, 2], "notes": "Six experimental throws, slight bias implemented explicitly as weight 3 for six, 2 for each other face (3/13 chance of six) to reflect written \"a little more often\"; random results retained. This is a bounded fictional flavor choice, not a new combat modifier or charge use. The reroll ability is not spent by ordinary throws.", "source": "the-sunken-run.md Room 10; items/the-mangy-dogs-dice.md Where the pieces are, What they do"}
83. {"type": "check resolved", "room": 10, "player_action": "Kino calls for Soul check to sense the die’s magic; no card/passive invoked.", "check": "Soul Read DC11 (obvious magical indications from warmth and unusual rolls; detection/interpretation of magical property)", "dice": [7, 9], "total": 20, "success": true, "outcome": "If successful, senses affinity for second chances and identifies written once-per-long-rest ability to reroll a just-rolled d6; does not learn its provenance or other dice. No ability use yet.", "source": "rules/resolution.md Read; the-sunken-run.md Room 10; items/the-mangy-dogs-dice.md"}
84. {"type": "loot collected", "room": 10, "player_action": "Kino pockets bone-white die and takes remaining Long Breath and Runner’s Vinegar.", "outcome": "Inventory updated; die charge 1/1, no other item taken. Cache now only candles, cup and four wooden dice."}
85. {"type": "declared check", "room": 10, "player_action": "Kino examines float behind grille.", "check": "Mind Reason Easy DC 11, pending player choice.", "notes": "No gate forced. When this inspection finishes, room counts once as explored (including cache and door); after first explored room 14, water clock advances. Not contingent on leaving a locked room."}
86. {"type": "check resolved", "room": 10, "check": {"character": "Kino", "goal": "examine the stone float and linkage behind grille without moving the door mechanism", "stat": "Mind", "mode": "Reason", "dc": 11, "skill_bonus": 0, "potential_advantage": "Three Moves Ahead if chosen", "source": "the-sunken-run.md Room 10 Counting Stair; gm-guide.md When to Call for Rolls; resolution.md Reason", "roll_status": "pending choice"}, "player_choice": "Three Moves Ahead Advantage", "dice": [10, 2, 5], "kept": [10, 5], "total": 19, "success": true, "outcome": "On success, Kino connects the float movement to door latch, and sees that filling sump raises float and releases stone door. No force applied."}
87. {"type": "water clock", "room": 10, "trigger": "Second explored room since last exploration advance (14, 10); Room 10 examined sufficiently, no need to exit through closed door.", "step": 4, "wanderer_roll": 2, "wanderer": true, "roster_roll": 3, "door_open": true}
88. {"type": "wanderer arrival", "room": 10, "outcome": "Water fills sump, float lifts bar; stone door opens at Flood. Floor water rises knee-deep. Five Wrackclaws arrive with water through open door and visibly approach party. No hidden ambush assumed; player can react before clash. No change to rolled roster.", "source": "the-sunken-run.md water clock, wanderers and Room 10; bestiary/wrackclaw.md behavior", "improvisation": "I1 direction of arrival through door in incoming water, consistent with aquatic creature behavior; no extra hazard or free attack invented."}
89. {"type": "between-scene draw / correction", "room": 10, "player_action": "Drew asks whether he draws because this is a new scene.", "outcome": "Fill to Mind as written. Should have refreshed after leaving room 14 (where RELEASE was discarded), now caught before initiative; no intervening reshuffle or attack.", "draws": {"Kino": ["MIRROR STEP"], "Odda Brannoc": [], "Wick Sorrel": []}, "source": "rules/character-creation.md Hand Size; rules/combat.md Turn Structure"}
90. {"type": "evasion attempt", "room": 10, "player_action": "Kino uses Mirror Step to walk past a Wrackclaw, calls for companions to push through.", "check": "Soul 2d10, DC13 due to knee-deep water and five creatures, Advantage from explicit Mirror Step discard. Not in combat yet, so no combat effect/position change; based on reflex/escape checks and matching name.", "dice": [3, 1, 3], "kept": [3, 3], "total": 10, "success": false, "notes": "Success creates a momentary opening for the group to attempt a coordinated push through as opposed to granting teleportation. Failure creatures close and initiate combat in wading room. No automatic combat Rooted outside an actual fight."}
91. {"type": "enemy shuffle and draw", "encounter": "flood wanderers", "character": "Wrackclaw 1", "hand": ["CARRION PULL"], "deck": ["PINCH", "SIDELONG SCUTTLE"]}
92. {"type": "enemy shuffle and draw", "encounter": "flood wanderers", "character": "Wrackclaw 2", "hand": ["SIDELONG SCUTTLE"], "deck": ["PINCH", "CARRION PULL"]}
93. {"type": "enemy shuffle and draw", "encounter": "flood wanderers", "character": "Wrackclaw 3", "hand": ["SIDELONG SCUTTLE"], "deck": ["PINCH", "CARRION PULL"]}
94. {"type": "enemy shuffle and draw", "encounter": "flood wanderers", "character": "Wrackclaw 4", "hand": ["SIDELONG SCUTTLE"], "deck": ["PINCH", "CARRION PULL"]}
95. {"type": "enemy shuffle and draw", "encounter": "flood wanderers", "character": "Wrackclaw 5", "hand": ["CARRION PULL"], "deck": ["SIDELONG SCUTTLE", "PINCH"]}
96. {"type": "encounter start", "room": 10, "round": 1, "enemies": "five Wrackclaws", "draws": {"Kino": ["CRIMSON GLYPH"], "Odda Brannoc": [], "Wick Sorrel": []}, "initiative": {"Kino": {"roll": 3, "soul": 4, "side": "party", "initiative": 7}, "Odda Brannoc": {"roll": 3, "soul": 3, "side": "party", "initiative": 6}, "Wick Sorrel": {"roll": 5, "soul": 4, "side": "party", "initiative": 9}, "Wrackclaw 1": {"roll": 1, "soul": 1, "side": "enemy", "initiative": 2}, "Wrackclaw 2": {"roll": 3, "soul": 1, "side": "enemy", "initiative": 4}, "Wrackclaw 3": {"roll": 1, "soul": 1, "side": "enemy", "initiative": 2}, "Wrackclaw 4": {"roll": 1, "soul": 1, "side": "enemy", "initiative": 2}, "Wrackclaw 5": {"roll": 4, "soul": 1, "side": "enemy", "initiative": 5}}, "provisional_order": ["Wick Sorrel", "Kino", "Odda Brannoc", "Wrackclaw 5", "Wrackclaw 2", "Wrackclaw 1", "Wrackclaw 3", "Wrackclaw 4"], "player_ties": [], "notes": "Kino failed pre-engagement escape; creatures close. Kino and Odda Frontline from trying to push through; Wick Backline; all combatants begin Rooted in Line room at Flood per written rule. Odda unspent Evade awaiting clarification before any defense."}
97. {"type": "attack resolution", "round": 1, "attacker": "Wick Sorrel", "target": "Wrackclaw 1", "attack": "DISORIENT", "defense": "CARRION PULL", "commitment": "c2b57f127987732579b3432b9cf5791cc94ea17e34cd3e19eba6f7435555e07d", "salt": "8dd21852c8371ccbc3fe09e8f368a146", "outcome": "attacker wins", "die": 2, "damage": 6, "HP": 0, "down": true, "retreat_due": false, "notes": "Wick tries to clear the nearest crab. No item or field medic used. Status tokens are held face up where relevant."}
98. {"type": "rules clarification / repair", "player_ruling": "All status effects expire at end of combat.", "outcome": "Removed carried Odda Evade before any use. FORESEE returns to card rotation; because discard already reshuffled before ruling, uniformly inserted into remaining deck rather than altering already-public draws. Fresh Flood Rooted unchanged.", "notes": "Drew’s clarification recorded; no fight affected by carried Evade. Original shuffle would include FORESEE, so previous new-scene draws could differ; not retroactively rerolled."}
99. {"type": "blind commitment", "round": 1, "attacker": "Kino", "target": "Wrackclaw 2", "defense": "SIDELONG SCUTTLE", "salt": "8ec26ec552b644e3b86603128582a425", "commitment": "eb86e5c59b1cdd33a74f6604ca2d5232e0c6933e6d58fd7d03152d80a3ed1b75", "notes": "Player chooses crab nearest doorway, assigned Wrackclaw 2, a visible spatial detail; creature defense committed without knowing attack."}
100. {"type": "attack resolution", "round": 1, "attacker": "Kino", "target": "Wrackclaw 2", "attack": "SLIP THE BLADE", "defense": "SIDELONG SCUTTLE", "commitment": "eb86e5c59b1cdd33a74f6604ca2d5232e0c6933e6d58fd7d03152d80a3ed1b75", "salt": "8ec26ec552b644e3b86603128582a425", "outcome": "attacker wins", "die": 1, "damage": 3, "HP": 3, "down": false, "retreat_due": true, "Kino_Evade": 1, "notes": "Card remains face up as Evade token. Damaged surviving Wrackclaw retreats on its next turn per source."}
101. {"type": "reroll", "room": 10, "round": 1, "player_action": "Kino invokes Bone-White Die on just-rolled Slip the Blade damage d6; then passes free action.", "old_die": 1, "new_die": 4, "updated_damage": 6, "target_HP": 0, "charge_remaining": 0, "notes": "Item rerolls ordinary d6, not weighted physical die; replace original damage rather than add it. Card's Evade effect unchanged. Ability triggered on immediate rolled d6, free action passed as declared."}
102. {"type": "turn start", "combatant": "Odda Brannoc", "round": 1, "draw": []}
103. {"type": "attack resolution", "round": 1, "attacker": "Odda Brannoc", "target": "Wrackclaw 5", "attack": "SHOULDER IN (Passive)", "defense": "NO DEFENSE", "commitment": "f08d2406a60c62eef66ef4af126864a94abcc71f727d3e621b80e716539ae9b6", "salt": "3b9226dd3d69f057210901898b0d89ad", "outcome": "attacker wins", "die": 6, "damage": 11, "HP": 0, "down": true, "notes": "Wound occupies second hand slot, uses legal reusable melee passive to clear nearby threat. Rooted does not prevent shove attack, no positional movement selected."}
104. {"type": "skipped turn", "round": 1, "combatant": "Wrackclaw 5", "reason": "Down"}
105. {"type": "skipped turn", "round": 1, "combatant": "Wrackclaw 2", "reason": "Down"}
106. {"type": "skipped turn", "round": 1, "combatant": "Wrackclaw 1", "reason": "Down"}
107. {"type": "attack resolution", "round": 1, "attacker": "Wrackclaw 3", "target": "Odda Brannoc", "attack": "SIDELONG SCUTTLE", "commitment": "4386e6bedc9579ac353203883606e9835a565006913cb1d49832450261cabb66", "salt": "5b6f2047f8d3e381e34fefa44f41115e", "defense": "SHOULDER IN", "outcome": "defender wins", "die": null, "damage": 0, "target_HP": 24, "Rooted_added": false, "pull_count": null, "Evade_gain": false, "notes": "Ally chooses independently by role and legal range, not attack color; Odda uses shoulder passive, Wick wants defensive Evade if ranged. Crab remains with the swarm."}
108. {"type": "blind commitment", "round": 1, "attacker": "Wrackclaw 4", "target": "Kino", "attack": "SIDELONG SCUTTLE", "commitment": "27a7cebfcd54f3325c78c659f4beee64de9415347c073f45090a78ce4a77c9fc", "salt": "3804faf3deb10ffe30db908e74d77008"}
109. {"type": "attack resolution", "round": 1, "attacker": "Wrackclaw 4", "target": "Kino", "attack": "SIDELONG SCUTTLE", "defense": "QUICKEN", "player_choice": "Shift Odda +2 if defense effect resolves", "commitment": "27a7cebfcd54f3325c78c659f4beee64de9415347c073f45090a78ce4a77c9fc", "salt": "3804faf3deb10ffe30db908e74d77008", "evade_roll": 2, "outcome": "tie", "die": 4, "damage": 5, "Kino_HP": 9, "Rooted_added": false, "shift_applied": true, "wheel": ["Odda Brannoc", "Wick Sorrel", "Kino", "Wrackclaw 5", "Wrackclaw 2", "Wrackclaw 1", "Wrackclaw 3", "Wrackclaw 4"], "notes": "Evade token spent on incoming attack. Quicken shift on tie or defender win; no shift after lost reveal. No crab position changes."}
110. {"type": "round begins", "round": 2, "wheel": ["Odda Brannoc", "Wick Sorrel", "Kino", "Wrackclaw 5", "Wrackclaw 2", "Wrackclaw 1", "Wrackclaw 3", "Wrackclaw 4"]}
111. {"type": "attack resolution", "round": 2, "attacker": "Odda Brannoc", "target": "Wrackclaw 4", "attack": "SHOULDER IN passive", "defense": "none, no cards in hand", "die": 2, "damage": 7, "HP": 0, "down": true, "notes": "Odda acts first after Quicken shift and attacks crab that just hit Kino. No item spent."}
112. {"type": "turn start", "round": 2, "combatant": "Wick Sorrel", "draw": ["SHELTER"]}
113. {"type": "attack resolution", "round": 2, "attacker": "Wick Sorrel", "target": "Wrackclaw 3", "attack": "SHELTER", "defense": "none, no card in hand", "die": 3, "damage": 7, "HP": 0, "down": true, "notes": "No ally at 6 HP or less, so no Immunity granted. Wick chooses quick finishing attack."}
114. {"type": "combat end", "room": 10, "rounds": 2, "outcome": "All five Wrackclaws Down; party victory. Doorway cleared.", "HP_start": {"Kino": 14, "Odda Brannoc": 24, "Wick Sorrel": 19}, "HP_end": {"Kino": 9, "Odda Brannoc": 24, "Wick Sorrel": 19}, "party_downs": 0, "party_deaths": 0, "items": "Bone-white die reroll 1 to 4, immediate kill rather than leaving damaged crab; now 0/1. No other potions spent.", "cleanup": "All status effects expire per Drew; source cards return to discard. Existing Wound cards remain as deck cards."}
115. {"type": "water clock", "trigger": "Wanderer fight ends", "room": 10, "step": 5, "wanderer_roll": 2, "wanderer": true, "roster_roll": 3, "door_open": true}
116. {"type": "between-scene draw", "room": 10, "draws": {"Kino": ["RELEASE", "AZURE GLYPH"], "Odda Brannoc": [], "Wick Sorrel": ["CALCULATE"]}, "notes": "Status effects expired at end, so cards released first."}
117. {"type": "wanderer arrival", "room": 10, "step": 5, "outcome": "After the end-of-fight clock roll, second group of five Wrackclaws appears farther along the passage. Door still open at Slack. Party can react before engagement; no hidden ambush or fudged roll.", "improvisation": "I1 arrival direction; no automatic extra attack. Creature roster rolled per table."}
118. {"type": "item use", "room": 10, "player_action": "Kino spends Luminova Powder on self outside combat then attempts to push through second group before door closes.", "item": "Luminova Powder", "healing": 7, "HP_after": 16, "remaining": 0, "notes": "Heal 8 capped at max. First escape attempt failed at Flood. Slack passage still has water but no initial combat Rooted."}
119. {"type": "declared check", "room": 10, "check": "Soul DC13 for narrow passage and five advancing creatures; no automatic Rooted outside combat; pending Advantage choice.", "notes": "Door remains open at Slack; successful push can leave encounter behind, failure begins engagement. No scene time advanced yet."}
120. {"type": "check resolved", "room": 10, "check": {"character": "Kino", "goal": "lead party past the five advancing Wrackclaws before float-lock door closes", "stat": "Soul", "mode": "escape/reflex", "dc": 13, "skill_bonus": 0, "potential_advantage": "Three Moves Ahead if explicitly chosen (planning the path and timing); card if player explains relevant purpose", "source": "rules/resolution.md and rules/combat.md Fleeing Combat as analogy; room 10, water clock and wanderers", "roll_status": "pending choice"}, "player_choice": "QUICK FEET passive gives Advantage; its name fits fast positioning and Kino is free to move outside combat.", "dice": [1, 3, 8], "kept": [8, 3], "total": 15, "success": true, "notes": "No card discarded. On success the party follows Kino through a momentary gap, not defeat or removal of the wandering creatures."}
121. {"type": "scene transition / evasion", "from": 10, "to": 16, "player_action": "Uses QUICK FEET and successfully leads party past second group before door closes.", "outcome": "No fight, no resource loss beyond prior Luminova; five crabs remain behind rather than being removed or defeated. Party enters long flooded weed/web gallery at Slack; no fixed fight specified at Slack. Bowl and Open Hand arches, unmarked webbed passage and high shaft visible. Cable runs along brackets toward the Hand arch.", "source": "the-sunken-run.md Room 16; Room 10 Float Lock; Wrackclaw behavior", "water_step": 5, "notes": "Parties have crossed from Old Halls into next area; initial test scope acknowledged in final without information on future encounters. No additional exploration clock until a new room is explored."}
122. {"type": "scene transition", "from": 16, "to": 17, "player_action": "Kino follows Bowl arch to learn what earlier levers drained.", "outcome": "Sees drained cistern and its still-living many-limbed inhabitant; mud floor per lever consequence. No combat initiated until player decides how to approach visible creature. No extra Spinner since loft brood destroyed.", "source": "the-sunken-run.md Room 17 and Room 13; bestiary/wrack-mother.md appearance and drained trait", "water_step": 5, "scope": "Player deliberately continues beyond Old Halls into Brood area; no silent encounter scaling."}
123. {"type": "encounter preparation", "room": 17, "player_action": "Kino chooses to take out the visible creature while its cistern is drained, explicitly prepares to engage.", "outcome": "Time and cause for single precombat ongoing status setup. Await specific Kino choice; no cards used on Kino’s behalf. Creature remains visible, fight not rolled.", "source": "rules/combat.md Setting one up before fight; Room 17"}
124. {"type": "precombat effect", "room": 17, "character": "Kino", "player_choice": "CRIMSON GLYPH waiting for next Red attack against Kino.", "notes": "One precombat ongoing permitted per character. Not in discard; no automatic use by GM."}
125. {"type": "enemy shuffle and draw", "encounter": "drained cistern", "character": "Wrack Mother", "hand": ["CONSUME", "HELD UNDER", "BIND", "DRAW IN", "HEAVE AND HAUL"], "deck": ["PULL", "GORE", "NAILED", "REND", "CLEAVE", "VEIL", "SWADDLE", "TAINT", "BRISTLE", "IRON GRIP", "PATIENCE OF STONE", "UNRAVEL", "GRAPPLE"]}
126. {"type": "encounter start", "room": 17, "party_draws": {"Kino": ["VERDANT GLYPH"], "Odda Brannoc": [], "Wick Sorrel": []}, "initiative": {"Kino": {"roll": 3, "soul": 4, "side": "party", "initiative": 7}, "Odda Brannoc": {"roll": 2, "soul": 3, "side": "party", "initiative": 5}, "Wick Sorrel": {"roll": 6, "soul": 4, "side": "party", "initiative": 10}, "Wrack Mother": {"roll": 2, "soul": 6, "side": "enemy", "initiative": 8}}, "order": ["Wick Sorrel", "Wrack Mother", "Kino", "Odda Brannoc"], "ties": [], "notes": "Drained cistern exception: one brood per mother turn and no Her Water. No Grid Spinner as loft brood destroyed. Mother starts alone Frontline as Odda closes; Kino and Wick remain at threshold in Backline, no invented movement on Kino’s behalf. No precombat card used for companions; available hand has no clearly applicable ongoing without choosing block-only effects."}
127. {"type": "attack resolution", "round": 1, "attacker": "Wick Sorrel", "target": "Wrack Mother", "attack": "CALLED SHOT", "defense": "DRAW IN", "commitment": "eaba5e29944dc0d03878750fce4fbe81eae809fc235e2ac554dca474c26e8df6", "salt": "d498cc7bfb7794203693388933a959a4", "block_selection": "random among range-legal cards independent of attack", "outcome": "tie", "die": 2, "damage": 5, "Mother_HP": 43, "Called_Shot_set": true, "defense_effect": "Mother Resist", "notes": "Wick attacks from backline; supports rapid defeat of big creature."}
128. {"type": "mother turn start", "round": 1, "draw": ["PULL"], "brood_spawned": "Wrackclaw brood 1", "brood_hand": ["CARRION PULL"], "notes": "Drained: one Wrackclaw joins directly after summoner in wheel. No water damage."}
129. {"type": "blind commitment", "round": 1, "attacker": "Wrack Mother", "target": "Odda Brannoc", "card": "BIND", "commitment": "f77a3a2e6d8c07a5936a6f13540c24f1225717987bb76dabd8699e7784f84461", "salt": "1a9bec58b72eaf6b6fe7c6f6c9da1d6d"}
130. {"type": "attack resolution", "round": 1, "attacker": "Wrack Mother", "target": "Odda Brannoc", "attack": "BIND", "defense": "OPEN GUARD", "commitment": "f77a3a2e6d8c07a5936a6f13540c24f1225717987bb76dabd8699e7784f84461", "salt": "1a9bec58b72eaf6b6fe7c6f6c9da1d6d", "outcome": "defender wins", "damage": 0, "defense_effect": "Vulnerable cancels Mother’s held Resist; both tokens clear.", "notes": "Odda independently chooses Open Guard to open the large threat to allies, using hand and range only. No Wound playable."}
131. {"type": "blind commitment", "round": 1, "attacker": "Wrackclaw brood 1", "target": "Kino", "card": "CARRION PULL", "commitment": "2eeaf5577dea122b9356bacc816b8261abea1afb4660b0af9639ddcf6513b964", "salt": "9bd3543c7e0babc2dc5ffc154c57d0fd", "notes": "New brood closes/grabs nearest front threat, or spits at nearest visible backline character."}
132. {"type": "pause / checkpoint", "local_date": "2026-12-26", "player_action": "Drew pauses for the night before choosing a defense against the first freshly spawned Wrackclaw.", "outcome": "No defense chosen, attack unrevealed, commitment and exact state preserved. Resume at pending blind defense prompt. No rerolls or advancement."}

## Issue ledger (increment only)

6. {"class": "open design space / player agency", "source": "the-weavers.md How the Grid Works, Tools; Room 14", "observed": "Player pursued iterative experimental use of loose Weaver strands and ordinary ruby through multiple successful checks. A closed weave retained faint movement briefly as local noncanonical observation; no existing source settles whether gemstone, a stable detached loop, or a purpose-built storage object can hold useful power.", "recommendation": "Consider defining selectively what happens when a thread is closed into a loop, how current is stored/decays, and what specialist weave/tool/price, if any, would support creative equipment instead of improvising a new combat ability."}
7. {"class": "GM execution", "source": "rules/character-creation.md Hand Size", "observed": "Did not refill Kino’s hand at first new scene after spending RELEASE outside combat; corrected when Drew asked before next fight.", "impact": "One fewer available card during exploratory actions in intervening scenes; Drew used the chosen Three Moves Ahead passive for float check. No card fight begun with reduced hand.", "recommendation": "Run fill-to-Mind on every actual scene transition, excluding active ongoing/status token cards."}

## Resume instructions (GM only)

1. Keep the pinned source revision and party sheet. Restore the snapshot below, with checkpoint 01 events/issues followed by the numbered increments in this file. The working state file already includes both.
2. Resume on the pending blind-defense prompt against the first spawned Wrackclaw. Do not draw, roll, reveal the attack, consume a card, or advance initiative until Drew chooses his defense. Preserve the commitment and its salt.
3. Only Drew chooses and plays Kino’s cards. Maintain the existing combat order, cards, health, item charges, status effects, and RNG state. Do not grant the improvised ruby experiment any lasting mechanical effect.
4. Continue appending to the run log; do not treat this unfinished combat as an encounter result.

## Checkpoint state (GM only)

~~~json
{
  "scene": {
    "room": 17,
    "water_step": 5,
    "rooms_explored_since_clock": 1,
    "visited": [
      9,
      13,
      14,
      10,
      16,
      17
    ],
    "explored": [
      9,
      13,
      14,
      10,
      16
    ],
    "known_marks": [
      "Open Hand arch",
      "Fish arch",
      "seven-notched hook",
      "black cable",
      "hook distinctly newer than stone carvings",
      "barb points toward entry",
      "Fish carving on first lever",
      "Bowl carving on second lever",
      "three cables converge at iron splice box",
      "Fish lever opens lower outflow",
      "Bowl lever opens a drain from a chamber elsewhere",
      "Bowl water would enter common channel; if outflow closed it could back up",
      "Fish then Bowl drained water away without flooding party",
      "ring enclosing a hook on step 40",
      "cable continues through narrow hole beside stone door",
      "Bowl arch off weed-covered gallery",
      "Open Hand arch off weed-covered gallery",
      "cable runs above water and continues through Open Hand"
    ],
    "starting_premise": "The party is hopelessly lost trying to map this part of the waterworks.",
    "player_map": [
      {
        "from": "Hall of Pillars",
        "arch": "Fish",
        "to": "Water machinery gallery"
      },
      {
        "from": "Water machinery gallery",
        "arch": "cable",
        "to": "Web-filled hall"
      },
      {
        "from": "Hall of Pillars",
        "arch": "Open Hand",
        "to": "Numbered stair and stone door"
      },
      {
        "from": "Numbered stair and float door",
        "arch": "open at Slack",
        "to": "Long weed-and-web gallery"
      },
      {
        "from": "Weed-and-web gallery",
        "arch": "Bowl",
        "to": "Drained cistern"
      }
    ],
    "levers": {
      "Fish": "opened first",
      "Bowl": "opened second",
      "outflow_open": true,
      "brood_cistern_drained": true,
      "persistent_effect": "Brood cistern mud floor; Mother spawns one Wrackclaw per turn independent of water step, for the rest of the Run"
    },
    "combat_cleared": true,
    "pending_wanderer": null,
    "visible_features": [
      "black crystal in iron cradle with purple glow",
      "ceramic-bushed cable ends",
      "web-wrapped crate",
      "two web-wrapped bodies",
      "arm-length rubber gloves and rubber waders",
      "iron hatch and unfamiliar lock"
    ],
    "crate_opened": true,
    "crate_contents_seen": "grey iridescent grit in wrapped portions",
    "gloves_removed": true,
    "cable_inspection": {
      "intact_disconnect_possible": true,
      "observed": "Each connection is mechanically held by a removable retaining collar around a ceramic fitting; cable is not fused into crystal. Carefully releasing collar and lifting end would not require cutting cable or damaging crystal. Electrical consequences unknown."
    },
    "cable_disconnected": {
      "count": 1,
      "intact": true,
      "node_intact": true,
      "observed": "At separation, brief purple flicker at the fitting; detached end goes quiet locally. Crystal and remaining connected cables continue humming. No damage to player, cable, or node; downstream effects unknown."
    },
    "ruby_experiment": {
      "ruby": "mounted in hilt of Kino sword; player established cosmetic detail",
      "contact": "pressed mounted gem against exposed cable fitting",
      "result": "Purple node light refracts inside ruby; no sustained vibration, new glow or obvious change to weapon. No mechanical benefit, no damage. Node and remaining connections remain intact."
    },
    "sword_experiment": {
      "contact": "foil blade tip against exposed node fitting, insulated gloves worn",
      "roll": {
        "dice": [
          10,
          8,
          2
        ],
        "kept": [
          10,
          8
        ],
        "total": 22,
        "success": true
      },
      "result": "Blade vibrates faintly in contact with vibrating exposed fitting; when removed the vibration dies. No evidence weapon can hold power; the contact does not recreate a woven wire connection; no mechanical benefit.",
      "node_damage": false,
      "player_damage": 0
    },
    "ruby_weave": {
      "success": true,
      "description": "A few strands from the physically intact, disconnected cable were separated and wound around the ruby. Hilt and strands held to exposed ceramic fitting, purple light travels along the woven strands surrounding ruby; the cable near the hilt vibrates again, ruby appears to pulse from surrounding strands. Sword remains physically tethered to the cable and in contact with node. No evidence yet of stored power when disconnected. No strand break or damage.",
      "independent_charge_tested": true,
      "mechanical_ability": null,
      "connected_to_node": false,
      "observations": "After withdrawing the hilt from the fitting, the small woven strands retain a faint moving shimmer and vibration for several breaths, then go quiet. The ruby’s light fades with the weave; no evidence the gemstone holds a lasting independent charge. Cable and sword remain unharmed; woven strands remain around ruby, tethered to cable unless deliberately separated."
    },
    "ruby_loop": {
      "formed": true,
      "description": "Detached a small group of strands from cable and interlaced their ends in a closed physical loop around ruby. No node or main cable damaged beyond loss of a few individual threads at exposed end. Touched loop back to fitting, charged it, then drew sword away fully independent of cable and node. A faint circulating purple pulse persists visibly for about a minute, gradually diminishing; flicker at rough join. No evidence of lasting charge or usable mechanical effect; current source of residual movement is observed in loop rather than established as ruby storage.",
      "charged": true,
      "persistent_independent_power": false,
      "mechanical_effect": null,
      "last_observation": "During walk back through machinery gallery and pillars, remaining glow faded away; loop still physically present, no charge demonstrated to persist through travel."
    },
    "loot_left_at_departure": [
      "opened crate and grey-iridescent grit",
      "second corpse with waders and glyph-burned apron",
      "remaining belongings on bodies",
      "hatch unexamined",
      "node intact, one cable remains detached"
    ],
    "cache_observed": true,
    "cache_open": true,
    "cache_contents": {
      "Long Breath": 0,
      "Runner’s Vinegar": 0,
      "Sanctuary Green": 0,
      "candle stubs": "a few",
      "cup and dice": "cup and four plain wooden dice only"
    },
    "die_inspected": true,
    "die_in_Kino_hand": false,
    "die_test_rolls": [
      6,
      5,
      6,
      6,
      3,
      2
    ],
    "die_magic_identified": true,
    "float_mechanism_understood": true,
    "float_door_open": true,
    "approaching_wanderers": {
      "type": "Wrackclaws",
      "count": 5,
      "approach": "visible further along the passage beyond the opened float door, drawn in on prior flood",
      "status": "bypassed, not slain",
      "terrain": "Line room at Slack; no Flood-start Rooted"
    },
    "evasion_attempt": {
      "success": false,
      "dice": [
        3,
        1,
        3
      ],
      "total": 10,
      "check": "Soul, Advantage; DC13"
    },
    "second_evasion_attempt": {
      "success": true,
      "rolls": [
        1,
        3,
        8
      ],
      "total": 15
    },
    "mother_sighting": {
      "state": "engaged",
      "water": "drained, mud floor",
      "web": "no grid brood from destroyed sac",
      "details_seen": [
        "large cistern",
        "mud floor and high water stains",
        "mass of web breathes, many limbs, hooked spines, tentacles"
      ]
    }
  },
  "party": {
    "Kino": {
      "mind": 4,
      "body": 2,
      "soul": 4,
      "hp": 16,
      "max_hp": 16,
      "hand": [
        "CERTAIN STRIKE",
        "RELEASE",
        "AZURE GLYPH",
        "VERDANT GLYPH"
      ],
      "deck": [
        "STILL POINT",
        "FORESEE"
      ],
      "discard": [
        "MIRROR STEP",
        "QUICKEN",
        "SLIP THE BLADE"
      ],
      "exile": [],
      "face_up": [
        {
          "card": "CRIMSON GLYPH",
          "color": "Red",
          "trigger": "next Red attack against Kino loses reveal"
        }
      ],
      "status": {},
      "items": {
        "Luminova Powder": 0,
        "Carrion Feather": 1,
        "Clay Bowl Tremor Detector": 1,
        "Long Breath": 1,
        "Runner’s Vinegar": 1
      },
      "armour": 0,
      "ring_available": true,
      "gear_carried": [
        "Bone-white die / reroll die"
      ],
      "gear_worn": [
        "Weaver’s gloves (rubber insulation)"
      ],
      "reroll_die_charge": 0,
      "position": "Backline"
    },
    "Odda Brannoc": {
      "mind": 2,
      "body": 5,
      "soul": 3,
      "hp": 24,
      "max_hp": 25,
      "hand": [
        "WOUND"
      ],
      "deck": [
        "WOUND",
        "BRISTLE",
        "SHARED BURDEN",
        "RETALIATE",
        "PULL",
        "SMOKESCREEN",
        "CHAIN"
      ],
      "discard": [
        "ATTRITION",
        "PRESSURE",
        "CLOSE IN",
        "OPEN GUARD"
      ],
      "exile": [],
      "face_up": [],
      "status": {},
      "items": {
        "Luminova Powder": 1,
        "Blood Phial": 1,
        "Terrormite Capsule": 0,
        "Sanctuary Green": 1
      },
      "armour": 1,
      "terrormite_wounds_due": 0,
      "position": "Frontline"
    },
    "Wick Sorrel": {
      "mind": 3,
      "body": 3,
      "soul": 4,
      "hp": 19,
      "max_hp": 19,
      "hand": [
        "SECOND WIND",
        "CALCULATE"
      ],
      "deck": [
        "AID",
        "WEATHERED"
      ],
      "discard": [
        "MEND",
        "ENFEEBLE",
        "SHARPEN",
        "DISORIENT",
        "SHELTER"
      ],
      "exile": [],
      "face_up": [
        {
          "card": "CALLED SHOT",
          "target": "Wrack Mother",
          "trigger": "double damage on Wick next attack against target"
        }
      ],
      "status": {},
      "items": {
        "Luminova Powder": 1,
        "Split Wedge": 0,
        "Minor Draught": 1,
        "Long Breath": 1
      },
      "armour": 0,
      "field_medic_charge": 1,
      "split_wedge_active": false,
      "position": "Backline",
      "called_shot_target": "Wrack Mother"
    }
  },
  "short_rests_remaining": 3,
  "combat": {
    "room": 17,
    "round": 1,
    "enemies": {
      "Wrack Mother": {
        "mind": 5,
        "body": 7,
        "soul": 6,
        "hp": 43,
        "max_hp": 48,
        "hand": [
          "CONSUME",
          "HELD UNDER",
          "HEAVE AND HAUL",
          "PULL"
        ],
        "deck": [
          "GORE",
          "NAILED",
          "REND",
          "CLEAVE",
          "VEIL",
          "SWADDLE",
          "TAINT",
          "BRISTLE",
          "IRON GRIP",
          "PATIENCE OF STONE",
          "UNRAVEL",
          "GRAPPLE"
        ],
        "discard": [
          "BIND",
          "DRAW IN"
        ],
        "face_up": [],
        "exile": [],
        "status": {
          "Resist": 0
        },
        "position": "Frontline",
        "down": false
      },
      "Wrackclaw brood 1": {
        "mind": 1,
        "body": 1,
        "soul": 1,
        "hp": 6,
        "max_hp": 6,
        "hand": [
          "CARRION PULL"
        ],
        "deck": [
          "SIDELONG SCUTTLE",
          "PINCH"
        ],
        "discard": [],
        "face_up": [],
        "exile": [],
        "status": {},
        "position": "Frontline",
        "retreat_due": false,
        "down": false
      }
    },
    "objects": {},
    "wheel": [
      "Wick Sorrel",
      "Wrack Mother",
      "Wrackclaw brood 1",
      "Kino",
      "Odda Brannoc"
    ],
    "turn_index": 2,
    "rolls": {
      "Kino": {
        "roll": 3,
        "soul": 4,
        "side": "party",
        "initiative": 7
      },
      "Odda Brannoc": {
        "roll": 2,
        "soul": 3,
        "side": "party",
        "initiative": 5
      },
      "Wick Sorrel": {
        "roll": 6,
        "soul": 4,
        "side": "party",
        "initiative": 10
      },
      "Wrack Mother": {
        "roll": 2,
        "soul": 6,
        "side": "enemy",
        "initiative": 8
      }
    },
    "live_web": false,
    "ring_target": null,
    "pending_reveal": {
      "attacker": "Wrackclaw brood 1",
      "target": "Kino",
      "defender": "Kino",
      "attack": "CARRION PULL",
      "salt": "9bd3543c7e0babc2dc5ffc154c57d0fd",
      "commitment": "2eeaf5577dea122b9356bacc816b8261abea1afb4660b0af9639ddcf6513b964"
    },
    "enemy_attacks_seen": [],
    "start_hp": {
      "Kino": 16,
      "Odda Brannoc": 24,
      "Wick Sorrel": 19
    },
    "terrain": "drained cistern, mud floor, no Her Water damage",
    "brood_per_turn": 1,
    "brood_cap": 4,
    "brood_count": 1,
    "mother_turn_started": false,
    "carrion_pulls": {},
    "pending_initiative_tie": []
  },
  "rng_state": [
    3,
    [
      2582502997,
      1540554835,
      3412360563,
      1057767947,
      3182973338,
      1384674109,
      3896699044,
      88000056,
      334290362,
      1537755381,
      4108010412,
      1885579421,
      2695187688,
      365155146,
      2844508985,
      454874567,
      357265530,
      1666750098,
      2452125730,
      3313176077,
      2059544795,
      3212570223,
      3812321916,
      376975846,
      1442961734,
      3189621700,
      4249439413,
      3339868821,
      2066943296,
      73272883,
      1242886108,
      1851007030,
      195684371,
      2513476493,
      1728561127,
      2142059170,
      201536203,
      4054235321,
      3259803985,
      2543604475,
      3352799881,
      3851623281,
      912091230,
      2161871961,
      2716583534,
      3154359980,
      4277779689,
      2879838228,
      1435934337,
      3946103819,
      2107172820,
      838166748,
      74706771,
      2595065924,
      1653913355,
      1557988618,
      3272207360,
      3909812004,
      306371234,
      736250168,
      1246386270,
      4253073611,
      3000256266,
      450369110,
      1033011738,
      4282115994,
      1599023080,
      3576376197,
      1721742749,
      2774696629,
      409398921,
      1165526415,
      4110591274,
      3250491978,
      1543946033,
      845330231,
      3599349702,
      2958658481,
      974625731,
      2826988165,
      1016008711,
      1045737045,
      2893487661,
      918853308,
      2543989669,
      353808152,
      3348379773,
      2285487714,
      2205138509,
      954894014,
      3972268329,
      91322026,
      4001574095,
      275154355,
      4142415132,
      1963264603,
      959323729,
      3378223292,
      2765725754,
      1303474896,
      43236951,
      2313104690,
      1293606016,
      2300240244,
      1381567551,
      3335196141,
      275572267,
      1395832044,
      2999327728,
      398351027,
      2310768958,
      987193497,
      2414271307,
      3024912055,
      2171370121,
      2247934123,
      2374469995,
      3298701815,
      2298776671,
      3190085065,
      2681087637,
      1711147631,
      1502394885,
      3632408112,
      2214283187,
      3476723390,
      405173099,
      2242568415,
      481364376,
      1186415882,
      1506625625,
      4087263578,
      738494230,
      967786623,
      4241108322,
      2989208642,
      3013777284,
      1270324285,
      1190586489,
      2631644053,
      3987957073,
      3062959099,
      4089656697,
      2907546106,
      1471845318,
      3770578328,
      3737655509,
      2623677173,
      3018497498,
      960522860,
      2570597094,
      162998401,
      3183136223,
      2267655174,
      3471627155,
      959995057,
      2278053018,
      3137158052,
      4056789450,
      2429447197,
      2758255895,
      1580631653,
      3614625079,
      1313828129,
      2223449234,
      3652595048,
      3240157264,
      1405288985,
      2959797236,
      3647288138,
      950926213,
      848120106,
      3590516399,
      3519054151,
      3855503406,
      305268358,
      2646206241,
      1875198338,
      3784428737,
      2632726286,
      1303252447,
      4078336980,
      2945418561,
      531637498,
      2232584241,
      409261750,
      2117970705,
      803348173,
      1877933327,
      1470168644,
      1906509518,
      3880706314,
      2013453168,
      1493049588,
      2635717778,
      1153210818,
      3306055492,
      956134807,
      2577512153,
      1100724464,
      3867849973,
      285678402,
      721310283,
      3655436397,
      1338663228,
      2889239418,
      3419579226,
      3532690313,
      2588340208,
      2770101006,
      3005615711,
      456310659,
      3130014887,
      624041163,
      4269445641,
      3072624523,
      4066765445,
      2877151122,
      1414267,
      1727911902,
      1080019586,
      4035461916,
      779405481,
      1866335358,
      3566251520,
      3990045944,
      392971420,
      119282002,
      2790790330,
      2951676763,
      4066982338,
      1702887174,
      3886957463,
      2482633615,
      3404375383,
      391167790,
      1761904068,
      552719841,
      41300723,
      3626836966,
      1199993265,
      3847875494,
      1118342282,
      3287160930,
      2708982164,
      953649349,
      685089109,
      1859697068,
      1720918538,
      23160726,
      4265799257,
      610050520,
      1774338824,
      3446703570,
      2318785802,
      586822529,
      3685522568,
      1509129515,
      1276334888,
      3192987718,
      3761350289,
      2394087354,
      1713928932,
      1187540495,
      3847027792,
      4278786936,
      2736944494,
      4112310483,
      1615646544,
      2690389541,
      491268893,
      3551840694,
      2194720197,
      128696340,
      2366498085,
      657201894,
      1735517660,
      3734498559,
      3616404062,
      255979887,
      1024313293,
      3504979568,
      3735256684,
      3910300010,
      2819897669,
      4070033925,
      1632092960,
      398738347,
      213239969,
      1969487726,
      2968590901,
      2077806330,
      3217901536,
      2848816146,
      1717051157,
      2343784088,
      994208201,
      3358446340,
      197180948,
      1609937665,
      2380681129,
      1306261488,
      3886491238,
      4266915708,
      3701069864,
      2781579330,
      3063858856,
      2818878653,
      116249220,
      1439600148,
      199316551,
      2836902007,
      501318821,
      962507387,
      302410474,
      2998038150,
      1430385916,
      3284693006,
      3775660999,
      1762516022,
      1992004829,
      193162331,
      1962386196,
      3249881123,
      2581057450,
      2967739702,
      1833746351,
      1620679696,
      579408540,
      1413752512,
      46606363,
      3017972042,
      1087104741,
      78396757,
      1149408258,
      1140777610,
      523176522,
      3579145284,
      558296247,
      3461412343,
      2248978937,
      3796965887,
      447018301,
      11019538,
      1153264052,
      4026616734,
      3026360225,
      1405551914,
      1906441511,
      1662933463,
      1900820426,
      640773833,
      3379316578,
      916198941,
      4032313486,
      3287773428,
      372530638,
      2419826399,
      4192739373,
      3126065449,
      325858473,
      3574392650,
      647588330,
      2813936168,
      3685183561,
      3209009850,
      2872684035,
      2553767889,
      76272635,
      2669162658,
      3401443166,
      3714183193,
      2047358075,
      1382724323,
      1389726800,
      2614531961,
      480318352,
      1699423699,
      3275235764,
      32160867,
      3126520578,
      3017846414,
      3842972007,
      19233737,
      3392225791,
      806453783,
      111318749,
      1207159107,
      2574968841,
      861207741,
      481677367,
      3490135858,
      1467968876,
      3036406153,
      1632590010,
      625493032,
      979634164,
      2612521395,
      692589171,
      585171034,
      1007250973,
      2984854867,
      2095976522,
      2612307439,
      297048758,
      2846388087,
      1960028347,
      2920409903,
      3280069408,
      4013064549,
      1769694329,
      1400217719,
      2251990473,
      4108203381,
      4154137460,
      3379704740,
      2421556832,
      1858911043,
      3771494703,
      3331556990,
      1294567418,
      2398613018,
      406641230,
      2436957479,
      2911727924,
      1194327667,
      2629463506,
      507141715,
      4153204362,
      1116330690,
      562548698,
      354556783,
      3624602146,
      1826422816,
      2375464661,
      1418015899,
      1379964882,
      3297012319,
      3408155761,
      1900730570,
      406203249,
      362746996,
      947348813,
      1294242819,
      1700433684,
      1376480556,
      430398264,
      3188944548,
      4108398728,
      3012939743,
      2624647930,
      3898768298,
      312114376,
      803166461,
      2573748421,
      2262944409,
      2240069573,
      3626611943,
      2226752632,
      1266041404,
      3921445237,
      1698370185,
      599339217,
      2700479800,
      1617462058,
      3403418144,
      1052283125,
      2293165995,
      1810066518,
      1175579402,
      3974377496,
      1920993886,
      4003004533,
      3084782522,
      129207862,
      1665270430,
      3925370741,
      4040890988,
      1382858245,
      2805541705,
      1805119470,
      1211210484,
      192381629,
      289808395,
      2148780807,
      3999379543,
      785277399,
      386672132,
      4255016683,
      3821692326,
      2441656668,
      3092224386,
      918727519,
      1861590318,
      3926628568,
      540939992,
      1735132037,
      4024884717,
      2259931155,
      4127686824,
      1347077299,
      1981755688,
      1038351649,
      1709328346,
      4247744928,
      4249597703,
      1887102359,
      2409189502,
      483453027,
      2828985539,
      4070046930,
      3647698363,
      2020239648,
      3556148673,
      4019065462,
      1639852190,
      1720677101,
      3875875449,
      634363861,
      3581581023,
      1638614819,
      1765557912,
      1013194578,
      3486431856,
      2961829456,
      1287219332,
      111071672,
      1204677340,
      4170899595,
      821179338,
      1404671445,
      4100143535,
      2879905508,
      1935490579,
      2132079789,
      4237307564,
      1963018061,
      197750304,
      3708352079,
      1300390945,
      3723345599,
      3754553557,
      2089671387,
      69285920,
      1448399680,
      895160483,
      1545871291,
      1691822450,
      34882690,
      4138014390,
      3472992360,
      2700967642,
      3289381387,
      2808099137,
      2498306948,
      798333261,
      3719920033,
      188773705,
      3927137596,
      2289463613,
      2226009617,
      84392636,
      663307517,
      3748924466,
      2891536674,
      3169656773,
      4158055729,
      3893299578,
      2602055324,
      799544989,
      429982240,
      3142513757,
      910392468,
      2252276831,
      2980701364,
      3117940839,
      2198669234,
      662114335,
      1639374709,
      3413551100,
      483540585,
      3962096458,
      1213343226,
      1274372836,
      692927253,
      1721830462,
      4156271496,
      2306034549,
      1279648250,
      3948050926,
      1238384525,
      1202191789,
      1615693149,
      3776551612,
      2381605927,
      3379323617,
      1920555700,
      2210114469,
      3396126846,
      2824184102,
      313550091,
      3839241219,
      2422604905,
      1706703943,
      689733623,
      2431821740,
      4130591095,
      651952029,
      2462680569,
      2386011564,
      4179741964,
      3534561327,
      3593524166,
      1421405819,
      1500056906,
      309660701,
      2440840008,
      51764781,
      3742837216,
      2332056200,
      2136821244,
      1627400425,
      1836435507,
      4019869697,
      264
    ],
    null
  ],
  "last_combat": {
    "room": 14,
    "round": 4,
    "enemies": {
      "Large Spinner": {
        "mind": 4,
        "body": 7,
        "soul": 5,
        "hp": 0,
        "max_hp": 50,
        "hand": [
          "SPINE LEG",
          "SPINE LEG",
          "SPINE LEG",
          "SPINE LEG"
        ],
        "deck": [
          "WEB LINE",
          "SPINE LEG",
          "CEILING WALK",
          "CEILING WALK",
          "SPINE LEG",
          "CEILING WALK",
          "WEB LINE",
          "CEILING WALK"
        ],
        "discard": [
          "WEB LINE",
          "CEILING WALK",
          "WEB LINE",
          "SPINE LEG"
        ],
        "exile": [],
        "face_up": [],
        "status": {
          "Evade": 0,
          "Weak": 1,
          "Pressure": "Red"
        },
        "position": "Frontline",
        "down": true
      },
      "Hatchling 1": {
        "mind": 1,
        "body": 1,
        "soul": 1,
        "hp": 0,
        "max_hp": 6,
        "hand": [],
        "deck": [
          "WEB LINE",
          "SPINE LEG"
        ],
        "discard": [
          "CEILING WALK"
        ],
        "exile": [],
        "face_up": [],
        "status": {},
        "position": "Backline",
        "down": true
      }
    },
    "objects": {
      "Egg sac": {
        "hp": 0,
        "max_hp": 20,
        "position": "Frontline"
      }
    },
    "wheel": [
      "Odda Brannoc",
      "Kino",
      "Large Spinner",
      "Wick Sorrel",
      "Hatchling 1"
    ],
    "turn_index": 1,
    "rolls": {
      "Kino": {
        "roll": 3,
        "soul": 4,
        "side": "party",
        "initiative": 7
      },
      "Odda Brannoc": {
        "roll": 6,
        "soul": 3,
        "side": "party",
        "initiative": 9
      },
      "Wick Sorrel": {
        "roll": 1,
        "soul": 4,
        "side": "party",
        "initiative": 5
      },
      "Large Spinner": {
        "roll": 1,
        "soul": 5,
        "side": "enemy",
        "initiative": 6
      },
      "Hatchling 1": {
        "roll": 3,
        "soul": 1,
        "side": "enemy",
        "initiative": 4
      }
    },
    "live_web": true,
    "live_web_damage": 2,
    "hatchling_count": 1,
    "ring_target": null,
    "pending_reveal": null,
    "first_turn_not_started": false,
    "enemy_attacks_seen": [
      "Large Spinner"
    ],
    "start_hp": {
      "Kino": 16,
      "Odda Brannoc": 25,
      "Wick Sorrel": 19
    },
    "turn_started": true,
    "action_available": false,
    "free_action_available": true
  },
  "last_wanderer_combat": {
    "room": 10,
    "round": 2,
    "enemies": {
      "Wrackclaw 1": {
        "mind": 1,
        "body": 1,
        "soul": 1,
        "hp": 0,
        "max_hp": 6,
        "hand": [],
        "deck": [
          "PINCH",
          "SIDELONG SCUTTLE"
        ],
        "discard": [
          "CARRION PULL"
        ],
        "face_up": [],
        "exile": [],
        "status": {
          "Rooted": 1
        },
        "position": "Frontline",
        "retreat_due": false,
        "down": true
      },
      "Wrackclaw 2": {
        "mind": 1,
        "body": 1,
        "soul": 1,
        "hp": 0,
        "max_hp": 6,
        "hand": [],
        "deck": [
          "PINCH",
          "CARRION PULL"
        ],
        "discard": [
          "SIDELONG SCUTTLE"
        ],
        "face_up": [],
        "exile": [],
        "status": {
          "Rooted": 1
        },
        "position": "Frontline",
        "retreat_due": false,
        "down": true
      },
      "Wrackclaw 3": {
        "mind": 1,
        "body": 1,
        "soul": 1,
        "hp": 0,
        "max_hp": 6,
        "hand": [],
        "deck": [
          "PINCH",
          "CARRION PULL"
        ],
        "discard": [
          "SIDELONG SCUTTLE"
        ],
        "face_up": [],
        "exile": [],
        "status": {
          "Rooted": 1
        },
        "position": "Frontline",
        "retreat_due": false,
        "down": true
      },
      "Wrackclaw 4": {
        "mind": 1,
        "body": 1,
        "soul": 1,
        "hp": 0,
        "max_hp": 6,
        "hand": [],
        "deck": [
          "PINCH",
          "CARRION PULL"
        ],
        "discard": [
          "SIDELONG SCUTTLE"
        ],
        "face_up": [],
        "exile": [],
        "status": {
          "Rooted": 1
        },
        "position": "Frontline",
        "retreat_due": false,
        "down": true
      },
      "Wrackclaw 5": {
        "mind": 1,
        "body": 1,
        "soul": 1,
        "hp": 0,
        "max_hp": 6,
        "hand": [
          "CARRION PULL"
        ],
        "deck": [
          "SIDELONG SCUTTLE",
          "PINCH"
        ],
        "discard": [],
        "face_up": [],
        "exile": [],
        "status": {
          "Rooted": 1
        },
        "position": "Frontline",
        "retreat_due": false,
        "down": true
      }
    },
    "objects": {},
    "wheel": [
      "Odda Brannoc",
      "Wick Sorrel",
      "Kino",
      "Wrackclaw 5",
      "Wrackclaw 2",
      "Wrackclaw 1",
      "Wrackclaw 3",
      "Wrackclaw 4"
    ],
    "turn_index": 2,
    "rolls": {
      "Kino": {
        "roll": 3,
        "soul": 4,
        "side": "party",
        "initiative": 7
      },
      "Odda Brannoc": {
        "roll": 3,
        "soul": 3,
        "side": "party",
        "initiative": 6
      },
      "Wick Sorrel": {
        "roll": 5,
        "soul": 4,
        "side": "party",
        "initiative": 9
      },
      "Wrackclaw 1": {
        "roll": 1,
        "soul": 1,
        "side": "enemy",
        "initiative": 2
      },
      "Wrackclaw 2": {
        "roll": 3,
        "soul": 1,
        "side": "enemy",
        "initiative": 4
      },
      "Wrackclaw 3": {
        "roll": 1,
        "soul": 1,
        "side": "enemy",
        "initiative": 2
      },
      "Wrackclaw 4": {
        "roll": 1,
        "soul": 1,
        "side": "enemy",
        "initiative": 2
      },
      "Wrackclaw 5": {
        "roll": 4,
        "soul": 1,
        "side": "enemy",
        "initiative": 5
      }
    },
    "live_web": false,
    "ring_target": null,
    "pending_reveal": null,
    "first_turn_not_started": true,
    "enemy_attacks_seen": [],
    "start_hp": {
      "Kino": 14,
      "Odda Brannoc": 24,
      "Wick Sorrel": 19
    },
    "terrain": "Line room at Flood; all initial Rooted as written",
    "carrion_pulls": {},
    "pending_initiative_tie": [],
    "action_available": false,
    "free_action_available": false,
    "turn_started": true
  }
}
~~~
