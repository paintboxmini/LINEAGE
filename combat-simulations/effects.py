"""Executing card Effects.

`cards.py` reads the structured half of a card — name, colour, stat, die,
range. This module reads the other half: the Effect and Defense Effect
prose, and turns the part of it that is regular into operations the engine
can actually run.

**The markdown stays the source of truth.** Nothing here asks a card file to
change shape, and no card carries a machine-readable annotation. The prose
is written for a person; this is a reader for it.

**A half either compiles completely or not at all.** Partial execution is
worse than none — an effect that grants the buff and silently drops the
"and draw 1" is a wrong fight reported as a right one. When any clause in a
half fails to parse, the whole half falls back to being printed for whoever
is playing, which is exactly what the engine did for every card before this
module existed. `python3 effects.py` reports how much of the pool compiles.

What is deliberately not attempted: anything needing a rules judgement a
person makes at the table (BECOMING permanently rewriting a deck, FOLLOW-UP
copying another card, PRESS THE WOUND counting status cards). Those narrate,
and they should.
"""

import re

# ---- statuses ----------------------------------------------------------

# Keyword -> Combatant attribute. Protect is handled separately: it needs a
# nominated ally, so it is not a simple counter.
STATUS_ATTR = {
    'deadly': 'deadly', 'weak': 'weak', 'evade': 'evade', 'resist': 'resist',
    'vulnerable': 'vulnerable', 'thorns': 'thorns', 'armour': 'armour',
    'armor': 'armour', 'ward': 'ward', 'quick': 'quick', 'blind': 'blind',
    'rooted': 'rooted', 'staggered': 'staggered', 'immunity': 'immunity',
}

# `rules/card-glossary.md`: the six things Ward prevents.
DEBUFFS = {'weak', 'blind', 'vulnerable', 'staggered', 'rooted'}

# `rules/card-glossary.md`: what "Positive Status Effects" names.
POSITIVE = ('evade', 'resist', 'deadly', 'protect', 'anchored', 'quick', 'immunity')

# `rules/card-glossary.md`, (0) Armour and (7) Thorns: the two statuses that
# are "not consumed", stack additively into one value, and already run to
# the end of the fight. Everything else is a charge that gets spent, so
# "lasts until the end of combat" would be changing it rather than
# describing it — which is why only these two can carry that sentence.
PERMANENT_STATUSES = {'armour', 'thorns'}

# The statuses a card stands in for while they last: "a Debuff or a Positive
# Status Effect" (`rules/card-glossary.md`, status-effect tokens). Armour,
# Thorns and Ward are in neither list.
TOKEN_STATUSES = DEBUFFS | (set(POSITIVE) - {'anchored', 'protect'})

STATUS_WORDS = sorted(set(list(STATUS_ATTR) + ['protect']), key=len, reverse=True)
STATUS_RE = '|'.join(STATUS_WORDS)


# ---- targets -----------------------------------------------------------

SELF, OPPONENT, ALLY, ALL_ALLIES, ALL_ENEMIES, PARTY, ANY = (
    'self', 'opponent', 'ally', 'all_allies', 'all_enemies', 'party', 'any')

# Narrower shapes a card can name.
ALLIES_HERE = 'allies_here'          # allies sharing your position
FRONT_ENEMIES = 'front_enemies'      # every enemy in the Frontline
OTHER_ENEMY = 'other_enemy'          # a random enemy that is not the defender
SELF_AND_ALLY = 'self_and_ally'      # "you and target ally each ..."
SELF_OR_ALLY = 'self_or_ally'        # "you or target ally ..."
SAME_POSITION_ENEMIES = 'enemies_here'   # enemies beside the defender
DEFENDER_POSITION = 'defender_position'  # the defender and everyone beside them
ENEMIES_BY_ME = 'enemies_by_me'          # every enemy in the actor's position
OTHER_BY_ME = 'other_by_me'              # one of those, not the defender
OTHER_FRONT = 'other_front'              # one Frontline enemy, not the defender


# A clause with no subject of its own inherits the last one named in the
# same half. "Target ally heals 4 and draws 1" draws for the ally, not for
# the caster; "Scry 2, then draw 1" is both the caster, because the caster
# was the subject already. Resolved at compile time, never at play time.
INHERIT = 'inherit'


class Context:
    """Everything an Op needs to resolve, for one triggering half.

    `actor` is whoever's card is resolving; `opponent` is the other side of
    the exchange. Both halves therefore use the same two names — "Defender
    gains Weak" on an attack and "Attacker gains Weak" on a defence are the
    same op with the same target.
    """

    def __init__(self, actor, opponent, allies, enemies, card, outcome,
                 damage_dealt=0, rng=None, log=print, agent=None):
        self.actor = actor
        self.opponent = opponent
        self.allies = [a for a in allies if a.alive()]
        self.enemies = [e for e in enemies if e.alive()]
        self.card = card
        self.outcome = outcome
        self.damage_dealt = damage_dealt
        self.rng = rng
        self.log = log
        self.agent = agent or getattr(actor, '_agent', None)
        # One half names its target once. "Target ally heals 4 and draws 1"
        # is one ally doing both, so the choice is made on the first clause
        # and reused by the rest — otherwise a human is asked twice and can
        # answer differently, which the card does not allow.
        self._picked = {}

        # Damage modifiers for the attack this half is attached to, written
        # by the 'pre' ops and read by the roll.
        self.dmg_bonus = 0
        self.dmg_dice = []
        self.dmg_mult = 1
        self.explode = 0
        self.damage_rolled = 0
        self.phase = 'post'
        self.scried = []
        self.scry_bottomed = []

    def resolve(self, spec, prompt='Target'):
        """A target spec to a list of combatants."""
        if spec == SELF:
            return [self.actor]
        if spec == OPPONENT:
            return [self.opponent] if self.opponent is not None else []
        if spec == ALL_ALLIES:
            return list(self.allies)
        if spec == PARTY:
            return [self.actor] + list(self.allies)
        if spec == ALL_ENEMIES:
            return list(self.enemies)
        if spec == ALLIES_HERE:
            return [a for a in self.allies if a.position == self.actor.position]
        if spec == FRONT_ENEMIES:
            from engine import FRONT
            return [e for e in self.enemies if e.position == FRONT]
        if spec == SAME_POSITION_ENEMIES:
            if self.opponent is None:
                return []
            return [e for e in self.enemies
                    if e is not self.opponent
                    and e.position == self.opponent.position]
        if spec == DEFENDER_POSITION:
            # WEEPING VEIL: "every enemy in the defender's position" is the
            # defender *and* whoever stands with them, unlike
            # SAME_POSITION_ENEMIES, which is the splash beside a target.
            if self.opponent is None:
                return []
            return [self.opponent] + self.resolve(SAME_POSITION_ENEMIES, prompt)
        if spec == ENEMIES_BY_ME:
            return [e for e in self.enemies
                    if e.position == self.actor.position]
        if spec in (OTHER_ENEMY, OTHER_BY_ME, OTHER_FRONT):
            from engine import FRONT
            where = {OTHER_ENEMY: None, OTHER_FRONT: FRONT,
                     OTHER_BY_ME: self.actor.position}[spec]
            rest = [e for e in self.enemies if e is not self.opponent
                    and (where is None or e.position == where)]
            if where is not None:
                rest = [e for e in rest if not e.down] or rest
            if not rest:
                return []
            rng = self.rng or self.actor.rng
            return [rng.choice(rest)]
        if spec == SELF_AND_ALLY:
            return [self.actor] + self.resolve(ALLY, prompt)
        if spec == SELF_OR_ALLY:
            pool = [self.actor] + [a for a in self.allies if not a.is_object]
            return [self._ask(spec, pool, prompt)]
        if spec == ALLY:
            # "Target ally" never means you (`rules/combat.md`, You Are Not
            # Your Own Ally). With nobody else on the side, it has no target.
            if not self.allies:
                return []
            return [self._ask(spec, self.allies, prompt)]
        if spec == ANY:
            pool = [self.actor] + self.allies + self.enemies
            return [self._ask(spec, pool, prompt)]
        return []

    def _ask(self, spec, pool, prompt):
        if spec in self._picked:
            return self._picked[spec]
        if len(pool) == 1 or self.agent is None:
            choice = pool[0]
        else:
            choice = self.agent.choose_target(self.actor, pool, prompt)
        self._picked[spec] = choice
        return choice


# ---- ops ---------------------------------------------------------------

class Op:
    #: 'pre' runs before this attack's damage is rolled, 'post' after it has
    #: landed. Only ops that change the damage of the attack they are
    #: attached to are 'pre' — MAUL grants Deadly *and* adds +2 to this
    #: attack, and Deadly must stay 'post' or it would be spent on the very
    #: roll it is meant to improve next time.
    phase = 'post'

    def run_phase(self, ctx, phase):
        """Run this op if it belongs to `phase`. Containers override to pass
        the question down — a Gated holding a damage modifier has to reach
        the pre phase, or the modifier is written after the roll it was
        meant to change."""
        if self.phase == phase:
            self.apply(ctx)

    def apply(self, ctx):
        raise NotImplementedError

    def __repr__(self):
        return f'{type(self).__name__}({self.__dict__})'


def grant(who, status, n=1, log=None, source=None):
    """Apply a status, honouring Ward.

    `rules/card-glossary.md`, Ward: prevents the next Debuff applied to you,
    automatically, and expires on use. Checked here so every path that
    grants a Debuff pays it — a card, a Special Rule, or the engine.
    """
    status = status.lower()
    if status in getattr(who, 'cannot_gain', ()):
        if log:
            log(f'  {who.name} cannot gain {status.title()}.')
        return False
    if status in DEBUFFS and who.ward > 0:
        who.ward -= 1
        if log:
            log(f'  {who.name} Wards off {status.title()}.')
        return False
    attr = STATUS_ATTR[status]
    setattr(who, attr, getattr(who, attr) + n)
    if log:
        amount = f' {n}' if n > 1 else ''
        log(f'  {who.name} gains {status.title()}{amount}.')
    return True


class Grant(Op):
    def __init__(self, target, status, n=1):
        self.target, self.status, self.n = target, status, n

    def apply(self, ctx):
        for who in ctx.resolve(self.target, f'Give {self.status.title()} to'):
            if self.status == 'protect':
                _grant_protect(who, ctx)
                if who.protect_for is not None:
                    _note_lot(ctx, who, ('protect', who.protect_for), 1)
                continue
            attr = STATUS_ATTR[self.status]
            before = getattr(who, attr)
            grant(who, self.status, self.n, log=ctx.log)
            if self.status in TOKEN_STATUSES:
                _note_lot(ctx, who, attr, getattr(who, attr) - before)


def _note_lot(ctx, who, status, n):
    """Remember that this card handed out a status, so the card can stand in
    for it until it is spent (`engine.Token`)."""
    if n > 0 and not who.is_object and getattr(ctx, 'lots', None) is not None:
        ctx.lots.append([who, status, n])


def _grant_protect(who, ctx):
    """`rules/card-glossary.md`: the next time an ally would take attack
    damage, you take it instead. The holder nominates which ally."""
    mates = [c for c in ([ctx.actor] + ctx.allies + ctx.enemies)
             if c.team == who.team and c is not who and c.alive()]
    if not mates:
        ctx.log(f'  {who.name} has no ally to Protect.')
        return
    ward = mates[0] if len(mates) == 1 or ctx.agent is None else \
        ctx.agent.choose_target(who, mates, 'Protect which ally')
    who.protect_for = ward
    ward._protected_by = who
    ctx.log(f'  {who.name} will take the next hit for {ward.name} (Protect).')


class Strip(Op):
    """Remove Positive Status Effects. `all` strips every one; otherwise the
    holder picks a single kind to take or remove."""

    def __init__(self, target, mode='all', steal=False):
        self.target, self.mode, self.steal = target, mode, steal

    def apply(self, ctx):
        for who in ctx.resolve(self.target, 'Strip buffs from'):
            held = [s for s in POSITIVE
                    if s in STATUS_ATTR and getattr(who, STATUS_ATTR[s], 0) > 0]
            if who.protect_for is not None:
                held.append('protect')
            if not held:
                ctx.log(f'  {who.name} has no Positive Status Effects.')
                continue
            picks = held if self.mode == 'all' else [
                held[0] if ctx.agent is None else
                ctx.agent.choose_option(ctx.actor, held, 'Take which')]
            for s in picks:
                if s == 'protect':
                    if who.protect_for is not None:
                        who.protect_for._protected_by = None
                        who.protect_for = None
                else:
                    setattr(who, STATUS_ATTR[s], getattr(who, STATUS_ATTR[s]) - 1)
                verb = 'takes' if self.steal else 'strips'
                ctx.log(f'  {ctx.actor.name} {verb} {s.title()} from {who.name}.')
                if self.steal:
                    grant(ctx.actor, s, log=ctx.log) if s != 'protect' \
                        else _grant_protect(ctx.actor, ctx)


class Damage(Op):
    def __init__(self, target, amount, unpreventable=False):
        self.target, self.amount, self.unpreventable = target, amount, unpreventable

    def apply(self, ctx):
        for who in ctx.resolve(self.target, 'Damage'):
            who.take(self.amount, unpreventable=self.unpreventable,
                     source=ctx.actor, log=ctx.log)


class Heal(Op):
    def __init__(self, target, amount):
        self.target, self.amount = target, amount

    def apply(self, ctx):
        for who in ctx.resolve(self.target, 'Heal'):
            who.heal(self.amount, log=ctx.log)
            ctx.log(f'  {who.name} heals {self.amount} '
                    f'({who.hp}/{who.max_hp} HP).')


class PayHP(Op):
    """An HP cost. `rules/card-glossary.md`, Unpreventable: HP costs land in
    full and cannot be reduced or reassigned."""

    def __init__(self, amount, is_cost=True):
        self.amount, self.is_cost = amount, is_cost

    def apply(self, ctx):
        if self.is_cost:
            ctx.actor.pay(self.amount, log=ctx.log)
        else:
            ctx.actor.take(self.amount, unpreventable=True, log=ctx.log)


def hp_cost(ops):
    """What a half asks its owner to pay, before any of it resolves. "Lose
    N HP" is a loss rather than a price, so it does not count."""
    return sum(op.amount for op in ops if isinstance(op, PayHP) and op.is_cost)


class Lifesteal(Op):
    """Heal for half the damage this attack actually dealt to HP, rounded
    down — after every reduction, since that is what landed.

    SKEWER and CONSUME used to write "heal yourself for the full damage
    dealt", which contradicted the glossary and was the number the
    middle-tier ruling on this keyword was made against. Settled on
    2026-09-18 in the glossary's favour: both cards now say only
    *Lifesteal*, and the keyword is beginner-legal again.
    """

    def apply(self, ctx):
        if ctx.damage_dealt > 0:
            healed = ctx.damage_dealt // 2
            ctx.actor.heal(healed, log=ctx.log)
            ctx.log(f'  {ctx.actor.name} Lifesteals {healed}.')


class Draw(Op):
    def __init__(self, target, n):
        self.target, self.n = target, n

    def apply(self, ctx):
        for who in ctx.resolve(self.target, 'Draw'):
            got = 0
            for _ in range(self.n):
                if not who.deck:
                    if not who.discard:
                        break
                    who.deck, who.discard = who.discard, []
                    (ctx.rng or who.rng).shuffle(who.deck)
                who.hand.append(who.deck.pop())
                got += 1
            if got:
                ctx.log(f'  {who.name} draws {got}.')


class Discard(Op):
    def __init__(self, target, n, at_random=False):
        self.target, self.n, self.at_random = target, n, at_random

    def apply(self, ctx):
        rng = ctx.rng or ctx.actor.rng
        for who in ctx.resolve(self.target, 'Discard'):
            for _ in range(min(self.n, len(who.hand))):
                card = rng.choice(who.hand) if self.at_random else who.hand[-1]
                who.hand.remove(card)
                who.discard.append(card)
            ctx.log(f'  {who.name} discards {min(self.n, len(who.hand) + self.n)}.')


class Exile(Op):
    """`rules/card-glossary.md`: removed from play for the rest of combat,
    not to the discard, and it comes back to the discard when combat ends."""

    def __init__(self, target, n, zone='hand'):
        self.target, self.n, self.zone = target, n, zone

    def apply(self, ctx):
        for who in ctx.resolve(self.target, 'Exile from'):
            pile = who.hand if self.zone == 'hand' else who.discard
            for _ in range(min(self.n, len(pile))):
                who.exiled.append(pile.pop())
            ctx.log(f'  {who.name} exiles {min(self.n, len(pile) + self.n)} '
                    f'from their {self.zone}.')


class Scry(Op):
    """Look at the top X of a deck and place each on top, on the bottom, or
    in the discard. The engine's stand-in for the judgement: keep what the
    holder can use now, bottom the rest."""

    def __init__(self, target, n):
        self.target, self.n = target, n

    def apply(self, ctx):
        for who in ctx.resolve(self.target, 'Scry'):
            look = [who.deck.pop() for _ in range(min(self.n, len(who.deck)))]
            if not look:
                continue
            if ctx.agent is not None and hasattr(ctx.agent, 'scry'):
                keep, bottom = ctx.agent.scry(who, look, ctx.opponent)
            else:
                keep, bottom = look, []
            for c in reversed(bottom):
                who.deck.insert(0, c)
            for c in keep:
                who.deck.append(c)
            if who is ctx.actor:
                # MATCHED PAIR and PIECE TOGETHER ask about the cards, not
                # about the act — so what was seen and where it went is
                # recorded for the clauses that follow.
                ctx.scried = list(look)
                ctx.scry_bottomed = list(bottom)
            ctx.log(f'  {who.name} Scrys {len(look)}'
                    + (f', bottoming {len(bottom)}.' if bottom else '.'))


class Move(Op):
    """Change position. Rooted and Anchored are handled by the position
    setter in engine.py, so forced and chosen movement pay the same price."""

    def __init__(self, target, to=None, optional=False):
        self.target, self.to, self.optional = target, to, optional

    def apply(self, ctx):
        from engine import FRONT, BACK
        for who in ctx.resolve(self.target, 'Move'):
            dest = self.to
            if dest is None:
                if self.optional and ctx.agent is not None:
                    if not ctx.agent.choose_yes_no(
                            ctx.actor, f'Move {who.name} to the other position'):
                        continue
                dest = BACK if who.position == FRONT else FRONT
            if who.position == dest:
                continue
            who.set_position(dest, log=ctx.log)


class Shift(Op):
    """Initiative Shift X. The wheel lives on the context when the caller
    supplies one; without it the shift is reported and not applied."""

    def __init__(self, target, amount):
        self.target, self.amount = target, amount

    def apply(self, ctx):
        wheel = getattr(ctx, 'wheel', None)
        for who in ctx.resolve(self.target, 'Initiative Shift'):
            if not _on_wheel(ctx, who, f'Initiative Shift {self.amount:+}'):
                continue
            note = wheel.shift(who, self.amount,
                               acting=getattr(ctx, 'acting', None))
            ctx.log(f'  {who.name} takes Initiative Shift {self.amount:+} '
                    f'— {note.split("→", 1)[-1].strip()}')
            _fire_passed(ctx, who, wheel)


def _fire_passed(ctx, mover, wheel):
    """SLIPSTREAM: an ally the shifted token was slid over. Only allies of
    the mover, and only the ones actually travelled across."""
    for token in getattr(wheel, 'passed', ()):
        if token is mover or getattr(token, 'team', None) != mover.team:
            continue
        if not any(p.kind is None and p.event == 'passed'
                   for p in getattr(token, 'pending', ())):
            continue
        allies = [c for c in ctx.allies + [ctx.actor] if c.team == token.team]
        enemies = [c for c in ctx.enemies if c.team != token.team]
        token.fire('passed', mover, allies, enemies, ctx.rng, ctx.log)


class StatLoss(Op):
    """`rules/card-glossary.md`, Stat Change — for the rest of the combat."""

    def __init__(self, target, stat, n=1):
        self.target, self.stat, self.n = target, stat, n

    def apply(self, ctx):
        for who in ctx.resolve(self.target, f'Drain {self.stat.title()}'):
            if who.ward > 0:
                who.ward -= 1
                ctx.log(f'  {who.name} Wards off the stat loss.')
                continue
            before = who.max_hp
            setattr(who, self.stat, max(0, getattr(who, self.stat) - self.n))
            who.hp = min(who.hp, who.max_hp)
            ctx.log(f'  {who.name} loses {self.n} {self.stat.title()} '
                    f'(Max HP {before} -> {who.max_hp}).')
            if who.max_hp <= 0 and not who.down:
                who.collapse(ctx.log)


class CounterAttack(Op):
    """"Deal this card's Attack damage back to the attacker, works with
    effects like deadly." """

    def apply(self, ctx):
        if ctx.opponent is None or ctx.card is None:
            return
        from engine import roll_hits
        dmg = roll_hits(ctx.actor, ctx.card, ctx.rng or ctx.actor.rng)
        ctx.log(f'  {ctx.actor.name} Counter Attacks.')
        ctx.opponent.take(dmg, source=ctx.actor, log=ctx.log)


class Anchored(Op):
    """`rules/card-glossary.md`: the benefit triggers at the start of each of
    your turns for as long as you hold position. It does not pay on the turn
    it is played — the first trigger is your next turn — and it ends the
    moment you move, voluntarily or not, or Collapse.

    A start-of-turn reaction that breaks on movement; nothing more special
    than that, now that reactions exist.
    """

    def __init__(self, ops, text):
        self.ops, self.text = ops, text

    def apply(self, ctx):
        from engine import Pending
        p = Pending(
            'turn_start', owner=ctx.actor, expires='combat', ops=self.ops,
            text=f'Anchored — {self.text}', breaks_on_move=True)
        ctx.actor.add_pending(p, log=ctx.log)
        if getattr(ctx, 'anchors', None) is not None:
            ctx.anchors.append((ctx.actor, p))


class Reaction(Op):
    """An effect that waits on an event rather than firing now — WEATHERED
    on being damaged, SEED on beginning a turn where it was planted."""

    def __init__(self, event, ops, text, target=SELF, expires='combat',
                 uses=None, here=False, breaks_on_move=False):
        self.event, self.ops, self.text = event, ops, text
        self.target, self.expires, self.uses, self.here = (
            target, expires, uses, here)
        self.breaks_on_move = breaks_on_move

    def apply(self, ctx):
        from engine import Pending
        for who in ctx.resolve(self.target, 'Attach to'):
            data = {'position': who.position} if self.here else {}
            p = Pending(
                self.event, owner=ctx.actor, expires=self.expires,
                ops=self.ops, uses=self.uses, data=data, text=self.text,
                breaks_on_move=self.breaks_on_move)
            who.add_pending(p, log=ctx.log)
            if self.breaks_on_move and getattr(ctx, 'anchors', None) is not None:
                ctx.anchors.append((who, p))


class Restrict(Op):
    """A rule the engine has to ask about before acting, rather than
    something that happens to anyone: a banned colour, a locked position, a
    forced target, a silenced Defense Effect."""

    def __init__(self, kind, target, text, expires='owner_next_turn',
                 uses=None, data=None):
        self.kind, self.target, self.text = kind, target, text
        self.expires, self.uses, self.data = expires, uses, data or {}

    def apply(self, ctx):
        from engine import Pending
        for who in ctx.resolve(self.target, 'Restrict'):
            data = dict(self.data)
            if data.get('who') == 'actor':
                data['who'] = ctx.actor
            if data.get('color') == 'just_played':
                card = getattr(ctx, 'opponent_card', None)
                if card is None:
                    continue
                data['color'] = card.color
            if data.get('color') == 'choose':
                colors = ['RED', 'BLUE', 'GREEN']
                data['color'] = (ctx.agent.choose_option(ctx.actor, colors,
                                                         'Name a colour')
                                 if ctx.agent else colors[0])
            who.add_pending(Pending(
                'restriction', owner=ctx.actor, expires=self.expires,
                kind=self.kind, uses=self.uses, data=data,
                text=self.text.replace('{color}', str(data.get('color', '')))),
                log=ctx.log)


class Gated(Op):
    """A clause that only fires when a condition holds."""

    def __init__(self, test, ops, label):
        self.test, self.ops, self.label = test, ops, label

    @property
    def phase(self):
        return 'pre' if any(op.phase == 'pre' for op in self.ops) else 'post'

    def run_phase(self, ctx, phase):
        if not any(op.phase == phase for op in self.ops):
            return
        if self.test(ctx):
            for op in self.ops:
                op.run_phase(ctx, phase)
        elif phase == 'post' or all(op.phase == 'pre' for op in self.ops):
            ctx.log(f'  ({self.label} — no effect.)')

    def apply(self, ctx):
        self.run_phase(ctx, 'post')


class Narrate(Op):
    """The fallback, and the behaviour every card had before this module:
    print the text and let the table apply it."""

    def __init__(self, text):
        self.text = text

    def apply(self, ctx):
        ctx.log(f'  {self.text}')


class AddStatusCard(Op):
    """`rules/card-glossary.md`, Status Cards. A Wound or an Exhaust is a
    real card that goes into a real pile, so it thickens the deck it lands
    in — which is why Exile is the only permanent answer to one."""

    def __init__(self, target, kind, n=1, where='deck_bottom'):
        self.target, self.kind, self.n, self.where = target, kind, n, where

    def apply(self, ctx):
        from cards import status_card
        for who in ctx.resolve(self.target, f'Add {self.kind}'):
            for _ in range(self.n):
                card = status_card(self.kind)
                if self.where == 'hand':
                    who.hand.append(card)
                elif self.where == 'shuffle':
                    rng = ctx.rng or who.rng
                    who.deck.insert(rng.randint(0, len(who.deck)), card)
                else:
                    who.deck.insert(0, card)
            where = {'hand': 'hand', 'shuffle': 'deck, shuffled in'}.get(
                self.where, 'the bottom of their deck')
            ctx.log(f'  {self.n} {self.kind} to {who.name}\'s {where}.')


class RemoveStatusCards(Op):
    """Wounds cleared out of a hand and discard pile. Removed from play, not
    discarded — a status card that leaves is destroyed."""

    def __init__(self, target, kind='Wound'):
        self.target, self.kind = target, kind

    def apply(self, ctx):
        for who in ctx.resolve(self.target, f'Clear {self.kind}s from'):
            gone = 0
            for pile in (who.hand, who.discard):
                keep = [c for c in pile if c.name != self.kind.upper()]
                gone += len(pile) - len(keep)
                pile[:] = keep
            ctx.log(f'  {gone} {self.kind}(s) removed from {who.name}.')


class Reveal(Op):
    """Information. The engine knows the hand, so it simply says it."""

    def __init__(self, target):
        self.target = target

    def apply(self, ctx):
        for who in ctx.resolve(self.target, 'Reveal'):
            ctx.log(f'  {who.name}\'s hand: '
                    + (', '.join(c.name for c in who.hand) or '(empty)'))


class ExileCardInPlay(Op):
    """FORGET: the card the other side just played leaves for the fight.

    It is always in flight when this runs — committed out of hand, not yet
    discarded — so it is moved straight to the exile pile and the exchange
    is told not to file it afterwards.

    There is deliberately no "remove it from the discard first" guard. A
    deck is built by drawing from a shared pool with replacement, so the
    same Card object can sit in a pile more than once; `card in discard`
    would then match a different copy and delete that one instead, losing a
    card that was never involved.
    """

    def apply(self, ctx):
        card = getattr(ctx, 'opponent_card', None)
        if ctx.opponent is None or card is None:
            return
        ctx.opponent.exiled.append(card)
        ctx.exiled_opponent_card = True
        ctx.log(f'  {card.name} is Exiled for the rest of combat.')


class HealByStat(Op):
    def __init__(self, target, stat, mult):
        self.target, self.stat, self.mult = target, stat, mult

    def apply(self, ctx):
        for who in ctx.resolve(self.target, 'Heal'):
            amount = self.mult * ctx.actor.stat(self.stat)
            who.heal(amount, log=ctx.log)
            ctx.log(f'  {who.name} heals {amount} ({who.hp}/{who.max_hp} HP).')


class Choose(Op):
    """A card that offers a menu. The holder picks one branch and only that
    branch runs — CHANNEL, STILL POINT, HASTEN, WAIT."""

    def __init__(self, branches, labels):
        self.branches, self.labels = branches, labels

    @property
    def phase(self):
        return 'pre' if any(o.phase == 'pre' for b in self.branches for o in b) \
            else 'post'

    def apply(self, ctx):
        i = 0
        if ctx.agent is not None and len(self.branches) > 1:
            pick = ctx.agent.choose_option(ctx.actor, list(self.labels), 'Choose one')
            i = self.labels.index(pick) if pick in self.labels else 0
        ctx.log(f'  chooses: {self.labels[i]}')
        for op in self.branches[i]:
            op.apply(ctx)


class MayPay(Op):
    """An optional cost with an attached rider — CONSUME's Exile. Declined
    costs nothing and grants nothing."""

    def __init__(self, cost, gain, label):
        self.cost, self.gain, self.label = cost, gain, label

    @property
    def phase(self):
        return 'pre' if any(o.phase == 'pre' for o in self.cost + self.gain) \
            else 'post'

    def apply(self, ctx):
        if ctx.agent is not None and not ctx.agent.choose_yes_no(ctx.actor, self.label):
            return
        if not ctx.actor.hand:
            ctx.log('  nothing in hand to pay with.')
            return
        for op in self.cost + self.gain:
            op.apply(ctx)


class Rushdown(Op):
    """A card that lets you Rushdown the opponent (`Combatant.rushdown`)."""

    def apply(self, ctx):
        if ctx.opponent is not None:
            ctx.actor.rushdown(ctx.opponent, log=ctx.log)


class ReturnToHand(Op):
    """FOCUS: the card comes back instead of going to the discard. _finish
    discards it after the Effect runs, so it is marked and skipped there."""

    def apply(self, ctx):
        if ctx.card is not None:
            ctx.return_card = True
            ctx.log(f'  {ctx.card.name} returns to hand.')


class DamageBonus(Op):
    """A flat change to this attack's damage — BURN BRIGHT, MAUL, PLANT."""
    phase = 'pre'

    def __init__(self, amount):
        self.amount = amount

    def apply(self, ctx):
        ctx.dmg_bonus += self.amount
        ctx.log(f'  {self.amount:+} damage on this attack.')


class DamageDie(Op):
    """An extra die on this attack rather than a flat number — GORE."""
    phase = 'pre'

    def __init__(self, sides):
        self.sides = sides

    def apply(self, ctx):
        ctx.dmg_dice.append(self.sides)
        ctx.log(f'  +d{self.sides} on this attack.')


class DamageMultiplier(Op):
    phase = 'pre'

    def __init__(self, factor):
        self.factor = factor

    def apply(self, ctx):
        ctx.dmg_mult *= self.factor
        ctx.log(f'  this attack deals {self.factor}x damage.')


class Explode(Op):
    """GAMBLER'S FOLLY: every odd die result is rolled again and added, up to
    a cap. Changes the shape of the distribution rather than its centre, so
    it is a flag on the roll rather than a number added to it."""
    phase = 'pre'

    def __init__(self, max_rolls=3):
        self.max_rolls = max_rolls

    def apply(self, ctx):
        ctx.explode = self.max_rolls
        ctx.log(f'  odd dice explode (up to {self.max_rolls} extra rolls).')


class Splash(Op):
    """CLEAVE and CHAIN: a share of this attack's damage to someone else.

    Measured off the damage this attack rolled, not off what survived the
    defender's Resist — "its damage" is a property of the attack, and a
    tough defender should not shrink what spills onto the person beside
    them.
    """

    def __init__(self, target, fraction, rounding='down'):
        self.target, self.fraction, self.rounding = target, fraction, rounding

    def apply(self, ctx):
        base = ctx.damage_rolled
        if base <= 0:
            return
        share = base * self.fraction
        amount = int(share + 0.999) if self.rounding == 'up' else int(share)
        if amount <= 0:
            return
        for who in ctx.resolve(self.target, 'Splash onto'):
            if who is ctx.opponent:
                continue
            who.take(amount, source=ctx.actor, log=ctx.log)


# ---- the reader --------------------------------------------------------
#
# A half is read left to right. Each rule below consumes a prefix of the
# remaining text and yields ops; when nothing matches what is left, the
# half has not been understood and the whole thing narrates instead.

def _statuses(text):
    """'Protect and Resist' -> [('protect',1),('resist',1)];
    'Thorns 4' -> [('thorns',4)]; 'Deadly twice' -> [('deadly',2)]."""
    out = []
    for part in re.split(r',\s*(?:and\s+)?|\s+and\s+', text.strip()):
        part = part.strip().rstrip('.')
        if not part:
            continue
        m = re.match(rf'^({STATUS_RE})(?:\s+(\d+)|\s+(twice))?$', part, re.I)
        if not m:
            return None
        n = int(m.group(2)) if m.group(2) else (2 if m.group(3) else 1)
        out.append((m.group(1).lower(), n))
    return out or None


def _grants(target, text):
    parsed = _statuses(text)
    if parsed is None:
        return None
    return [Grant(target, s, n) for s, n in parsed]


WHO = {
    'you': SELF, 'yourself': SELF, 'self': SELF,
    'defender': OPPONENT, 'the defender': OPPONENT, 'them': OPPONENT,
    'attacker': OPPONENT, 'the attacker': OPPONENT,
    'target ally': ALLY, 'an ally': ALLY, 'a target ally': ALLY,
    'all allies': ALL_ALLIES, 'your party': PARTY,
    'you and all allies': PARTY, 'any target': ANY,
    # Bare "target" is the other side of this exchange — PUSH moves the
    # defender, SUNDER drains them. Only "any target" is a free choice.
    'target': OPPONENT,
    'each enemy': ALL_ENEMIES, 'every enemy': ALL_ENEMIES,
    'all enemies': ALL_ENEMIES, 'target enemy': OPPONENT,
    'they': INHERIT, 'all allies in your position': ALLIES_HERE,
    'all frontline enemies': FRONT_ENEMIES,
    'a random enemy other than the defender': OTHER_ENEMY,
    'you and target ally': SELF_AND_ALLY,
    'target ally in your position': ALLY, 'an enemy': OPPONENT,
}


def _who(word):
    return WHO.get((word or '').strip().lower().rstrip('.'))


RULES = []
MENU_RULES = []


def rule(pattern):
    def wrap(fn):
        RULES.append((re.compile(pattern, re.I), fn))
        return fn
    return wrap


def menu(pattern):
    """Checked before RULES. A menu must be read whole — otherwise an
    ordinary rule consumes its first branch and the rest fails to parse,
    which is how STILL POINT and HASTEN were being lost."""
    def wrap(fn):
        MENU_RULES.append((re.compile(pattern, re.I), fn))
        return fn
    return wrap


class ReadOut(Op):
    """A sentence the table keeps count of and the fight doesn't turn on."""

    def __init__(self, text):
        self.text = text

    def apply(self, ctx):
        ctx.log(f'  {self.text}')


@rule(r'^(counts as a CARRION PULL success against them)')
def _r_carrion_pull_success(m):
    """WEB LINE and DRAW IN keep CARRION PULL's count going. Who has gone into
    the water is the GM's to say (`bestiary/wrackclaw.md`), so it is read out,
    and the rest of the card still happens."""
    return [ReadOut(m.group(1))]


# -- grants ------------------------------------------------------------

@rule(rf'^(?:you\s+)?gains?\s+((?:{STATUS_RE})(?:[\s,]+(?:and\s+)?(?:{STATUS_RE})(?:\s+\d+|\s+twice)?)*(?:\s+\d+|\s+twice)?)')
def _r_gain_self(m):
    return _grants(SELF, m.group(1))


@rule(rf'^(you|the defender|defender|the attacker|attacker|target ally in your position|target ally|target enemy|all allies|target)\s+gains?\s+((?:{STATUS_RE})(?:[\s,]+(?:and\s+)?(?:{STATUS_RE})(?:\s+\d+|\s+twice)?)*(?:\s+\d+|\s+twice)?)')
def _r_gain_other(m):
    who = _who(m.group(1))
    return _grants(who, m.group(2)) if who else None


@rule(rf'^give (any target|target ally)\s+({STATUS_RE})')
def _r_give(m):
    who = _who(m.group(1))
    return [Grant(who, m.group(2).lower())] if who else None


class TempHP(Op):
    """`rules/card-glossary.md`, Temporary HP. It stacks."""

    def __init__(self, target, n):
        self.target, self.n = target, n

    def apply(self, ctx):
        for who in ctx.resolve(self.target, 'Give temporary HP to'):
            who.temp_hp += self.n
            ctx.log(f'  {who.name} gains {self.n} temporary HP.')


@rule(r'^(?:you\s+)?gains?\s+(\d+)\s+temporary HP')
def _r_temp_hp(m):
    return [TempHP(SELF, int(m.group(1)))]


# -- healing and HP ----------------------------------------------------

@rule(r'^(?:you and all allies|your party|all allies)\s+heals?\s+(\d+)(?:\s*HP)?')
def _r_heal_party(m):
    return [Heal(PARTY, int(m.group(1)))]


@rule(r'^target ally(?: in your position)?\s+heals?\s+(\d+)(?:\s*HP)?')
def _r_heal_ally(m):
    return [Heal(ALLY, int(m.group(1)))]


@rule(r'^heals?\s+(\d+)(?:\s*HP)?')
def _r_heal_self(m):
    return [Heal(INHERIT, int(m.group(1)))]


@rule(r'^pay\s+(\d+)\s*HP')
def _r_pay(m):
    return [PayHP(int(m.group(1)))]


@rule(r'^lose\s+(\d+)\s*HP')
def _r_lose(m):
    return [PayHP(int(m.group(1)), is_cost=False)]


@rule(r'^lifesteal')
def _r_lifesteal(m):
    return [Lifesteal()]


# -- damage ------------------------------------------------------------

@rule(r'^deal\s+(\d+)\s+(unpreventable\s+)?damage to (?:the\s+)?(attacker|defender)'
      r'(,\s*unpreventable)?')
def _r_damage(m):
    unp = bool(m.group(2) or m.group(3))
    return [Damage(OPPONENT, int(m.group(1)), unpreventable=unp)]


@rule(r'^deal\s+(\d+)\s+unpreventable damage to (?:any enemy|target enemy)')
def _r_damage_any(m):
    return [Damage(ANY, int(m.group(1)), unpreventable=True)]


@rule(r'^counter attack')
def _r_counter(m):
    return [CounterAttack()]


# -- cards -------------------------------------------------------------

@rule(r'^target ally draws?\s+(\d+)')
def _r_draw_ally(m):
    return [Draw(ALLY, int(m.group(1)))]


@rule(r'^(?:and\s+)?draws?\s+(\d+|a|an)(?:\s+cards?)?')
def _r_draw(m):
    n = m.group(1)
    return [Draw(INHERIT, 1 if n.lower() in ('a', 'an') else int(n))]


@rule(r'^(defender|attacker) discards?\s+(\d+) card at random')
def _r_discard_them(m):
    return [Discard(OPPONENT, int(m.group(2)), at_random=True)]


@rule(r'^discard\s+(\d+)(?:\s+random)?(?:\s+cards?)?(?:\s+from your hand)?')
def _r_discard(m):
    return [Discard(SELF, int(m.group(1)))]


@rule(r'^exile\s+(\d+) cards? from your (hand|discard pile)')
def _r_exile(m):
    zone = 'hand' if m.group(2).lower() == 'hand' else 'discard'
    return [Exile(SELF, int(m.group(1)), zone)]


@rule(r'^(?:you and target ally each\s+)?scry\s+(\d+)')
def _r_scry(m):
    return [Scry(SELF, int(m.group(1)))]


# -- movement ----------------------------------------------------------

@rule(r'^move to the (backline|frontline)')
def _r_move_self_to(m):
    from engine import FRONT, BACK
    return [Move(SELF, BACK if m.group(1).lower() == 'backline' else FRONT)]


@rule(r'^move (?:the\s+)?(target|defender|attacker) to (?:the\s+)?(backline|frontline)')
def _r_move_them(m):
    from engine import FRONT, BACK
    who = _who(m.group(1))
    dest = BACK if m.group(2).lower() == 'backline' else FRONT
    return [Move(who, dest)] if who else None


@rule(r'^(?:pull (?:the )?(defender|attacker) to|(?:the )?(defender|attacker) moves to) '
      r'(?:the\s+)?frontline')
def _r_pull(m):
    from engine import FRONT
    return [Move(OPPONENT, FRONT)]


@rule(r'^you may change positions?')
def _r_may_move(m):
    return [Move(SELF, optional=True)]


@rule(r'^you and (?:the\s+)?(?:defender|attacker) both move positions?')
def _r_both_move(m):
    return [Move(SELF), Move(OPPONENT)]


@rule(r'^you and the (?:defender|attacker) move into frontline')
def _r_both_front(m):
    from engine import FRONT
    return [Move(SELF, FRONT), Move(OPPONENT, FRONT)]


# -- initiative --------------------------------------------------------

@rule(r'^apply initiative shift\s+([+-]?\d+) to '
      r'(yourself|an ally|target ally|all allies|the attacker|attacker|defender|the defender|any target|them)')
def _r_shift(m):
    who = _who(m.group(2))
    return [Shift(who, int(m.group(1)))] if who else None


# -- stats and buff removal -------------------------------------------

@rule(r'^(?:the )?(target|defender|attacker) loses 1 (mind|body|soul) this combat')
def _r_statloss(m):
    who = _who(m.group(1))
    return [StatLoss(who, m.group(2).lower())] if who else None


@rule(r'^remove every positive status effect from the (defender|attacker)')
def _r_strip_all(m):
    return [Strip(OPPONENT, 'all')]


@rule(r'^(?:remove one positive status effect of your choice from each enemy'
      r'|all enemies lose one positive status effect of your choice)')
def _r_strip_each(m):
    return [Strip(ALL_ENEMIES, 'one')]


@rule(r"^steal one positive status effect of your choice that the (?:defender|attacker) "
      r"currently has\s*[—-]+\s*it'?s removed from them, not just copied")
def _r_steal(m):
    return [Strip(OPPONENT, 'one', steal=True)]


@rule(r'^take 1 stack of a positive status effect the defender has\.?\s*it moves to you')
def _r_steal_stack(m):
    return [Strip(OPPONENT, 'one', steal=True)]


# ---- gates -------------------------------------------------------------

GATES = [
    (re.compile(r'^only on a clean win\s*[—-]*\s*(?:not a tie)?[.,]?\s*', re.I),
     lambda ctx: ctx.outcome == 'attacker wins', 'clean win only'),
    (re.compile(r'^on a clean win only[.,]?\s*', re.I),
     lambda ctx: ctx.outcome == 'attacker wins', 'clean win only'),
    (re.compile(r'^on a clean win,\s*', re.I),
     lambda ctx: ctx.outcome == 'attacker wins', 'clean win only'),
    (re.compile(r'^only on a tie[.,]?\s*', re.I),
     lambda ctx: ctx.outcome == 'tie', 'tie only'),
    (re.compile(r'^if your HP is (\d+) or less,\s*', re.I),
     None, 'HP threshold'),
    # Before the roll there is no damage to look at, so in the pre phase
    # this reads as "this attack is landing" — which on a win or a tie it
    # is. After the roll it reads literally.
    (re.compile(r'^if this attack deals damage,\s*', re.I),
     lambda ctx: (ctx.outcome in ('attacker wins', 'tie') if getattr(ctx, 'phase', 'post') == 'pre'
                  else ctx.damage_dealt > 0), 'damage dealt'),
    (re.compile(r'^if target ally\'s HP is (\d+) or less,\s*', re.I),
     None, 'ally HP threshold'),
    # MEASURE (`campaign/chris.md`). Three things have to be true and the
    # third is the one that bites: there must *be* a card you played last
    # turn. A turn spent moving, Staggered, or in cover played none, and a
    # card played to defend was played on someone else's turn — see
    # `engine.Combatant.last_color`. So the rotation has to be kept up
    # rather than merely started.
    # Flow (`rules/card-glossary.md`, 2026-10-05): the last card you
    # revealed, attacking or defending, is a different colour from this one.
    (re.compile(r'^(?:cadence|flow):\s*', re.I),
     lambda ctx: (getattr(ctx.actor, 'flow_prev', None) is not None
                  and ctx.card is not None
                  and ctx.actor.flow_prev != ctx.card.color),
     'flow'),
    (re.compile(r'^if the card you played last turn was a different '
                r'colou?r than this one,\s*', re.I),
     lambda ctx: (getattr(ctx.actor, 'last_color', None) is not None
                  and ctx.card is not None
                  and ctx.actor.last_color != ctx.card.color),
     'the colour changed'),
]

SEP = re.compile(r'^\s*(?:[.,;]|\s+and\b|\s+then\b)+\s*', re.I)


def compile_half(text, other=None, name=None):
    """Prose to ops, or None when any part of it is not understood.

    `other` is the card's *other* half, needed only by a half that points at
    it — KILLSWITCH's defence half is the words "Same choice." and nothing
    else. `name` is the card's own name, which an Ongoing Effect needs
    because the card on the table *is* the effect, so the thing has to be
    called something. Callers that have the card pass both
    (`engine.compiled`); callers compiling a fragment pass neither, and a
    back-reference with nothing to point at narrates, which is the right
    answer.
    """
    if not text:
        return None
    s = ' '.join(text.split()).strip()
    if s.lower() in ('none.', 'none', ''):
        return None

    # "Same choice." — the half is the other half. Compiled without an
    # `other` of its own so a pair of halves that each point at the other
    # cannot loop.
    if re.fullmatch(r'same(?: as)?(?: the)? (?:choice|effect)\.?'
                    r'|as (?:the )?(?:attack )?effect\.?', s, re.I):
        return compile_half(other, name=name) if other else None

    # A trailing gate reads the same as a leading one (FORGET puts it last).
    trailing = re.search(
        r'\.\s*((?:only on a clean win\s*[—-]*\s*not a tie|on a clean win only)\.?)$',
        s, re.I)
    if trailing:
        s = s[:trailing.start()] + '.'
        s = trailing.group(1) + ' ' + s

    # Anchored wraps everything after it.
    m = re.match(r'^anchored\s*[—-]+\s*(.+)$', s, re.I)
    if m:
        # "at the start of each of your turns" restates Anchored's own
        # definition; the op already fires then.
        body = re.sub(r'(?:,\s*)?at the start of each of your turns[,]?\s*',
                      '', m.group(1), flags=re.I).strip()
        inner = compile_half(body)
        if inner and len(inner) == 1 and isinstance(inner[0], Reaction):
            # "Anchored — the next time X happens, ..." is not something
            # that fires at the start of each turn. It is a reaction that
            # Anchored keeps alive while you hold position, so it is
            # installed once and dies on movement like any other Anchored.
            inner[0].breaks_on_move = True
            inner[0].text = f'Anchored — {inner[0].text}'
            return inner
        return [Anchored(inner, body)] if inner else None

    gate = None
    gate_subject = None
    for pattern, test, label in GATES:
        g = pattern.match(s)
        if g:
            s = s[g.end():]
            if test is None:
                n = int(g.group(1))
                who = 'ally' if 'ally' in label else 'self'
                def _hp_at_most(ctx, n=n, who=who):
                    # No ally on the field means no ally to measure, and
                    # the gated clause has nothing to fire on.
                    subject = ctx.resolve(ALLY) if who == 'ally' else [ctx.actor]
                    return bool(subject) and subject[0].hp <= n
                test = _hp_at_most
            gate = (test, label)
            if 'ally' in label:
                gate_subject = ALLY
            break

    ops = []
    while s:
        sep = SEP.match(s)
        if sep and sep.end():
            s = s[sep.end():]
            if not s:
                break
        for pattern, fn in MENU_RULES + RULES:
            m = pattern.match(s)
            if not m:
                continue
            built = fn(m)
            if built is None:
                continue
            ops.extend(built)
            s = s[m.end():]
            break
        else:
            return None

    if not ops:
        return None

    subject = gate_subject or SELF
    for op in ops:
        target = getattr(op, 'target', None)
        if target == INHERIT:
            op.target = subject
        elif target in (SELF, OPPONENT, ALLY, ALL_ALLIES, ALL_ENEMIES, PARTY, ANY):
            subject = target

    # Last, so the sentences that reach backwards see the ops in the shape
    # the rest of this function left them in.
    ops = _resolve_durations(ops, name)
    if not ops:
        return None

    if gate:
        return [Gated(gate[0], ops, gate[1])]
    return ops


# -- second pass: shapes the first pass left narrated --------------------

@rule(r'^(?:apply\s+)?initiative shift\s+([+-]?\d+) to '
      r'(yourself|an ally|all allies|the attacker|attacker|defender|the defender|any target|them)')
def _r_shift2(m):
    who = _who(m.group(2))
    return [Shift(who, int(m.group(1)))] if who else None


@rule(r'^(?:move|push) (?:the\s+)?(target|defender|attacker|any target) to '
      r'(?:the\s+)?(backline|other position|position of your choice)')
def _r_push(m):
    """"To the backline" is a destination. "The other position" is a flip,
    which is not the same thing when they are already in the Backline."""
    from engine import BACK
    who = _who(m.group(1))
    if not who:
        return None
    dest = BACK if m.group(2).lower() == 'backline' else None
    return [Move(who, dest)]


@rule(r'^move self to any position')
def _r_move_any(m):
    return [Move(SELF, optional=True)]


@rule(r'^all enemies must move to backline if possible')
def _r_repel(m):
    from engine import BACK
    return [Move(ALL_ENEMIES, BACK)]


@rule(r'^add (\d+) exhaust cards? to your hand')
def _r_exhaust(m):
    return [AddStatusCard(SELF, 'Exhaust', int(m.group(1)), where='hand')]


@rule(r"^add (\d+) wound to the bottom of (?:the\s+)?(defender|attacker)'?s? deck")
def _r_wound(m):
    return [AddStatusCard(OPPONENT, 'Wound', int(m.group(1)))]


@rule(r"^shuffle (\d+) wounds? into (?:the\s+)?(defender|attacker)'?s? deck")
def _r_wound_shuffle(m):
    """JAGGED RAPIER (Barracuda's crew, 2026-11-15)."""
    return [AddStatusCard(OPPONENT, 'Wound', int(m.group(1)), where='shuffle')]


@rule(r"^add (\d+) wounds? to (?:the\s+)?(defender|attacker)'?s? hand")
def _r_wound_hand(m):
    """FLAY (Barracuda, 2026-11-15): straight into the hand."""
    return [AddStatusCard(OPPONENT, 'Wound', int(m.group(1)), where='hand')]


@rule(r"^remove all wounds (?:from target ally'?s? hand and discard pile|"
      r"in your hand and discard pile)")
def _r_dewound(m):
    return [RemoveStatusCards(ALLY if 'target ally' in m.group(0).lower() else SELF)]


@rule(r"^(?:they\s+)?heals?\s+(\d+)\s*HP")
def _r_heal_they(m):
    return [Heal(INHERIT, int(m.group(1)))]


@rule(r'^heal\s+(\d+)\s*[x×]\s*your (soul|body|mind)')
def _r_heal_stat(m):
    return [HealByStat(SELF, m.group(2).lower(), int(m.group(1)))]


@rule(r'^target collapsed ally heals?\s+(\d+)(?:\s*HP)?')
def _r_heal_collapsed(m):
    return [Heal(ALLY, int(m.group(1)))]


@rule(r"^(?:look at the (defender|attacker)'?s hand|(defender|attacker) reveals hand)")
def _r_reveal(m):
    return [Reveal(OPPONENT)]


@rule(r"^exile the (?:defender|attacker)'?s card until end of combat")
def _r_forget(m):
    return [ExileCardInPlay()]


# -- third pass: the cheap tail ------------------------------------------

@rule(rf'^(?:and\s+)?(?:they\s+)?gains?\s+((?:{STATUS_RE})(?:[\s,]+(?:and\s+)?(?:{STATUS_RE})(?:\s+\d+|\s+twice)?)*(?:\s+\d+|\s+twice)?)')
def _r_gain_inherit(m):
    return [Grant(INHERIT, s_, n) for s_, n in (_statuses(m.group(1)) or [])] or None


@rule(rf'^all allies in your position gains?\s+({STATUS_RE})')
def _r_gain_here(m):
    return [Grant(ALLIES_HERE, m.group(1).lower())]


@rule(rf'^apply ({STATUS_RE}) to all (?:frontline enemies|enemies in the frontline), and to yourself')
def _r_smokescreen(m):
    return [Grant(FRONT_ENEMIES, m.group(1).lower()), Grant(SELF, m.group(1).lower())]


@rule(rf'^apply ({STATUS_RE}) to (any target|target ally|all allies)')
def _r_apply_to(m):
    who = _who(m.group(2))
    return [Grant(who, m.group(1).lower())] if who else None


@rule(r'^deal\s+(\d+)\s+unpreventable damage to a random enemy other than the defender')
def _r_splash(m):
    return [Damage(OTHER_ENEMY, int(m.group(1)), unpreventable=True)]


@rule(r'^(?:and\s+)?may change positions?')
def _r_may_move_inherit(m):
    return [Move(INHERIT, optional=True)]


@rule(r'^all allies may change positions?')
def _r_allies_may_move(m):
    return [Move(ALL_ALLIES, optional=True)]


@rule(r'^you and target ally each scry\s+(\d+)')
def _r_pair_scry(m):
    return [Scry(SELF_AND_ALLY, int(m.group(1)))]


@rule(r'^(?:each\s+)?draws?\s+(\d+)')
def _r_pair_draw(m):
    return [Draw(INHERIT, int(m.group(1)))]


@rule(r'^rushdown')
def _r_rushdown(m):
    return [Rushdown()]


@rule(r'^return this card to your hand')
def _r_return(m):
    return [ReturnToHand()]


@rule(r'^move with them')
def _r_move_along(m):
    return [Move(SELF)]


@rule(r'^if this is a tie, deal\s+(\d+) instead')
def _r_tie_instead(m):
    """DEAD HEAT: the tie branch replaces the flat damage above it rather
    than adding to it, so it undoes the difference."""
    return [Gated(lambda ctx: ctx.outcome == 'tie',
                  [Damage(OPPONENT, int(m.group(1)) - 2, unpreventable=False)],
                  'tie tops it up')]


# -- modal cards: a menu where only the chosen branch runs ---------------

def _branches(text, sep=r',\s*or\s+|\s+or\s+|,\s*'):
    """Split a menu into branches, compiling each. All or nothing: a menu
    with one unreadable option is not a menu this can offer."""
    parts = [p.strip().rstrip('.') for p in re.split(sep, text) if p.strip()]
    out, labels = [], []
    for part in parts:
        ops = compile_half(part)
        if ops is None:
            return None, None
        out.append(ops)
        labels.append(part)
    return (out, labels) if len(out) > 1 else (None, None)


@menu(r'^choose one for target ally\s*[—-]+\s*(.+?)\.?$')
def _r_channel(m):
    """CHANNEL — the menu is for the ally, so each branch is read as theirs."""
    body = m.group(1)
    parts = [p.strip() for p in re.split(r',\s*or\s+|,\s*', body) if p.strip()]
    branches, labels = [], []
    for part in parts:
        ops = compile_half(part)
        if ops is None:
            return None
        for op in ops:
            if getattr(op, 'target', None) in (SELF, INHERIT):
                op.target = ALLY
        branches.append(ops)
        labels.append(part)
    return [Choose(branches, labels)] if len(branches) > 1 else None


@menu(r'^scry 1, gain ward, or apply weak to any target')
def _r_still_point(m):
    return [Choose([[Scry(SELF, 1)], [Grant(SELF, 'ward')], [Grant(ANY, 'weak')]],
                   ['Scry 1', 'gain Ward', 'apply Weak to any target'])]


@menu(r'^apply initiative shift \+1 to yourself, or -1 to the attacker \(choose\)')
def _r_hasten(m):
    return [Choose([[Shift(SELF, 1)], [Shift(OPPONENT, -1)]],
                   ['Initiative Shift +1 to yourself',
                    'Initiative Shift -1 to the attacker'])]


@menu(r'^apply initiative shift -1, -2, or -3 to yourself \(choose\)')
def _r_wait(m):
    return [Choose([[Shift(SELF, -1)], [Shift(SELF, -2)], [Shift(SELF, -3)]],
                   ['-1', '-2', '-3'])]


@menu(r'^you may exile one card from your own hand to give the (?:defender|attacker) '
      r'weak and blind')
def _r_consume_cost(m):
    return [MayPay([Exile(SELF, 1, 'hand')],
                   [Grant(OPPONENT, 'weak'), Grant(OPPONENT, 'blind')],
                   'Exile a card to apply Weak and Blind')]


@menu(rf'^(?:you and (?:all|your) allies|your party) gains?\s+'
      rf'((?:{STATUS_RE})(?:[\s,]+(?:and\s+)?(?:{STATUS_RE}))*)')
def _r_gain_party(m):
    return _grants(PARTY, m.group(1))


@menu(r'^heal\s+(\d+)\s*[x×]\s*your (soul|body|mind)')
def _r_heal_stat_first(m):
    """Read before the plain heal rule, which would otherwise take the
    number and leave the multiplier stranded."""
    return [HealByStat(SELF, m.group(2).lower(), int(m.group(1)))]


# -- deferred: effects that wait on an event ----------------------------

@menu(r'^when you are damaged, (.+?)\.?$')
def _r_on_damaged(m):
    """PAIN IS FUEL, WEATHERED. Inside an Anchored the wrapper has already
    been stripped, so this reads the same either way."""
    inner = compile_half(m.group(1))
    return [Reaction('damaged', inner, f'when damaged — {m.group(1)}')] if inner else None


@menu(r'^this combat, when you are damaged, (.+?)\.?$')
def _r_this_combat_damaged(m):
    inner = compile_half(m.group(1))
    return [Reaction('damaged', inner, f'when damaged — {m.group(1)}')] if inner else None


@menu(r'^if you are attacked again before your next turn, (.+?)\.?$')
def _r_on_attacked(m):
    inner = compile_half(m.group(1))
    if inner is None:
        return None
    return [Reaction('attacked', inner, f'if attacked again — {m.group(1)}',
                     expires='owner_next_turn', uses=1)]


@menu(r'^when you are attacked before your next turn, draw 1 card before '
      r'defending\.? activates multiple times\.?$')
def _r_anticipate(m):
    return [Reaction('attacked', [Draw(SELF, 1)],
                     'draws before defending', expires='owner_next_turn')]


@menu(r'^plant a seed at your current position\.? the next time you begin your '
      r'turn at this position, (.+?)\.?$')
def _r_seed(m):
    inner = compile_half(m.group(1))
    if inner is None:
        return None
    return [Reaction('turn_start', inner, f'seeded here — {m.group(1)}',
                     uses=1, here=True)]


# -- deferred: restrictions the engine asks about ------------------------

@menu(r'^name a color\.? the (?:defender|attacker) cannot play that color on '
      r'their next reveal')
def _r_axiom(m):
    from engine import NO_COLOR
    return [Restrict(NO_COLOR, OPPONENT, 'cannot play {color} on their next reveal',
                     uses=1, data={'color': 'choose'})]


@menu(r'^the (?:defender|attacker) cannot play the color they just played on '
      r'their next reveal')
def _r_pressure(m):
    from engine import NO_COLOR
    return [Restrict(NO_COLOR, OPPONENT, 'cannot play {color} on their next reveal',
                     uses=1, data={'color': 'just_played'})]


@menu(r'^each time the (?:defender|attacker) changes position before your '
      r'next turn, they take (\d+) damage')
def _r_think_twice(m):
    from engine import MOVE_COSTS
    n = int(m.group(1))
    return [Restrict(MOVE_COSTS, OPPONENT, f'moving costs {n}',
                     data={'damage': n, 'who': 'actor'})]


@menu(r'^neither you nor the (?:defender|attacker) may change position until '
      r'your next turn')
def _r_corner(m):
    from engine import NO_MOVE
    return [Restrict(NO_MOVE, SELF, 'pinned in place'),
            Restrict(NO_MOVE, OPPONENT, 'pinned in place')]


@menu(r'^(?:the )?(?:target|defender|attacker) cannot attack or be attacked until your next turn')
def _r_partition(m):
    from engine import NO_ATTACK, NO_TARGET
    return [Restrict(NO_ATTACK, OPPONENT, 'partitioned — cannot attack'),
            Restrict(NO_TARGET, OPPONENT, 'partitioned — cannot be attacked')]


@menu(r'^(?:defender|attacker) cannot trigger defense effects until their next turn')
def _r_unname(m):
    from engine import NO_DEFENSE_EFFECT
    return [Restrict(NO_DEFENSE_EFFECT, OPPONENT, 'Defense Effects silenced')]


@menu(r'^(?:the defender|the attacker|enemy|target) must (?:target|attack) you (?:again )?'
      r'(?:on their next turn|if able on their next turn)(?: if possible)?')
def _r_must_target(m):
    from engine import MUST_TARGET
    return [Restrict(MUST_TARGET, OPPONENT, 'must answer you next turn',
                     uses=1, data={'who': 'actor'})]


@menu(r'^you may ignore the next ability that forces you to move positions')
def _r_grounding(m):
    from engine import IGNORE_FORCED_MOVE
    return [Restrict(IGNORE_FORCED_MOVE, SELF, 'will ignore the next forced move',
                     expires='combat', uses=1)]


@menu(r'^skip your draw step next turn')
def _r_skip_draw(m):
    from engine import SKIP_DRAW
    return [Restrict(SKIP_DRAW, SELF, 'skips their next draw step',
                     expires='combat', uses=1)]


@menu(r'^next attack against you adds 1 wound to the bottom of your deck '
      r'instead of dealing damage')
def _r_rend(m):
    from engine import WOUND_INSTEAD
    return [Restrict(WOUND_INSTEAD, SELF, 'the next hit becomes a Wound',
                     expires='combat', uses=1)]


# -- damage this attack carries -----------------------------------------

@rule(r'^deal \+(\d+) damage this attack')
def _r_flat_bonus(m):
    return [DamageBonus(int(m.group(1)))]


@menu(r'^if (?:the )?(?:target|defender) is (?:in the )?frontline, deal \+d(\d+) additional damage')
def _r_gore(m):
    from engine import FRONT
    return [Gated(lambda ctx: ctx.opponent is not None
                  and ctx.opponent.position == FRONT,
                  [DamageDie(int(m.group(1)))], 'target is Frontline')]


@menu(r'^if you did not reposition last turn, deal \+(\d+) damage')
def _r_plant(m):
    return [Gated(lambda ctx: not getattr(ctx.actor, 'moved_last_turn', False),
                  [DamageBonus(int(m.group(1)))], 'held position last turn')]


@menu(r'^every odd die result explodes.*?\(max (\d+) extra rolls\.?\)')
def _r_gamblers_ruin(m):
    """GAMBLER'S FOLLY. The card's "if this attack deals damage" is stripped
    as a gate before this runs, and in the pre phase that gate reads as
    "this attack is landing"."""
    return [Explode(int(m.group(1)))]


@menu(r'^this attack also deals half its damage, rounded down, to '
      r'(?:every other enemy|all other enemies) in the defender\'s position')
def _r_cleave(m):
    return [Splash(SAME_POSITION_ENEMIES, 0.5, 'down')]


@menu(r'^attack deals half damage \(rounded up\) to an additional enemy')
def _r_chain(m):
    return [Splash(OTHER_ENEMY, 0.5, 'up')]


def _on_wheel(ctx, who, what):
    """Whether this target has a token to move at all.

    An Object never gets one (`campaign/pat.md`, Wild Magic Summoning:
    spirits "never get a token on the initiative wheel"), and neither does
    anything that has already left the fight. An order effect aimed at one
    has nothing to act on, which is a real outcome rather than an error —
    guarded here rather than in the wheel, which is right to treat a token
    it does not hold as a caller mistake.
    """
    wheel = getattr(ctx, 'wheel', None)
    if wheel is None:
        ctx.log(f'  (no wheel in this context — {what} is not applied.)')
        return False
    if who not in wheel.slots:
        ctx.log(f'  {who.name} is not on the wheel — {what} does nothing.')
        return False
    return True


class WheelSwap(Op):
    """PRIORITY: exchange slots in the initiative order."""

    def __init__(self, target):
        self.target = target

    def apply(self, ctx):
        for who in ctx.resolve(self.target, 'Swap with'):
            if not _on_wheel(ctx, who, 'the swap') \
                    or not _on_wheel(ctx, ctx.actor, 'the swap'):
                continue
            ctx.log('  ' + ctx.wheel.swap(ctx.actor, who,
                                          acting=getattr(ctx, 'acting', None)))


class WheelMoveAfter(Op):
    """STARING CONTEST: take your place immediately behind someone."""

    def __init__(self, target):
        self.target = target

    def apply(self, ctx):
        for who in ctx.resolve(self.target, 'Follow'):
            if not _on_wheel(ctx, who, 'the move') \
                    or not _on_wheel(ctx, ctx.actor, 'the move'):
                continue
            ctx.log('  ' + ctx.wheel.move_after(
                ctx.actor, who, acting=getattr(ctx, 'acting', None)))


@menu(r'^swap places with the (?:defender|attacker) in the initiative order')
def _r_priority(m):
    return [WheelSwap(OPPONENT)]


@menu(r'^(?:change your place in the initiative order to immediately follow '
      r'after the (?:defender|attacker)|move yourself to immediately follow '
      r'the (?:defender|attacker) in the initiative order)'
      r'(?:\.? the new order takes effect this cycle)?')
def _r_staring_contest(m):
    return [WheelMoveAfter(OPPONENT)]


class RevealTop(Op):
    """PROFILE: look at the top of your own deck and compare its colour to
    the card the other side just played."""

    def __init__(self, status):
        self.status = status

    def apply(self, ctx):
        if not ctx.actor.deck or ctx.opponent is None:
            return
        top = ctx.actor.deck[-1]
        other = getattr(ctx, 'opponent_card', None)
        if other is None:
            return
        ctx.log(f'  {ctx.actor.name} reveals {top.name} ({top.color}).')
        if top.color == other.color:
            grant(ctx.opponent, self.status, log=ctx.log)
        else:
            ctx.log(f'  no match against {other.color}.')


class TransferHP(Op):
    """SHARED BURDEN's defence half: "Target ally heals up to 5. You lose
    that much HP." Capped at 5 since 2026-11-15 (Drew) — uncapped, it let one
    player pour a whole health bar into another. `cap=None` is the old
    uncapped wording, still read so an old printing runs."""

    def __init__(self, cap=None):
        self.cap = cap

    def apply(self, ctx):
        allies = ctx.resolve(ALLY, 'Give HP to')
        if not allies:
            return
        who = allies[0]
        room = max(0, who.max_hp - who.hp)
        most = max(0, min(room, ctx.actor.hp - 1))
        if self.cap is not None:
            most = min(most, self.cap)
        if most <= 0:
            ctx.log('  nothing to transfer.')
            return
        amount = most
        if ctx.agent is not None and hasattr(ctx.agent, 'choose_amount'):
            amount = ctx.agent.choose_amount(ctx.actor, 0, most,
                                             f'HP to give {who.name}')
        if amount <= 0:
            return
        ctx.actor.pay(amount, log=ctx.log)
        who.heal(amount, log=ctx.log)
        ctx.log(f'  {ctx.actor.name} gives {who.name} {amount} HP.')


class DiscardHandDraw(Op):
    """RELEASE: "You may discard your hand, then draw that many cards." """

    def apply(self, ctx):
        if not ctx.actor.hand:
            return
        if ctx.agent is not None and not ctx.agent.choose_yes_no(
                ctx.actor, f'Discard your hand of {len(ctx.actor.hand)} and redraw'):
            return
        n = len(ctx.actor.hand)
        ctx.actor.discard.extend(ctx.actor.hand)
        ctx.actor.hand.clear()
        ctx.log(f'  {ctx.actor.name} discards {n} and draws again.')
        Draw(SELF, n).apply(ctx)


class EachAllyChooses(Op):
    """RELEASE's defence half: every ally picks for themselves."""

    def __init__(self, branches, labels):
        self.branches, self.labels = branches, labels

    def apply(self, ctx):
        for mate in ctx.resolve(ALL_ALLIES, 'Each ally'):
            i = 0
            if ctx.agent is not None and len(self.branches) > 1:
                pick = ctx.agent.choose_option(mate, list(self.labels),
                                               f'{mate.name} chooses')
                i = self.labels.index(pick) if pick in self.labels else 0
            sub = Context(mate, ctx.opponent, [ctx.actor], ctx.enemies,
                          ctx.card, ctx.outcome, rng=ctx.rng, log=ctx.log,
                          agent=getattr(mate, '_agent', ctx.agent))
            sub.wheel = ctx.wheel
            sub.lots = getattr(ctx, 'lots', None)
            ctx.log(f'  {mate.name}: {self.labels[i]}')
            for op in self.branches[i]:
                op.apply(sub)


class Adjacent(Op):
    """ALIGN: a rider that only pays when the two of you act next to each
    other on the wheel."""

    def __init__(self, ops, label):
        self.ops, self.label = ops, label

    def apply(self, ctx):
        mate = (ctx.resolve(ALLY, 'Align with') or [None])[0]
        if mate is None or ctx.wheel is None:
            return
        # An ally can be an Object — a summoned spirit is on the table and
        # resolves as an ally, but never has a wheel token, so it cannot be
        # adjacent to anything in the order.
        if not _on_wheel(ctx, mate, self.label) \
                or not _on_wheel(ctx, ctx.actor, self.label):
            return
        if ctx.wheel.adjacent(ctx.actor, mate):
            ctx.log(f'  {ctx.actor.name} and {mate.name} act side by side.')
            for op in self.ops:
                op.apply(ctx)
        else:
            ctx.log(f'  ({self.label} — not adjacent.)')


class Check(Op):
    """`rules/resolution.md`: 2d10 + stat, meet or beat the DC."""

    def __init__(self, dc, stat, ops, label):
        self.dc, self.stat, self.ops, self.label = dc, stat, ops, label

    def apply(self, ctx):
        rng = ctx.rng or ctx.actor.rng
        roll = rng.randint(1, 10) + rng.randint(1, 10) + ctx.actor.stat(self.stat)
        ok = roll >= self.dc
        ctx.log(f'  {ctx.actor.name} rolls {roll} against DC {self.dc} '
                f'({self.stat.title()}) — {"success" if ok else "failure"}.')
        if ok:
            for op in self.ops:
                op.apply(ctx)


class OpponentCheck(Op):
    """A check the other side of the exchange makes, with something done to
    them on a failure. `Check` above is the actor reading something; this is
    the actor making somebody else try (OUT OF MIND)."""

    def __init__(self, dc, stat, ops, label):
        self.dc, self.stat, self.ops, self.label = dc, stat, ops, label

    def apply(self, ctx):
        who = ctx.opponent
        if who is None:
            return
        rng = ctx.rng or ctx.actor.rng
        roll = rng.randint(1, 10) + rng.randint(1, 10) + who.stat(self.stat)
        ok = roll >= self.dc
        ctx.log(f'  {who.name} rolls {roll} against DC {self.dc} '
                f'({self.stat.title()}, {self.label}) — '
                f'{"success" if ok else "failure"}.')
        if not ok:
            for op in self.ops:
                op.apply(ctx)


class LoseTrack(Op):
    """OUT OF MIND: the opponent cannot attack the actor until they spend an
    Action finding them again. Lasts the fight; finding it is what ends it
    (`play.take_turn`)."""

    def apply(self, ctx):
        from engine import LOST_TRACK, Pending
        who = ctx.opponent
        if who is None or who.restriction(LOST_TRACK, who=ctx.actor):
            return
        who.add_pending(Pending(
            'restriction', owner=ctx.actor, expires='combat', kind=LOST_TRACK,
            data={'who': ctx.actor},
            text=f'has lost track of {ctx.actor.name}'), log=ctx.log)


class RevealStats(Op):
    """What a successful STUDY or MEASURE buys. Stats are the deck's colour
    split, so this is more than trivia (`rules/cards.md`, Enemy decks).

    **And it is the one legitimate way past the information rule.** An
    agent may not read a stat line (`agents.Knowledge`); it infers the
    colour split slowly, by watching cards come out. This card hands it
    over at a stroke — which is the whole point of the card, and until now
    the op printed the numbers to the log and nothing read them, so MEASURE
    and STUDY were paying out into the void.

    The whole team learns it, not just the reader. At a table the number
    gets said out loud, and a party that cannot pass it along is a party
    playing a different card.
    """

    def __init__(self, target):
        self.target = target

    def apply(self, ctx):
        import engine
        for who in ctx.resolve(self.target, 'Read'):
            ctx.log(f'  {who.name}: Body {who.body} / Mind {who.mind} / '
                    f'Soul {who.soul} — so {who.body} Red, {who.mind} Blue, '
                    f'{who.soul} Green.')
            split = {'RED': who.body, 'BLUE': who.mind, 'GREEN': who.soul}
            told = 0
            for c in engine.table():
                if c.team != ctx.actor.team or c.is_object:
                    continue
                known = getattr(getattr(c, '_agent', None), 'known', None)
                if known is not None:
                    known.learn_stats(who.name, split)
                    told += 1
            if told > 1:
                ctx.log(f'  — and {ctx.actor.name} tells the rest of the party.')


@menu(r'^the next time you attack the (?:defender|attacker), deal double damage')
def _r_called_shot(m):
    return [StandingMod(mult=2, on_defender=True, uses=1,
                        text='double damage against this target, once')]


@menu(r'^discard a card, gain \+(\d+) damage with that color the rest of combat')
def _r_attune(m):
    return [AttuneMod(int(m.group(1)))]


@menu(r'^your attacks deal \+(\d+) damage')
def _r_climb_bonus(m):
    """CLIMB's Anchored rider. `rules/card-glossary.md` says an Anchored
    benefit triggers at the start of each of your turns, so this grants one
    attack's worth of bonus per turn held rather than a permanent one."""
    return [StandingMod(bonus=int(m.group(1)), uses=1,
                        text=f'+{m.group(1)} damage on this turn\'s attack')]


@menu(r'^anchored\s*[—-]+\s*(.+)$')
def _r_anchored_midway(m):
    """CLIMB reads "Move to the Backline. Anchored — ...", so Anchored is
    not always the first word of a half. It still wraps everything after
    it."""
    body = re.sub(r'(?:,\s*)?at the start of each of your turns[,]?\s*', '',
                  m.group(1), flags=re.I).strip()
    inner = compile_half(body)
    if inner and len(inner) == 1 and isinstance(inner[0], Reaction):
        inner[0].breaks_on_move = True
        inner[0].text = f'Anchored — {inner[0].text}'
        return inner
    return [Anchored(inner, body)] if inner else None


@menu(r'^(?:when|the next time) an ally passes through your position in the '
      r'initiative order, (.+?)\.?$')
def _r_slipstream(m):
    """SLIPSTREAM. "Passes through your position" is the ring motion — an
    ally slid over your slot by an Initiative Shift — not the marker
    arriving at you. Drew's reading, 2026-09-18.

    "When", not "the next time", so it pays every time it happens for as
    long as the Anchored holds. The wrapper supplies the limit: hold
    position and keep collecting, move and it is over.
    """
    inner = compile_half(m.group(1))
    if inner is None:
        return None
    return [Reaction('passed', inner,
                     f'when an ally is shifted through your slot — {m.group(1)}')]


# -- the seated singles --------------------------------------------------

@menu(r'^scry (\d+)\. if they share a color, (.+?)\.?$')
def _r_matched_pair(m):
    inner = compile_half(m.group(2))
    if inner is None:
        return None
    n = int(m.group(1))
    return [Scry(SELF, n),
            Gated(lambda ctx: len(ctx.scried) == n
                  and len({c.color for c in ctx.scried}) == 1,
                  inner, 'the two shared a colour')]


@menu(r'^scry (\d+)\. if you bottom both, (.+?)\.?$')
def _r_understanding(m):
    inner = compile_half(m.group(2))
    if inner is None:
        return None
    return [Scry(SELF, int(m.group(1))),
            Gated(lambda ctx: len(ctx.scry_bottomed) == 2,
                  inner, 'both went to the bottom')]


@menu(rf'^scry (\d+), then you may reveal the top card of your deck\. if it '
      rf"matches the (?:defender|attacker)'s card color, they gain ({STATUS_RE})")
def _r_profile(m):
    return [Scry(SELF, int(m.group(1))), RevealTop(m.group(2).lower())]


@menu(rf'^target ally in your position gains ({STATUS_RE})\. if they also act '
      rf'next to you in the initiative order, you gain ({STATUS_RE}) too')
def _r_align(m):
    return [Grant(ALLY, m.group(1).lower()),
            Adjacent([Grant(SELF, m.group(2).lower())], 'the rider')]


@menu(r'^you may discard your hand, then draw that many cards')
def _r_release(m):
    return [DiscardHandDraw()]


@menu(r'^all allies may move position or gain initiative shift \+(\d+)')
def _r_release_def(m):
    return [EachAllyChooses(
        [[Move(SELF, optional=False)], [Shift(SELF, int(m.group(1)))]],
        ['move position', f'Initiative Shift +{m.group(1)}'])]


@menu(r'^choose an amount\. target ally gains that much HP and you lose that '
      r'much HP')
def _r_shared_burden(m):
    return [TransferHP()]


@menu(r'^target ally heals up to (\d+)\. you (?:pay|lose) that much HP')
def _r_shared_burden_capped(m):
    return [TransferHP(cap=int(m.group(1)))]


class DiscardUpToDraw(Op):
    """STUDY: "Discard up to 2 cards, then draw that many." The agent
    always takes the full number its hand allows."""

    def __init__(self, n):
        self.n = n

    def apply(self, ctx):
        k = min(self.n, len(ctx.actor.hand))
        if k <= 0:
            return
        Discard(SELF, k).apply(ctx)
        Draw(SELF, k).apply(ctx)


@menu(r'^discard up to (\d+)(?: cards?)?, then draw that many')
def _r_discard_up_to(m):
    return [DiscardUpToDraw(int(m.group(1)))]


@menu(r'^pull (?:the )?(defender|attacker) to (?:the )?frontline\. '
      r'if (?:they were already there|defender is already in frontline), '
      r'(.+?)(?: instead)?\.?$')
def _r_pull_or_else(m):
    """PULL (2026-11-15): the pull, or — against someone already on the
    Frontline — the rider instead. Checked before the move, so the rider
    reads where they stood when the card landed."""
    from engine import FRONT
    inner = compile_half(m.group(2))
    if not inner:
        return None
    return [Gated(lambda ctx: ctx.opponent is not None
                  and ctx.opponent.position == FRONT,
                  inner, 'not already Frontline'),
            Move(OPPONENT, FRONT)]


@menu(r'^make a DC (\d+) (mind|body|soul)/\w+ check\. on a success, '
      r'the (?:attacker|defender) reveals their stats')
def _r_study(m):
    return [Check(int(m.group(1)), m.group(2).lower(),
                  [RevealStats(OPPONENT)], 'the read')]


_DIFFICULTY = r'(?:easy|normal|hard|extreme)\s*\((\d+)\)'


@menu(rf'^(?:the\s+)?defender makes an? {_DIFFICULTY} (mind|body|soul)/\w+ check\. '
      r'on a failure, they cannot attack you until they spend an action '
      r'finding you again')
def _r_out_of_mind(m):
    return [OpponentCheck(int(m.group(1)), m.group(2).lower(), [LoseTrack()],
                          'keeping track')]


@rule(rf"^(?:every enemy|all enemies) in the defender's position gains?\s+({STATUS_RE})")
def _r_defender_position(m):
    return [Grant(DEFENDER_POSITION, m.group(1).lower())]


class StandingMod(Op):
    """A damage modifier that outlives this exchange.

    CALLED SHOT keys on a target, ATTUNE on a colour, CLIMB on neither.
    """

    def __init__(self, bonus=0, mult=1, color=None, on_defender=False,
                 uses=None, text='a standing bonus'):
        self.bonus, self.mult, self.color = bonus, mult, color
        self.on_defender, self.uses, self.text = on_defender, uses, text

    def apply(self, ctx):
        ctx.actor.standing_mods.append({
            'bonus': self.bonus, 'mult': self.mult, 'color': self.color,
            'target': ctx.opponent if self.on_defender else None,
            'uses': self.uses, 'text': self.text})
        ctx.log(f'  {ctx.actor.name}: {self.text}.')


class AttuneMod(Op):
    """ATTUNE: "Discard a card, gain +2 damage with that color the rest of
    combat." The colour is whatever was discarded, so the discard has to
    happen first and be looked at."""

    def __init__(self, amount):
        self.amount = amount

    def apply(self, ctx):
        if not ctx.actor.hand:
            ctx.log('  nothing to discard.')
            return
        rng = ctx.rng or ctx.actor.rng
        card = rng.choice(ctx.actor.hand)
        if ctx.agent is not None and hasattr(ctx.agent, 'choose_option'):
            names = [c.name for c in ctx.actor.hand]
            pick = ctx.agent.choose_option(ctx.actor, names, 'Discard which')
            card = next((c for c in ctx.actor.hand if c.name == pick), card)
        ctx.actor.hand.remove(card)
        ctx.actor.discard.append(card)
        ctx.actor.standing_mods.append({
            'bonus': self.amount, 'mult': 1, 'color': card.color,
            'target': None, 'uses': None,
            'text': f'+{self.amount} damage with {card.color}'})
        ctx.log(f'  {ctx.actor.name} discards {card.name} — '
                f'+{self.amount} damage with {card.color} for the fight.')


# ---- stances, durations, and the two sentences that reach backwards ----
#
# Most card prose is things that happen. Three shapes are not: a sentence
# that sets how long the clause before it lasts, a sentence that says
# replaying the card replaces rather than stacks, and a half that is just a
# pointer at the other half. All three are resolved at compile time and
# none of them survives into the ops the engine runs.


class UntilEndOfCombat(Op):
    """Compile-time marker for "Lasts until the end of combat."

    Never runs. `_resolve_durations` consumes it and sets the duration on
    whatever preceded it — CLIMB and KILLSWITCH both say "your attacks deal
    +2 damage" and differ only in this sentence, so it has to be able to
    reach back and change what it follows.
    """

    def apply(self, ctx):          # pragma: no cover - unreachable
        raise AssertionError('a duration marker reached the engine')


class Ongoing(Op):
    """Compile-time marker for a card that opens "Ongoing — ...".

    `rules/combat.md`, Ongoing Effects: the card "remains face up in front
    of the player after use. The effect persists until its stated condition
    is met, at which point the card is discarded." So the word does two
    jobs at once — it sets the duration (the fight, unless the card names an
    earlier condition) and it says where the card physically is, which is
    not the discard pile and therefore not the next reshuffle either
    (`rules/card-glossary.md`, status-effect tokens).

    Consumed by `_resolve_durations`, which wraps everything else in a
    Stance.
    """

    def apply(self, ctx):          # pragma: no cover - unreachable
        raise AssertionError('an ongoing marker reached the engine')


class EndsOnColourRepeat(Op):
    """Compile-time marker for "Playing the same colour 2 attacks in a row
    ends it." Consumed by `_resolve_durations`, which sets the flag on the
    Stance in the same half."""

    def apply(self, ctx):          # pragma: no cover - unreachable
        raise AssertionError('a stance-ending marker reached the engine')


class Stance(Op):
    """A choice that stays up for the fight and replaces itself.

    KILLSWITCH (`campaign/chris.md`): "Lasts until the end of combat.
    Playing KILLSWITCH again replaces your current choice rather than adding
    to it. Playing the same colour 2 attacks in a row ends it."
    A killswitch flips; it does not accumulate. Without the second
    sentence the card is a stacking buff, so the engine has to be able to
    take back what the card granted last time — and only that much. Armour
    that arrived from somewhere else is not KILLSWITCH's to remove.

    So rather than assuming what the branches do, this watches: it records
    what changed while the chosen branch ran, and undoes exactly that the
    next time the same card is played. A branch that granted nothing takes
    nothing back.
    """

    def __init__(self, key, ops, ends_on_repeat=False):
        self.key, self.ops = key, ops
        self.ends_on_repeat = ends_on_repeat

    @property
    def phase(self):
        return 'pre' if any(o.phase == 'pre' for o in self.ops) else 'post'

    def run_phase(self, ctx, phase):
        mine = [o for o in self.ops if o.phase == phase]
        if not mine:
            return
        who = ctx.actor
        # A half whose ops straddle both phases would otherwise revoke twice
        # and record the second half of itself as a fresh stance.
        seen = getattr(ctx, 'stances_revoked', None)
        if seen is None:
            seen = ctx.stances_revoked = set()
        if self.key not in seen:
            seen.add(self.key)
            self._revoke(who, who.stances.pop(self.key, None), ctx.log)

        attrs = sorted(set(STATUS_ATTR.values()))
        before_status = {a: getattr(who, a, 0) for a in attrs}
        before_mods = list(who.standing_mods)

        for op in mine:
            op.run_phase(ctx, phase)

        held = who.stances.setdefault(
            self.key, {'status': {}, 'mods': [], 'card': ctx.card,
                       'ends_on_repeat': self.ends_on_repeat})
        # The card itself is the effect: it sits face up until this ends
        # (`rules/combat.md`, Ongoing Effects), so it must not be discarded
        # out of the exchange that played it.
        ctx.stays_in_play = True
        for a in attrs:
            gained = getattr(who, a, 0) - before_status[a]
            if gained > 0:
                held['status'][a] = held['status'].get(a, 0) + gained
        for mod in who.standing_mods:
            if not any(mod is seen_mod for seen_mod in before_mods):
                held['mods'].append(mod)

    def apply(self, ctx):
        self.run_phase(ctx, 'post')

    def _revoke(self, who, held, log):
        _take_back(who, self.key, held, log, 'replaces what it set before')


def _take_back(who, key, held, log, why):
    """Undo exactly what a stance granted, and nothing else, and send the
    card that was holding it to the discard.

    Armour that arrived from another card is not this one's to remove, so
    what comes off is the recorded amount rather than the current total.
    """
    if not held:
        return
    card = held.get('card')
    if card is not None:
        for live in list(getattr(who, 'in_play', [])):
            if live is card:
                who.in_play.remove(live)
                who.discard.append(live)
                break
    gone = []
    for attr, n in held.get('status', {}).items():
        current = getattr(who, attr, 0)
        if current > 0:
            setattr(who, attr, max(0, current - n))
            gone.append(f'{attr.title()} {min(n, current)}')
    for mod in held.get('mods', []):
        for live in list(who.standing_mods):
            if live is mod:
                who.standing_mods.remove(live)
                gone.append(mod.get('text', 'a standing bonus'))
    if gone:
        log(f'  {key} {why} — {", ".join(gone)} ends.')


def end_stances_on_repeat(who, color, log):
    """KILLSWITCH: "Playing the same colour 2 attacks in a row ends it."
    Called by `engine` when an attack repeats the colour of the one before
    it, for the stances that carry the clause — a stance without it is
    untouched.
    """
    for key, held in list(who.stances.items()):
        if not held.get('ends_on_repeat'):
            continue
        who.stances.pop(key, None)
        _take_back(who, key, held, log,
                   f'ends on two {color} attacks running')


def _extend_to_combat(op):
    """Set this op's duration to the end of the fight, or refuse.

    Refusing is the point. An op whose duration this does not know how to
    set makes the whole half narrate, which is the rule everywhere else in
    this module — a stance that silently lasts one turn is a wrong fight
    reported as a right one.
    """
    if isinstance(op, StandingMod):
        op.uses = None
        op.text = re.sub(r" on this turn's attack$", ' for the fight', op.text)
        return True
    if isinstance(op, Grant):
        # Armour and Thorns already run to the end of the fight, so the
        # sentence restates the status rather than changing it.
        return op.status in PERMANENT_STATUSES
    if isinstance(op, Choose):
        return all(all(_extend_to_combat(o) for o in b) for b in op.branches)
    if isinstance(op, Gated):
        return all(_extend_to_combat(o) for o in op.ops)
    return False


def _resolve_durations(ops, name=None):
    """Fold the sentences that are terms rather than events into the ops
    they modify.

    "Ongoing —" says the card sits on the table and runs for the fight.
    "Lasts until the end of combat." says the duration on its own.
    "Playing the same colour 2 attacks in a row ends it." says when
    the ongoing effect stops.

    Returns None — narrate the whole half — when one of them has nothing it
    can apply to, rather than dropping it and running the rest.
    """
    out = []
    ongoing = False
    ends_on_repeat = False
    for op in ops:
        if isinstance(op, Ongoing):
            ongoing = True
            continue
        if isinstance(op, EndsOnColourRepeat):
            ends_on_repeat = True
            continue
        if isinstance(op, UntilEndOfCombat):
            if not out or not all(_extend_to_combat(o) for o in out):
                return None
            continue
        out.append(op)

    if ongoing:
        # An Ongoing Effect runs to the end of the fight unless the card
        # names an earlier condition, so the duration comes with the word.
        if not out or not all(_extend_to_combat(o) for o in out):
            return None
        return [Stance(name or 'this card', out, ends_on_repeat)]
    if ends_on_repeat:
        # "ends it" — there has to be an "it".
        return None
    return out


@rule(r'^lasts until the end of combat')
def _r_until_end_of_combat(m):
    return [UntilEndOfCombat()]


@rule(r'^ongoing\s*[\u2014-]+\s*')
def _r_ongoing(m):
    return [Ongoing()]


@rule(r'^playing the same colou?r \d+ attacks in a row ends it')
def _r_ends_on_repeat(m):
    return [EndsOnColourRepeat()]


@menu(r'^choose one\s*(?:[\u2014-]+|:)\s*([^.]+?)\s*(?=\.|$)')
def _r_choose_one(m):
    """The general modal shape — a menu followed by more sentences, rather
    than a menu that is the whole half. KILLSWITCH is the first of these."""
    branches, labels = _branches(m.group(1))
    return [Choose(branches, labels)] if branches else None


# ---- clauses these three cards needed ---------------------------------


@rule(r'^(?:the\s+)?(?:defender|attacker|target)\s+reveals their stats')
def _r_reveals_stats(m):
    """MEASURE. "The defender" on an attack half and "the attacker" on a
    defence half are the same person — the other side of the exchange — so
    both read as OPPONENT, which is this module's convention throughout
    (see `Context`)."""
    return [RevealStats(OPPONENT)]


@rule(r'^deal \+(\d+) damage(?!\s+this attack)')
def _r_flat_bonus_bare(m):
    """"Deal +2 damage" with no rider, which is how most of the corpus
    writes it. The longer "deal +N damage this attack" is registered above
    and is tried first; the lookahead here says so out loud."""
    return [DamageBonus(int(m.group(1)))]


@rule(r'^if you won this exchange,\s*(.+?)\.?$')
def _r_won_exchange(m):
    """RIPOSTE. Not the same question as "on a clean win" — that gate is
    written from the attacker's side and reads the outcome literally. This
    one is asked by whichever half is speaking, and the defence half of a
    riposte wins the exchange by *not* being hit.

    "again" in "gain Deadly again" says this is a second application of the
    status, which is what running the op a second time already is.
    """
    body = re.sub(r'\s+again$', '', m.group(1).strip().rstrip('.'))
    inner = compile_half(body)
    if inner is None:
        return None
    return [Gated(_won_the_exchange, inner, 'won the exchange')]


def _won_the_exchange(ctx):
    """Did the half's own side win? `ctx.acting` is whose turn it is, which
    is the attacker — so the actor is the attacker exactly when those two
    are the same combatant (`engine._begin`)."""
    acting = getattr(ctx, 'acting', None)
    attacking = acting is None or ctx.actor is acting
    return ctx.outcome == ('attacker wins' if attacking else 'defender wins')


# ---- carried gear that fills in a card --------------------------------
#
# Two of Kevin's cards print no effect of their own: GRIND SHOT's lines are
# whatever round is in the grinder, and SERVE hands over a prepared drink
# and lets the drink do the work. Both read their tables out of
# `campaign/kevin.md` rather than repeating them here, so the markdown
# stays the source of truth and the cells go through this same reader.


def _rounds():
    import cards as cardlib
    global _ROUNDS
    if _ROUNDS is None:
        _ROUNDS = cardlib.load_grinder_rounds()
    return _ROUNDS


def _drinks():
    import cards as cardlib
    global _DRINKS
    if _DRINKS is None:
        _DRINKS = cardlib.load_drinks()
    return _DRINKS


_ROUNDS = None
_DRINKS = None


class AsLoadedRound(Op):
    """GRIND SHOT: "As the loaded round."

    The card has no text of its own. Which half is speaking decides which
    column of the load table is read — `ctx.acting` is whose turn it is, so
    the actor is the attacker exactly when those two are the same
    combatant, the same test the riposte gate uses.

    Runs in whichever phase the load's own ops belong to, because a load
    can be a damage modifier (cinder flake) or a status (everything else),
    and a damage modifier has to reach the roll.
    """

    #: Declared 'pre' so the "Effect:" header prints before the damage line
    #: when a damage-modifying round is in. run_phase does the real work.
    phase = 'pre'

    def _ops(self, ctx):
        load = (getattr(ctx.actor, 'load', None) or '').lower()
        if not load:
            return None, 'nothing loaded'
        row = _rounds().get(load)
        if row is None:
            return None, f'{load} is not a round this reader knows'
        acting = getattr(ctx, 'acting', None)
        attacking = acting is None or ctx.actor is acting
        text = row[0] if attacking else row[1]
        if not text:
            return [], f'{load} — a plain round does nothing'
        ops = compile_half(text)
        if ops is None:
            return None, f'{load}: {text}'
        return ops, load

    def run_phase(self, ctx, phase):
        ops, why = self._ops(ctx)
        if ops is None:
            if phase == 'post':
                ctx.log(f'  ({why}.)')
            return
        if not ops:
            if phase == 'post':
                ctx.log(f'  ({why}.)')
            return
        if phase == 'post':
            ctx.log(f'  loaded: {why}.')
        for op in ops:
            op.run_phase(ctx, phase)

    def apply(self, ctx):
        self.run_phase(ctx, 'post')


class ServeDrink(Op):
    """SERVE. A prepared drink leaves Kevin's stock and the drinker gets
    whatever it says, resolved as theirs rather than his — the drink text is
    written from the drinker's side ("Gain Quick", "heal 3 HP")."""

    def __init__(self, target):
        self.target = target

    def apply(self, ctx):
        stock = getattr(ctx.actor, 'drinks', None)
        if not stock:
            ctx.log(f'  {ctx.actor.name} has no prepared drink.')
            return
        name = stock[0]
        if ctx.agent is not None and hasattr(ctx.agent, 'choose_option') \
                and len(stock) > 1:
            pick = ctx.agent.choose_option(ctx.actor, list(stock), 'Which drink')
            name = pick if pick in stock else stock[0]
        text = _drinks().get(name.lower())
        ops = compile_half(text) if text else None
        for who in ctx.resolve(self.target, 'Hand the drink to'):
            stock.remove(name)
            if ops is None:
                ctx.log(f'  {who.name} drinks {name}: {text or "?"}')
                return
            ctx.log(f'  {who.name} drinks {name}.')
            sub = Context(who, ctx.opponent, [ctx.actor], ctx.enemies,
                          ctx.card, ctx.outcome, rng=ctx.rng, log=ctx.log,
                          agent=getattr(who, '_agent', None))
            sub.wheel = getattr(ctx, 'wheel', None)
            sub.acting = getattr(ctx, 'acting', None)
            for op in ops:
                op.apply(sub)
            return


@rule(r'^as the loaded round')
def _r_as_loaded(m):
    return [AsLoadedRound()]


@rule(r'^give a prepared drink to an ally in your position\.?\s*'
      r'they consume it immediately')
def _r_serve(m):
    return [ServeDrink(ALLY)]


@rule(r'^consume a prepared drink yourself')
def _r_drink_self(m):
    return [ServeDrink(SELF)]


# ---- summoned spirits --------------------------------------------------
#
# `campaign/pat.md`, Wild Magic Summoning: "Whenever you summon a spirit,
# roll a d10 — this is the spirit's HP. If the spirit reaches 0 HP, it
# dissipates." Spirits are Objects, not combatants: they do not act, take no
# turn, and never get a token on the wheel. They hold HP at the summoner's
# position and can be attacked directly.


class PlantSeed(Op):
    """`campaign/chris.md`, Seeds. `rules/combat.md`, Objects.

    Pay HP, and what you paid is standing over there now. The Object holds
    exactly the HP that left him, which is AMALGAMOUS FORM's rule about a
    structure made from a split-off piece rather than a cost invented for
    this card (`campaign/passives.md`).
    """

    COST = 3
    GROWTH = 3

    def apply(self, ctx):
        from engine import Combatant, table, set_table
        who = ctx.actor
        if any(c.is_object and c.summoner is who and c.is_seed
               for c in table()):
            ctx.log(f'  {who.name} already has a seed planted.')
            return
        if who.hp < self.COST:
            ctx.log(f'  {who.name} cannot pay {self.COST} HP — nothing planted.')
            return
        who.pay(self.COST, log=ctx.log)
        # The roll goes into Soul for the same reason a spirit's does:
        # max HP is derived and must stay derived (`rules/invariants.md`),
        # and 4x0 + 0 + n is exactly n.
        seed = Combatant(f"{who.name}'s seed", 0, 0, self.COST,
                         deck=[], position=who.position, team=who.team)
        seed.is_object = True
        seed.is_seed = True
        seed.summoner = who
        seed.grows_by = self.GROWTH
        seed._agent = getattr(who, '_agent', None)
        # The card is what says the seed is there — face up in front of
        # him, the way an Ongoing Effect is tracked (`rules/combat.md`,
        # Objects). It goes to the discard when the seed does, which is
        # also why he can only have one: no deck runs a card twice.
        seed.tracker = ctx.card
        ctx.stays_in_play = True
        set_table(table() + [seed])
        ctx.log(f'  {who.name} plants a seed — {self.COST} HP, '
                f'{seed.position}.')


@menu(r'^plant a seed\.?$')
def _r_plant_seed(m):
    return [PlantSeed()]


class PlaceShard(PlantSeed):
    """`campaign/chris.md`, SHARD — the damage seed. A seed in every way
    until it is taken back, when it pays its HP out as bonus damage on the
    next attack instead of healing (`engine.harvest_seed`)."""

    def apply(self, ctx):
        from engine import table
        before = set(id(o) for o in table())
        super().apply(ctx)
        for o in table():
            if id(o) not in before and o.is_seed:
                o.is_shard = True
                o.name = o.name.replace("'s seed", "'s shard")


@menu(r'^place a shard\.?$')
def _r_place_shard(m):
    return [PlaceShard()]


@menu(r'^if the top card of your discard pile is a different colou?r than '
      r'this one, (.+?)\.?$')
def _r_gated_on_discard(m):
    """SEED's defence half. Blocking costs no Action, so an ungated planting
    half would seed for free every time somebody swung at him
    (`campaign/chris.md`, Seeds). The pile is face up, so the gate is
    something anyone at the table can check.
    """
    inner = compile_half(m.group(1))
    if inner is None:
        return None

    def test(ctx):
        pile = [c for c in ctx.actor.discard if c.color]
        if not pile:
            return False
        return pile[-1].color != ctx.card.color

    return [Gated(test, inner, 'the discard pile shows another colour')]


class ExtraFreeAction(Op):
    """ON THE FLY: "Take a free action. This is in addition to your one for
    the turn." (`cards/kevin.md`, `rules/combat.md` Free Actions.)

    Kevin is the only character whose free action is contested — reload,
    eat or drink, throw an orange, one per turn, every turn — and nothing
    else in the game relieves it. On his own turn this is a second one. On
    a Defense Effect it is more than that: a free action otherwise exists
    only on your own turn, so this is the one way anybody takes one while
    being attacked.
    """

    def apply(self, ctx):
        ctx.actor.extra_free += 1
        ctx.log(f'  {ctx.actor.name} has a free action in hand.')


@menu(r'^take a free action\. this is in addition to your one for the turn\.?$')
def _r_on_the_fly(m):
    return [ExtraFreeAction()]


class Summon(Op):
    """Put a spirit on the field at the summoner's position.

    The d10 comes from the Trait rather than from either card, so both
    triggers roll the same way. `rider` is an Ongoing Effect the spirit
    carries — installed when it arrives and taken back when it dies, which
    is what "kill the totem, lose the buff" means.
    """

    def __init__(self, rider=None, label=''):
        self.rider, self.label = rider, label

    def apply(self, ctx):
        from engine import Combatant, table, set_table, d
        rng = ctx.rng or ctx.actor.rng
        hp = d(10, rng)

        standing = sum(1 for c in table()
                       if c.is_object and c.summoner is ctx.actor and c.alive())
        # The cap is three — there are three cursed royals and there have
        # only ever been three. A summon with all three out replaces one of
        # them, the summoner's choice (`campaign/pat.md`, Wild Magic
        # Summoning, confirmed 2026-10-04). The weakest goes: a fresh roll
        # is worth most where the old one has least left.
        if standing >= 3:
            weakest = min((c for c in table() if c.is_object
                           and c.summoner is ctx.actor and c.alive()),
                          key=lambda c: c.hp)
            ctx.log(f'  {ctx.actor.name} calls with all three out — '
                    f'{weakest.name} gives way.')
            weakest.dissipate(ctx.log)

        n = 1 + sum(1 for c in table()
                    if c.is_object and c.summoner is ctx.actor)
        # Wild Magic Summoning sets the HP outright. max_hp is derived and
        # must stay derived (`rules/invariants.md`, the named caching bug),
        # so the roll goes into Soul — 4x0 + 0 + hp is exactly hp, and a
        # spirit never rolls a stat for anything, having no cards and no
        # turn.
        spirit = Combatant(f"{ctx.actor.name}'s spirit {n}", 0, 0, hp,
                           deck=[], position=ctx.actor.position,
                           team=ctx.actor.team)
        spirit.is_object = True
        spirit.summoner = ctx.actor
        spirit._agent = getattr(ctx.actor, '_agent', None)
        # The card that made it is what says it is there, face up until the
        # spirit goes (`rules/combat.md`, Objects) — so it cannot come back
        # round and call the same one twice.
        if ctx.card is not None and not ctx.actor.is_passive(ctx.card):
            spirit.tracker = ctx.card
            ctx.stays_in_play = True
        set_table(table() + [spirit])
        ctx.log(f'  {ctx.actor.name} summons a spirit — {hp} HP, '
                f'{spirit.position}.')

        if self.rider is not None:
            self.rider(ctx, spirit)
        elif self.label:
            ctx.log(f'  it carries: {self.label}')


def _totem_tie_win(ctx, spirit):
    """HERE BOY: "the next time you tie in RPS, you win instead. This is
    tied to the spirit's survival — kill the totem, lose the effect."

    Ruled 2026-09-21. It was the summoner's outright before that, which
    made HERE BOY's spirit a body with no purpose while LET'S GO's was a
    totem worth defending — two summons on one sheet doing different
    kinds of thing for no stated reason. Now both are worth standing in
    front of.

    The charge still belongs to the summoner rather than the spirit, for
    the reason it always did: an Object does not act and cannot defend, so
    it never reaches a reveal and could never spend one. What the spirit
    holds is whether the charge is still there.
    """
    ctx.actor.wins_next_tie += 1
    spirit.tie_win_for = ctx.actor
    ctx.log(f'  {ctx.actor.name} will win their next tie, '
            f'while the spirit stands.')


def _totem_damage_buff(ctx, spirit):
    """LET'S GO: "you and your allies deal +2 damage this combat. This buff
    is tied to the spirit's survival — kill the totem, lose the buff."

    A standing modifier on every living ally, recorded on the spirit so it
    can be taken back the moment the spirit drops.
    """
    held = []
    for who in [ctx.actor] + list(ctx.allies):
        if who.is_object:
            continue
        mod = {'bonus': 2, 'mult': 1, 'color': None, 'target': None,
               'uses': None, 'text': "+2 damage while the totem stands"}
        who.standing_mods.append(mod)
        held.append((who, mod))
    spirit.totem_buff = held
    ctx.log('  the totem stands: +2 damage to the party while it lives.')


class WinsNextTie(Op):
    """HERE BOY: "The summoning grants you the Ongoing Effect: the next time
    you tie in RPS, you win instead."

    Ruled 2026-09-19 to be the summoner rather than the spirit, which could
    never have used it — an Object does not act and cannot defend, so it
    never reaches a reveal. Held until spent, on either side of an exchange
    (`campaign/pat-cards.md`).
    """

    def apply(self, ctx):
        ctx.actor.wins_next_tie += 1
        ctx.log(f'  {ctx.actor.name} will win their next tie.')


# The cards no longer restate the summoning rules — the d10 and the effect
# ending with the spirit live on the Trait (`campaign/pat.md`, Wild Magic
# Summoning, 2026-10-04). Both readings are still accepted.
@menu(r'^summon a spirit to your position(?: \(wild magic summoning[^)]*\))?\.?\s*'
      r'it carries the ongoing effect: the next time you tie in rps, you '
      r"win instead\.?(?: this is tied to the spirit's survival[^.]*\.?)?")
def _r_here_boy(m):
    return [Summon(rider=_totem_tie_win)]


@menu(r'^summon a spirit(?: \(wild magic summoning[^)]*\))?\.?\s*'
      r'it carries the ongoing effect: you and (?:your|all) allies deal \+(\d+) '
      r'damage this combat\.?.*')
def _r_lets_go(m):
    return [Summon(rider=_totem_damage_buff)]



# ---- the party's own advancement cards ----------------------------------
#
# Wordings that arrived on cards the players took after session one
# (`campaign/session-1-cards.md`, `campaign/pat-cards.md`,
# `campaign/chris.md`, `campaign/pat.md`).

def _totem_heal_on_tie(n):
    """STANDING WATCH: "whenever you tie, heal 2", for as long as the spirit
    stands. A tie is the colours matching, whatever happens next — HOLD THE
    LINE "always ties" and then wins, and that is still a tie. Paid by
    `engine.resolve_attack`."""
    def rider(ctx, spirit):
        spirit.tie_heal = n
        ctx.log(f'  {ctx.actor.name} heals {n} whenever they tie, '
                f'while the spirit stands.')
    return rider


@menu(r'^summon a spirit to your position\.?\s*it carries the ongoing effect: '
      r'whenever you tie, heal (\d+)\.?')
def _r_standing_watch(m):
    return [Summon(rider=_totem_heal_on_tie(int(m.group(1))))]


def _spirits(who):
    from engine import table
    return sum(1 for c in table() if c.is_object and not c.is_seed
               and c.summoner is who and c.alive())


@menu(rf"^the defender gains ({STATUS_RE})\. if you have two or more spirits "
      rf"out, all enemies in the defender's position gain ({STATUS_RE}) instead")
def _r_speak(m):
    return [Gated(lambda ctx: _spirits(ctx.actor) >= 2,
                  [Grant(DEFENDER_POSITION, m.group(2).lower())],
                  'two or more spirits out'),
            Gated(lambda ctx: _spirits(ctx.actor) < 2,
                  [Grant(OPPONENT, m.group(1).lower())],
                  'fewer than two spirits out')]


class GrantPerSpirit(Op):
    """SPEAK's defence half: "The attacker gains Weak for each spirit you
    have out." Nothing with none out."""

    def __init__(self, target, status):
        self.target, self.status = target, status

    def apply(self, ctx):
        n = _spirits(ctx.actor)
        if n:
            Grant(self.target, self.status, n).apply(ctx)


@menu(rf'^the attacker gains ({STATUS_RE}) for each spirit you have out')
def _r_speak_defence(m):
    return [GrantPerSpirit(OPPONENT, m.group(1).lower())]


@menu(r'^if this is a tie, (.+?)(?: as well)?\.?$')
def _r_if_a_tie(m):
    """DRILLED, as the second sentence of a half."""
    inner = compile_half(m.group(1))
    return [Gated(lambda ctx: ctx.outcome == 'tie', inner, 'a tie')] \
        if inner else None


class ShedDebuffs(Op):
    """Caine's LEVEL THE FIELD: "Remove one Debuff from yourself and one
    from each ally." The one most in the way goes first."""

    ORDER = ('staggered', 'vulnerable', 'weak', 'blind', 'rooted')

    def apply(self, ctx):
        for who in ctx.resolve(PARTY, 'Clean'):
            for status in self.ORDER:
                if getattr(who, status, 0) > 0:
                    setattr(who, status, getattr(who, status) - 1)
                    ctx.log(f'  {who.name} sheds {status.title()}.')
                    break


@menu(r'^remove one debuff from yourself and one from each ally')
def _r_shed_debuffs(m):
    return [ShedDebuffs()]


@menu(r'^you or target ally, in any position, heals (\d+) HP')
def _r_mend_either(m):
    return [Heal(SELF_OR_ALLY, int(m.group(1)))]


def _flowing(ctx):
    prev = getattr(ctx.actor, 'flow_prev', None)
    return prev is not None and ctx.card is not None and prev != ctx.card.color


@menu(r'^apply initiative shift \+(\d+) to yourself\. flow: make it \+(\d+)')
def _r_accelerando(m):
    return [Gated(_flowing, [Shift(SELF, int(m.group(2)))], 'flow'),
            Gated(lambda ctx: not _flowing(ctx),
                  [Shift(SELF, int(m.group(1)))], 'no flow')]


class SaveOrSwap(Op):
    """SLIP THROUGH: "The defender makes a Body Save, DC 10 + your Mind. On
    a failure, swap positions with them." Side by side already, there is
    nothing to swap."""

    def __init__(self, stat, base, own):
        self.stat, self.base, self.own = stat, base, own

    def apply(self, ctx):
        who = ctx.opponent
        if who is None or who.position == ctx.actor.position:
            return
        dc = self.base + ctx.actor.stat(self.own)
        if not who.is_object:
            rng = ctx.rng or ctx.actor.rng
            roll = rng.randint(1, 10) + rng.randint(1, 10) + who.stat(self.stat)
            ctx.log(f'  {who.name} rolls {roll} against DC {dc} '
                    f'({self.stat.title()}).')
            if roll >= dc:
                return
        mine, theirs = ctx.actor.position, who.position
        who.set_position(mine, log=ctx.log, forced=True)
        ctx.actor.set_position(theirs, log=ctx.log)


@menu(r'^the defender makes a (mind|body|soul) save, DC (\d+) \+ your '
      r'(mind|body|soul)\. on a failure, swap positions with them')
def _r_slip_through(m):
    return [SaveOrSwap(m.group(1).lower(), int(m.group(2)),
                       m.group(3).lower())]


class CompelAllEnemies(Op):
    """LET'S GO's defence half: every enemy makes a Soul Save against the
    caster's Soul + a margin, and whoever fails has to answer him next turn.

    The Save is an ordinary check from the *enemy's* side
    (`rules/resolution.md`: 2d10 + stat, meet or beat), so it rolls once per
    enemy rather than once for the room. The compulsion reuses MUST_TARGET,
    which MOCKERY and INTERCEPT already run on.

    *The card's third sentence — what a failing enemy does when it cannot
    reach him — is the Rushdown fallback, and the engine's forced-target
    machinery already sends them at him by the shortest legal route, so
    there is nothing separate to run.*
    """

    def __init__(self, margin):
        self.margin = margin

    def apply(self, ctx):
        from engine import MUST_TARGET, Pending
        rng = ctx.rng or ctx.actor.rng
        dc = ctx.actor.soul + self.margin
        for foe in list(ctx.enemies):
            if foe.is_object or not foe.alive():
                continue
            roll = rng.randint(1, 10) + rng.randint(1, 10) + foe.soul
            if roll >= dc:
                ctx.log(f'  {foe.name} rolls {roll} against DC {dc} (Soul) '
                        f'— holds.')
                continue
            ctx.log(f'  {foe.name} rolls {roll} against DC {dc} (Soul) '
                    f'— must answer {ctx.actor.name}.')
            foe.add_pending(Pending(
                'restriction', owner=ctx.actor, expires='owner_next_turn',
                kind=MUST_TARGET, uses=1, data={'who': ctx.actor},
                text=f'must answer {ctx.actor.name} next turn'),
                log=ctx.log)


@menu(r'^(?:every enemy makes|all enemies make) a soul save, dc = your soul stat \+ (\d+)\.\s*'
      r'anyone who fails must attack you on their next turn\.?.*')
def _r_lets_go_defence(m):
    return [CompelAllEnemies(int(m.group(1)))]


# ---- card traits -------------------------------------------------------
#
# Some text is not an effect that happens — it is a property of the card
# while the exchange resolves. "Wins ties" is not something you do; it is
# something the reveal has to ask about. These are read off a card once and
# consulted by engine.resolve_attack rather than run as ops.
#
# Special Rule lines live here and nowhere else. Until now nothing read
# them at all: seven core cards carry one, and every one of them is about
# resolution.


# ---- the bestiary's own phrasing ---------------------------------------
#
# Creature cards say what core cards say in other words: "Apply Blind to the
# defender" for "Defender gains Blind". Everything here is something the
# engine already did; only the sentence is new. Added 2026-12-24 for the
# creatures whose pages quote a fight. Core cards are read by the rules above
# and none of them reads differently for this.

_OVER = r'(?=\s*(?:[.,;]|and\b|then\b|$))'


@rule(rf'^(?:also\s+)?apply ({STATUS_RE})(?: to (?:the )?(?:defender|attacker))?{_OVER}')
def _r_apply_plain(m):
    return [Grant(OPPONENT, m.group(1).lower())]


@menu(r'^(?:the )?defender gains blind until the end of their next turn')
def _r_blind_spelled_out(m):
    """SNUFF spells out how long Blind lasts anyway
    (`rules/card-glossary.md`, Blind)."""
    return [Grant(OPPONENT, 'blind')]


@menu(r'^the defender is moved to frontline with you and gains rooted')
def _r_overbear(m):
    """OVERBEAR."""
    from engine import FRONT
    return [Move(SELF, FRONT), Move(OPPONENT, FRONT), Grant(OPPONENT, 'rooted')]


@rule(rf'^all enemies in (your position|the frontline) gains? (?:1 )?({STATUS_RE}){_OVER}')
def _r_all_here(m):
    where = ENEMIES_BY_ME if 'your' in m.group(1).lower() else FRONT_ENEMIES
    return [Grant(where, m.group(2).lower())]


@menu(r'^gain (armour|thorns) (\d+) for the rest of combat')
def _r_for_the_rest(m):
    """Both already run to the end of the fight."""
    return [Grant(SELF, m.group(1).lower(), int(m.group(2)))]


@rule(r'^pull them to (?:the )?frontline')
def _r_pull_them(m):
    from engine import FRONT
    return [Move(OPPONENT, FRONT)]


@rule(r'^you and the defender both move to (?:the )?frontline')
def _r_both_front(m):
    from engine import FRONT
    return [Move(SELF, FRONT), Move(OPPONENT, FRONT)]


@menu(r'^the attacker moves to frontline with you')
def _r_attacker_front(m):
    from engine import FRONT
    return [Move(SELF, FRONT), Move(OPPONENT, FRONT)]


def _below_half(ctx):
    return ctx.actor.hp * 2 < ctx.actor.max_hp


def _back(who):
    from engine import BACK
    return who is not None and who.position == BACK


_IF = [
    (r'the defender is in the backline', lambda ctx: _back(ctx.opponent)),
    (r'you are in the backline', lambda ctx: _back(ctx.actor)),
    (r'you were in backline at the start of your last turn',
     lambda ctx: ctx.actor.began_last_turn_at == 'Backline'),
    (r'(?:the )?defender is rooted',
     lambda ctx: ctx.opponent is not None and ctx.opponent.rooted > 0),
    (r'you are below half hp', _below_half),
    # COIL LATCH and STILL GROUND. A combatant's flag clears as their own turn
    # begins, so on the Stonecoil's turn it covers the one they just took.
    (r'the defender (?:moved this turn|changed positions since their last turn)',
     lambda ctx: ctx.opponent is not None and ctx.opponent.moved_this_turn),
]
for _pattern, _test in _IF:
    @rule(rf'^if {_pattern},\s*([^.]+)')
    def _r_if(m, test=_test):
        # "If the defender is Rooted, they gain Vulnerable": they, not you.
        body = re.sub(r'^they gain', 'the defender gains', m.group(1), flags=re.I)
        inner = compile_half(body)
        return [Gated(test, inner, m.group(0).split(',')[0])] if inner else None


@rule(r'^deal (\d+) damage to one other frontline enemy(?: of your choice)?')
def _r_other_front(m):
    return [Damage(OTHER_FRONT, int(m.group(1)))]


@rule(r'^deal half the total attack damage \(rounded up\) to another '
      r'frontline enemy')
def _r_splinter(m):
    return [Splash(OTHER_FRONT, 0.5, 'up')]


class StatDamage(Op):
    """TAIL BLADE: "Also deal Body damage to one other enemy"."""

    def __init__(self, target, stat):
        self.target, self.stat = target, stat

    def apply(self, ctx):
        for who in ctx.resolve(self.target, 'Damage'):
            who.take(ctx.actor.stat(self.stat), source=ctx.actor, log=ctx.log)


@rule(r'^(?:also )?deal (body|mind|soul) damage to one other enemy in this '
      r'position')
def _r_tail_blade(m):
    return [StatDamage(OTHER_BY_ME, m.group(1).lower())]


@menu(r'^if this attack wins, the ground here gives way\s*[\u2014-]+\s*every '
      r'combatant in this position moves to frontline and cannot leave it '
      r'until the end of their next turn')
def _r_tuskwork(m):
    """The attack is Melee, so "this position" is already the Frontline. One
    round, counted from the Gowra's own turn."""
    from engine import NO_MOVE
    held = [Restrict(NO_MOVE, who, 'in the hole') for who in (SELF, ENEMIES_BY_ME)]
    return [Gated(lambda ctx: ctx.outcome == 'attacker wins', held, 'a clean win')]


def _best_card(who):
    """The card you'd take out of a hand you can see: the biggest die."""
    real = [c for c in who.hand if c.color != 'COLORLESS']
    return max(real, key=lambda c: (c.die + who.stat(c.stat), c.name)) if real else None


class TakeBestCard(Op):
    """HALF-SEEN: look at their hand and discard one of them."""

    def __init__(self, target=OPPONENT):
        self.target = target

    def apply(self, ctx):
        for who in ctx.resolve(self.target, 'Discard from'):
            pick = _best_card(who)
            if pick is not None:
                who.hand.remove(pick)
                who.discard.append(pick)
                ctx.log(f'  {who.name} loses {pick.name}.')


@menu(r"^look at the defender'?s hand and discard 1 of them")
def _r_half_seen(m):
    return [TakeBestCard()]


class SpendAnAlly(Op):
    """CUTS BOTH WAYS: 2 to an ally beside you, and this attack hits harder
    for it. With nobody beside it there is nothing to pay with."""
    phase = 'pre'

    def __init__(self, cost, bonus):
        self.cost, self.bonus = cost, bonus

    def apply(self, ctx):
        beside = [a for a in ctx.resolve(ALLIES_HERE)
                  if not a.is_object and not a.down]
        if not beside:
            ctx.log('  (nobody beside them \u2014 no effect.)')
            return
        who = min(beside, key=lambda a: a.seen_damage)
        who.take(self.cost, source=ctx.actor, log=ctx.log)
        ctx.dmg_bonus += self.bonus


@menu(r'^deal (\d+) damage to target ally in your position\. if you do, '
      r'deal \+(\d+) damage')
def _r_cuts_both_ways(m):
    return [SpendAnAlly(int(m.group(1)), int(m.group(2)))]


# -- Harlock ---------------------------------------------------------------

class NameTheCost(Op):
    """THE PRICE: the other side picks a card out of their hand, chosen by
    Harlock, or the damage. They pay the card once the damage would hurt."""

    def __init__(self, amount):
        self.amount = amount

    def apply(self, ctx):
        who = ctx.opponent
        if who is None:
            return
        if _best_card(who) is not None and who.hp <= 2 * self.amount:
            TakeBestCard().apply(ctx)
        else:
            who.take(self.amount, unpreventable=True, source=ctx.actor,
                     log=ctx.log)


@menu(r'^name the cost\. the defender chooses: discard a card of your choosing '
      r'from their hand, or take (\d+) unpreventable damage')
def _r_the_price(m):
    return [NameTheCost(int(m.group(1)))]


@menu(r'^the attacker chooses: their card is discarded with no effect, or they '
      r'take (\d+) unpreventable damage')
def _r_the_price_defending(m):
    """An attack that lost has no Effect to give up, so the card goes and it
    costs nothing. On a tie the Effect has happened: the damage it is."""
    return [Gated(lambda ctx: ctx.outcome == 'tie',
                  [Damage(OPPONENT, int(m.group(1)), unpreventable=True)],
                  'the card was lost already')]


@menu(r'^scry (\d+) on any one deck(?: in the combat)?\.?\s*'
      r'(gain quick)?')
def _r_any_deck(m):
    return [Scry(SELF, int(m.group(1)))] + (
        [Grant(SELF, 'quick')] if m.group(2) else [])


class LoseStatusCard(Op):
    """CUT THE LINE: one status card gone for good, out of the hand first."""

    def __init__(self, target=SELF, only=None):
        self.target, self.only = target, only

    def apply(self, ctx):
        for who in ctx.resolve(self.target, 'Clear'):
            for pile in (who.hand, who.discard):
                bad = next((c for c in pile if c.color == 'COLORLESS'
                            and self.only in (None, c.name)), None)
                if bad is not None:
                    pile.remove(bad)
                    ctx.log(f'  {who.name} is rid of {bad.name}.')
                    break


@menu(r'^exile one wound, exhaust, or status card from your hand or discard pile')
def _r_cut_the_line(m):
    return [LoseStatusCard()]


@rule(r'^destroy 1 wound in your hand or discard pile')
def _r_shed_skin(m):
    return [LoseStatusCard(only='WOUND')]


class ReadTheirDeck(Op):
    """VIBRATION LOCK: look at the top of their deck, and a match with what
    they just played tells it where they are. The card is left where it was."""

    def apply(self, ctx):
        who = ctx.opponent
        if who is None or not who.deck:
            return
        top = who.deck[-1]
        ctx.log(f'  {ctx.actor.name} looks at the top of {who.name}\'s deck.')
        if top.color == who.last_reveal_color:
            Grant(OPPONENT, 'blind').apply(ctx)


@menu(r"^scry 1 of (?:the )?defender'?s deck\. if that card matches the color "
      r'they just played, apply blind')
def _r_vibration_lock(m):
    return [ReadTheirDeck()]


@menu(r'^scry (\d+) of your own deck')
def _r_own_deck(m):
    return [Scry(SELF, int(m.group(1)))]


@rule(r'^if you are at frontline, you may move to backline for free')
def _r_step_off(m):
    from engine import FRONT
    return [Gated(lambda ctx: ctx.actor.position == FRONT,
                  [Move(SELF, optional=True)], 'already back')]



class Traits:
    __slots__ = ('wins_ties', 'tie_instead_of_loss', 'reverse_outcome',
                 'ignores_evade', 'ignores_resist', 'ignores_attacker_blind',
                 'mutes_opponent_effect', 'mutes_opponent_defense_effect',
                 'mutes_defense_effect_on_tie', 'extra_attack_on_clean_win',
                 'extra_action_on_collapse', 'returns_unless_loss',
                 'always_exiled', 'mirrors_color')

    def __init__(self, **kw):
        for k in self.__slots__:
            setattr(self, k, kw.get(k, False))

    def any(self):
        return any(getattr(self, k) for k in self.__slots__)

    def __repr__(self):
        on = [k for k in self.__slots__ if getattr(self, k)]
        return f'<Traits {" ".join(on) or "none"}>'


_TRAIT_PATTERNS = (
    ('wins_ties', r'\bwins ties\b|\byou win on a tie\b'),
    ('tie_instead_of_loss', r'if you would lose this exchange, it is a tie instead'),
    ('reverse_outcome', r'on reveal, reverse the RPS outcome'),
    ('ignores_evade', r'cannot be evaded'),
    ('ignores_resist', r'cannot be .*?resisted|cannot be evaded, resisted'),
    ('ignores_attacker_blind', r'or affected by blind'),
    ('mutes_opponent_effect', r"the attacker's effect does not trigger this exchange"),
    ('mutes_opponent_defense_effect',
     r"the defender's defense effect does not trigger this exchange"),
    ('mutes_defense_effect_on_tie',
     r"if this attack ties, the defender's defense effect does not trigger"),
    ('extra_attack_on_clean_win',
     r'on a clean win, immediately make another attack against the same defender'),
    ('extra_action_on_collapse',
     r'if this attack drops \(collapses\) the defender, gain another action'),
    ('returns_unless_loss',
     r'returns to your hand instead of your discard pile after use'),
    ('always_exiled', r'exiled after use instead of sent to discard'),
    # HOLD THE LINE (`cards/pat.md`). The card takes the colour it is
    # resolving against, so the reveal can only be a tie — it never wins or
    # loses on colour. Without this it reads as plain COLORLESS, which
    # auto-loses to any real colour (`cards/colorless.md`), and the card
    # comes out doing the exact opposite of what it says.
    ('mirrors_color',
     r"this card'?s colou?r becomes identical to whatever it'?s resolving "
     r'against'),
)

# Traits read off the attack half, the defence half, and the Special Rule.
# A Special Rule applies whichever side of the exchange the card is on.
_ATTACK_SIDE = ('effect', 'special_rule')
_DEFENSE_SIDE = ('defense_effect', 'special_rule')

_TRAIT_CACHE = {}


def _read_traits(texts):
    joined = ' '.join(t for t in texts if t)
    found = {}
    for name, pattern in _TRAIT_PATTERNS:
        if re.search(pattern, joined, re.I):
            found[name] = True
    return Traits(**found)


def traits(card, side):
    """`side` is 'attack' or 'defense' — which half of the exchange this
    card is being played on. The Special Rule counts on both.

    Keyed on the text rather than on the card object. id() is not a safe
    cache key here: a pool that goes out of scope is collected and the next
    pool's cards can land on the same ids, which hands back another card's
    traits. Text is also what actually determines the answer, so a card
    file edited between runs re-reads correctly.
    """
    if card is None:
        return Traits()
    fields = _ATTACK_SIDE if side == 'attack' else _DEFENSE_SIDE
    key = tuple(getattr(card, f, None) for f in fields)
    hit = _TRAIT_CACHE.get(key)
    if hit is None:
        hit = _read_traits(key)
        _TRAIT_CACHE[key] = hit
    return hit


# ---- coverage ------------------------------------------------------
#
# Keep this block last. @rule registers at import time, so a rule
# defined below the __main__ guard is not registered when this file is
# run as a script — it silently does not count.
# ---- ----------------------------------------------------------

def coverage(pool):
    """(compiled, trait, narrated) halves, for `python3 effects.py`.

    A half is handled either by compiling to ops or by being read as a
    trait the reveal consults. Counting only the first would under-report:
    "You win on a tie" is not an op and never will be, and it is fully
    modelled.
    """
    done, trait, left = [], [], []
    for c in pool:
        for half, text in (('E', c.effect), ('D', c.defense_effect)):
            if not text or text.strip().lower() in ('none.', 'none'):
                continue
            row = (c.name, half, text.strip())
            if compile_half(text):
                done.append(row)
            elif _read_traits([text]).any():
                trait.append(row)
            else:
                left.append(row)
    return done, trait, left


if __name__ == '__main__':
    import sys
    import cards as cardlib

    pool = cardlib.core_pool()
    done, trait, left = coverage(pool)
    total = len(done) + len(trait) + len(left)
    handled = len(done) + len(trait)
    print(f'{handled}/{total} effect halves are modelled '
          f'({100 * handled / total:.0f}%)')
    print(f'  {len(done):>3} compile to operations')
    print(f'  {len(trait):>3} are traits the reveal consults')
    print(f'  {len(left):>3} narrate')

    # Kept apart on purpose: for a long time only the core figure was
    # printed, and it hid how many creature cards did nothing in a fight.
    core = {c.name for c in pool}
    other = [c for c in cardlib.load() if c.name not in core]
    d2, t2, l2 = coverage(other)
    print(f'{len(d2) + len(t2)}/{len(d2) + len(t2) + len(l2)} on every other '
          f'card: creatures, characters, signatures\n')

    if '-v' in sys.argv:
        print('Traits:')
        for name, half, text in sorted(trait):
            print(f'  {name:<18} {half}  {text[:96]}')
        print('\nNarrated:')
        for name, half, text in sorted(left):
            print(f'  {name:<18} {half}  {text[:96]}')
        print('\nNarrated, creatures and characters:')
        for name, half, text in sorted(l2):
            print(f'  {name:<22} {half}  {text[:92]}')
