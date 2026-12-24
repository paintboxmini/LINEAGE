"""Combat state and resolution.

Implements `rules/combat.md` and `rules/card-glossary.md` as of 2026-09-06,
including that day's changes: the always-roll Blind/Evade order and Mutual
Miss, Immunity scoped to damage inside the pipeline, Cover Evade as a
persistent dodge distinct from the Evade keyword, and Down defending
normally.

The engine resolves the structured parts — who wins, how much damage lands,
what the pipeline does to it. Card Effects are read by `effects.py` and run
from `_finish` below; a half that module cannot read is printed for whoever
is playing, which is what every card did before it existed.
"""

import math
import random
import re

import effects as fx
from cards import Card

FRONT, BACK = 'Frontline', 'Backline'


class Pending:
    """Something a card left behind, waiting on an event.

    Two shapes share one container because they share one lifetime.

    A **reaction** carries ops and runs them when `event` fires on its
    holder — WEATHERED on being damaged, SEED on beginning a turn in the
    right place, Anchored at the start of every turn.

    A **restriction** carries no ops. The engine asks whether one is in
    force before doing something: playing a colour, moving, attacking,
    triggering a Defense Effect. It is a question the engine asks, not a
    thing that happens to a combatant.

    `owner` is whose turn the expiry is measured against, which is not
    always the holder. PARTITION reads "until *your* next turn" on the
    card that played it, so the restriction sits on the target and expires
    on the caster's turn.
    """

    __slots__ = ('event', 'ops', 'kind', 'owner', 'expires', 'uses', 'data',
                 'text', 'breaks_on_move')

    def __init__(self, event, owner, expires='combat', ops=(), kind=None,
                 uses=None, data=None, text='', breaks_on_move=False):
        self.event = event
        self.owner = owner
        self.expires = expires        # 'combat' | 'owner_next_turn' | 'once'
        self.ops = list(ops)
        self.kind = kind              # set on a restriction, None on a reaction
        self.uses = uses              # None = unlimited while it lasts
        self.data = data or {}
        self.text = text
        self.breaks_on_move = breaks_on_move

    def spend(self):
        if self.uses is not None:
            self.uses -= 1
        return self.uses is not None and self.uses <= 0

    def __repr__(self):
        return f'<Pending {self.kind or self.event}: {self.text}>'


class Token:
    """What a face-up card is still standing for.

    `rules/card-glossary.md`, status-effect tokens: a card that grants a
    Debuff or a Positive Status Effect *is* the token — it sits in front of
    whoever it affects and is discarded "for real once the effect resolves,
    triggers, or expires", so it is out of its owner's rotation the whole
    time. A spirit's card works the same way (`rules/combat.md`, Objects)
    and `dissipate` handles it on its own.

    `lots` are [holder, status, stacks left]; `anchors` are the start-of-turn
    triggers an Anchored card is holding up. A consumable uses the same
    record with no card, because the one-at-a-time rule asks the same
    question: is anything it gave you still unspent?
    """

    __slots__ = ('card', 'lots', 'anchors', 'name')

    def __init__(self, card, lots, anchors=(), name=None):
        self.card = card
        self.lots = [list(l) for l in lots]
        self.anchors = list(anchors)
        self.name = name

    def live(self):
        return bool(self.lots) or bool(self.anchors)


def _lot_left(holder, status):
    if holder.dead:
        return 0
    if isinstance(status, tuple):          # ('protect', the ally covered)
        return 1 if status[1]._protected_by is holder else 0
    return getattr(holder, status, 0)


def settle_tokens(log=None):
    """Discard every face-up card whose effect is spent.

    Statuses are plain counts and are spent in many places, so rather than
    have each of those know about cards, this compares: when a holder has
    fewer stacks than the cards in front of them account for, the oldest
    card's stacks went first.
    """
    owners = [c for c in _TABLE if c.tokens]
    if not owners:
        return
    claimed = {}
    for owner in owners:
        for tok in owner.tokens:
            for lot in tok.lots:
                claimed.setdefault((id(lot[0]), lot[1]), []).append(lot)
    for (_, status), lots in claimed.items():
        over = sum(l[2] for l in lots) - max(0, _lot_left(lots[0][0], status))
        for lot in lots:
            if over <= 0:
                break
            gone = min(over, lot[2])
            lot[2] -= gone
            over -= gone
    for owner in owners:
        for tok in list(owner.tokens):
            tok.lots = [l for l in tok.lots if l[2] > 0]
            tok.anchors = [(who, p) for who, p in tok.anchors
                           if p in who.pending]
            if tok.live():
                continue
            owner.tokens.remove(tok)
            _shelve(owner, tok.card)


def _shelve(owner, card):
    """A face-up card goes to its owner's discard."""
    if card is None:
        return
    for i, live in enumerate(owner.in_play):
        if live is card:
            owner.in_play.pop(i)
            owner.discard.append(card)
            return


# Restriction kinds the engine knows how to ask about.
NO_COLOR = 'no_color'            # cannot play this colour on the next reveal
NO_MOVE = 'no_move'              # cannot change position
NO_ATTACK = 'no_attack'          # cannot attack
NO_TARGET = 'no_target'          # cannot be attacked
NO_DEFENSE_EFFECT = 'no_defense_effect'
MUST_TARGET = 'must_target'      # must attack a named combatant if able
SKIP_DRAW = 'skip_draw'
IGNORE_FORCED_MOVE = 'ignore_forced_move'
WOUND_INSTEAD = 'wound_instead'  # next attack wounds rather than damages
MOVE_COSTS = 'move_costs'        # moving is allowed and charges damage
LOST_TRACK = 'lost_track'        # cannot attack a named combatant until found


class Combatant:
    def __init__(self, name, body, mind, soul, deck, position=FRONT, team='party',
                 rng=None):
        self.name = name
        self.body, self.mind, self.soul = body, mind, soul
        self.team = team
        self._position = position

        # Everything waiting on an event: Anchored, reactions, restrictions.
        self.pending = []

        self.hp_extra = 0        # a boss's own HP total, over the formula
        self.hp = self.max_hp

        # Every shuffle this combatant ever makes comes from here. Using the
        # module-level random instead made --seed a lie: the deck order and
        # every reshuffle were outside the seeded stream, so the same seed
        # gave a different fight.
        self.rng = rng or random
        self.deck = list(deck)
        self.rng.shuffle(self.deck)
        self.hand = []
        self.discard = []
        self.exiled = []
        # `rules/combat.md`, Ongoing Effects: a card producing one "remains
        # face up in front of the player after use", and is discarded only
        # when its stated condition is met. That is a fifth pile, and it is
        # the point — a card sitting here is not in the discard, so it is
        # not in the next reshuffle either, which is the real cost of
        # holding an Ongoing Effect (`rules/card-glossary.md`,
        # status-effect tokens).
        self.in_play = []

        # What each face-up card is still standing for, and what each
        # consumable has left behind. See `Token`.
        self.tokens = []

        # `rules/character-creation.md`, Passives and Traits: a Passive is
        # card-shaped and sits face up in its own zone. It is never drawn,
        # never discarded, and is not part of any pile — playing one spends
        # the Action exactly like a card from hand, and what it saves is the
        # card, never the turn.
        #
        # **Attacks and blocks both**, ruled 2026-09-19. This engine first
        # took the conservative reading — that "playing one spends your
        # Action" made it an attack-only thing — and flagged it as a table
        # question. The table answered: a Passive is a card, and a card
        # defends.
        #
        # That is a bigger change than it sounds. A Both-range Passive is a
        # legal block in every exchange, so nobody who holds one is ever
        # without an answer, which is exactly the thing hand size was buying
        # (`combat-simulations/README.md`).
        self.passives = []

        # Carried gear that fills in a card (`campaign/kevin.md`). `load` is
        # the round currently in the grinder, spent when GRIND SHOT resolves
        # win or lose; `rounds` is the rest of the bandolier; `drinks` are
        # prepared servings SERVE hands out; `oranges` are thrown for a free
        # action. Rounds and drinks are names, looked up against the tables
        # in that file.
        self.load = None
        self.rounds = []
        self.drinks = []
        self.oranges = 0

        # Any other consumable, as (name, effect text), and how many can be
        # active at once: one, or two with Gluttony (`rules/combat.md`, One
        # consumable effect at a time).
        self.consumables = []
        self.consumable_slots = 1

        # `campaign/pat.md`, Wild Magic Summoning: a summoned spirit holds
        # HP at its summoner's position and can be attacked, but it is not a
        # combatant — it does not act, takes no turn, and never gets a token
        # on the wheel. Modelled as a Combatant with this flag rather than
        # as its own class, so the damage pipeline, targeting and positions
        # all work on it unchanged. Having no hand, it can never choose a
        # defence, which is exactly the "auto-hits, no RPS" that file calls
        # the natural reading.
        #
        # "Object" is deliberately not a formal category in `rules/`
        # (`campaign/pat.md`), so this is not one here either — it is a flag
        # on the one thing that needs it.
        self.is_object = False
        self.summoner = None
        self.totem_buff = []

        # HERE BOY: a held Ongoing Effect that turns your next tie into a
        # win, on either side of the exchange (`campaign/pat-cards.md`).
        # Stacks, and one is spent per tie it resolves.
        self.wins_next_tie = 0

        # Everything the table has watched land on this combatant, added up.
        # **This is public and `hp` is not.** A hit is announced and its
        # number is read out, so anyone playing can keep a running total of
        # what a creature has absorbed — but not of what it has left, which
        # would need `max_hp`. That asymmetry is the point: an agent using
        # this is inferring toughness from play rather than reading a sheet
        # it was never handed (`agents.Knowledge`).
        self.seen_damage = 0

        # Objects (`rules/combat.md`, Objects). `is_seed` and `grows_by`
        # belong to the one kind that gets bigger on its own
        # (`campaign/chris.md`, Seeds); a spirit has neither.
        self.is_seed = False
        self.is_shard = False     # SHARD: a seed taken back as damage, not HP
        self.shard_bonus = 0      # banked by taking a shard back; spent by the next attack
        self.shard_live = 0       # the bonus riding on the attack now resolving
        self.grows_by = 0
        self.tracker = None       # the card sitting face up for this Object
        self.tie_win_for = None   # HERE BOY: whose tie-win this spirit holds
        self.tie_heal = 0         # STANDING WATCH: what its summoner heals on a tie

        # ON THE FLY: free actions beyond the one per turn everyone gets.
        # `rules/combat.md`, Free Actions — the cap names this card as its
        # only exception.
        self.extra_free = 0

        # Stacking statuses, held as counts.
        self.deadly = 0
        self.weak = 0
        self.evade = 0
        self.resist = 0
        self.vulnerable = 0
        self.thorns = 0
        self.armour = 0
        self.ward = 0
        self.quick = 0            # banked free Move Positions
        self.blind = 0
        self.rooted = 0
        self.staggered = 0
        self.temp_hp = 0
        self.blind_ending = 0    # how much of it goes at the end of this turn
        self.immunity = 0
        self.protect_for = None   # ally whose next hit this combatant takes
        self._protected_by = None  # set on the ally being shielded

        self.in_cover = False     # Cover Evade: persistent, never spent
        self.down = False
        self.collapses = 0           # times Down this fight
        # Healed above 0 and still on the ground: standing costs the Action
        # (`rules/combat.md`, Standing Up). Kept apart from `down` because
        # the two answer different questions — a side whose last member is
        # getting up is still in the fight.
        self.prone = False
        self.dead = False
        self.acted_last_turn = False

        # PLANT asks whether you held position through your last turn.
        self.moved_this_turn = False
        self.moved_last_turn = False
        self.began_turn_at = self.began_last_turn_at = None
        self.ever_moved = False      # this combat

        # Turns handed back mid-turn: DOUBLE DOWN and TRAMPLE.
        self.extra_attacks = 0
        self.extra_actions = 0
        # A creature's printed Traits, where the engine has to know them: how
        # many Actions it takes a turn (the weeping wolf's Never Still), and any
        # status it can never be given (its A Hundred Eyes).
        self.actions_per_turn = 1
        self.cannot_gain = set()
        # Something a Trait does at the top of a turn — Brood, Live Web, an egg
        # sac hatching. A callable taking (who, wheel, log, rng), set by
        # whoever builds the fight (`fights.py`).
        self.at_turn_start = None
        self.at_turn_end = None
        self.on_moved = None         # called when their position changes

        # Damage modifiers that outlive the exchange that granted them —
        # CALLED SHOT against one target, ATTUNE on one colour, CLIMB while
        # Anchored. Each is {bonus, mult, color, target, uses, text}.
        self.standing_mods = []

        # The colour of the card you played on your own last turn, which is
        # what MEASURE asks about (`campaign/chris.md`). Rolled forward once
        # at the top of each of your turns by `play.take_turn`, so a half
        # resolving mid-turn still sees the previous turn's colour and not
        # the card doing the asking.
        #
        # A card played to *defend* is not "a card you played last turn" —
        # it was played on someone else's. Only attacks are recorded.
        self.last_color = None
        self.color_this_turn = None

        # Flow (`rules/card-glossary.md`): the colour of the last card this
        # combatant revealed, attacking or defending. `flow_prev` is the one
        # before the card now resolving, which is what a Flow clause asks.
        self.last_reveal_color = None
        self.flow_prev = None

        # The colour of the attack before this one. A different question
        # from last_color above: that one is per *turn*, which is what
        # MEASURE asks; this is per *attack*, which is what KILLSWITCH asks.
        # They come apart in both directions — a turn that hands back a
        # second attack has two attacks in a row inside one turn, and a turn
        # spent moving is not an attack at all, so it breaks a turn streak
        # without breaking an attack streak.
        self.last_attack_color = None

        # Stances: a choice that stays up for the fight and replaces itself
        # rather than stacking (KILLSWITCH). Keyed by card name, holding
        # exactly what that card granted so it can take back that much and
        # no more. See `effects.Stance`.
        self.stances = {}

    # ---- derived --------------------------------------------------------

    # ---- position ------------------------------------------------------

    @property
    def position(self):
        return self._position

    def set_position(self, dest, log=None, forced=False):
        """The one way position changes, so Rooted and Anchored are paid
        wherever the movement came from.

        `rules/card-glossary.md`, Rooted: the next movement is cancelled and
        the charge is spent, forced movement included. Anchored: if you move,
        voluntarily or by an enemy effect, it ends immediately.
        """
        if dest == self._position:
            return False

        # `rules/combat.md`, While Down: you cannot change position. Being
        # shoved is somebody else's doing and still works.
        if (self.down or self.prone) and not forced:
            if log:
                log(f'  {self.name} is Down and cannot move.')
            return False

        # CORNER and friends: a restriction that simply forbids it.
        # CORNER is the Minotaur's card since 2026-09-26, not a player's;
        # the engine matches on the text, so nothing here moved with it.
        locked = self.restriction(NO_MOVE)
        if locked is not None:
            if log:
                log(f'  {self.name} cannot change position right now.')
            return False

        if forced:
            # GROUNDING STANCE: ignore the next ability that forces a move.
            ignore = self.restriction(IGNORE_FORCED_MOVE)
            if ignore is not None:
                self.spend_restriction(ignore, log=log)
                if log:
                    log(f'  {self.name} plants — the forced movement is ignored.')
                return False

        if self.rooted > 0:
            self.rooted -= 1
            if log:
                log(f'  {self.name} is Rooted — the move is cancelled.')
            return False
        self._position = dest
        self.in_cover = False    # cover ends when you leave the Backline
        self.moved_this_turn = self.ever_moved = True
        if log:
            log(f'  {self.name} moves to the {dest}.')
        if self.on_moved is not None:
            self.on_moved()
        self.break_anchors(log=log, reason='moved')

        # THINK TWICE: the move is legal and it costs. Charged after the
        # move, every time, for as long as the restriction is in force —
        # NO_MOVE forbids, this one prices.
        toll = self.restriction(MOVE_COSTS)
        if toll is not None:
            self.take(toll.data.get('damage', 0), source=toll.data.get('who'),
                      log=log)
        return True

    def spend_blind(self):
        """One roll uses it up, and the one that runs out first goes first."""
        self.blind -= 1
        self.blind_ending = max(0, self.blind_ending - 1)

    def rushdown(self, target, log=None):
        """Close on a Backline enemy (`rules/combat.md`, Positioning ->
        Rushdown).

        Not a move behind their line and not a shove of theirs. The line of
        conflict is a relative thing — where each combatant stands in relation
        to it, not a fixed place on a map — so closing on a Backline enemy
        redraws the line to sit between the two of you. Both of you are
        Frontline afterwards because that is what the line now means.

        Which is why the target's own Rooted does not stop it: they never
        changed position. The line came to them. The mover's Rooted does stop
        it, the same as any other movement of their own.
        """
        log = log or (lambda *a: None)
        if self.position != FRONT:
            log(f'  {self.name} must be Frontline to Rushdown.')
            return
        if target.team == self.team or target.position == FRONT:
            return
        if self.rooted > 0:
            self.rooted -= 1
            log(f'  {self.name} is Rooted — the Rushdown is cancelled.')
            return
        target._position = FRONT          # the line moved, they did not
        target.in_cover = False
        target.break_anchors(log, reason='the line closed on them')
        log(f'  {self.name} closes — the Frontline is between them '
            f'and {target.name} now.')

    def break_anchors(self, log=None, reason='moved'):
        """`rules/card-glossary.md`, Anchored: moving ends it immediately.
        Only the Anchored reactions go — a restriction placed on you is not
        something your own movement clears."""
        gone = [p for p in self.pending if p.breaks_on_move]
        if gone:
            if log:
                log(f'  {self.name} {reason} — Anchored ends.')
            self.pending = [p for p in self.pending if not p.breaks_on_move]

    # ---- pending effects ------------------------------------------------

    def add_pending(self, p, log=None):
        self.pending.append(p)
        if log and p.text:
            log(f'  {self.name}: {p.text}')

    def restriction(self, kind, **match):
        """The first restriction of this kind in force, or None. `match`
        narrows it — restriction(NO_COLOR, color='RED')."""
        for p in self.pending:
            if p.kind != kind:
                continue
            if all(p.data.get(k) == v for k, v in match.items()):
                return p
        return None

    def spend_restriction(self, p, log=None):
        if p.spend():
            self.pending.remove(p)
        if log and p.text:
            log(f'  {self.name}: {p.text}')

    def fire(self, event, opponent, allies, enemies, rng, log, **data):
        """Run every reaction waiting on `event`."""
        import effects as _fx
        for p in list(self.pending):
            if p.kind is not None or p.event != event or p not in self.pending:
                continue
            if p.data.get('position') and p.data['position'] != self.position:
                continue
            if p.text:
                log(f'  {self.name}: {p.text}')
            ctx = _fx.Context(self, opponent, allies, enemies, None, event,
                              rng=rng, log=log)
            ctx.wheel = data.get('wheel')
            for op in p.ops:
                op.apply(ctx)
            if p.spend() and p in self.pending:
                self.pending.remove(p)

    def expire_pending(self, log=None):
        """Called at the start of this combatant's turn. Anything measured
        against *their* next turn ends here, whoever is holding it — which
        is why this sweeps the whole table rather than just self."""
        for c in _TABLE or [self]:
            gone = [p for p in c.pending
                    if p.expires == 'owner_next_turn' and p.owner is self]
            for p in gone:
                c.pending.remove(p)
                if log and p.text:
                    log(f'  {c.name}: {p.text} — ends.')

    def tick_anchors(self, opponent_default, allies, enemies, rng, log):
        """Start-of-turn triggers. `rules/card-glossary.md`: the benefit
        triggers at the start of each of your turns for as long as you hold
        position — never on the turn it was played."""
        self.fire('turn_start', opponent_default, allies, enemies, rng, log)

    @property
    def max_hp(self):
        """rules/character-creation.md: max HP = (4 x Body) + Mind + Soul.

        Derived on read, never stored. rules/invariants.md, Confirmed:
        caching this and failing to invalidate it on a stat change is the
        named bug, so there is nothing here to invalidate.

        A boss may carry its own total instead (`CLAUDE.md`, Derived math).
        That is held as the difference, so losing a stat still costs it what
        that stat was worth (`rules/card-glossary.md`, Stat Change).
        """
        return 4 * self.body + self.mind + self.soul + self.hp_extra

    def carry_hp(self, total):
        """Give a boss the HP total on its sheet."""
        self.hp_extra += total - self.max_hp
        self.hp = self.max_hp

    @property
    def hand_size(self):
        """rules/character-creation.md: hand size is Mind, with no minimum.
        A hand of zero is allowed (2026-09-28)."""
        return max(0, self.mind)

    @property
    def death_threshold(self):
        """"If you reach negative half your Max HP (rounded up), you die.\""""
        return -math.ceil(self.max_hp / 2)

    def stat(self, name):
        """A card's stat bonus, or 0 for a card that has no stat.

        A colorless card carries "no stat bonus" on its face
        (`cards/colorless.md`), so `Card.stat` is None for one and every
        caller that scores or rolls a card has to survive that. `roll_damage`
        already did; the agents' card-scoring did not, and a colorless card
        in hand crashed the defence chooser outright.
        """
        if not name:
            return 0
        return {'body': self.body, 'mind': self.mind, 'soul': self.soul}[name.lower()]

    def alive(self):
        return not self.dead

    # ---- deck ----------------------------------------------------------

    def draw_up(self, log=None):
        """"At the start of your turn, draw until you reach your maximum hand
        size. If your deck is empty, shuffle your discard pile into a new
        deck before drawing.\""""
        drawn = 0
        while len(self.hand) < self.hand_size:
            if not self.deck:
                if not self.discard:
                    break
                self.deck = self.discard
                self.discard = []
                self.rng.shuffle(self.deck)
                if log:
                    log(f'{self.name} reshuffles their discard into a new deck.')
            self.hand.append(self.deck.pop())
            drawn += 1
        return drawn

    def playable(self, opponent, passives=True, position=None,
                 defending=False, closing=False):
        """Cards whose Range is legal for the current positions.

        Hand, plus the Passives in their own zone — a Passive is a legal
        thing to attack *or* block with on any exchange its Range and its
        Applies When allow (`Combatant.passives`). `passives=False` is kept
        for callers that want the hand alone.

        `position` answers the same question from somewhere else without
        going there: what would be legal if I stood in the Backline? That
        is what an agent has to know to decide whether moving is worth a
        turn, and asking it by shuffling the combatant back and forth would
        leave the table wrong if anything raised in between. `closing` asks
        it of a Rushdown: both of us in the Frontline.

        An attack whose line asks for HP you don't have is not legal
        (`rules/card-glossary.md`, Paying HP). Blocking never pays the
        Attack line, so `defending` skips that.
        """
        banned = {p.data.get('color') for p in self.pending if p.kind == NO_COLOR}
        pool = list(self.hand)
        if passives:
            pool += [c for c in self.passives if self.passive_applies(c, opponent)]
        where = FRONT if closing else position or self.position
        theirs = FRONT if closing else opponent.position
        return [c for c in pool
                if c.is_playable()
                and (defending or self.hp >= c.attack_hp_cost())
                and c.color not in banned
                and c.range_ok(where, theirs)]

    def dissipate(self, log=None):
        """`campaign/pat.md`: "If the spirit reaches 0 HP, it dissipates."

        An Object does not Collapse and is not Down — it leaves. Anything
        it was holding up leaves with it, which is what LET'S GO means by
        *kill the totem, lose the buff*.
        """
        if self.dead:
            return
        self.dead = True
        self.down = True
        if log:
            log(f'{self.name} dissipates.')
        for who, mod in getattr(self, 'totem_buff', ()) or ():
            for live in list(who.standing_mods):
                if live is mod:
                    who.standing_mods.remove(live)
        if getattr(self, 'totem_buff', None):
            if log:
                log('  the totem is gone — the party loses its bonus.')
            self.totem_buff = []
        # HERE BOY, ruled 2026-09-21: the tie-win is the spirit's to hold,
        # so it goes when the spirit does. Only an unspent one — a charge
        # already used is not clawed back.
        owner = getattr(self, 'tie_win_for', None)
        if owner is not None:
            if owner.wins_next_tie > 0:
                owner.wins_next_tie -= 1
                if log:
                    log(f'  the totem is gone — {owner.name} loses the '
                        f'held tie-win.')
            self.tie_win_for = None
        # The card that was tracking it stops being face up and is discarded
        # (`rules/combat.md`, Objects).
        card, owner = self.tracker, self.summoner
        if card is not None and owner is not None:
            if card in owner.in_play:
                owner.in_play.remove(card)
                owner.discard.append(card)
            self.tracker = None
        global _TABLE
        _TABLE = [c for c in _TABLE if c is not self]

    def spend_load(self, log=None):
        """THE PEPPER GRINDER: the load is spent when GRIND SHOT resolves,
        win or lose — blocking with it burns the round the same as firing
        it. Called from `_finish`, so a loss still costs the round."""
        if self.load is None:
            return
        if log:
            log(f'  {self.name} spends the {self.load}.')
        self.load = None

    def is_passive(self, card):
        return card is not None and any(card is p for p in self.passives)

    def passive_applies(self, card, opponent):
        """Whether this Passive's Applies When is satisfied right now.

        **Mostly it cannot be known.** An Applies When is a fiction gate a
        person rules on — *a cutting edge is the answer*, *he set it up*,
        *genuine hostile intent is present*. The engine does not model the
        fiction, so it answers yes by default, and the few gates that are
        actually mechanical are checked below.

        That makes Passive usage in this engine an **upper bound**: a table
        says no sometimes and this never does.
        """
        text = (getattr(card, 'applies_when', '') or '').lower()
        # SPLIT ATTENTION: "More than one thing is happening and he is
        # tracking all of it ... Against a single opponent in an empty room
        # there is nothing to divide."
        if 'more than one thing is happening' in text:
            return len([e for e in _TABLE
                        if e.team != self.team and e.alive()]) > 1
        return True

    # ---- damage --------------------------------------------------------

    def take(self, amount, unpreventable=False, source=None, log=None,
             ignore_resist=False):
        """Apply damage through the pipeline (`rules/combat.md`).

        reassignment -> Immunity -> Armour -> Resist/Vulnerable
        -> temporary HP -> HP.

        Unpreventable damage bypasses the pipeline: it was never attack
        damage, so nothing reduces it. Temporary HP is not a reduction and
        still absorbs it. An HP cost is not damage at all (`pay`).

        `amount` is a list for an attack that hits more than once: Armour
        comes off each hit, and everything after that sees the total.
        """
        target = self
        hits = amount if isinstance(amount, list) else [amount]
        amount = sum(hits)

        if not unpreventable:
            # reassignment — the damage lands on someone else instead, in
            # full, before anything reduces it.
            guard = self._protected_by
            if guard is not None and guard.alive():
                if log:
                    log(f'{guard.name} takes the hit for {self.name} (Protect).')
                target = guard
                guard._protected_by = None
                self._protected_by = None

            # Immunity, held by whoever is actually receiving the damage.
            if target.immunity > 0 and amount > 0:
                target.immunity -= 1
                if log:
                    log(f'{target.name} is Immune — the damage is reduced to 0.')
                return 0

            if target.armour:
                amount = sum(max(0, h - target.armour) for h in hits)

            # One stack of each cancels the other first, and both are used.
            r, v = (0 if ignore_resist else target.resist), target.vulnerable
            cancel = min(r, v)
            r, v = r - cancel, v - cancel
            target.resist -= cancel
            target.vulnerable -= cancel
            if r > 0:
                amount = amount // 2
                target.resist -= 1
            elif v > 0:
                amount = int(amount * 1.5)
                target.vulnerable -= 1

        soaked = min(target.temp_hp, amount)
        if soaked:
            target.temp_hp -= soaked
            amount -= soaked
            if log:
                log(f"{target.name}'s temporary HP absorbs {soaked}.")
        return target._lose(amount, source, log)

    def pay(self, amount, log=None):
        """An HP cost: regular HP only, and nothing reduces it
        (`rules/card-glossary.md`, Paying HP)."""
        return self._lose(amount, None, log)

    def _lose(self, amount, source, log):
        """HP actually going, and what follows from it."""
        target = self
        before = target.hp
        target.hp -= amount

        # "A single attack cannot push a standing combatant below 0 HP."
        if not target.down and target.hp < 0:
            target.hp = 0

        dealt = before - target.hp
        target.seen_damage += dealt
        if log and dealt:
            log(f'{target.name} takes {dealt} ({target.hp}/{target.max_hp} HP).')

        if target.hp <= 0 and target.is_object:
            target.dissipate(log)
        elif target.hp <= 0 and not target.down:
            target.collapse(log)
        if target.hp <= target.death_threshold:
            target.dead = True
            if log:
                log(f'{target.name} dies.')

        # WEATHERED, PAIN IS FUEL: "when you are damaged".
        if dealt > 0 and target.alive() and any(
                p.kind is None and p.event == 'damaged' for p in target.pending):
            allies = [c for c in _TABLE if c.team == target.team and c is not target]
            enemies = [c for c in _TABLE if c.team != target.team]
            target.fire('damaged', source, allies, enemies, None, log or (lambda *a: None))
        return dealt

    def collapse(self, log=None):
        self.down = True
        self.collapses += 1
        self.prone = False
        if log:
            log(f'{self.name} Collapses.')
        self.break_anchors(log=log, reason='Collapsed')

    def heal(self, amount, log=None):
        was_down = self.down
        self.hp = min(self.max_hp, self.hp + amount)
        if was_down and self.hp > 0:
            self.down = False   # healing ends the Collapse; it does not stand you up
            self.prone = True   # that costs the Action (`play.take_turn`)
            if log:
                log(f'{self.name} is healed above 0 — still Down until they stand.')
        return amount

    def __str__(self):
        return self.name


# ---- attack resolution -------------------------------------------------

class Outcome:
    ATTACKER = 'attacker wins'
    DEFENDER = 'defender wins'
    TIE = 'tie'
    MUTUAL_MISS = 'mutual miss'


def d(sides, rng=random):
    return rng.randint(1, sides)


def _roll_die(sides, rng, explode=0):
    """One die, exploding on odd results while rolls remain.

    GAMBLER'S FOLLY: "every odd die result explodes — roll it again and add
    to the damage. (Max 3 extra rolls.)"
    """
    total = d(sides, rng)
    last = total
    while explode > 0 and last % 2 == 1:
        last = d(sides, rng)
        total += last
        explode -= 1
    return total


# Bonus dice an Attack line offers for something being true, and the test for
# it: (attacker, defender, the card, what the defender played or None).
EARNED = [
    # TRACE
    (r'if the defender plays the same colou?r as either of the top two cards '
     r'of their discard pile',
     lambda me, them, card, block: block is not None and bool(block.color)
     and block.color in [c.color for c in them.discard[-2:]]),
    # PIECE TOGETHER: any card but this one.
    (r'discard a card; if you do',
     lambda me, them, card, block: any(c is not card for c in me.hand)),
    # GUTTERING
    (r'if you are below half HP',
     lambda me, them, card, block: me.hp * 2 < me.max_hp),
    # RHYTHM BREAK
    (r'if the defender moved since their last turn',
     lambda me, them, card, block: them.moved_this_turn),
    # STILL COUNTING
    (r'if you have not changed position this combat',
     lambda me, them, card, block: not me.ever_moved),
]


def earned_dice(attacker, defender, card, block=None):
    """The conditional dice this attack rolls, as things stand."""
    dice = []
    for when, met in EARNED:
        m = re.search(when + r', \+(\d+)d(\d+)', card.attack or '', re.I)
        if m and met(attacker, defender, card, block):
            dice += [int(m[2])] * int(m[1])
    return dice


def expected_damage(me, card, target):
    """What an attack does on average, by the same rough die-over-two the
    agents weigh everything else with. Before the reveal, so nothing that
    turns on what the defender plays is counted."""
    dice = card.attack_extra_dice() + earned_dice(me, target, card)
    return (card.attack_hits() * (me.stat(card.stat) + (card.die or 0) / 2)
            + sum(dice) / 2)


def roll_hits(attacker, card, rng=random, **mods):
    """One roll for each time the attack hits. Deadly or Weak, and anything
    added to the damage, go on the first (`rules/combat.md`, An attack that
    hits twice)."""
    hits = [roll_damage(attacker, card, rng, **mods)]
    for _ in range(card.attack_hits() - 1):
        hits.append(roll_damage(attacker, card, rng, mult=mods.get('mult', 1),
                                stacks=False))
    return hits


def roll_damage(attacker, card, rng=random, bonus=0, extra_dice=(), mult=1,
                explode=0, stacks=True):
    """Stat + die, with Deadly/Weak folded in. One stack of each cancels
    before either applies.

    `bonus`, `extra_dice`, `mult` and `explode` are this attack's own
    modifiers, written by the Effect before the roll (see `_finish`).
    `stacks=False` leaves Deadly and Weak for another roll.
    """
    # A Colorless card has no stat to add — it is the flat die and nothing
    # else (`cards/colorless.md`).
    base = attacker.stat(card.stat) if card.stat else 0
    total = base + (_roll_die(card.die, rng, explode) if card.die else 0)
    total += bonus
    for sides in [*card.attack_extra_dice(), *extra_dice]:
        total += _roll_die(sides, rng, explode)
    if not stacks:
        return max(0, int(total * mult))

    deadly, weak = attacker.deadly, attacker.weak
    cancel = min(deadly, weak)
    deadly, weak = deadly - cancel, weak - cancel
    attacker.deadly = max(0, attacker.deadly - cancel - (1 if deadly else 0))
    attacker.weak = max(0, attacker.weak - cancel - (1 if weak else 0))
    if deadly:
        total += d(6, rng)
    elif weak:
        total -= d(6, rng)
    return max(0, int(total * mult))


def resolve_attack(attacker, defender, atk_card, def_card, rng=random,
                   log=print, wheel=None):
    """One exchange, following `rules/combat.md` Attack Resolution.

    `def_card` may be None — the defender cannot or chooses not to defend.
    Returns an Outcome.
    """
    log(f'{attacker.name} attacks {defender.name}.')

    # What this combatant played on their own turn, read next turn by
    # anything asking about a colour change. Recorded here rather than in
    # play.py so an extra attack handed back mid-turn also counts, and only
    # for the attacker — a defence is played on someone else's turn.
    # Flow: every revealed card counts, a block included, so both sides
    # roll their last-revealed colour forward here, on the reveal.
    for who, card in ((attacker, atk_card), (defender, def_card)):
        if card is not None:
            who.flow_prev = who.last_reveal_color
            who.last_reveal_color = card.color

    # SHARD (`campaign/chris.md`, SHARD — the damage seed): a bonus taken
    # back from a shard is spent by the next attack whatever happens. It
    # adds to the damage only if this attack lands; blocked or missed, it
    # is simply gone. The holder's own blocks never reach this line.
    attacker.shard_live = attacker.shard_bonus
    attacker.shard_bonus = 0

    if atk_card is not None:
        attacker.color_this_turn = atk_card.color
        # KILLSWITCH: "Playing the same colour 2 attacks in a row ends it."
        # **On the reveal**, which is when a committed card becomes a
        # played one (`rules/combat.md`, Attack Resolution: the cards
        # "reveal simultaneously — only now do they become public"). So it
        # is asked here, at the top of the exchange, and an attack that is
        # then dodged still counted: it was revealed, so it was an attack,
        # and it is still the last colour you led with. A block is not an
        # attack and never reaches here.
        if atk_card.color and attacker.last_attack_color == atk_card.color:
            fx.end_stances_on_repeat(attacker, atk_card.color, log)
        if atk_card.color:
            attacker.last_attack_color = atk_card.color

    # PARTITION: the target is out of the exchange entirely, either side.
    # The cards were already committed, so they still go to the discard —
    # an exchange that does not happen must not eat them.
    for who, kind in ((attacker, NO_ATTACK), (defender, NO_TARGET)):
        if who.restriction(kind) is not None:
            log(f'  {who.name} is partitioned — the attack does not happen.')
            if not attacker.is_passive(atk_card):
                attacker.discard.append(atk_card)
            if def_card is not None and not defender.is_passive(def_card):
                defender.discard.append(def_card)
            return Outcome.MUTUAL_MISS

    # What the Attack line asks for is paid at the reveal, whether or not the
    # attack lands (`rules/cards.md`, The Attack line): REPAY's 3 HP, and
    # OVERCOMMIT's Vulnerable, which the card then stands for.
    price = []
    if atk_card is not None:
        if atk_card.attack_hp_cost():
            attacker.pay(atk_card.attack_hp_cost(), log=log)
        for status in atk_card.attack_gains():
            if fx.grant(attacker, status, log=log):
                price.append([attacker, fx.STATUS_ATTR[status.lower()], 1])

    def finish(outcome):
        return _finish(outcome, attacker, defender, atk_card, def_card, log,
                       rng, wheel, price)

    atk_traits = fx.traits(atk_card, 'attack')
    def_traits = fx.traits(def_card, 'defense')

    # Step 3. Every check that applies actually rolls, whether or not it
    # ends up mattering: being attacked is what triggers them.
    atk_blind_miss = attacker.blind > 0 and d(2, rng) == 1
    if attacker.blind:
        attacker.spend_blind()
    if atk_traits.ignores_attacker_blind and atk_blind_miss:
        # CERTAIN STRIKE: the stack is still spent — being attacked is what
        # triggers a check — but the miss does not land.
        log(f'  {atk_card.name} cannot be affected by Blind.')
        atk_blind_miss = False

    evaded = False
    if atk_traits.ignores_evade:
        if defender.evade > 0:
            defender.evade -= 1
        log(f'  {atk_card.name} cannot be Evaded.')
    elif defender.in_cover:
        # Cover Evade — rolls the same, but is never spent, and stands in
        # for held stacks while it lasts.
        evaded = d(2, rng) == 1
        if evaded:
            log(f'{defender.name} dodges from cover.')
    elif defender.evade > 0:
        defender.evade -= 1
        evaded = d(2, rng) == 1
        if evaded:
            log(f'{defender.name} evades.')

    def_blind_miss = False
    if defender.blind > 0 and def_card is not None:
        def_blind_miss = d(2, rng) == 1
        defender.spend_blind()

    # Resolution priority.
    if evaded:
        return finish(Outcome.DEFENDER)
    if atk_blind_miss and def_blind_miss:
        log('Both miss — Mutual Miss. No damage, no Effect, no Defense Effect.')
        return finish(Outcome.MUTUAL_MISS)
    if atk_blind_miss:
        log(f'{attacker.name} misses (Blind).')
        return finish(Outcome.DEFENDER)
    if def_blind_miss:
        log(f'{defender.name} misses their block (Blind).')
        return finish(Outcome.ATTACKER)
    if def_card is None:
        log(f'{defender.name} has no legal defense.')
        return finish(Outcome.ATTACKER)

    # Step 5. Reveal.
    log(f'  {atk_card.name} ({atk_card.color}) vs {def_card.name} ({def_card.color})')
    if atk_traits.mirrors_color or def_traits.mirrors_color:
        # HOLD THE LINE takes the colour it is resolving against, so there
        # is nothing for RPS to decide. A guaranteed tie, which its own
        # "you win on a tie" then converts on defence and cannot convert on
        # offence — a full block one way, a bare d4 that always lands the
        # other (a tie lands the hit since 2026-10-03).
        mirror = atk_card if atk_traits.mirrors_color else def_card
        log(f'  {mirror.name} takes the colour it is facing — a tie.')
        outcome = Outcome.TIE
    elif atk_card.ties(def_card):
        outcome = Outcome.TIE
    elif atk_card.beats(def_card):
        outcome = Outcome.ATTACKER
    elif def_card.beats(atk_card):
        outcome = Outcome.DEFENDER
    else:
        outcome = Outcome.TIE

    # STANDING WATCH pays on the colours matching, whoever the tie then goes
    # to. Counted before the exchange, so a spirit does not pay out on the
    # tie that called it.
    watched = [(who, sum(o.tie_heal for o in _TABLE
                         if o.summoner is who and o.alive()))
               for who in (attacker, defender)] if outcome == Outcome.TIE else []

    outcome = _apply_traits(outcome, atk_traits, def_traits, atk_card,
                            def_card, log)
    outcome = _held_tie_win(outcome, attacker, defender, log)
    result = finish(outcome)
    for who, n in watched:
        if n and who.alive():
            who.heal(n, log=log)
            log(f'  {who.name} heals {n} on the tie.')
    return result


def _apply_traits(outcome, atk_traits, def_traits, atk_card, def_card, log):
    """Cards that change what the reveal means, in a fixed order.

    1. **Reversal** (PARADOX, "on reveal") acts on the raw result, and a tie
       has nothing to reverse. Two reversals cancel.
    2. **A floor on losing** (REBUTTAL, "if you would lose ... it is a tie
       instead") turns a loss into a tie.
    3. **Winning ties** (STAND, CALL, ADAPT, ANTICIPATE, PUNISH) resolves
       what is by then a tie. Both sides holding it cancels, as those cards
       say: "it stays a tie".

    The order has a consequence worth knowing rather than hiding: REBUTTAL
    converting a loss into a tie hands the exchange to an opponent who wins
    ties. The floor stops you losing the reveal; it does not stop them
    winning it.
    """
    if atk_traits.reverse_outcome != def_traits.reverse_outcome \
            and outcome != Outcome.TIE:
        outcome = (Outcome.DEFENDER if outcome == Outcome.ATTACKER
                   else Outcome.ATTACKER)
        log('  The outcome is reversed.')

    if outcome == Outcome.DEFENDER and atk_traits.tie_instead_of_loss:
        outcome = Outcome.TIE
        log(f'  {atk_card.name} cannot lose — it is a tie instead.')
    elif outcome == Outcome.ATTACKER and def_traits.tie_instead_of_loss:
        outcome = Outcome.TIE
        log(f'  {def_card.name} cannot lose — it is a tie instead.')

    if outcome == Outcome.TIE:
        a, dfn = atk_traits.wins_ties, def_traits.wins_ties
        if a and dfn:
            log('  Both cards win ties — they cancel, and it stays a tie.')
        elif a:
            outcome = Outcome.ATTACKER
            log(f'  {atk_card.name} wins ties.')
        elif dfn:
            outcome = Outcome.DEFENDER
            log(f'  {def_card.name} wins ties.')
    return outcome


def _held_tie_win(outcome, attacker, defender, log):
    """A tie-win somebody is *holding* rather than one a card carries.

    HERE BOY grants it to the summoner (`campaign/pat-cards.md`). Checked
    after the cards' own tie traits, so a card that wins ties resolves the
    tie before a held charge has to be spent on it — no charge is wasted on
    an exchange that was already going to be won.

    Both sides holding one cancels, the same way two tie-winning cards do,
    and both spend a charge doing it.
    """
    if outcome != Outcome.TIE:
        return outcome
    a = attacker.wins_next_tie > 0
    d = defender.wins_next_tie > 0
    if a and d:
        attacker.wins_next_tie -= 1
        defender.wins_next_tie -= 1
        log('  Both are holding a tie-win — they cancel, and it stays a tie.')
        return outcome
    if a:
        attacker.wins_next_tie -= 1
        log(f'  {attacker.name} spends a held tie-win.')
        return Outcome.ATTACKER
    if d:
        defender.wins_next_tie -= 1
        log(f'  {defender.name} spends a held tie-win.')
        return Outcome.DEFENDER
    return outcome


def _finish(outcome, attacker, defender, atk_card, def_card, log,
            rng=random, wheel=None, price=()):
    """Apply the outcome, run whatever of each half is executable, then
    discard both cards. `price` is any status the Attack line cost."""
    dealt = 0
    returned_atk = returned_def = False
    gone_atk = gone_def = False   # a card exiled out of the exchange itself
    held_atk = held_def = False   # a card that stays face up as an Ongoing
    atk_traits = fx.traits(atk_card, 'attack')
    def_traits = fx.traits(def_card, 'defense')

    # INVERT and DEAD HEAT: one card silences the other's half.
    mute_atk = def_traits.mutes_opponent_effect
    mute_def = def_card is not None and (
        atk_traits.mutes_opponent_defense_effect
        or (outcome == Outcome.TIE and atk_traits.mutes_defense_effect_on_tie))

    # A tie lands the hit too (Drew, 2026-10-03): damage and the Effect
    # exactly as on a win, and then the Defense Effect on top. So both
    # outcomes walk the same path here, and the tie picks up its Defense
    # Effect afterwards.
    if outcome in (Outcome.ATTACKER, Outcome.TIE):
        # The Effect gets a look in before the roll, because some of it is
        # about the roll. Only the 'pre' ops run here — everything else
        # waits until the damage has landed, so Deadly is banked for the
        # next attack rather than spent on this one.
        ctx, ops = (None, None) if mute_atk else _begin(
            atk_card, 'effect', attacker, defender, outcome, log, rng, wheel,
            def_card, announce=False)
        if mute_atk:
            log(f'  {atk_card.name}\'s Effect does not trigger this exchange.')
        line = None if mute_atk else header(atk_card, 'effect')
        pre_first = bool(ops) and any(op.phase == 'pre' for op in ops)
        if line and pre_first:
            log(line)
        if ops:
            _phase(ops, ctx, 'pre')

        bonus, mult = _standing(attacker, atk_card, defender, log)
        swap = defender.restriction(WOUND_INSTEAD)
        if swap is not None:
            from cards import status_card
            defender.deck.insert(0, status_card('Wound'))
            defender.spend_restriction(swap, log=log)
            log(f'  The hit lands as a Wound in {defender.name}\'s deck '
                f'instead of damage.')
            rolled = dealt = 0
        else:
            earned = earned_dice(attacker, defender, atk_card, def_card)
            if earned and 'discard a card' in atk_card.attack.lower():
                spent = attacker.hand.pop()
                attacker.discard.append(spent)
                log(f'  {attacker.name} discards {spent.name} for it.')
            hits = roll_hits(
                attacker, atk_card, rng,
                bonus=(ctx.dmg_bonus if ctx else 0) + bonus + attacker.shard_live,
                extra_dice=[*(ctx.dmg_dice if ctx else ()), *earned],
                mult=(ctx.dmg_mult if ctx else 1) * mult,
                explode=ctx.explode if ctx else 0)
            rolled = sum(hits)
            dealt = defender.take(hits, source=attacker, log=log,
                                  ignore_resist=atk_traits.ignores_resist)

        # On the hit, not on the damage: Armour stopping it all still counts
        # as being hit (`rules/card-glossary.md`, Thorns).
        if defender.thorns and \
                (atk_card.range or '').strip().lower().startswith('melee'):
            log(f'{defender.name}\'s Thorns bites back.')
            attacker.take(defender.thorns, unpreventable=True, log=log)

        if line and not pre_first:
            log(line)
        if ops:
            ctx.damage_dealt = dealt
            ctx.damage_rolled = rolled
            _phase(ops, ctx, 'post')
            returned_atk, gone_def, held_atk = _settle(ctx, atk_card, attacker)

    elif outcome == Outcome.DEFENDER:
        log('  No damage.')
        if mute_def:
            log(f'  {def_card.name}\'s Defense Effect does not trigger '
                f'this exchange.')
        else:
            returned_def, gone_atk, held_def = _run(
                def_card, 'defense_effect', defender, attacker, outcome, 0,
                log, rng, wheel, atk_card)
    if outcome == Outcome.TIE and def_card is not None:
        if mute_def:
            log(f'  {def_card.name}\'s Defense Effect does not trigger '
                f'this exchange.')
        else:
            returned_def, gone_atk, held_def = _run(
                def_card, 'defense_effect', defender, attacker, outcome, 0,
                log, rng, wheel, atk_card)

    # FOCUS returns itself to hand instead of discarding. Tracked here, not
    # on the Card: build_deck draws from a shared pool, so one Card object is
    # in several decks at once and must never carry per-fight state.
    # Special Rules about where the card goes afterwards.
    if atk_traits.returns_unless_loss and outcome != Outcome.DEFENDER:
        returned_atk = True
        attacker.hand.append(atk_card)
        log(f'  {atk_card.name} returns to hand.')
    if def_traits.returns_unless_loss and outcome != Outcome.ATTACKER:
        returned_def = True
        defender.hand.append(def_card)
        log(f'  {def_card.name} returns to hand.')
    if atk_traits.always_exiled and not returned_atk:
        gone_atk = True
        attacker.exiled.append(atk_card)
        log(f'  {atk_card.name} is Exiled after use.')
    if def_traits.always_exiled and not returned_def:
        gone_def = True
        defender.exiled.append(def_card)
        log(f'  {def_card.name} is Exiled after use.')

    # TRAMPLE and DOUBLE DOWN hand the attacker something back; the turn
    # loop in play.py is what can actually spend it.
    if outcome == Outcome.ATTACKER and atk_traits.extra_attack_on_clean_win:
        attacker.extra_attacks += 1
        log(f'  {attacker.name} attacks again immediately.')
    if outcome in (Outcome.ATTACKER, Outcome.TIE):
        if atk_traits.extra_action_on_collapse and defender.down:
            attacker.extra_actions += 1
            log(f'  {attacker.name} gains another action.')

    # An Ongoing Effect stays face up in front of its player instead of
    # going to the discard, and leaves for the discard when it ends
    # (`rules/combat.md`, Ongoing Effects). That is also why it cannot be
    # played twice over itself: while the effect is running the card is on
    # the table, not in the deck and not in the pile a reshuffle draws from.
    # A card whose text defers to carried gear spends that gear when it
    # resolves, whatever the outcome was — see Combatant.spend_load.
    for who, half, card in ((attacker, 'effect', atk_card),
                            (defender, 'defense_effect', def_card)):
        if card is None:
            continue
        ops = compiled(card, half)
        if ops and any(isinstance(o, fx.AsLoadedRound) for o in ops):
            who.spend_load(log)

    if price and held_atk is not True:
        held_atk = Token(atk_card, [*(held_atk.lots if held_atk else ()), *price],
                         held_atk.anchors if held_atk else ())

    # A Passive was never in a pile and does not enter one — it goes back
    # to being face up in its own zone, which is where it already was.
    if attacker.is_passive(atk_card):
        pass
    elif held_atk and not returned_atk and not gone_atk:
        _face_up(attacker, atk_card, held_atk, log)
    elif not returned_atk and not gone_atk:
        attacker.discard.append(atk_card)
    if def_card is not None and not returned_def and not gone_def \
            and not defender.is_passive(def_card):
        if held_def:
            _face_up(defender, def_card, held_def, log)
        else:
            defender.discard.append(def_card)
    settle_tokens(log)
    return outcome


# Compiled halves, keyed by the text itself — the same wording on two cards
# compiles once, and a card file edited between runs is re-read by cards.py
# and lands here as new text.
_COMPILED = {}


def compiled(card, half):
    text = getattr(card, half, None)
    if not text or text.strip().lower() in ('none.', 'none'):
        return None
    # A half can point at the other one ("Same choice."), so the key has to
    # be both texts — the same words mean different things on a card whose
    # other half differs.
    other = getattr(card, 'defense_effect' if half == 'effect' else 'effect', None)
    name = getattr(card, 'name', None)
    key = (text, other, name)
    if key not in _COMPILED:
        _COMPILED[key] = fx.compile_half(text, other=other, name=name)
    return _COMPILED[key]


def header(card, half):
    """The "Effect: ..." line, or None when there is nothing to read out.

    Separated from `_begin` so the caller can decide *when* to print it. A
    half that changes this attack's damage has to be announced before the
    damage line; everything else reads better after it.
    """
    if card is None:
        return None
    text = getattr(card, half, None)
    if not text or text.strip().lower() in ('none.', 'none'):
        return None
    label = 'Effect' if half == 'effect' else 'Defense Effect'
    return f'  {label}: {text}'


def _begin(card, half, actor, opponent, outcome, log, rng, wheel,
           opponent_card=None, announce=True):
    """Compile a half and build its context, without running anything.

    Returns (ctx, ops). `ops` is None when the half narrates or is silenced,
    in which case the caller has nothing to run.
    """
    if card is None:
        return None, None
    text = getattr(card, half, None)
    if not text or text.strip().lower() in ('none.', 'none'):
        return None, None
    label = 'Effect' if half == 'effect' else 'Defense Effect'
    if half == 'defense_effect':
        if actor.restriction(NO_DEFENSE_EFFECT) is not None:
            log(f'  {actor.name} cannot trigger Defense Effects — {label} '
                f'does not fire.')
            return None, None
    if announce:
        log(f'  {label}: {text}')
    ops = compiled(card, half)
    if ops is None:
        return None, None
    cost = fx.hp_cost(ops)
    if cost > actor.hp:
        log(f'  {actor.name} cannot pay {cost} HP — no effect.')
        return None, None
    ctx = fx.Context(actor, opponent,
                     allies=[c for c in _TABLE if c.team == actor.team and c is not actor],
                     enemies=[c for c in _TABLE if c.team != actor.team],
                     card=card, outcome=outcome, damage_dealt=0,
                     rng=rng, log=log)
    ctx.wheel = wheel
    ctx.opponent_card = opponent_card
    # Whose turn this exchange is happening on. Not the same as the actor:
    # a Defense Effect's actor is the defender, and it is still the
    # attacker's turn.
    ctx.acting = actor if half == 'effect' else opponent
    ctx.return_card = False
    ctx.exiled_opponent_card = False
    ctx.stays_in_play = False
    ctx.lots = []          # statuses this half handed out
    ctx.anchors = []       # and the Anchored triggers it set
    return ctx, ops


def _phase(ops, ctx, phase):
    ctx.phase = phase
    for op in ops:
        op.run_phase(ctx, phase)


def _settle(ctx, card, actor):
    """What the half did to the cards in play."""
    if ctx is None:
        return False, False, False
    if ctx.return_card:
        actor.hand.append(card)
    held = ctx.stays_in_play
    if not held and not ctx.return_card and (ctx.lots or ctx.anchors):
        held = Token(card, ctx.lots, ctx.anchors)
    return ctx.return_card, ctx.exiled_opponent_card, held


def _face_up(who, card, held, log):
    """Leave a card on the table. `held` is True for an Ongoing Effect or an
    Object's card, which end by their own rules, and a `Token` for one that
    is standing in for a status."""
    who.in_play.append(card)
    if isinstance(held, Token):
        who.tokens.append(held)
    log(f'  {card.name} stays face up in front of {who.name}.')


def _run(card, half, actor, opponent, outcome, dealt, log, rng, wheel,
         opponent_card=None):
    """Run one half whole, for the outcomes that roll no damage.

    Returns (returned_to_hand, exiled_the_other_card).
    """
    ctx, ops = _begin(card, half, actor, opponent, outcome, log, rng, wheel,
                      opponent_card)
    if ctx is None:
        if card is not None:
            text = getattr(card, half, None)
            if text and text.strip().lower() not in ('none.', 'none') \
                    and compiled(card, half) is None:
                pass    # already read out by _begin
        return False, False, False
    ctx.damage_dealt = dealt
    _phase(ops, ctx, 'pre')
    _phase(ops, ctx, 'post')
    return _settle(ctx, card, actor)


def ongoing_halves(card):
    """The halves of a card that produce an Ongoing Effect.

    Read off the prose rather than a list of names, the same way everything
    else here is — `rules/combat.md`, Ongoing Effects.
    """
    out = []
    for half in ('effect', 'defense_effect'):
        text = (getattr(card, half, None) or '')
        if 'ongoing' in text.lower():
            out.append(half)
    return out


def set_up_before_the_fight(who, log=None, rng=random, opponent=None):
    """`rules/combat.md`, Setting one up before the fight.

    "A character who has time and a reason may set up one Ongoing Effect
    before initiative is rolled. One, not two." The card goes face up and
    the fight starts with it already running.

    **This was missing entirely, and it is most of what an Ongoing card is
    worth.** Without it, KILLSWITCH has to be played mid-fight, which means
    winning a reveal with Soul 2 and a d4 before the stance ever goes up —
    so the simulator was reporting a card that is fine at the table as one
    nobody would play. Whether the party *has* time and a reason is a table
    judgement and not the engine's to make, which is why this is asked for
    by the caller rather than assumed.

    Returns the card set up, or None.
    """
    log = log or (lambda *a: None)
    options = [c for c in who.hand if ongoing_halves(c)]
    if not options:
        return None
    card = who._agent.choose_prepared(who, options)
    if card is None:
        return None
    half = ongoing_halves(card)[0]
    if compiled(card, half) is None:
        log(f'{who.name} would set up {card.name}, but its Effect has to be '
            f'read at the table: {getattr(card, half)}')
        return None
    log(f'{who.name} sets up {card.name} before the fight.')
    who.hand.remove(card)
    returned, _gone, held = _run(card, half, who, opponent, Outcome.TIE, 0,
                                 log, rng, None)
    if returned:
        pass                      # the half put it back in hand itself
    elif held:
        # "These cards remain face up in front of the player after use"
        # (`rules/combat.md`). A stance that is up with its card already in
        # the discard cannot be discarded again when it ends.
        _face_up(who, card, held, log)
    else:
        who.discard.append(card)
    return card


def _standing(attacker, card, defender, log):
    """Standing damage modifiers that match this attack, spent as they
    apply. A modifier can be keyed to a colour, to a target, or to
    neither."""
    bonus, mult = 0, 1
    for mod in list(attacker.standing_mods):
        if mod.get('color') and mod['color'] != card.color:
            continue
        if mod.get('target') is not None and mod['target'] is not defender:
            continue
        bonus += mod.get('bonus', 0)
        mult *= mod.get('mult', 1)
        log(f'  {mod.get("text", "a standing bonus")} applies.')
        if mod.get('uses') is not None:
            mod['uses'] -= 1
            if mod['uses'] <= 0:
                attacker.standing_mods.remove(mod)
    return bonus, mult


# Everyone in the current fight. Set by play.py before the first exchange so
# that "all allies" and "any enemy" have something to resolve against; an
# exchange run outside a fight simply sees the two combatants in it.
_TABLE = []


def grow_objects(who, log=None):
    """`campaign/chris.md`, Seeds: a seed gains HP at the start of each of
    its owner's turns, up to that owner's own maximum.

    Not while they are Collapsed — it is their body, and their body is
    busy. The cap is the owner's max HP rather than the seed's, because a
    seed has no stats of its own to derive one from.
    """
    log = log or (lambda *a: None)
    if who.down:
        return
    for obj in _TABLE:
        if not (obj.is_object and obj.grows_by and obj.summoner is who):
            continue
        room = who.max_hp - obj.hp
        if room <= 0:
            continue
        gain = min(obj.grows_by, room)
        obj.soul += gain          # max HP is derived; the HP lives in Soul
        obj.hp += gain
        log(f'  {obj.name} grows to {obj.hp} HP.')


def harvest_seed(who, log=None):
    """Consume a seed you are standing with, as a free action: heal its HP.

    Returns the amount healed, or 0 if there was nothing to take.
    """
    log = log or (lambda *a: None)
    seed = next((o for o in _TABLE if o.is_object and o.is_seed
                 and o.summoner is who and o.position == who.position
                 and o.alive()), None)
    if seed is None:
        return 0
    amount = seed.hp
    if seed.is_shard:
        who.shard_bonus = amount
        log(f'  {who.name} takes the shard back — +{amount} on the next attack.')
        seed.hp = 0
        seed.dissipate(log)
        return amount
    healed = who.heal(amount, log=log)
    log(f'  {who.name} takes the seed back — {healed} HP.')
    seed.hp = 0
    seed.dissipate(log)
    return healed


def table():
    """Everyone in the current fight, including anything summoned into it.
    `play.run` reads this each turn so a mid-fight arrival is visible."""
    return list(_TABLE)


# The initiative wheel of the current fight. It is a physical wheel on the
# table with everyone's token on it (`rules/combat.md`), so unlike a hand or
# a stat line it is public — anyone playing can look at it and count whose
# turn comes before theirs. Agents use it for exactly that and nothing else.
_WHEEL = None


def set_wheel(wheel):
    global _WHEEL
    _WHEEL = wheel


def wheel():
    """Turn order as it currently stands, or None outside a fight."""
    return _WHEEL


def set_table(combatants):
    """Called by play.run at the start of every fight. Anything resolving
    "all allies" or "any enemy" reads this, so it must describe the fight in
    progress — see the note there."""
    global _TABLE
    _TABLE = list(combatants)
