"""Who decides what a combatant does.

Three kinds: a human at the keyboard, a scripted opponent, and a random
one. All three answer the same three questions, so any mix can share a
table — a human party against scripted creatures is the normal case.
"""

import random

from engine import FRONT, BACK, NO_ATTACK, expected_damage


class Knowledge:
    """What one combatant has been allowed to notice about another.

    **The hidden zones are hidden, and that is not negotiable by an agent
    that would play better with a peek.** A hand is hidden. A deck is
    hidden. So are HP, max HP and the stat line — an agent may not read
    them and may not decide anything on them.

    What is public is what happens in front of everyone: a card is revealed
    to be played, and after the exchange it goes to the discard pile where
    it stays face up. An Ongoing Effect sits on the table. A hit is announced
    with its number. Position, Down and the status tokens are all on the
    table too.

    So knowing an opponent is not a lookup, it is a slow accumulation, and
    an agent early in a fight is supposed to be ignorant. Every card they
    reveal is one more sample of a deck whose colour counts follow their
    stat line (`rules/cards.md`, Enemy decks) — which means **watching
    someone play is how you learn their stats**, the same inference the
    deck rule's side effect describes, run the legal way round.

    Memory rather than a live read of the discard pile, deliberately: a
    deck reshuffles when it runs out and the pile empties, and nobody at
    the table forgets what they watched go into it.
    """

    def __init__(self):
        self.colors = {}      # name -> Counter of colours revealed
        self._seen = {}       # name -> ids already counted
        self.stats = {}       # name -> colour split, when a card bought it

    def knows_stats(self, name):
        """Whether a card bought this opponent's colour split outright."""
        return name in self.stats

    def learn_stats(self, name, split):
        """A card handed the stat line over — MEASURE, STUDY
        (`effects.RevealStats`). Stats are hidden until something in the
        game makes them public, and then they are simply known: the deck
        rule turns a stat block into an exact colour composition, so this
        replaces the inference rather than adding to it.
        """
        self.stats[name] = dict(split)

    def observe(self, other):
        """Fold in whatever of theirs is currently face up."""
        from collections import Counter
        seen = self._seen.setdefault(other.name, set())
        counts = self.colors.setdefault(other.name, Counter())
        for card in list(other.discard) + list(other.in_play):
            if id(card) in seen:
                continue
            seen.add(id(card))
            if card.color:
                counts[card.color] += 1
        return counts

    def color_odds(self, other, color):
        """(P(they play a colour this one beats), P(they play this one)).

        Laplace-smoothed toward "no idea", so the first exchange of a fight
        is a shrug and the tenth is an opinion.
        """
        from cards import BEATS
        known = self.stats.get(other.name)
        if known:
            # Bought outright, so no smoothing: this is the composition,
            # not an estimate of it.
            n = sum(known.values())
            if n:
                return (known.get(BEATS.get(color), 0) / n,
                        known.get(color, 0) / n)
        counts = self.observe(other)
        alpha = 1.0
        n = sum(counts.values()) + 3 * alpha
        return ((counts.get(BEATS.get(color), 0) + alpha) / n,
                (counts.get(color, 0) + alpha) / n)


class Agent:
    def __init__(self, rng=None):
        self.rng = rng or random
        self.known = Knowledge()

    def choose_action(self, me, foes, allies):
        """Return ('attack', target) | ('move',) | ('rushdown', target) |
        ('free', free action) | ('cover',) | ('pass',)."""
        raise NotImplementedError

    def choose_attack(self, me, target):
        """Return a Card from me.hand that is range-legal, or None."""
        raise NotImplementedError

    def choose_defense(self, me, attacker):
        """Return a range-legal Card from me.hand, or None to take the hit."""
        raise NotImplementedError

    def worth_attacking(self, me, foes):
        """Everyone worth going for: whoever is still standing.

        `rules/gm-guide.md`, Who they go for when somebody is Down. A creature
        whose page says it stays on the Down is the exception. Somebody healed
        and not yet up is about to be a danger, so they count as standing.
        """
        live = [f for f in foes if f.alive()]
        fallen = [f for f in live if f.down]
        if getattr(me, 'stays_on_the_down', False) and fallen:
            return fallen
        return [f for f in live if not f.down] or live

    def closes_on(self, me, live):
        """Who a Rushdown would bring into reach, for somebody holding Melee
        cards with their target hanging back."""
        if me.position != FRONT:
            return []
        return [f for f in live if f.position == BACK
                and not me.playable(f) and me.playable(f, closing=True)]

    # ---- choices a card Effect asks for (effects.py) --------------------
    #
    # Defaults that are legal and not stupid, so a new agent only overrides
    # what it wants an opinion about.

    def choose_target(self, me, options, prompt='Target'):
        return options[0]

    def choose_option(self, me, options, prompt='Choose'):
        return options[0]

    def choose_yes_no(self, me, prompt):
        return True

    def choose_amount(self, me, low, high, prompt='How much'):
        return high

    def scry(self, who, look, opponent=None):
        """Return (keep_on_top, send_to_bottom). Top of deck is last."""
        return look, []

    def choose_prepared(self, me, options):
        """Which Ongoing Effect to set up before initiative, or None.

        `rules/combat.md`, Setting one up before the fight — one card, and
        only when the fiction gives the character time and a reason. The
        caller decides whether the fight allows it at all; this only picks.
        """
        return options[0]

    # ---- the shape of a kit --------------------------------------------

    # What one card out of hand is worth when cards are tight, in the same
    # damage-equivalent units everything else here is scored in. Swept.
    _CARD_VALUE = 2.0

    def _turns_before_mine(self, me):
        """How many enemy turns come before my next one.

        Off the initiative wheel, which is a physical object on the table
        (`rules/combat.md`) and public in a way a hand is not — counting
        whose token sits between yours and the marker is something every
        player does. Falls back to "one enemy turn" when there is no wheel,
        which is the duel case.
        """
        import engine
        wheel = engine.wheel()
        if wheel is None or me not in wheel.order():
            return sum(1 for c in engine.table()
                       if c.team != me.team and c.alive() and not c.is_object)
        order = wheel.order()
        i = order.index(me)
        ahead = order[:i]        # they act before the wheel comes back to me
        return sum(1 for c in ahead
                   if c.team != me.team and c.alive() and not c.is_object)

    def _card_price(self, me):
        """What it costs to spend one card out of hand right now.

        **This is the whole Passive decision, and it is a prediction rather
        than a ranking.** A Passive is the weakest thing a character holds —
        no Effect, small die — so on raw value it loses to almost anything
        in hand. What it has instead is that it costs nothing: it never
        leaves its zone. So the question at every exchange is not "which of
        these is stronger", it is **can I afford to spend the card**.

        And the answer is knowable, because a hand refills. You draw back up
        to hand size at the start of your turn (`rules/combat.md`), so a card
        spent on defence is replaced — the only thing it costs you is the
        blocks you still have to make *before* your turn comes round. Count
        the enemy turns between here and there, compare against what you are
        holding, and spending is free whenever the hand covers them.

        It is when the hand does not cover them that the Passive earns its
        keep, and that is the case a rule about strength gets exactly
        backwards: a Soul-primary character holding two cards against three
        incoming attacks should block with the Passive **because** it is
        free, not in spite of it being weak.
        """
        import engine
        turns = self._turns_before_mine(me)
        # Their turns are not all aimed at me. With allies standing, an
        # attack lands on any one of us, so what I have to cover is my share
        # of them — which is why a lone character hoards and a character in
        # a party can spend.
        share = max(1, sum(1 for c in engine.table()
                           if c.team == me.team and c.alive()
                           and not c.is_object))
        need = turns / share
        spare = len(me.hand) - 1      # what is left if this one goes
        if spare >= need:
            return 0.0                # covered — the card is free to spend
        return self._CARD_VALUE * (need - spare)


class RandomAgent(Agent):
    """Plays legally and at random. Useful as a baseline opponent and for
    shaking out illegal states."""

    def choose_action(self, me, foes, allies):
        live = [f for f in foes if f.alive()]
        if not live:
            return ('pass',)
        if me.down:
            return ('pass',)
        if me.playable(live[0]) or len(live) > 1:
            for f in self.rng.sample(live, len(live)):
                if me.playable(f):
                    return ('attack', f)
        if not me.rooted:
            return ('move',)
        return ('pass',)

    def choose_attack(self, me, target):
        opts = me.playable(target)
        return self.rng.choice(opts) if opts else None

    def choose_defense(self, me, attacker):
        opts = me.playable(attacker, defending=True)
        return self.rng.choice(opts) if opts else None


class SimpleAI(Agent):
    """A creature that plays to type rather than at random: closes when it
    can attack, hits the weakest reachable target, defends with the colour
    that beats what it has most often seen. Not clever — just not random."""

    def choose_action(self, me, foes, allies):
        if me.down:
            return ('pass',)
        live = self.worth_attacking(me, foes)
        if not live:
            return ('pass',)
        reachable = [f for f in live if me.playable(f)]
        if reachable:
            if me.restriction(NO_ATTACK) is not None:
                return ('pass',)
            return ('attack', self._pick_target(me, reachable))
        # Rooted or not: the move is what tears free of it.
        near = self.closes_on(me, live)
        if near:
            return ('rushdown', self._pick_target(me, near))
        return ('move',)

    # Mind at which a creature reads the table rather than the nearest body.
    _CLEVER = 3

    def _pick_target(self, me, options):
        """Who a creature goes for.

        **Anything with Mind 3 or more goes for a spirit or a seed when it
        can reach one** (Drew, 2026-12-23) — it can see what is holding the
        party up, and an Object is hit automatically (`rules/combat.md`,
        Objects). Duller things hit whoever they like, which is what the
        table has watched absorb the most.

        Without this a creature swung at a spirit about one time in twelve,
        and a card whose whole counterplay is "kill the totem" was being
        measured as though nobody would ever try.
        """
        if me.mind >= self._CLEVER:
            props = [f for f in options if f.is_object]
            if props:
                return self._weakest(props)
        return self._weakest(options)

    def choose_free_action(self, me, foes, allies):
        """Spend a banked Quick rather than an Action to get within reach."""
        if me.quick and not me.down and not me.prone and not me.rooted:
            live = self.worth_attacking(me, foes)
            if any(me.playable(f) for f in live):
                return None
            near = self.closes_on(me, live)
            if near:
                return ('quick', 'rushdown', self._pick_target(me, near))
            there = BACK if me.position == FRONT else FRONT
            if any(me.playable(f, position=there) for f in live):
                return ('quick',)
        return None

    def _weakest(self, options):
        """Whoever the table has watched absorb the most, ties at random.

        **Not HP, and not a fraction of it.** Neither is public
        (`Knowledge`). What is public is the damage announced as it lands,
        so the most anyone can honestly say is "I have put more into that
        one than into this one" — never how much is left, which would need
        a max HP nobody was shown. It is a cruder signal than HP on
        purpose, and it costs the agent something: a big creature that has
        soaked a lot still reads as the hurt one.

        Ties break at random, which is not a detail. `min` breaks a tie by
        list order, and list order is the same on every turn of every
        fight: with two party members level, every creature in the
        encounter picked the same one, forever. Measured over 250 fights,
        whoever was listed first of two 18 HP characters took ~1600 attacks
        and went down 62-71% of the time while the other took ~700 and went
        down under 30% — and they swapped when the list was reordered. It
        read as a finding about a character and was a finding about a list.
        """
        worst = max(f.seen_damage for f in options)
        tied = [f for f in options if f.seen_damage >= worst]
        return self.rng.choice(tied) if len(tied) > 1 else tied[0]

    def choose_attack(self, me, target):
        opts = me.playable(target)
        if not opts:
            return None
        # Biggest expected damage, less what the card costs to spend; ties
        # broken by the bigger die. A Passive is priced at zero because it
        # never leaves its zone.
        price = self._card_price(me)
        return max(opts, key=lambda c: (
            expected_damage(me, c, target) - (0 if me.is_passive(c) else price),
            c.die))

    def choose_defense(self, me, attacker):
        opts = me.playable(attacker, defending=True)
        if not opts:
            return None
        price = self._card_price(me)
        return max(opts, key=lambda c: (
            me.stat(c.stat) + c.die / 2 - (0 if me.is_passive(c) else price),
            c.die))

    def choose_target(self, me, options, prompt='Target'):
        """Help the ally who has taken the most; hurt the enemy who has.
        Which way round is decided by whose side they are on.

        Both read `seen_damage` rather than HP, for the reason in
        `_weakest` — and note it is the same measure on both sides now,
        where this class once used raw HP in one method and the fraction in
        the other, one method apart.
        """
        # A spirit is an ally on the table and no use to help: it never acts.
        friends = [o for o in options if o.team == me.team and not o.is_object]
        if friends and any(w in prompt.lower() for w in
                           ('heal', 'give', 'protect', 'draw', 'ally')):
            return self._weakest(friends)
        foes = [o for o in options if o.team != me.team]
        return self._weakest(self.worth_attacking(me, foes) or options)

    def choose_option(self, me, options, prompt='Choose'):
        return options[0]

    def choose_yes_no(self, me, prompt):
        return True

    def choose_amount(self, me, low, high, prompt='How much'):
        """Give what can be spared rather than everything: half the room,
        so a transfer never leaves the giver on the floor."""
        return max(low, min(high, (low + high) // 2))

    def scry(self, who, look, opponent=None):
        """Bottom the cards that cannot be played from here, keep the rest.
        A Wound or an Exhaust is always worth bottoming."""
        keep, bottom = [], []
        for c in look:
            playable = opponent is None or c.range_ok(who.position, opponent.position)
            (keep if playable and c.color != 'COLORLESS' else bottom).append(c)
        return keep, bottom


class HumanAgent(Agent):
    """Prompts at the terminal. Always shows the legal options and nothing
    else, so an illegal choice is not reachable from the menu."""

    def __init__(self, ask=input, show=print):
        super().__init__()
        self.ask, self.show = ask, show

    def _health(self, me, other):
        """What this player is entitled to see about someone's condition.

        Their own sheet, or a teammate's, is theirs to read. An opponent's
        is not: `Knowledge` makes HP and max HP hidden for agents, and a
        human reading them off the prompt would be the same leak with a
        person in the loop. What everyone can see is the damage that has
        been announced as it landed, and whether they are still standing.
        """
        if other is me or other.team == me.team:
            return f'{other.hp}/{other.max_hp} HP'
        return (f'{other.seen_damage} damage taken'
                + (', DOWN' if other.down else ''))

    def _pick(self, prompt, options, allow_none=False):
        if not options:
            return None
        for i, (label, _) in enumerate(options, 1):
            self.show(f'   {i}. {label}')
        if allow_none:
            self.show('   0. (none)')
        while True:
            raw = self.ask(f'{prompt} > ').strip()
            if raw == '0' and allow_none:
                return None
            if raw.isdigit() and 1 <= int(raw) <= len(options):
                return options[int(raw) - 1][1]
            self.show('   — pick one of the listed numbers.')

    def choose_action(self, me, foes, allies):
        live = [f for f in foes if f.alive()]
        opts = []
        for f in live:
            legal = me.playable(f)
            if legal and not me.down:
                opts.append((f'Attack {f.name} ({self._health(me, f)}, '
                             f'{f.position})', ('attack', f)))
        if not me.down and not me.rooted:
            other = BACK if me.position == FRONT else FRONT
            opts.append((f'Move Position → {other}', ('move',)))
            if me.position == BACK:
                opts.append(('Take Cover (persistent dodge until you attack)', ('cover',)))
        opts.append(('Pass', ('pass',)))
        self.show(f'\n {me.name} — {me.hp}/{me.max_hp} HP, {me.position}'
                  + (' [DOWN]' if me.down else ''))
        self.show(f' Hand: ' + ', '.join(f'{c.name}({c.color[0]})' for c in me.hand))
        return self._pick('Action', opts)

    def choose_attack(self, me, target):
        legal = me.playable(target)
        opts = [(f'{c.name} — {c.color}, {c.attack}, {c.range}', c) for c in legal]
        self.show(f'\n Attacking {target.name}:')
        return self._pick('Card', opts)

    def choose_defense(self, me, attacker):
        legal = me.playable(attacker, defending=True)
        if not legal:
            self.show(f'\n {me.name} has no legal defense against '
                      f'{attacker.name}.')
            return None
        opts = [(f'{c.name} — {c.color}, def: {c.defense_effect or "None."}', c)
                for c in legal]
        self.show(f'\n {attacker.name} attacks {me.name} '
                  f'({me.hp}/{me.max_hp} HP). Defend with:')
        return self._pick('Defense', opts, allow_none=True)

    # ---- Effect choices -------------------------------------------------

    def choose_target(self, me, options, prompt='Target'):
        opts = [(f'{c.name} ({self._health(me, c)}, {c.position})', c)
                for c in options]
        self.show(f'\n {prompt}:')
        return self._pick('Target', opts)

    def choose_option(self, me, options, prompt='Choose'):
        self.show(f'\n {prompt}:')
        return self._pick('Option', [(str(o).title(), o) for o in options])

    def choose_yes_no(self, me, prompt):
        while True:
            raw = self.ask(f' {prompt}? [y/n] > ').strip().lower()
            if raw in ('y', 'yes'):
                return True
            if raw in ('n', 'no'):
                return False

    def scry(self, who, look, opponent=None):
        keep, bottom = [], []
        self.show(f'\n Scrying {len(look)}:')
        for c in look:
            where = self._pick(f'{c.name} ({c.color})',
                               [('Top', 'top'), ('Bottom', 'bottom')])
            (keep if where == 'top' else bottom).append(c)
        return keep, bottom

    def choose_amount(self, me, low, high, prompt='How much'):
        while True:
            raw = self.ask(f' {prompt} ({low}-{high}) > ').strip()
            if raw.isdigit() and low <= int(raw) <= high:
                return int(raw)
            self.show(f'   — a number from {low} to {high}.')


class KitAI(SimpleAI):
    """Plays a character's kit rather than maximising one damage roll.

    `SimpleAI` picks the biggest expected number, on attack and on defence
    alike, and that is the right baseline for a creature — it is also why
    the structural encounter figures in `rules/gm-guide.md` are built on it
    and should stay built on it. **This is the agent for a player
    character**, where "the biggest number" is often the wrong play and
    sometimes actively throws the kit away.

    Four things it knows that SimpleAI does not:

    1. **A defence is won on colour, not on damage.** A defender who wins
       deals nothing, so scoring a block by its Attack line is scoring the
       wrong thing entirely. This scores it by the odds of actually winning
       the reveal, read off what colours the attacker's deck is made of.
    2. **Some cards are worth far more on one side than the other.** HOLD
       THE LINE mirrors its opponent's colour and therefore always ties, so
       attacking with it is a sure d4 with no stat behind it (a tie lands
       the hit since 2026-10-03) — and blocking with it is a guaranteed
       stop. Same card, very different value, depending on which side of
       the exchange.
    3. **A colour played twice running can cost you a stance.** KILLSWITCH
       ends on the same colour two attacks in a row, so while it is up, a
       repeat is not free.
    4. **Some effects are worth more than the damage on the card.** Setting
       a stance that is not up, putting a totem on the table that buffs the
       whole party, banking a tie-win.

    Everything here is a heuristic about card *properties* the engine can
    already see — a gated colour change, a stance that ends on a repeat, a
    summon — rather than a list of card names.

    **Measured, and the result is not what it looks like at first.**

    In a **duel** this is worth nothing. Mirror matches — the same kit on
    both sides, one agent each — put it at parity with SimpleAI at best,
    and an early version lost 60/40. A duel is a pure damage race with no
    allies and no time, and in one of those "play the biggest card" is very
    nearly the correct strategy. Ablated a method at a time, the duel gives
    50.0% for every part of this class on every character — which is to say
    the benchmark cannot see any of it, and a weight tuned against it is a
    weight tuned against nothing.

    In a **party fight** it is worth a great deal:

        party of three, 300 fights each      SimpleAI    KitAI
        vs 4 wrackclaws                        86.3%     88.3%
        vs 5 wrackclaws                        80.0%     83.7%

        who goes down, vs 5 wrackclaws       SimpleAI    KitAI
        Chris                                    31%       25%
        Kevin                                    27%       20%
        Pat                                      26%       21%

    It is ahead of `SimpleAI` on win rate and on down rate against every
    foe shape tried — 2/1/1, 1/2/1, 1/1/2, 2/2/2, 3/1/1, 1/3/1 — and the
    margin is widest against the shape that punishes a bad read: 80.0%
    against 89.6% at 1/3/1.

    That gap is the whole point of the class. Setup plays — a totem that
    buffs everyone, a drink handed to somebody else, a stance held across a
    long fight — pay back over time and across people, and neither of those
    things exists in a duel. **So judge an agent on the fight the character
    was built for, not on the convenient benchmark.**

    The weights are swept against the party fight rather than chosen by
    eye, and the honest reading is that **most of them do not matter**:

    - `_REPEAT_PENALTY` earns its keep, by about a point of win rate at
      both encounter sizes. Turning it off is the only single change in the
      grid that costs anything. Anywhere from -1.0 down is the same.
    - `_EFFECT_VALUE` is flat from 0.25 to 1.5 and costs about a point at
      0.0. It stays at 0.5, which is the middle of the flat part.
    - `_SETUP_BONUS`, `_STANCE_REPLAY` and `_BANK_TIE_WIN` move nothing
      measurable across their whole range. `_STANCE_REPLAY` in particular
      cannot fire at all: no deck runs a card twice, so once KILLSWITCH is
      face up there is no second copy to replay over it. They are kept
      because they are correct, not because they have been shown to pay.
    - `_CARD_VALUE`, on `Agent`, prices a card out of hand against the
      blocks still to come — see `_card_price`. Flat from 0.5 to 4.0 on the
      real kits and kept at 2.0 for the same reason.
    - `_MATCHUP_TRUST` is how far to believe the colour read on attack, and
      it is the one weight where both ends are measurably wrong. At 0.0 the
      attacker is blind to the triangle and loses three points against a
      Red-heavy deck; at 1.0 it over-reads a handful of cards and loses one
      against Blue- and Green-heavy ones. 0.5 is the peak and the middle of
      the flat part, at 88.6% mean across six foe shapes against 88.0% blind.

    **A caution, because this sweep has now been wrong once.** An earlier
    reading of it concluded that `_SETUP_BONUS` was inert because "Chris
    never sets his stance" — KILLSWITCH legal 2232 times and chosen twice
    — and wrote that up as a finding about the card being priced out. It
    was not about the card. His MIMETIC BLADE Passive was competing on its
    number alone and crowding the stance out; once a Passive was priced
    against the card it saves rather than played whenever it rolled bigger,
    KILLSWITCH came back into the rotation and stances started going up. **A weight
    that reads as inert is as likely to mean the agent never reaches the
    situation as it is to mean the weight does not matter**, and the two
    look identical in the sweep.
    """

    # Weights, in damage-equivalents. Swept against the party fight rather
    # than chosen by eye — and mostly they do not matter. See the note on
    # tuning in the class docstring for which of them has been shown to.
    _EFFECT_VALUE = 0.5
    _SETUP_BONUS = 1.0      # a stance not yet up, or a totem not yet out
    _STANCE_REPLAY = -2.0   # the same stance again
    _REPEAT_PENALTY = -2.0  # a colour that would end a stance
    _BANK_TIE_WIN = 1.0
    _MATCHUP_TRUST = 0.5    # how far to trust the colour read on attack
    _MOVE_GAIN = 2.0        # how much better the other position must be
    _QUICK_GAIN = 1.1       # the same, when a Quick makes the move free
    _ANCHOR_TURNS = 2.0     # how many times an Anchored is expected to pay

    # What one stack is worth, in damage: about half a d6 for the ones that
    # move a roll, less for the ones that only sometimes matter.
    _STACK = {'deadly': 3.5, 'weak': 3.5, 'vulnerable': 3.0, 'resist': 3.0,
              'evade': 3.0, 'staggered': 4.0, 'blind': 3.0, 'armour': 3.0,
              'immunity': 5.0, 'thorns': 1.0, 'rooted': 1.0, 'ward': 1.0,
              'quick': 1.0}

    # ---- shared scoring -------------------------------------------------

    def _ops(self, card, half):
        import engine
        try:
            return engine.compiled(card, half) or []
        except Exception:
            return []

    def _mirrors(self, card):
        """A card that takes its opponent's colour can never win the reveal
        on colour, so it always ties — HOLD THE LINE."""
        import effects as fx
        return fx.traits(card, 'attack').mirrors_color

    def _wins_ties_on_defence(self, card):
        import effects as fx
        return fx.traits(card, 'defense').wins_ties

    # ---- where to stand -------------------------------------------------

    def choose_action(self, me, foes, allies):
        """Attack, move, or take cover — position is a real decision.

        **Moving buys range legality and nothing else.** `rules/combat.md`,
        Positioning: *"Position provides no automatic protection. The
        Frontline does not shield the Backline from being targeted."* So
        there is no hiding, and the only reason to spend a turn walking is
        that the cards you are holding do not reach from where you stand.

        Which makes the arithmetic about how much fight is left. Stay k
        turns and you attack k times at what this position offers; move and
        you attack k-1 times at what the other one offers. So it pays when

            value there / value here  >  k / (k - 1)

        and with four or five turns to go that is about a quarter better.
        `_MOVE_GAIN` is that ratio, swept rather than reasoned into place.

        `SimpleAI` keeps the old behaviour — it moves only when it has no
        legal attack at all — because it plays creatures, and the encounter
        figures in `rules/gm-guide.md` are built on it.
        """
        if me.down:
            return ('pass',)
        live = self.worth_attacking(me, foes)
        if not live:
            return ('pass',)

        # A step has to beat what reaches from here by a margin. With nothing
        # in reach any step will do, and it is what tears free of a Rooted.
        here = self._reach_value(me, live, me.position)
        step = self._best_step(me, live, allies)
        if here is None:
            if step is not None and step[0] > 0:
                return step[1]
            if step is None and me.position == BACK \
                    and not self._anchored_here(me, allies) \
                    and any(me.playable(f, closing=True) for f in live):
                return ('move',)          # and Rushdown from there
        elif me.restriction(NO_ATTACK) is None:
            if step is not None and not me.rooted \
                    and step[0] > here * self._MOVE_GAIN:
                return step[1]
            # Position is this method's decision; *who* to hit is not, and
            # it stays what it was — the one the table has watched absorb
            # the most, ties at random (`_weakest`). An earlier cut of this
            # picked the target with the best attack value instead and
            # quietly threw focus fire away, which cost six points of party
            # win rate and looked like a finding about movement.
            return ('attack', self._weakest([f for f in live if me.playable(f)]))

        # Nothing reaches from either position. Backline can at least take
        # cover — a dodge that persists instead of being spent
        # (`rules/combat.md`, Cover) — which beats passing for free.
        # An Action that has nothing to hit can still do a second free
        # action's job (`rules/combat.md`, Free Actions).
        spare = self.choose_free_action(me, foes, allies)
        if spare is not None:
            return ('free', spare)
        if me.position == BACK and not me.in_cover:
            return ('cover',)
        return ('pass',)

    # ---- what holding still is worth ------------------------------------

    def _worth(self, me, ops, allies=()):
        """What running these ops once would be worth, in damage."""
        import effects as fx
        total = 0.0
        for op in ops or ():
            if isinstance(op, fx.Heal):
                total += self._heal_worth(me, op, allies)
            elif isinstance(op, fx.Grant):
                total += self._STACK.get(op.status, 1.0) * op.n
            elif isinstance(op, fx.StandingMod):
                total += op.bonus
            elif isinstance(op, fx.Damage):
                total += op.amount
            elif isinstance(op, fx.Draw):
                total += 1.0
            elif isinstance(op, fx.Shift):
                total += 0.5 * abs(op.amount)
            elif isinstance(op, fx.Gated):
                total += 0.5 * self._worth(me, op.ops, allies)
            else:
                total += self._EFFECT_VALUE
        return total

    def _heal_worth(self, me, op, allies):
        """Healing is worth what it puts back, and most of all when it puts
        somebody back in the fight. A teammate's condition is public to the
        party; an ally's exact HP is left out of it all the same."""
        import effects as fx
        missing = me.max_hp - me.hp
        mine = 0.6 * min(op.amount, missing)
        if op.target == fx.SELF:
            return mine
        mates = [a for a in allies if not a.is_object and a.alive()]
        if op.target == fx.ALLIES_HERE:
            mates = [a for a in mates if a.position == me.position]
        theirs = 0.0
        for a in mates:
            theirs = max(theirs, 0.6 * op.amount + 3.0 if a.down
                         else 0.6 * min(op.amount, a.seen_damage))
        if op.target in (fx.ALLY, fx.ALL_ALLIES, fx.ALLIES_HERE):
            return theirs
        return max(mine, theirs)

    def _best_step(self, me, live, allies, walk_only=False):
        """The better of walking to the other position and closing on somebody
        in the Backline, as (what it would be worth, the action), or None.

        Walking ends anything Anchored, so what that still has to pay comes
        off. A Rushdown doesn't: the line moves and you don't.
        """
        steps = []
        there = self._reach_value(me, live, BACK if me.position == FRONT else FRONT)
        if there is not None:
            steps.append((there - self._anchored_here(me, allies), ('move',)))
        near = [f for f in live if f.position == BACK
                and me.playable(f, closing=True)]
        if near and me.position == FRONT and not walk_only:
            steps.append((self._reach_value(me, near, closing=True),
                          ('rushdown', self._weakest(near))))
        return max(steps, key=lambda s: s[0]) if steps else None

    def _anchored_here(self, me, allies=()):
        """What walking off would throw away: every Anchored effect up, for
        as long as it could still be expected to pay."""
        return sum(self._ANCHOR_TURNS * self._worth(me, p.ops, allies)
                   for p in me.pending if p.breaks_on_move and p.ops)

    def _reach_value(self, me, live, position=None, closing=False):
        """What standing at `position` is worth, or None if nothing reaches.

        The mean of the best two options rather than the single best one.
        A position is worth how much of your hand it keeps live, and one
        card's score moves too much from turn to turn to stand on: scored
        on the single best card, the character whose kit spans both ranges
        paced back and forth all fight — 74 reversals inside two actions
        across 200 fights — because whichever side he stood on, the other
        looked about as good and noise decided it.
        """
        best = None
        price = self._card_price(me)
        for f in live:
            opts = me.playable(f, position=position, closing=closing)
            if not opts:
                continue
            vals = sorted((self._attack_value(me, c, f)
                           - (0 if me.is_passive(c) else price)
                           for c in opts), reverse=True)[:2]
            score = sum(vals) / len(vals)
            if best is None or score > best:
                best = score
        return best

    # ---- attacking ------------------------------------------------------

    def choose_attack(self, me, target):
        """Best value, and on a tie the colour you did not just play.

        **The tiebreak was the other half of the colour blindness.** Two
        options at the same value used to be settled by the bigger die,
        which is a variance preference dressed up as a decision — the mean
        is already inside the value. Chris's two Passives score 6.0 and
        6.0, so the die alone decided which colour he led with, forever,
        whoever he was fighting.

        Changing colour is the better default and this game says so three
        times over: MEASURE pays for a colour change, KILLSWITCH ends on a
        repeat, and an opponent who is tracking what you play — which is
        what `Knowledge` does — is exactly who a repeated colour is
        readable by. Measured over five foe shapes it is worth about a
        point of party win rate on average and three against a Red-heavy
        deck, which is more than the matchup weighting itself buys.
        """
        opts = me.playable(target)
        if not opts:
            return None
        price = self._card_price(me)
        return max(opts, key=lambda c: (
            self._attack_value(me, c, target)
            - (0 if me.is_passive(c) else price),
            c.color != me.last_attack_color,
            c.die or 0))

    def _attack_value(self, me, card, target):
        """What an attack is worth, through the reveal rather than before it.

        **An attack that loses the reveal deals nothing**, and this class
        scored defences on the colour matchup while scoring attacks on the
        raw number — the defender read the triangle and the attacker was
        blind to it. Leading Blue into a creature whose deck is half Green
        is a lost reveal and a wasted turn, and the old scorer could not
        see the difference between that and a clean hit.

        So the damage and the Effect are both weighted by the chance of not
        losing the reveal — a win *or* a tie, because since 2026-10-03 a tie
        lands the hit as well (`rules/combat.md`, Attack Resolution) and
        `_finish` runs the attacker's half on both. The colour-repeat penalty is the one thing left
        unweighted: a stance ends on a repeated colour **when the card is
        revealed**, which is before anyone knows who won the exchange
        (`rules/combat.md`, Attack Resolution).

        Both weights are normalised so that **an agent who has seen nothing
        scores exactly what the old one did.** With the smoothed prior at a
        flat third, `runs` is 1.0, and the tuned weights
        below keep the meanings they were tuned with. The scorer only
        starts to diverge as the discard pile fills, which is the point:
        it plays the matchup once it has watched enough to have one.
        """
        import effects as fx
        beat, tie = self._odds(card, target)
        # Shrink toward "no idea" before multiplying damage by it. The raw
        # odds are an estimate off a handful of cards, and a noisy estimate
        # multiplied into the damage is a noisy score — measured, trusting
        # them in full won four points against a Red-heavy deck and lost
        # one against Blue- and Green-heavy ones, because it would lead a
        # small Green die into Blue rather than a big Red one.
        # Shrinkage is there because a read off a handful of cards is an
        # estimate. A split a card *bought* is not an estimate, so it is
        # believed in full — which is the difference MEASURE is paying for.
        t = 1.0 if self.known.knows_stats(target.name) else self._MATCHUP_TRUST
        beat = t * beat + (1 - t) / 3.0
        tie = t * tie + (1 - t) / 3.0
        # A tie lands the hit as well as a win does (`rules/combat.md`,
        # Attack Resolution), so damage and the Effect carry the same
        # weight: both happen unless the reveal is lost.
        runs = 1.5 * (beat + tie)    # 1.0 against an unknown opponent
        # What the Attack line costs is paid win or lose, so it isn't weighted.
        value = expected_damage(me, card, target) * runs \
            - sum(self._STACK.get(s.lower(), 0) for s in card.attack_gains())

        ops = self._ops(card, 'effect')

        # A stance is worth setting if one is not already up, and worth
        # very little if the same one is. This returns rather than falling
        # through, which exempts the stance card from the colour-repeat
        # penalty below — deliberately: replaying KILLSWITCH replaces the
        # choice rather than ending it (`campaign/chris.md`), so green into
        # green is not a repeat that costs him anything.
        for op in ops:
            if isinstance(op, fx.Stance):
                return value + runs * (self._SETUP_BONUS
                                       if op.key not in me.stances
                                       else self._STANCE_REPLAY)

        # A totem that buffs the party is worth more than its own damage.
        # Its card is on the table while the spirit stands, so a summon in
        # hand is always a different one — worth it until the three-spirit
        # cap means calling one costs another.
        if any(isinstance(op, fx.Summon) for op in ops):
            value += self._SETUP_BONUS * runs if fx._spirits(me) < 3 else 0.0

        # Anchored pays from the next turn on, for as long as this position
        # holds. A discount, not a prize (`rules/card-glossary.md`,
        # Anchored), so it is priced on two triggers and no more.
        import engine
        mates = [c for c in engine.table()
                 if c.team == me.team and c is not me]
        for op in ops:
            if isinstance(op, fx.Anchored):
                value += runs * self._ANCHOR_TURNS * self._worth(
                    me, op.ops, mates)
            elif isinstance(op, fx.Heal):
                value += runs * self._heal_worth(me, op, mates)

        # A held tie-win is worth banking, once.
        if any(isinstance(op, fx.WinsNextTie) for op in ops) \
                and not me.wins_next_tie:
            value += self._BANK_TIE_WIN * runs

        # An Effect gated on "the card you played last turn was a different
        # colour" only pays when it is true, so only count it then.
        for op in ops:
            if isinstance(op, fx.Gated) and op.label in ('the colour changed', 'flow'):
                prev = me.last_reveal_color if op.label == 'flow' else me.last_color
                if prev and prev != card.color:
                    value += self._EFFECT_VALUE * runs
                    for inner in op.ops:
                        if isinstance(inner, fx.DamageBonus):
                            value += inner.amount * runs
                break
        else:
            if ops:
                value += self._EFFECT_VALUE * runs

        # The load is the card, so score GRIND SHOT with what is in it.
        if any(isinstance(op, fx.AsLoadedRound) for op in ops):
            value += self._load_value(me) * runs

        # Repeating a colour ends a stance that says it does.
        if me.last_attack_color == card.color:
            for key, held in me.stances.items():
                if held.get('ends_on_repeat'):
                    value += self._REPEAT_PENALTY
                    break
        return value

    def _load_value(self, me):
        import effects as fx
        if not me.load:
            return 0.0
        row = fx._rounds().get(me.load.lower())
        if not row or not row[0]:
            return 0.0
        ops = fx.compile_half(row[0]) or []
        return sum(op.amount if isinstance(op, fx.DamageBonus)
                   else self._EFFECT_VALUE for op in ops)

    # ---- defending ------------------------------------------------------

    def choose_defense(self, me, attacker):
        opts = me.playable(attacker, defending=True)
        if not opts:
            return None
        price = self._card_price(me)
        return max(opts, key=lambda c: (
            self._defence_value(me, c, attacker)
            - (0 if me.is_passive(c) else price), c.die or 0))

    def _defence_value(self, me, card, attacker):
        """What a block is actually worth: the odds of winning the reveal.

        Winning means no damage *and* the Defense Effect. A tie means taking
        the hit and still getting the Defense Effect. Losing means taking
        the hit. Damage on the card itself never happens on defence at all,
        so it is not counted.
        """
        from cards import BEATS
        beat, tie = self._odds(card, attacker)
        import engine
        import effects as fx
        value = beat * 3.0
        ops = self._ops(card, 'defense_effect')
        if ops:
            value += self._EFFECT_VALUE * (beat + tie)
        mates = [c for c in engine.table()
                 if c.team == me.team and c is not me]
        for op in ops:
            if isinstance(op, fx.Anchored):
                value += (beat + tie) * self._ANCHOR_TURNS * self._worth(
                    me, op.ops, mates)
            elif isinstance(op, fx.Heal):
                value += (beat + tie) * self._heal_worth(me, op, mates)
        return value

    def _odds(self, card, attacker):
        """(P(this colour beats theirs), P(it ties)), from what this
        attacker has been *seen* to play.

        A mirroring card ties with certainty, and one that also wins ties on
        defence is therefore a guaranteed block.

        Everything else is inference, because nothing else is available.
        Hands, decks and stat lines are hidden (`Knowledge`), so the only
        evidence about what colour is coming is the colours that have
        already come. Early in a fight the smoothing makes this very close
        to a shrug, and it should be: an agent that has seen two cards does
        not know anything yet. It sharpens as the discard pile fills.

        **Two earlier versions of this were wrong, and the second was wrong
        in a way worth remembering.**

        It first counted `attacker.hand + attacker.deck` — hidden zones, and
        on top of that the one set of cards guaranteed not to hold the
        attack being answered, because `play.py` pulls the attack card out
        of hand before it asks the defender to block. Measured over 1950
        defences the prior was not noisy but inverted: a colour holding none
        of that pool was the colour played 62% of the time, one holding 70%
        of it was played 0% of the time, and where the model predicted no
        damage with certainty, damage got through 65% of the time.

        It was then replaced by the attacker's stat line, which is exact —
        deck size is total stats and each colour's count equals its matching
        stat (`rules/cards.md`, Enemy decks) — and still not allowed, for
        the same reason the hand is not. A stat block is a sheet the
        defender was never shown. The legitimate version of that same
        inference is this one: watch the cards, and the stat line is what
        you converge on.
        """
        if self._mirrors(card):
            return (1.0, 0.0) if self._wins_ties_on_defence(card) else (0.0, 1.0)
        return self.known.color_odds(attacker, card.color)

    # ---- the free action ------------------------------------------------

    def choose_free_action(self, me, foes, allies):
        """One per turn (`rules/combat.md`, Free Actions), so this is a real
        choice rather than a checklist: reload, drink, or throw."""
        import engine
        hurt = me.hp <= me.max_hp * 0.5

        # A banked Quick is a move that costs no Action. First when nothing
        # in hand reaches from here, last when the other side is only better.
        step = self._quick_worth_it(me, foes, allies)
        if step and step[0] == 'needed':
            return step[1]

        # A seed is only worth taking for what it would actually heal —
        # harvesting at full HP throws the bank away, and the whole point
        # of a bank over a tick is that it waits (`campaign/chris.md`,
        # Seeds). So take it when the healing would not be wasted.
        banked = self._my_seed(me)
        if banked and self._my_seed_is_shard(me):
            # A shard pays out on one attack, so it is worth taking back
            # once it has grown past a hit's worth, and never while a
            # bonus is already waiting to be spent.
            if not me.shard_bonus and banked >= 9:
                return ('harvest',)
            banked = 0
        if banked:
            missing = me.max_hp - me.hp
            if missing >= banked or (hurt and missing >= banked * 0.6):
                return ('harvest',)

        # Only a special round is ever chambered. Plain rounds feed from the
        # hopper on their own and never cost a free action (`campaign/kevin.md`,
        # How It Works — Drew, 2026-10-07).
        special = [r for r in me.rounds if r.lower() != 'plain']

        dose = self._best_consumable(me, foes, allies, step)
        if dose is not None and hurt:
            return dose
        if me.load is None and special:
            return ('reload', self._best_round(me, special))
        if me.oranges > 0:
            live = [f for f in self.worth_attacking(me, foes)
                    if not f.is_object]
            if len(live) >= 2:
                where = max((engine.FRONT, engine.BACK),
                            key=lambda p: sum(1 for f in live if f.position == p))
                if sum(1 for f in live if f.position == where) >= 2:
                    return ('orange', where)
        if step:
            return step[1]
        return dose

    def _quick_worth_it(self, me, foes, allies, banked=None, walk_only=False):
        """What to spend a Quick on, or None: ('needed', the free action) when
        nothing reaches from here and something would after it, 'better' when
        the step is only worth taking because it is free."""
        if not (me.quick if banked is None else banked) \
                or me.down or me.prone or me.rooted:
            return None
        live = self.worth_attacking(me, foes)
        here = self._reach_value(me, live, me.position)
        step = self._best_step(me, live, allies, walk_only)
        if step is None or step[0] <= (here or 0) * self._QUICK_GAIN:
            return None
        how = ('quick',) if step[1] == ('move',) else ('quick',) + step[1]
        return ('needed' if here is None else 'better', how)

    def _best_consumable(self, me, foes, allies, step):
        """The drink or other consumable most worth using now, or None.

        Priced on what it would do this turn, so a heal waits until it would
        not be wasted and a Quick waits until there is somewhere to go.
        """
        import effects as fx
        best, worth = None, 1.0
        held = [('drink', n, fx._drinks().get(n.lower())) for n in me.drinks]
        held += [('consume', n, text) for n, text in me.consumables]
        for kind, name, text in held:
            ops = fx.compile_half(text) if text else None
            if not ops:
                continue
            if any(isinstance(o, fx.Grant) and o.status == 'quick'
                   for o in ops):
                if step or not self._quick_worth_it(me, foes, allies, True):
                    continue
            got = self._worth(me, ops, allies)
            if got >= worth:
                best, worth = (kind, name), got
        return best

    def choose_yes_no(self, me, prompt):
        """"You may change position" is only worth taking when the other
        side is better, and not worth an Anchored that is still paying."""
        if prompt.startswith(f'Move {me.name} '):
            import engine
            foes = [c for c in engine.table()
                    if c.team != me.team and c.alive()]
            mates = [c for c in engine.table()
                     if c.team == me.team and c is not me]
            return self._quick_worth_it(me, foes, mates, True,
                                        walk_only=True) is not None
        return True

    def choose_target(self, me, options, prompt='Target'):
        """Heal whoever is on the ground first."""
        if 'heal' in prompt.lower():
            floor = [o for o in options if o.team == me.team and o.down
                     and not o.is_object]
            if floor:
                return self._weakest(floor)
        return super().choose_target(me, options, prompt)

    def _my_seed(self, me):
        """How much is standing in my own seed here, or 0.

        **This reads an Object's HP, and that is not a hole in the
        information rule.** A seed is a piece of this character that they
        paid for and have watched grow at the start of every one of their
        turns since (`campaign/chris.md`, Seeds) — they know its size the
        way they know their own. `test_information.py` exempts this one
        function by name rather than the method that calls it, so the
        exemption stays the size of the reason for it.
        """
        import engine
        seed = next((o for o in engine.table()
                     if o.is_object and o.is_seed and o.summoner is me
                     and o.position == me.position and o.alive()), None)
        return seed.hp if seed is not None else 0

    def _my_seed_is_shard(self, me):
        import engine
        return any(o.is_object and o.is_seed and o.is_shard and o.summoner is me
                   and o.position == me.position and o.alive()
                   for o in engine.table())

    def _best_round(self, me, rounds=None):
        import effects as fx
        rows = fx._rounds()

        def worth(name):
            row = rows.get(name.lower())
            if not row or not row[0]:
                return 0.0
            ops = fx.compile_half(row[0]) or []
            return sum(op.amount if isinstance(op, fx.DamageBonus)
                       else self._EFFECT_VALUE for op in ops)
        return max(rounds or me.rounds, key=worth)

    # ---- choices a card Effect asks for ---------------------------------

    def choose_prepared(self, me, options):
        """A stance set before the fight costs no turn and no reveal, so
        take the one whose Effect is worth most — scored as an attack
        Effect would be, minus the card's own damage, which a prepared
        card never rolls."""
        def worth(card):
            return self._attack_value(me, card, me) - expected_damage(me, card, me)
        return max(options, key=worth)

    def choose_option(self, me, options, prompt='Choose'):
        """Prefer a mode that is actually doing something. Armour is worth
        more when the fight is going badly, damage when it is not."""
        low = me.hp <= me.max_hp * 0.4
        for opt in options:
            text = opt.lower()
            if low and 'armour' in text:
                return opt
            if not low and 'damage' in text:
                return opt
        return options[0]
