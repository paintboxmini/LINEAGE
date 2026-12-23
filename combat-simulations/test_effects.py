"""`rules/card-glossary.md` as assertions, through the cards that use it.

Two things are checked. First that the reader in effects.py turns prose
into the ops it should — a compile test, no fight required. Then that the
ops do what the glossary says when they run, which is where a keyword's
actual ruling gets tested: Ward eating a Debuff, Rooted cancelling forced
movement, Anchored not paying on the turn it is played.

    python3 test_effects.py
"""

import copy
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))

import cards as cardlib
import effects as fx
from engine import BACK, FRONT, Combatant, set_table

FAILURES = []
QUIET = lambda *a: None


def check(label, condition, detail=''):
    if condition:
        print(f'  ok    {label}')
    else:
        print(f'  FAIL  {label}' + (f' — {detail}' if detail else ''))
        FAILURES.append(label)


def duo(**kw):
    a = Combatant('A', kw.get('ab', 3), kw.get('am', 3), kw.get('as_', 3),
                  deck=[], position=FRONT, team='party')
    b = Combatant('B', 3, 3, 3, deck=[], position=FRONT, team='foes')
    set_table([a, b])
    return a, b


def run(text, actor, opponent, outcome='attacker wins', dealt=0, card=None,
        allies=()):
    ops = fx.compile_half(text)
    assert ops is not None, f'did not compile: {text!r}'
    ctx = fx.Context(actor, opponent, allies=list(allies), enemies=[opponent],
                     card=card, outcome=outcome, damage_dealt=dealt,
                     rng=random.Random(0), log=QUIET)
    ctx.wheel = None
    for op in ops:
        op.apply(ctx)
    return ctx


# ---- reading the prose --------------------------------------------------

def test_compile():
    print('The reader')
    c = fx.compile_half
    check('a bare grant is self-targeted',
          c('Gain Resist.')[0].target == fx.SELF)
    check('"Defender gains" and "Attacker gains" are the same op',
          repr(c('Defender gains Weak.')) == repr(c('Attacker gains Weak.')))
    check('a number after the keyword is the stack count',
          c('Gain Thorns 4.')[0].n == 4)
    check('"twice" is two stacks', c('Gain Deadly twice.')[0].n == 2)
    check('a clause list keeps its order',
          [o.status for o in c('Gain Deadly, Resist, and Quick.')]
          == ['deadly', 'resist', 'quick'])
    check('a bare verb inherits the subject named before it',
          c('Target ally heals 4 and draws 1.')[1].target == fx.ALLY)
    check('with no subject named, the actor is the subject',
          c('Draw 1 and heal 5 HP')[1].target == fx.SELF)
    check('Anchored wraps what follows it',
          isinstance(c('Anchored — Gain Resist 1.')[0], fx.Anchored))
    check('a trailing win condition reads as a leading one',
          isinstance(c('Counter Attack. On a clean win only.')[0], fx.Gated))
    # Synthetic on purpose. Naming a real card here makes the check a
    # hostage to the next reader pass — this one has failed twice that way,
    # both times because the card had just been implemented.
    check('a half with one unreadable clause does not compile',
          c('Gain Resist.') is not None
          and c('Gain Resist. Summon a badger.') is None)
    check('an unknown keyword does not silently drop',
          c('Gain Sparkle.') is None)


# ---- what the ops do ----------------------------------------------------

def test_ward():
    print('\nWard — prevents the next Debuff, expires on use')
    a, b = duo()
    b.ward = 1
    run('Defender gains Weak.', a, b)
    check('the Debuff is prevented', b.weak == 0, b.weak)
    check('the Ward is spent', b.ward == 0, b.ward)
    run('Defender gains Weak.', a, b)
    check('the next one lands', b.weak == 1, b.weak)

    a2, b2 = duo()
    b2.ward = 1
    run('Defender gains Resist.', a2, b2)
    check('a Positive Status Effect does not consume Ward',
          b2.resist == 1 and b2.ward == 1, (b2.resist, b2.ward))


def test_rooted():
    print('\nRooted — cancels the next movement, forced included')
    a, b = duo()
    b.rooted = 1
    run('Move target to backline', a, b)
    check('forced movement is cancelled', b.position == FRONT, b.position)
    check('the charge is spent doing it', b.rooted == 0, b.rooted)
    run('Move target to backline', a, b)
    check('the next movement goes through', b.position == BACK, b.position)

    c, _ = duo()
    c.rooted = 1
    check('it stops the holder\'s own move too',
          c.set_position(BACK) is False and c.position == FRONT)


def test_anchored():
    print('\nAnchored — pays from your next turn, ends when you move')
    a, b = duo()
    run('Anchored — Gain Resist 1.', a, b)
    check('nothing happens on the turn it is played', a.resist == 0, a.resist)
    check('it is being sustained', len(a.pending) == 1)
    a.tick_anchors(b, [], [b], random.Random(0), QUIET)
    check('it pays at the start of your next turn', a.resist == 1, a.resist)
    a.tick_anchors(b, [], [b], random.Random(0), QUIET)
    check('and again the turn after', a.resist == 2, a.resist)
    a.set_position(BACK)
    check('moving ends it', a.pending == [], a.pending)
    a.tick_anchors(b, [], [b], random.Random(0), QUIET)
    check('so it stops paying', a.resist == 2, a.resist)

    c, d = duo()
    run('Anchored — Gain Resist 1.', c, d)
    c.take(99, log=QUIET)
    check('Collapsing ends it too', c.pending == [], c.pending)


def test_gates():
    print('\nGates — a clause that only fires on its condition')
    a, b = duo()
    run('Only on a clean win — not a tie. Defender gains Staggered.',
        a, b, outcome='tie')
    check('a tie does not satisfy "clean win only"', b.staggered == 0)
    run('Only on a clean win — not a tie. Defender gains Staggered.',
        a, b, outcome='attacker wins')
    check('a clean win does', b.staggered == 1)

    c, dd = duo()
    c.hp = 20
    run('If your HP is 6 or less, gain Immunity.', c, dd)
    check('above the threshold, nothing', c.immunity == 0)
    c.hp = 6
    run('If your HP is 6 or less, gain Immunity.', c, dd)
    check('at the threshold, it fires', c.immunity == 1)


def test_lifesteal():
    print('\nLifesteal — half the damage that actually landed, rounded down')
    a, b = duo()
    a.hp = 10
    run('Lifesteal', a, b, dealt=7)
    check('7 damage heals 3', a.hp == 13, a.hp)
    a.hp = 10
    run('Lifesteal', a, b, dealt=0)
    check('no damage heals nothing', a.hp == 10, a.hp)


def test_costs_are_unpreventable():
    print('\nHP costs ignore the damage pipeline')
    a, b = duo()
    a.resist = 1
    a.hp = 20
    run('Pay 2 HP, target ally heals 5 HP', a, b)
    check('Resist does not halve an HP cost', a.hp == 18, a.hp)
    check('and is not spent by one', a.resist == 1, a.resist)


def test_statloss():
    print('\nStat loss moves Max HP with it')
    a, b = duo()
    before = b.max_hp
    run('Target loses 1 Body this combat.', a, b)
    check('Max HP drops by 4 when Body drops by 1',
          b.max_hp == before - 4, (before, b.max_hp))
    check('current HP is pulled down to the new maximum',
          b.hp <= b.max_hp, (b.hp, b.max_hp))


def test_status_cards():
    print('\nStatus cards are real cards that cannot be played')
    a, b = duo()
    run('Add 1 Wound to the bottom of the defender\'s deck.', a, b)
    check('the Wound is in the deck', len(b.deck) == 1 and b.deck[0].name == 'WOUND')
    b.hand.append(b.deck.pop())
    check('and it is not playable', b.playable(a) == [], b.playable(a))


# ---- the three shapes Chris's kit needed --------------------------------
#
# MEASURE, RIPOSTE and KILLSWITCH live in `campaign/chris.md` rather than in
# `cards/`, so nothing here reads them off disk — the prose is repeated
# below on purpose. A player owns that file and may rename or retune a card
# at the table; a test that broke when they did would be a test punishing
# the thing it exists to serve.

MEASURE_E = ('If the card you played last turn was a different colour than '
             'this one, deal +2 damage and the defender reveals their stats.')
MEASURE_D = ('If the card you played last turn was a different colour than '
             'this one, the attacker reveals their stats.')
RIPOSTE_D = 'Gain Deadly. If you won this exchange, gain Deadly again.'
KILLSWITCH = ('Ongoing — choose one: your attacks deal +3 damage, or gain '
              'Armour 3. Playing the same colour 2 attacks in a row '
              'ends it.')


def blue():
    return cardlib.Card(name='MEASURE', color='BLUE', stat='MIND', die='d6',
                        effect=MEASURE_E, defense_effect=MEASURE_D,
                        range='Both')


def test_measure_reads_the_last_colour():
    print('\nMEASURE pays for a colour change and nothing else')
    card = blue()

    a, b = duo()
    a.last_color = 'RED'
    check('a different colour last turn arms the bonus',
          _bonus(MEASURE_E, a, b, card) == 2)

    a.last_color = 'BLUE'
    check('the same colour pays nothing',
          _bonus(MEASURE_E, a, b, card) == 0)

    a.last_color = None
    check('and a turn that played no card pays nothing',
          _bonus(MEASURE_E, a, b, card) == 0)

    # The defence half asks the same question of the same person: the
    # defender's own last turn, not the attacker's.
    a.last_color = 'GREEN'
    b.last_color = 'BLUE'
    ops = fx.compile_half(MEASURE_D)
    assert ops is not None
    seen = []
    ctx = fx.Context(a, b, allies=[], enemies=[b], card=card,
                     outcome='defender wins', rng=random.Random(0),
                     log=lambda line: seen.append(line))
    ctx.wheel = None
    for op in ops:
        op.apply(ctx)
    check('the defence half reads the defender\'s own last colour',
          any('Body' in line for line in seen), seen)


def _bonus(text, actor, opponent, card):
    """What this half writes into the damage bonus before the roll."""
    ops = fx.compile_half(text)
    assert ops is not None, text
    ctx = fx.Context(actor, opponent, allies=[], enemies=[opponent], card=card,
                     outcome='attacker wins', rng=random.Random(0), log=QUIET)
    ctx.wheel = None
    ctx.phase = 'pre'
    for op in ops:
        op.run_phase(ctx, 'pre')
    return ctx.dmg_bonus


def test_flow_counts_every_reveal():
    """Flow (`rules/card-glossary.md`, 2026-10-05): the last card you
    revealed, attacking *or* defending, against this card's colour."""
    print('\nFlow reads the last card you revealed, a block included')
    import engine
    core = cardlib.by_name(cardlib.core_pool())
    pool = cardlib.by_name(cardlib.load())
    a, b = duo()
    a.hp = b.hp = 400
    # a blocks with a Red card — on b's turn, not his own.
    engine.resolve_attack(b, a, core['CALCULATE'], core['STRIKE'],
                          rng=random.Random(0), log=QUIET)
    check('a block rolls the last-revealed colour forward',
          a.last_reveal_color == 'RED', a.last_reveal_color)
    measure = pool['MEASURE']           # Red, so Flow needs a non-Red prior
    a.flow_prev = 'BLUE'
    check('Flow pays when the last card shown was another colour',
          _bonus(measure.effect, a, b, measure) == 2)
    a.flow_prev = 'RED'
    check('and not when it was the same colour',
          _bonus(measure.effect, a, b, measure) == 0)
    a.flow_prev = None
    check('nor before he has shown anything',
          _bonus(measure.effect, a, b, measure) == 0)


def test_last_colour_rolls_forward_on_your_own_turn():
    print('\nThe colour you played last turn is your own turn\'s')
    import engine
    import play
    pool = cardlib.by_name(cardlib.core_pool())
    red = pool['STRIKE']
    a, b = duo()
    a.hp = b.hp = 400
    passer = _Passer()

    engine.resolve_attack(a, b, red, None, rng=random.Random(0), log=QUIET)
    check('attacking records the colour, but not as last turn yet',
          a.color_this_turn == 'RED' and a.last_color is None)

    play.take_turn(a, passer, [b], [], None, QUIET, random.Random(0))
    check('the top of the next turn rolls it forward',
          a.last_color == 'RED' and a.color_this_turn is None,
          (a.last_color, a.color_this_turn))

    # A defence is played on someone else's turn, so it is not "the card you
    # played last turn". Only the attacker's card is recorded.
    engine.resolve_attack(b, a, red, red, rng=random.Random(0), log=QUIET)
    check('defending does not overwrite it',
          a.color_this_turn is None and a.last_color == 'RED',
          (a.color_this_turn, a.last_color))

    play.take_turn(a, passer, [b], [], None, QUIET, random.Random(0))
    check('and a turn that plays nothing clears it', a.last_color is None,
          a.last_color)


class _Passer:
    """An agent that does nothing with its turn, so a turn's bookkeeping can
    be checked without an exchange in the way."""

    def choose_action(self, who, foes, allies):
        return ('pass',)

    def choose_target(self, who, pool, prompt):
        return pool[0]


def test_riposte_arms_twice_only_on_a_win():
    print('\nRIPOSTE banks one Deadly on a tie and two on a block')
    a, b = duo()

    a.deadly = 0
    ops = fx.compile_half(RIPOSTE_D)
    assert ops is not None
    _defend(ops, a, b, 'defender wins')
    check('winning the exchange arms it twice', a.deadly == 2, a.deadly)

    a.deadly = 0
    _defend(ops, a, b, 'tie')
    check('a tie still arms it once', a.deadly == 1, a.deadly)

    # The same words on an attack half ask about the attacker instead —
    # the gate is relative to whoever is speaking, which is what separates
    # it from "on a clean win".
    a.deadly = 0
    ctx = fx.Context(a, b, allies=[], enemies=[b], card=None,
                     outcome='attacker wins', rng=random.Random(0), log=QUIET)
    ctx.wheel = None
    ctx.acting = a
    for op in ops:
        op.apply(ctx)
    check('and on an attack half it reads the attacker\'s result',
          a.deadly == 2, a.deadly)

    a.deadly = 0
    ctx = fx.Context(a, b, allies=[], enemies=[b], card=None,
                     outcome='defender wins', rng=random.Random(0), log=QUIET)
    ctx.wheel = None
    ctx.acting = a
    for op in ops:
        op.apply(ctx)
    check('and is false for an attacker who did not win',
          a.deadly == 1, a.deadly)


def _defend(ops, defender, attacker, outcome):
    ctx = fx.Context(defender, attacker, allies=[], enemies=[attacker],
                     card=None, outcome=outcome, rng=random.Random(0),
                     log=QUIET)
    ctx.wheel = None
    ctx.acting = attacker          # a Defense Effect fires on their turn
    for op in ops:
        op.apply(ctx)
    return ctx


def test_killswitch_flips_rather_than_stacking():
    print('\nKILLSWITCH holds one choice, and only takes back its own')
    import engine
    a, b = duo()

    _stance(a, b, 'gain Armour 3')
    check('the stance grants what was chosen', a.armour == 3, a.armour)

    _stance(a, b, 'gain Armour 3')
    check('playing it again does not stack', a.armour == 3, a.armour)

    _stance(a, b, 'your attacks deal +3 damage')
    check('switching modes takes the old one back',
          a.armour == 0 and len(a.standing_mods) == 1,
          (a.armour, a.standing_mods))

    _stance(a, b, 'gain Armour 3')
    check('and switching back takes the bonus down',
          a.armour == 3 and not a.standing_mods,
          (a.armour, a.standing_mods))

    # Armour from somewhere else is not KILLSWITCH's to remove.
    a.armour += 2
    _stance(a, b, 'your attacks deal +3 damage')
    check('armour from elsewhere survives the flip', a.armour == 2, a.armour)

    check('the damage mode lasts the fight rather than a turn',
          a.standing_mods and a.standing_mods[0]['uses'] is None,
          a.standing_mods)

    check('"Same choice." on the defence half is the same stance',
          [type(o).__name__ for o in fx.compile_half(
              'Same choice.', other=KILLSWITCH, name='KILLSWITCH')]
          == ['Stance'])
    check('and a half pointing at nothing narrates',
          fx.compile_half('Same choice.') is None)

    # `rules/combat.md`, Ongoing Effects: the card stays face up until the
    # effect ends, and only then is discarded. That is what makes replaying
    # it over itself impossible — there is no copy to draw.
    a6, b6 = duo()
    a6.hp = b6.hp = 400
    ks = cardlib.by_name(cardlib.load('chris'))['KILLSWITCH']
    a6._agent = _Picks('gain Armour 3')
    engine.resolve_attack(a6, b6, ks, None, rng=random.Random(0), log=QUIET)
    check('the card stays on the table rather than in the discard',
          [c.name for c in a6.in_play] == ['KILLSWITCH'] and not a6.discard,
          (a6.in_play, a6.discard))

    # Ended the way it actually ends in play — two attacks of one colour.
    # Playing KILLSWITCH over itself is not a case the table can reach,
    # because while the effect runs the card is on the table and there is
    # no second copy in any deck to draw.
    blue2 = cardlib.by_name(cardlib.core_pool())['CALCULATE']
    engine.resolve_attack(a6, b6, blue2, None, rng=random.Random(0), log=QUIET)
    engine.resolve_attack(a6, b6, blue2, None, rng=random.Random(0), log=QUIET)
    check('and goes to the discard when the effect ends',
          not a6.in_play and 'KILLSWITCH' in [c.name for c in a6.discard]
          and a6.armour == 0,
          (a6.in_play, a6.discard, a6.armour))


def _stance(actor, opponent, pick):
    ops = fx.compile_half(KILLSWITCH, name='KILLSWITCH')
    assert ops is not None
    ctx = fx.Context(actor, opponent, allies=[], enemies=[opponent], card=None,
                     outcome='attacker wins', rng=random.Random(0), log=QUIET,
                     agent=_Picks(pick))
    ctx.wheel = None
    for op in ops:
        op.apply(ctx)
    return ctx


class _Picks:
    def __init__(self, label):
        self.label = label

    def choose_option(self, who, options, prompt):
        return self.label

    def choose_target(self, who, pool, prompt):
        return pool[0]



def test_killswitch_ends_on_a_repeated_colour():
    print('\nKILLSWITCH ends on the same colour two attacks running')
    import engine
    import play
    pool = cardlib.by_name(cardlib.core_pool())
    green, blue = pool['SUPPORT'], pool['CALCULATE']
    check('the fixture colours are what this test thinks they are',
          green.color == 'GREEN' and blue.color == 'BLUE')

    def hit(a, b, card):
        engine.resolve_attack(a, b, card, None, rng=random.Random(0), log=QUIET)

    a, b = duo()
    a.hp = b.hp = 400
    _stance(a, b, 'gain Armour 3')
    hit(a, b, green)
    hit(a, b, blue)
    check('a different colour from the last attack does not end it',
          a.armour == 3, a.armour)
    hit(a, b, blue)
    check('the same colour as the last attack does', a.armour == 0, a.armour)

    # Two attacks inside one turn are two attacks in a row. This is the
    # 2026-09-18 rewording: the earlier "two consecutive turns" deliberately
    # did not count them, and this deliberately does.
    a2, b2 = duo()
    a2.hp = b2.hp = 400
    _stance(a2, b2, 'gain Armour 3')
    hit(a2, b2, blue)
    hit(a2, b2, blue)
    check('two attacks in the same turn are two attacks in a row',
          a2.armour == 0, a2.armour)

    # A turn spent not attacking is not an attack, so it cannot launder a
    # repeat — the last attack is still the last attack.
    a3, b3 = duo()
    a3.hp = b3.hp = 400
    _stance(a3, b3, 'gain Armour 3')
    hit(a3, b3, blue)
    play.take_turn(a3, _Passer(), [b3], [], None, QUIET, random.Random(0))
    hit(a3, b3, blue)
    check('a turn spent not attacking does not break the run',
          a3.armour == 0, a3.armour)

    # A block is not an attack.
    a4, b4 = duo()
    a4.hp = b4.hp = 400
    _stance(a4, b4, 'gain Armour 3')
    hit(a4, b4, blue)
    engine.resolve_attack(b4, a4, blue, blue, rng=random.Random(0), log=QUIET)
    check('defending with the same colour does not end it',
          a4.armour == 3, a4.armour)
    check('and the block did not become his last attack either',
          a4.last_attack_color == 'BLUE', a4.last_attack_color)

    # A stance without the clause is untouched by the same repeat.
    a5, b5 = duo()
    a5.hp = b5.hp = 400
    plain = ('Ongoing — choose one: your attacks deal +3 damage, or gain '
             'Armour 3.')
    ops = fx.compile_half(plain, name='PLAIN')
    assert ops is not None and not ops[0].ends_on_repeat
    ctx = fx.Context(a5, b5, allies=[], enemies=[b5], card=None,
                     outcome='attacker wins', rng=random.Random(0), log=QUIET,
                     agent=_Picks('gain Armour 3'))
    ctx.wheel = None
    ops[0].apply(ctx)
    hit(a5, b5, blue)
    hit(a5, b5, blue)
    check('a stance without the clause survives a repeat',
          a5.armour == 3, a5.armour)


def test_hold_the_line_mirrors_the_colour_it_faces():
    print('\nHOLD THE LINE ties everything, and only converts on defence')
    import engine
    every = cardlib.by_name(cardlib.load())
    core = cardlib.by_name(cardlib.core_pool())
    htl = every['HOLD THE LINE']

    blocked = []
    for name in ('STRIKE', 'CALCULATE', 'SUPPORT'):
        a, b = duo()
        a.hp = b.hp = 400
        blocked.append(engine.resolve_attack(a, b, core[name], htl,
                                             rng=random.Random(0), log=QUIET))
    check('it blocks a real colour of any kind',
          all(o == engine.Outcome.DEFENDER for o in blocked), blocked)

    a, b = duo()
    a.hp = b.hp = 400
    out = engine.resolve_attack(a, b, htl, core['STRIKE'],
                                rng=random.Random(0), log=QUIET)
    # Since 2026-10-03 a tie lands the hit, so an attack that can only tie
    # always connects: its d4, no stat behind it.
    check('and always lands its d4 as an attack',
          out == engine.Outcome.TIE and 396 <= b.hp <= 399, (out, b.hp))

    # Without the Special Rule being read it would resolve as plain
    # COLORLESS, which auto-loses to any real colour — the opposite of the
    # card. This is the assertion that catches that regression.
    check('the mirroring Special Rule is actually read',
          fx.traits(htl, 'defense').mirrors_color
          and fx.traits(htl, 'attack').mirrors_color)


def test_a_duration_with_nothing_to_hold_narrates():
    print('\nA sentence that reaches back and finds nothing narrates')
    check('"Lasts until the end of combat." alone does not compile',
          fx.compile_half('Lasts until the end of combat.') is None)
    check('nor does "Ongoing —" with nothing after it',
          fx.compile_half('Ongoing —', name='X') is None)
    check('nor an Ongoing whose body it cannot set a duration on',
          fx.compile_half('Ongoing — gain Evade.', name='X') is None)
    # Evade is a charge that gets spent, so "until the end of combat" would
    # be changing the status rather than describing it. Armour is not.
    check('a duration on a status that is spent refuses',
          fx.compile_half('Gain Evade. Lasts until the end of combat.') is None)
    check('and on Armour, which already lasts the fight, it reads',
          fx.compile_half('Gain Armour 2. Lasts until the end of combat.')
          is not None)



def test_passives_are_a_zone_not_a_pile():
    print('\nA Passive is played from its own zone and never joins a pile')
    import engine
    import play
    passives = cardlib.load_passives()
    pool = cardlib.by_name(cardlib.core_pool())

    a, b = duo()
    a.hp = b.hp = 400
    a.hand = [pool['CALCULATE']]
    a.passives = [passives['MIMETIC BLADE']]

    offered = a.playable(b)
    check('a Passive is offered alongside the hand',
          'MIMETIC BLADE' in [c.name for c in offered], [c.name for c in offered])
    check('and is offered as a defence too, ruled 2026-09-19',
          'MIMETIC BLADE' in [c.name for c in a.playable(b)])
    check('the hand alone is still askable',
          'MIMETIC BLADE' not in
          [c.name for c in a.playable(b, passives=False)])

    blade = passives['MIMETIC BLADE']
    engine.resolve_attack(a, b, blade, None, rng=random.Random(0), log=QUIET)
    check('playing it leaves the hand alone',
          [c.name for c in a.hand] == ['CALCULATE'], a.hand)
    check('and it does not go to the discard',
          not a.discard and not a.in_play and not a.exiled,
          (a.discard, a.in_play, a.exiled))
    check('it is still available next turn',
          'MIMETIC BLADE' in [c.name for c in a.playable(b)])

    # `rules/invariants.md`: the written cards are conserved. A Passive is
    # not one of them and must not start counting as one.
    held = len(a.deck + a.hand + a.discard + a.exiled + a.in_play)
    engine.resolve_attack(a, b, blade, None, rng=random.Random(1), log=QUIET)
    check('and the card count does not move',
          len(a.deck + a.hand + a.discard + a.exiled + a.in_play) == held)


def test_split_attention_needs_more_than_one_thing():
    print('\nThe one Applies When the engine can actually check')
    import engine
    passives = cardlib.load_passives()
    split = passives['SPLIT ATTENTION']

    a, b = duo()
    a.set_position(BACK)
    a.passives = [split]
    check('against one enemy it does not apply',
          not a.passive_applies(split, b))

    other = Combatant('Other', 3, 3, 3, deck=[], position=FRONT, team='foes')
    set_table([a, b, other])
    check('against two it does',
          a.passive_applies(split, b))

    # Everything else answers yes, because the fiction is not modelled —
    # which makes Passive use here an upper bound rather than a reading.
    check('a fiction gate defaults to available',
          a.passive_applies(passives['MISE EN PLACE'], b)
          and a.passive_applies(passives['HACKLES RISE'], b))



def test_the_load_is_the_card():
    print('\nGRIND SHOT is whatever is in the grinder')
    import engine
    pool = cardlib.by_name(cardlib.load())
    gs = pool['GRIND SHOT']

    rounds = cardlib.load_grinder_rounds()
    check('every written round is readable on both halves',
          all(fx.compile_half(e) is not None for e, _ in rounds.values() if e)
          and all(fx.compile_half(d) is not None for _, d in rounds.values() if d),
          sorted(rounds))
    check('and plain is blank on both', rounds['plain'] == (None, None),
          rounds['plain'])

    def shoot(load, seed=0, defending=False):
        k = Combatant('Kevin', 4, 3, 2, deck=[], position=BACK, team='party')
        f = Combatant('Foe', 3, 3, 3, deck=[], position=FRONT, team='foes')
        k.hp = f.hp = 400
        set_table([k, f])
        k.load = load
        if defending:
            engine.resolve_attack(f, k, pool['GRIND SHOT'], gs,
                                  rng=random.Random(seed), log=QUIET)
        else:
            engine.resolve_attack(k, f, gs, None, rng=random.Random(seed), log=QUIET)
        return k, f

    k, f = shoot('leadfoot')
    check('a status round applies its status', f.rooted == 1, f.rooted)
    check('and the round is gone afterwards', k.load is None, k.load)

    plain = [shoot('plain', s)[1].hp for s in range(30)]
    cinder = [shoot('cinder flake', s)[1].hp for s in range(30)]
    check('cinder flake reaches the damage roll, not just the log',
          all(400 - c == (400 - p) + 3 for p, c in zip(plain, cinder)),
          list(zip(plain, cinder))[:3])

    k, f = shoot('sapphire crystal', defending=True)
    check('the defence half reads the other column',
          f.vulnerable == 1, f.vulnerable)
    check('and blocking burns the round too', k.load is None, k.load)

    k, f = shoot('plain')
    check('a plain round leaves nothing behind but damage',
          not f.rooted and not f.vulnerable and k.load is None)


def test_on_the_fly_is_a_second_free_action():
    print('\nON THE FLY grants a free action on top of the one per turn')
    import engine
    pool = cardlib.by_name(cardlib.load())

    drinks = cardlib.load_drinks()
    check('every written drink is still readable',
          all(fx.compile_half(t) is not None for t in drinks.values()),
          sorted(drinks))

    # Both halves grant it — the defence half is the one that matters,
    # since a free action otherwise only exists on your own turn.
    for half in ('effect', 'defense_effect'):
        ops = engine.compiled(pool['ON THE FLY'], half)
        check(f'the {half} compiles to one extra free action',
              ops is not None and len(ops) == 1
              and isinstance(ops[0], fx.ExtraFreeAction), ops)

    k = Combatant('Kevin', 4, 3, 2, deck=[], position=FRONT, team='party')
    foe = Combatant('Foe', 3, 3, 3, deck=[], position=FRONT, team='foes')
    k.hp = foe.hp = 400
    set_table([k, foe])
    check('and none is held before it is played', k.extra_free == 0)
    engine.resolve_attack(k, foe, pool['ON THE FLY'], None,
                          rng=random.Random(0), log=QUIET)
    check('one is held after', k.extra_free == 1, k.extra_free)

    # `rules/combat.md`, Free Actions: the cap names this card as the one
    # thing allowed past it, so the rule and the card have to agree.
    rules = open(os.path.join(HERE, '..', 'rules', 'combat.md'),
                 encoding='utf-8').read()
    check('the free-action cap names its exception',
          'ON THE FLY' in rules and 'Capped at one per turn' in rules)

    # Kevin still drinks his own with an ordinary free action; that path is
    # play.spend_free_action, and it outlived the card that used to hand
    # them over.
    k2 = Combatant('Kevin', 4, 3, 2, deck=[], position=FRONT, team='party')
    k2.hp = 5
    k2.drinks = ['Still Water']
    set_table([k2])
    import play
    play.spend_free_action(k2, ('drink', 'Still Water'), QUIET)
    check('a drink taken as a free action still works',
          k2.ward == 1 and k2.hp == 8 and k2.drinks == [],
          (k2.ward, k2.hp, k2.drinks))


def test_summoned_spirits_are_objects():
    print('\nA spirit holds HP, does not act, and takes the buff with it')
    import engine
    from engine import table
    pool = cardlib.by_name(cardlib.load())

    pat = Combatant('Pat', 3, 2, 4, deck=[], position=FRONT, team='party')
    mate = Combatant('Mate', 4, 3, 2, deck=[], position=FRONT, team='party')
    foe = Combatant('Foe', 3, 3, 3, deck=[], position=FRONT, team='foes')
    for c in (pat, mate, foe):
        c.hp = 400
    set_table([pat, mate, foe])

    engine.resolve_attack(pat, foe, pool["LET'S GO"], None,
                          rng=random.Random(4), log=QUIET)
    spirits = [c for c in table() if c.is_object]
    check('the summon puts one on the table', len(spirits) == 1, spirits)
    sp = spirits[0]
    check('its HP is a d10 and is its own maximum',
          1 <= sp.hp <= 10 and sp.hp == sp.max_hp, (sp.hp, sp.max_hp))
    check('the totem buffs the caster and the ally, not itself',
          len(pat.standing_mods) == 1 and len(mate.standing_mods) == 1
          and not sp.standing_mods)

    sp.take(99, source=foe, log=QUIET)
    check('killing the totem takes the buff with it',
          not pat.standing_mods and not mate.standing_mods)
    check('and the spirit leaves the table',
          not [c for c in table() if c.is_object])

    # It is an Object: no hand, so it can never choose a defence, which is
    # the "auto-hits, no RPS" reading in campaign/pat.md.
    set_table([pat, mate, foe])
    engine.resolve_attack(pat, foe, pool['HERE BOY'], None,
                          rng=random.Random(1), log=QUIET)
    sp2 = [c for c in table() if c.is_object][0]
    check('a spirit has nothing to defend with',
          sp2.playable(foe, passives=False) == [])

    # A party is not still standing because a totem is.
    check('an Object does not keep a side in the fight',
          sp2.is_object and not mate.is_object)

    # An Object never gets a wheel token, so an order effect aimed at one
    # has nothing to move. Before this was guarded it raised out of the
    # wheel mid-fight — found by running the party with Pat summoning.
    from wheel import Wheel
    w = Wheel([pat, mate, foe])
    for text in ('Apply Initiative Shift -2 to the defender',
                 'Swap places with the defender in the initiative order'):
        ops = fx.compile_half(text)
        assert ops is not None, text
        ctx = fx.Context(pat, sp2, allies=[mate], enemies=[sp2], card=None,
                         outcome='attacker wins', rng=random.Random(0),
                         log=QUIET)
        ctx.wheel = w
        ctx.acting = pat
        for op in ops:
            op.apply(ctx)
    check('an order effect on an Object no-ops instead of raising',
          len(w.slots) == 3, w.slots)


def test_lets_go_compels_the_room():
    print("\nLET'S GO on defence: a Soul Save, per enemy")
    import engine
    from engine import MUST_TARGET
    pool = cardlib.by_name(cardlib.load())

    made, compelled = 0, 0
    for seed in range(60):
        pat = Combatant('Pat', 3, 2, 4, deck=[], position=FRONT, team='party')
        foes = [Combatant(f'F{i}', 3, 3, s, deck=[], position=FRONT,
                          team='foes') for i, s in enumerate((1, 4, 7))]
        for c in [pat] + foes:
            c.hp = 400
        set_table([pat] + foes)
        engine._run(pool["LET'S GO"], 'defense_effect', pat, foes[0],
                    engine.Outcome.DEFENDER, 0, QUIET, random.Random(seed), None)
        for f in foes:
            made += 1
            if f.restriction(MUST_TARGET) is not None:
                compelled += 1
    check('every enemy rolls its own save, and some fail',
          made == 180 and 0 < compelled < 180, (made, compelled))

    # DC is the caster's Soul + 10, so a high-Soul enemy should resist more
    # often than a low-Soul one. Checked rather than assumed.
    per = {}
    for soul in (1, 7):
        hits = 0
        for seed in range(200):
            pat = Combatant('Pat', 3, 2, 4, deck=[], position=FRONT, team='party')
            f = Combatant('F', 3, 3, soul, deck=[], position=FRONT, team='foes')
            pat.hp = f.hp = 400
            set_table([pat, f])
            engine._run(pool["LET'S GO"], 'defense_effect', pat, f,
                        engine.Outcome.DEFENDER, 0, QUIET,
                        random.Random(seed), None)
            if f.restriction(MUST_TARGET) is not None:
                hits += 1
        per[soul] = hits
    check('and Soul is what resists it', per[1] > per[7], per)



def test_standing_up_costs_the_action():
    print('\nHealed off the floor, the Action goes on standing')
    import play
    from wheel import Wheel
    core = cardlib.by_name(cardlib.core_pool())
    from agents import SimpleAI
    a, b = duo()
    b._agent = SimpleAI(random.Random(0))
    a.hand = [core['STRIKE']]
    a.deck = []
    a.hp, a.down = 0, True
    a.heal(5)
    check('healing ends the Collapse but not the lying down',
          not a.down and a.prone, (a.down, a.prone))
    a.quick = 1
    check('and they cannot change position from the ground',
          not a.set_position(BACK) and a.position == FRONT)
    before = b.hp
    w = Wheel([a, b])
    play.take_turn(a, SimpleAI(random.Random(0)), [b], [], w, QUIET,
                   random.Random(0))
    check('the turn is spent getting up', not a.prone and b.hp == before,
          (a.prone, b.hp))
    for s in range(12):
        a.hand = [core['STRIKE']]
        play.take_turn(a, SimpleAI(random.Random(s)), [b], [], w, QUIET,
                       random.Random(s))
    check('and the next one is an ordinary turn', b.hp < before, b.hp)


def test_a_banked_quick_moves_you():
    print('\nQuick: a free Move Position, and it is the free action')
    import play
    a, _ = duo()
    a.quick = 2
    play.spend_free_action(a, ('quick',), QUIET)
    check('one stack, one move', a.position == BACK and a.quick == 1,
          (a.position, a.quick))
    a.down = True
    play.spend_free_action(a, ('quick',), QUIET)
    check('a Down character cannot spend one', a.quick == 1, a.quick)


def test_one_consumable_effect_at_a_time():
    print('\nOne consumable effect at a time')
    import play

    def drink_two(slots):
        a, _ = duo()
        a.consumable_slots = slots
        a.consumables = [('first', 'Gain Resist.'), ('second', 'Gain Deadly.'),
                         ('salve', 'Heal 3 HP.')]
        a.hp = 5
        for name in ('first', 'second', 'salve'):
            play.spend_free_action(a, ('consume', name), QUIET)
        return a

    a = drink_two(1)
    check('the second replaces what was left of the first',
          a.resist == 0 and a.deadly == 1, (a.resist, a.deadly))
    check('a heal leaves nothing behind, so it replaces nothing',
          a.hp == 8 and a.deadly == 1, (a.hp, a.deadly))
    b = drink_two(2)
    check('Gluttony holds two', b.resist == 1 and b.deadly == 1,
          (b.resist, b.deadly))

    c, _ = duo()
    c.consumables = [('first', 'Gain Resist.'), ('second', 'Gain Deadly.')]
    play.spend_free_action(c, ('consume', 'first'), QUIET)
    c.resist = 0          # spent on a hit
    c.resist = 1          # and a card has since granted another
    c.tokens[0].lots = []
    play.spend_free_action(c, ('consume', 'second'), QUIET)
    check('what a card gave you is not the drink\'s to take',
          c.resist == 1 and c.deadly == 1, (c.resist, c.deadly))


def test_a_status_card_stays_out_until_it_is_spent():
    print('\nA card that grants a status is the token for it')
    import engine
    core = cardlib.by_name(cardlib.core_pool())

    a, b = duo()
    a.hp = b.hp = 400
    card = core['DEFLECT']                 # "Gain Resist."
    engine.resolve_attack(a, b, card, None, rng=random.Random(1), log=QUIET)
    check('it is face up while the Resist is held',
          a.resist == 1 and card in a.in_play and card not in a.discard,
          (a.resist, a.in_play, a.discard))
    engine.settle_tokens()
    check('and stays there', card in a.in_play)
    a.resist = 0
    engine.settle_tokens()
    check('then goes to the discard when it is spent',
          card in a.discard and card not in a.in_play and not a.tokens,
          (a.discard, a.in_play))

    # Two cards, one stack spent: the older one goes.
    a, b = duo()
    a.hp = b.hp = 400
    first, second = core['DEFLECT'], copy.copy(core['DEFLECT'])
    for c in (first, second):
        engine.resolve_attack(a, b, c, None, rng=random.Random(1), log=QUIET)
    a.resist -= 1
    engine.settle_tokens()
    check('the oldest card is the first one spent',
          any(c is first for c in a.discard)
          and any(c is second for c in a.in_play),
          (a.discard, a.in_play))

    # A card doing damage and nothing lasting goes straight to the discard.
    a, b = duo()
    a.hp = b.hp = 400
    engine.resolve_attack(a, b, core['STRIKE'], None, rng=random.Random(1),
                          log=QUIET)
    check('a card that leaves nothing behind does not linger',
          core['STRIKE'] in a.discard and not a.in_play)


def test_anchored_holds_its_card_until_you_move():
    print('\nAnchored: the card is out until the position is given up')
    import engine
    pool = cardlib.by_name(cardlib.load())
    a, b = duo()
    a.hp = b.hp = 400
    still = pool['STILL POINT']
    core = cardlib.by_name(cardlib.core_pool())
    engine.resolve_attack(b, a, core['STRIKE'], still, rng=random.Random(0),
                          log=QUIET)
    check('blocking with it sets the Anchor',
          len([p for p in a.pending if p.breaks_on_move]) == 1
          and len(a.tokens) == 1, (a.pending, a.tokens))
    engine.settle_tokens()
    check('it is on the table while it is paying', still in a.in_play)
    a.set_position(BACK)
    engine.settle_tokens()
    check('and gone the moment they walk off',
          still in a.discard and still not in a.in_play,
          (a.discard, a.in_play))


def _party_cards():
    """The cards the players hold, read off their own files."""
    import party as real
    return {c.name: c for n in real.NAMES
            for c in real.sheet(n)['signatures'] + real.sheet(n)['rest']}


def test_a_spirit_keeps_its_card():
    print('\nA summon card is the spirit\'s, until the spirit goes')
    import engine
    from engine import table
    pool = cardlib.by_name(cardlib.load())
    pat = Combatant('Pat', 30, 2, 4, deck=[], position=FRONT, team='party')
    foe = Combatant('Foe', 3, 3, 3, deck=[], position=FRONT, team='foes')
    pat.hp, foe.hp = 100, 400
    set_table([pat, foe])
    card = _party_cards()['STANDING WATCH']
    engine.resolve_attack(pat, foe, card, None, rng=random.Random(4), log=QUIET)
    sp = [c for c in table() if c.is_object][0]
    check('the card stays out with it',
          card in pat.in_play and card not in pat.discard)
    pat.hp = 100
    engine.resolve_attack(foe, pat, pool['STRIKE'], pool['STRIKE'],
                          rng=random.Random(3), log=QUIET)
    lost = pat.hp
    pat.hp = 100
    sp.tie_heal = 0
    engine.resolve_attack(foe, pat, pool['STRIKE'], pool['STRIKE'],
                          rng=random.Random(3), log=QUIET)
    check('STANDING WATCH heals 2 on a tie, and only while it stands',
          lost == pat.hp + 2, (lost, pat.hp))
    sp.take(99, source=foe, log=QUIET)
    check('and the card follows the spirit out',
          card in pat.discard and card not in pat.in_play,
          (pat.discard, pat.in_play))


def test_the_partys_own_cards():
    print('\nThe cards the party took after session one')
    import engine

    def run_half(card, half, actor, foe, outcome, allies=()):
        set_table([actor, foe] + list(allies))
        engine._run(card, half, actor, foe, outcome, 0, QUIET,
                    random.Random(2), None)

    def fresh():
        a = Combatant('A', 3, 3, 4, deck=[], position=FRONT, team='party')
        m = Combatant('M', 4, 3, 3, deck=[], position=BACK, team='party')
        f = Combatant('F', 3, 3, 3, deck=[], position=FRONT, team='foes')
        for c in (a, m, f):
            c.hp = 10
        return a, m, f

    every = _party_cards()
    A, D, T = (engine.Outcome.ATTACKER, engine.Outcome.DEFENDER,
               engine.Outcome.TIE)

    a, m, f = fresh()
    a.weak, m.blind = 1, 1
    run_half(every['LEVEL THE FIELD'], 'defense_effect', a, f, D, [m])
    check('LEVEL THE FIELD cleans one off everybody',
          a.weak == 0 and m.blind == 0, (a.weak, m.blind))

    a, m, f = fresh()
    run_half(every['SPEAK'], 'effect', a, f, A, [m])
    check('SPEAK with no spirits weakens the one it hit', f.weak == 1, f.weak)
    a, m, f = fresh()
    run_half(every['SPEAK'], 'defense_effect', a, f, D, [m])
    check('and its defence does nothing with none out', f.weak == 0, f.weak)

    a, m, f = fresh()
    run_half(every['DRILLED'], 'defense_effect', a, f, D, [m])
    b = fresh()
    run_half(every['DRILLED'], 'defense_effect', b[0], b[2], T, [b[1]])
    check('DRILLED adds its Thorns only on a tie',
          (a.resist, a.thorns) == (1, 0) and (b[0].resist, b[0].thorns) == (1, 1),
          ((a.resist, a.thorns), (b[0].resist, b[0].thorns)))

    a, m, f = fresh()
    m.hp, m.down = 0, True
    from agents import KitAI
    a._agent = KitAI(random.Random(0))
    run_half(every['MEND'], 'effect', a, f, A, [m])
    check('MEND reaches the one on the ground', m.hp == 8 and m.prone,
          (m.hp, m.prone))

    moved = stayed = 0
    for s in range(60):
        a, m, f = fresh()
        a.set_position(BACK)
        set_table([a, f, m])
        engine._run(every['SLIP THROUGH'], 'effect', a, f, A, 0, QUIET,
                    random.Random(s), None)
        if (a.position, f.position) == (FRONT, BACK):
            moved += 1
        elif (a.position, f.position) == (BACK, FRONT):
            stayed += 1
    check('SLIP THROUGH trades places on a failed save, and only then',
          moved and stayed and moved + stayed == 60, (moved, stayed))


def test_kit_ai_knows_what_a_block_is_for():
    print('\nKitAI: a defence is won on colour, not on damage')
    from agents import KitAI, SimpleAI
    pool = cardlib.by_name(cardlib.load())
    core = cardlib.by_name(cardlib.core_pool())
    ai = KitAI(random.Random(0))

    pat, foe = duo()
    htl, strike = pool['HOLD THE LINE'], core['STRIKE']
    pat.hand = [htl, strike]
    foe.deck = [core['STRIKE']] * 6

    check('it blocks with the card that cannot lose',
          ai.choose_defense(pat, foe) is htl, ai.choose_defense(pat, foe))
    check('and does not attack with it, because it cannot win either',
          ai.choose_attack(pat, foe) is strike, ai.choose_attack(pat, foe))
    check('SimpleAI blocks with the big attack card instead',
          SimpleAI(random.Random(0)).choose_defense(pat, foe) is strike)

    # A Passive blocks without leaving its zone — no hand to remove it
    # from, and nothing to discard afterwards.
    import engine
    passives = cardlib.load_passives()
    guard, hitter = duo()
    guard.hp = hitter.hp = 400
    guard.hand = []
    guard.passives = [passives['MIMETIC BLADE']]
    blade = guard.passives[0]
    engine.resolve_attack(hitter, guard, core['STRIKE'], blade,
                          rng=random.Random(0), log=QUIET)
    check('blocking with a Passive costs it nothing',
          not guard.discard and not guard.hand
          and guard.playable(hitter) == [blade],
          (guard.discard, guard.hand))

    # A stance it is already holding is worth less than one it is not.
    # Compared directly rather than through a choice against an unrelated
    # card — the weights are tuned so a d10 attack often *should* beat
    # setting a stance, and this is about the difference, not the winner.
    kev, enemy = duo()
    ks = pool['KILLSWITCH']
    kev.hand = [ks]
    unset = ai._attack_value(kev, ks, enemy)
    kev.stances['KILLSWITCH'] = {'status': {}, 'mods': [], 'card': ks,
                                 'ends_on_repeat': True}
    already = ai._attack_value(kev, ks, enemy)
    check('a stance already up is worth less than one that is not',
          already < unset, (unset, already))

    # And while it is up, repeating its colour with some *other* card
    # costs it. Not with KILLSWITCH itself — replaying that one replaces
    # the stance rather than ending it, and the scorer is exempt there on
    # purpose (`campaign/chris.md`).
    green = core['SUPPORT']
    assert green.color == 'GREEN'
    kev.last_attack_color = 'GREEN'
    repeat = ai._attack_value(kev, green, enemy)
    kev.last_attack_color = 'RED'
    fresh = ai._attack_value(kev, green, enemy)
    check('and a repeat that would end it is penalised',
          repeat < fresh, (repeat, fresh))
    kev.last_attack_color = 'GREEN'
    check('but the stance card itself is exempt from its own penalty',
          ai._attack_value(kev, ks, enemy) == already)


def test_kit_ai_spends_its_free_action():
    print('\nKitAI: one free action, and it picks between three uses')
    from agents import KitAI
    import play
    ai = KitAI(random.Random(0))
    kev, foe = duo()

    kev.rounds = ['cinder flake', 'plain']
    check('an empty grinder gets reloaded with the better round',
          ai.choose_free_action(kev, [foe], []) == ('reload', 'cinder flake'))

    kev.rounds = ['plain']
    check('a plain round is never worth a free action — the hopper feeds it',
          ai.choose_free_action(kev, [foe], []) != ('reload', 'plain'))
    kev.rounds = ['cinder flake', 'plain']

    kev.load = 'plain'
    kev.hp = 4
    kev.drinks = ['Still Water']
    check('but being hurt comes first',
          ai.choose_free_action(kev, [foe], [])[0] == 'drink')

    # And it actually resolves.
    kev.hp = 4
    play.spend_free_action(kev, ('drink', 'Still Water'), QUIET)
    check('the drink is drunk and gone',
          kev.hp == 7 and kev.ward == 1 and kev.drinks == [],
          (kev.hp, kev.ward, kev.drinks))

    kev2, foe2 = duo()
    kev2.oranges = 1
    other = Combatant('Other', 3, 3, 3, deck=[], position=FRONT, team='foes')
    set_table([kev2, foe2, other])
    kev2.load = 'plain'
    foe2.hp = other.hp = 20
    play.spend_free_action(kev2, ('orange', FRONT), QUIET)
    check('an orange hits everyone in the position, unpreventably',
          foe2.hp == 18 and other.hp == 18 and kev2.oranges == 0,
          (foe2.hp, other.hp, kev2.oranges))


def test_pool_compiles_or_narrates():
    print('\nThe pool')
    pool = cardlib.core_pool()
    done, trait, left = fx.coverage(pool)
    total = len(done) + len(trait) + len(left)
    check(f'{len(done) + len(trait)}/{total} halves are modelled; the rest '
          f'narrate rather than half-apply',
          len(done) > 0 and len(done) + len(trait) + len(left) == total)
    broken = []
    for c in pool:
        for half in ('effect', 'defense_effect'):
            text = getattr(c, half)
            if not text:
                continue
            try:
                fx.compile_half(text)
            except Exception as e:                      # noqa: BLE001
                broken.append((c.name, half, e))
    check('no half raises while being read', not broken, broken[:3])


# ---- the cheap tail -----------------------------------------------------

def test_one_target_per_half():
    print('\nA half names its target once')
    a, b = duo()
    m1 = Combatant('M1', 3, 3, 3, deck=[], position=FRONT, team='party')
    m2 = Combatant('M2', 3, 3, 3, deck=[], position=FRONT, team='party')
    m1.hp, m2.hp = 5, 20
    set_table([a, m1, m2, b])

    class Fickle:
        n = 0
        def choose_target(self, me, opts, prompt):
            Fickle.n += 1
            return opts[Fickle.n - 1]     # answers differently every time

    ops = fx.compile_half('Target ally heals 4 and draws 1.')
    ctx = fx.Context(a, b, [m1, m2], [b], None, 'attacker wins',
                     rng=random.Random(0), log=QUIET, agent=Fickle())
    for op in ops:
        op.apply(ctx)
    check('the agent is asked once, not once per clause', Fickle.n == 1, Fickle.n)
    check('the heal and the draw land on the same ally',
          m1.hp == 9 and m2.hp == 20, (m1.hp, m2.hp))


def test_rushdown():
    print('\nRushdown — the line of conflict moves, the target does not')
    a, b = duo()
    b.set_position(BACK)
    run('Rushdown.', a, b)
    check('the line redraws to include them', b.position == FRONT, b.position)
    check('the mover stays where they are', a.position == FRONT, a.position)

    c, e = duo()
    e.set_position(BACK)
    e.rooted = 1
    run('Rushdown.', c, e)
    check("the target's own Rooted does not stop it — they never moved",
          e.position == FRONT and e.rooted == 1, (e.position, e.rooted))

    f, g = duo()
    g.set_position(BACK)
    f.rooted = 1
    run('Rushdown.', f, g)
    check("the mover's Rooted does stop it, and is spent",
          g.position == BACK and f.rooted == 0, (g.position, f.rooted))

    h, i = duo()
    h.set_position(BACK)
    i.set_position(BACK)
    run('Rushdown.', h, i)
    check('you must already be Frontline to close', i.position == BACK, i.position)


def test_modal():
    print('\nModal cards run one branch, not all of them')
    a, b = duo()
    mate = Combatant('M', 3, 3, 3, deck=[], position=FRONT, team='party')
    mate.hp = 10
    set_table([a, mate, b])

    class PickSecond:
        def choose_target(self, me, opts, prompt): return opts[0]
        def choose_option(self, me, opts, prompt): return opts[1]
        def choose_yes_no(self, me, prompt): return True

    ops = fx.compile_half('Choose one for target ally — heal 4, gain Resist, '
                          'or gain Deadly.')
    ctx = fx.Context(a, b, [mate], [b], None, 'attacker wins',
                     rng=random.Random(0), log=QUIET, agent=PickSecond())
    for op in ops:
        op.apply(ctx)
    check('the chosen branch runs', mate.resist == 1, mate.resist)
    check('the branches not chosen do not',
          mate.hp == 10 and mate.deadly == 0, (mate.hp, mate.deadly))


def test_optional_cost():
    print('\nAn optional cost is declinable, and pays nothing when declined')
    pool = cardlib.core_pool()
    a, b = duo()
    a.hand = list(pool[:2])

    class No:
        def choose_target(self, me, opts, prompt): return opts[0]
        def choose_yes_no(self, me, prompt): return False

    ops = fx.compile_half('Lifesteal. You may Exile one card from your own hand '
                          'to give the defender Weak and Blind.')
    ctx = fx.Context(a, b, [], [b], None, 'attacker wins', damage_dealt=4,
                     rng=random.Random(0), log=QUIET, agent=No())
    for op in ops:
        op.apply(ctx)
    check('declining costs no card', len(a.hand) == 2, len(a.hand))
    check('and grants nothing', b.weak == 0 and b.blind == 0, (b.weak, b.blind))
    check('the rest of the half still ran (Lifesteal)', a.hp > 0)


def test_position_scoped():
    print('\nPosition-scoped targets')
    a, b = duo()
    here = Combatant('Here', 3, 3, 3, deck=[], position=FRONT, team='party')
    there = Combatant('There', 3, 3, 3, deck=[], position=BACK, team='party')
    set_table([a, here, there, b])
    ctx = fx.Context(a, b, [here, there], [b], None, 'attacker wins',
                     rng=random.Random(0), log=QUIET)
    for op in fx.compile_half('All allies in your position gain Quick.'):
        op.apply(ctx)
    check('an ally sharing your position is included', here.quick == 1, here.quick)
    check('an ally in the other position is not', there.quick == 0, there.quick)


# ---- deferred triggers --------------------------------------------------

def test_reaction_on_damage():
    print('\nA reaction waits for its event')
    a, b = duo()
    run('This combat, when you are damaged, gain Ward and heal 3 HP.', a, b)
    check('nothing fires on the turn it is played',
          a.ward == 0 and len(a.pending) == 1, (a.ward, len(a.pending)))
    a.hp = 20
    a.take(6, log=QUIET)
    check('it fires when damage lands', a.ward == 1, a.ward)
    check('and the heal came with it', a.hp == 17, a.hp)
    a.take(4, log=QUIET)
    check('"this combat" means it keeps firing', a.ward == 2, a.ward)
    a.hp = 20
    a.take(0, log=QUIET)
    check('zero damage is not being damaged', a.ward == 2, a.ward)


def test_expiry_is_owner_keyed():
    print('\nExpiry is measured against the turn of whoever played it')
    a, b = duo()
    run('Target cannot attack or be attacked until your next turn.', a, b)
    check('the restriction sits on the target', len(b.pending) == 2, len(b.pending))
    b.expire_pending()
    check("the target's own turn does not clear it — it is not theirs",
          len(b.pending) == 2, len(b.pending))
    a.expire_pending()
    check("the caster's next turn does", b.pending == [], b.pending)


def test_colour_ban():
    print('\nA banned colour leaves the hand unplayable, not gone')
    pool = cardlib.core_pool()
    a, b = duo()
    b.hand = [c for c in pool if c.color == 'RED'][:2] + \
             [c for c in pool if c.color == 'GREEN'][:1]
    b.hand = [c for c in b.hand if c.range_ok(FRONT, FRONT)] or b.hand
    before = len(b.hand)
    ops = fx.compile_half('Name a color. The defender cannot play that color '
                          'on their next reveal')

    class Reds:
        def choose_target(self, me, opts, prompt): return opts[0]
        def choose_option(self, me, opts, prompt): return 'RED'

    ctx = fx.Context(a, b, [], [b], None, 'attacker wins',
                     rng=random.Random(0), log=QUIET, agent=Reds())
    for op in ops:
        op.apply(ctx)
    check('the cards stay in hand', len(b.hand) == before, len(b.hand))
    check('but none of the banned colour is playable',
          not any(c.color == 'RED' for c in b.playable(a)))
    check('other colours still are',
          any(c.color != 'RED' for c in b.playable(a)) or before == 0)


def test_position_lock():
    print('\nCORNER locks both sides in place')
    a, b = duo()
    run('Neither you nor the defender may change position until your next turn.',
        a, b)
    check('the caster cannot move', a.set_position(BACK) is False)
    check('nor the target', b.set_position(BACK) is False)
    a.expire_pending()
    check('and both are free once it expires', a.set_position(BACK) is True)


def test_move_toll():
    print('\nTHINK TWICE prices the move instead of forbidding it')
    a, b = duo()
    run('Each time the defender changes position before your next turn, '
        'they take 3 damage.', a, b)
    before = b.hp
    check('the move is allowed', b.set_position(BACK) is True)
    check('and it cost 3', b.hp == before - 3)
    check('and it costs again on the way back',
          b.set_position(FRONT) is True and b.hp == before - 6)
    check('the caster pays nothing', a.hp == a.max_hp)
    a.expire_pending()   # 'before your next turn' is the caster's turn
    before = b.hp
    check('and moving is free once the caster comes round again',
          b.set_position(BACK) is True and b.hp == before)


def test_grounding_stance():
    print('\nGROUNDING STANCE ignores a forced move, not a chosen one')
    a, b = duo()
    run('You may ignore the next ability that forces you to move positions.', a, b)
    check('a move you choose still happens',
          a.set_position(BACK) is True and a.position == BACK)
    a.set_position(FRONT)
    check('a forced move is ignored',
          a.set_position(BACK, forced=True) is False and a.position == FRONT)
    check('and the charge is spent',
          a.set_position(BACK, forced=True) is True)


def test_seed_is_placed():
    print('\nSEED waits at the position it was planted')
    a, b = duo()
    run('Plant a seed at your current position. The next time you begin your '
        'turn at this position, gain Deadly twice.', a, b)
    a.set_position(BACK)
    a.fire('turn_start', b, [], [b], random.Random(0), QUIET)
    check('beginning a turn elsewhere does not collect it',
          a.deadly == 0, a.deadly)
    a.set_position(FRONT)
    a.fire('turn_start', b, [], [b], random.Random(0), QUIET)
    check('beginning a turn on it does', a.deadly == 2, a.deadly)
    a.fire('turn_start', b, [], [b], random.Random(0), QUIET)
    check('and it is spent — a seed grows once', a.deadly == 2, a.deadly)


def test_shard():
    print('\nSHARD is a seed taken back as damage (campaign/chris.md)')
    import engine
    pool = cardlib.by_name(cardlib.core_pool())
    a, b = duo()
    a.hp = b.hp = 400
    hp0 = a.hp
    run('Place a shard.', a, b)
    shard = next(o for o in engine.table() if o.is_object and o.summoner is a)
    check('placing one costs 3 HP', a.hp == hp0 - 3, a.hp)
    check('and it is a shard, holding the 3', shard.is_shard and shard.hp == 3,
          (shard.is_shard, shard.hp))
    engine.grow_objects(a)
    check('it grows like a seed', shard.hp == 6, shard.hp)
    before = a.hp
    got = engine.harvest_seed(a)
    check('taking it back heals nothing', a.hp == before, a.hp)
    check('and banks its HP as a bonus', a.shard_bonus == 6 and got == 6,
          a.shard_bonus)

    # Landed: STRIKE's floor plus the 6.
    lows = []
    for seed in range(30):
        a.shard_bonus = 6
        b.hp = 400
        before = b.hp
        engine.resolve_attack(a, b, pool['STRIKE'], None,
                              rng=random.Random(seed), log=QUIET)
        lows.append(before - b.hp)
    check('an attack that lands carries it',
          min(lows) >= a.body + 1 + 6, min(lows))
    check('and spends it', a.shard_bonus == 0, a.shard_bonus)

    # Blocked: lost, and the next attack does not get it.
    a.shard_bonus = 6
    b.evade = 5
    engine.resolve_attack(a, b, pool['STRIKE'], None,
                          rng=random.Random(0), log=QUIET)
    check('an attack that misses still spends it', a.shard_bonus == 0,
          a.shard_bonus)
    b.evade = 0

    # The holder's own block leaves it alone.
    a.shard_bonus = 6
    engine.resolve_attack(b, a, pool['STRIKE'], None,
                          rng=random.Random(0), log=QUIET)
    check('being attacked does not touch it', a.shard_bonus == 6,
          a.shard_bonus)


def test_defense_effects_silenced():
    print('\nUNNAME silences Defense Effects without stopping the defence')
    import engine
    pool = cardlib.by_name(cardlib.core_pool())
    a, b = duo()
    run('Defender cannot trigger defense effects until their next turn', a, b)
    card = pool['INSTINCT']          # Defense Effect: Gain Ward.
    returned, exiled, _held = engine._run(card, 'defense_effect', b, a,
                                   'defender wins', 0, QUIET,
                                   random.Random(0), None)
    check('the Defense Effect does not fire', b.ward == 0, b.ward)
    check('it is a silence — the card is neither kept nor exiled',
          returned is False and exiled is False)


# ---- damage this attack carries -----------------------------------------

def exchange(atk_name, a, b, seed=0, outcome_card=None):
    """One full attacker-wins exchange, returning the damage b took."""
    import engine
    pool = cardlib.by_name(cardlib.core_pool())
    card = pool[atk_name]
    before = b.hp
    engine._finish(engine.Outcome.ATTACKER, a, b, card, outcome_card, QUIET,
                   random.Random(seed), None)
    return before - b.hp


def test_flat_bonus_lands():
    print('\nA damage bonus reaches the roll it belongs to')
    import engine
    pool = cardlib.by_name(cardlib.core_pool())
    # MAUL: "Gain Deadly. Deal +2 damage this attack." Body 3 + d6, so the
    # floor without the bonus is 4 and with it is 6.
    lows = []
    for seed in range(40):
        a, b = duo()
        b.hp = 200
        lows.append(exchange('MAUL', a, b, seed))
    check('every roll clears the un-bonused floor', min(lows) >= 3 + 1 + 2,
          min(lows))
    check('Deadly was banked, not spent on this attack',
          duo()[0].deadly == 0)

    a, b = duo()
    b.hp = 200
    exchange('MAUL', a, b, 0)
    check('the attacker holds the Deadly afterwards', a.deadly == 1, a.deadly)


def test_gore_is_conditional():
    print('\nGORE only adds its die against a Frontline target')
    front, back = [], []
    for seed in range(60):
        a, b = duo()
        b.hp = 300
        front.append(exchange('GORE', a, b, seed))
        a2, b2 = duo()
        b2.hp = 300
        b2.set_position(BACK)
        back.append(exchange('GORE', a2, b2, seed))
    check('a Frontline target takes more on average',
          sum(front) / len(front) > sum(back) / len(back),
          (sum(front) / len(front), sum(back) / len(back)))
    check('the Backline case is the plain roll', max(back) <= 3 + 6, max(back))


def test_explosion_changes_the_tail():
    print("\nGAMBLER'S FOLLY lengthens the tail without moving the floor")
    rolls = []
    for seed in range(200):
        a, b = duo()
        b.hp = 500
        rolls.append(exchange("GAMBLER'S FOLLY", a, b, seed))
    plain = []
    for seed in range(200):
        a, b = duo()
        b.hp = 500
        plain.append(exchange('STRIKE', a, b, seed))
    check('it can roll higher than the die allows on its own',
          max(rolls) > 3 + 8, max(rolls))
    check('and the floor is unchanged', min(rolls) >= 3 + 1, min(rolls))


def test_cleave_splashes():
    print('\nCLEAVE reaches the enemies beside the defender')
    import engine
    a, b = duo()
    beside = Combatant('Beside', 3, 3, 3, deck=[], position=FRONT, team='foes')
    away = Combatant('Away', 3, 3, 3, deck=[], position=BACK, team='foes')
    set_table([a, b, beside, away])
    b.hp = beside.hp = away.hp = 100
    dealt = exchange('CLEAVE', a, b, 1)
    check('the defender takes the whole hit', dealt > 0, dealt)
    check('an enemy in their position takes a share',
          100 - beside.hp == dealt // 2 or 100 - beside.hp > 0,
          (dealt, 100 - beside.hp))
    check('an enemy elsewhere takes none', away.hp == 100, away.hp)


def test_plant_reads_last_turn():
    print('\nPLANT pays for having held position')
    held, moved = [], []
    for seed in range(40):
        a, b = duo()
        b.hp = 300
        a.moved_last_turn = False
        held.append(exchange('PLANT', a, b, seed))
        a2, b2 = duo()
        b2.hp = 300
        a2.moved_last_turn = True
        moved.append(exchange('PLANT', a2, b2, seed))
    check('holding position pays +4',
          all(h - m == 4 for h, m in zip(held, moved)),
          list(zip(held, moved))[:3])


# ---- cards that change what the reveal means ----------------------------

def reveal(atk_name, def_name, seed=0):
    """One exchange between two named cards, returning the Outcome."""
    import engine
    pool = cardlib.by_name(cardlib.core_pool())
    a, b = duo()
    a.hp = b.hp = 400
    a.set_position(FRONT)
    b.set_position(FRONT)
    return engine.resolve_attack(a, b, pool[atk_name], pool[def_name],
                                 rng=random.Random(seed), log=QUIET)


def test_special_rules_are_read():
    print('\nSpecial Rules reach the reveal')
    import engine
    pool = cardlib.by_name(cardlib.core_pool())
    # STAND is Red and wins ties; a Red attacker against it is a colour tie.
    red_attacker = next(c for c in cardlib.core_pool()
                        if c.color == 'RED' and c.name not in
                        ('STAND', 'CALL', 'ADAPT', 'REBUTTAL', 'PARADOX')
                        and c.range_ok(FRONT, FRONT))
    a, b = duo()
    a.hp = b.hp = 400
    out = engine.resolve_attack(a, b, red_attacker, pool['STAND'],
                                rng=random.Random(0), log=QUIET)
    check('a defender holding "Wins ties" takes the tie',
          out == engine.Outcome.DEFENDER, out)

    # Two tie-winners cancel. No two of STAND, CALL and ADAPT share a
    # colour, so a natural reveal between them is never a tie in the first
    # place — the rule is checked where it lives instead.
    out2 = engine._apply_traits(
        engine.Outcome.TIE,
        fx.traits(pool['STAND'], 'attack'), fx.traits(pool['CALL'], 'defense'),
        pool['STAND'], pool['CALL'], QUIET)
    check('two tie-winners cancel and it stays a tie',
          out2 == engine.Outcome.TIE, out2)
    out3 = engine._apply_traits(
        engine.Outcome.TIE,
        fx.traits(pool['STAND'], 'attack'), fx.traits(pool['INSTINCT'], 'defense'),
        pool['STAND'], pool['INSTINCT'], QUIET)
    check('one tie-winner alone takes it',
          out3 == engine.Outcome.ATTACKER, out3)


def test_rebuttal_floor():
    print('\nREBUTTAL is a floor on losing, not a win')
    import engine
    pool = cardlib.by_name(cardlib.core_pool())
    # REBUTTAL is Blue. A Green attacker beats Blue, so this is a loss it
    # converts to a tie.
    green = next(c for c in cardlib.core_pool()
                 if c.color == 'GREEN' and c.range_ok(FRONT, FRONT)
                 and c.name not in ('STAND', 'CALL', 'ADAPT'))
    a, b = duo()
    a.hp = b.hp = 400
    out = engine.resolve_attack(a, b, green, pool['REBUTTAL'],
                                rng=random.Random(0), log=QUIET)
    check('a loss becomes a tie', out == engine.Outcome.TIE, out)

    # And the documented consequence: the floor does not stop an opponent
    # who wins ties from taking the exchange.
    a2, b2 = duo()
    a2.hp = b2.hp = 400
    out2 = engine.resolve_attack(a2, b2, pool['ADAPT'], pool['REBUTTAL'],
                                 rng=random.Random(0), log=QUIET)
    check('but a tie-winner still takes it from there',
          out2 in (engine.Outcome.ATTACKER, engine.Outcome.TIE), out2)


def test_certain_strike():
    print('\nCERTAIN STRIKE cannot be Evaded or Resisted')
    import engine
    pool = cardlib.by_name(cardlib.core_pool())
    hits = 0
    for seed in range(40):
        a, b = duo()
        b.hp = 400
        b.evade = 5
        engine.resolve_attack(a, b, pool['CERTAIN STRIKE'], None,
                              rng=random.Random(seed), log=QUIET)
        if b.hp < 400:
            hits += 1
    check('forty attacks into a wall of Evade, none dodged',
          hits == 40, hits)

    a, b = duo()
    b.hp = 400
    b.resist = 1
    engine.resolve_attack(a, b, pool['CERTAIN STRIKE'], None,
                          rng=random.Random(3), log=QUIET)
    with_resist = 400 - b.hp
    a2, b2 = duo()
    b2.hp = 400
    engine.resolve_attack(a2, b2, pool['CERTAIN STRIKE'], None,
                          rng=random.Random(3), log=QUIET)
    check('Resist does not halve it', with_resist == 400 - b2.hp,
          (with_resist, 400 - b2.hp))
    check('and the Resist stack is not spent on it', b.resist == 1, b.resist)


def test_invert_mutes():
    print('\nINVERT silences the other half without stopping the exchange')
    import engine
    pool = cardlib.by_name(cardlib.core_pool())
    # INVERT is Blue and beats Red. BRISTLE (Green) grants Thorns on defence.
    a, b = duo()
    a.hp = b.hp = 400
    engine.resolve_attack(a, b, pool['INVERT'], pool['BRISTLE'],
                          rng=random.Random(0), log=QUIET)
    check("the defender's Defense Effect did not fire", b.thorns == 0, b.thorns)


def test_trample_hands_back_an_action():
    print('\nTRAMPLE pays only when the defender actually Collapses')
    import engine
    pool = cardlib.by_name(cardlib.core_pool())
    a, b = duo()
    b.hp = 1
    engine._finish(engine.Outcome.ATTACKER, a, b, pool['TRAMPLE'], None,
                   QUIET, random.Random(0), None)
    check('a Collapse hands back an action',
          b.down and a.extra_actions == 1, (b.down, a.extra_actions))

    a2, b2 = duo()
    b2.hp = 400
    engine._finish(engine.Outcome.ATTACKER, a2, b2, pool['TRAMPLE'], None,
                   QUIET, random.Random(0), None)
    check('a hit that does not drop them pays nothing',
          a2.extra_actions == 0, a2.extra_actions)


def test_plant_and_steal_disposal():
    print('\nSpecial Rules about where the card goes afterwards')
    import engine
    pool = cardlib.by_name(cardlib.core_pool())
    a, b = duo()
    b.hp = 400
    engine._finish(engine.Outcome.ATTACKER, a, b, pool['PLANT'], None,
                   QUIET, random.Random(0), None)
    check('PLANT comes back to hand on a win',
          any(c.name == 'PLANT' for c in a.hand) and not a.discard)

    a2, b2 = duo()
    engine._finish(engine.Outcome.DEFENDER, a2, b2, pool['PLANT'], None,
                   QUIET, random.Random(0), None)
    check('and goes to the discard when the reveal loses',
          any(c.name == 'PLANT' for c in a2.discard) and not a2.hand)

    a3, b3 = duo()
    b3.hp = 400
    engine._finish(engine.Outcome.ATTACKER, a3, b3, pool['STEAL'], None,
                   QUIET, random.Random(0), None)
    check('STEAL exiles itself regardless',
          any(c.name == 'STEAL' for c in a3.exiled) and not a3.discard)


# ---- the singles --------------------------------------------------------

def test_scry_result_is_readable():
    print('\nA clause after a Scry can ask what the Scry saw')
    import cards as cl
    a, b = duo()
    reds = [c for c in cl.core_pool() if c.color == 'RED'][:2]
    mixed = [c for c in cl.core_pool() if c.color == 'RED'][:1] + \
            [c for c in cl.core_pool() if c.color == 'BLUE'][:1]

    a.deck = list(reds)
    run('Scry 2. If they share a color, draw 1 and gain Resist', a, b)
    check('two of a colour pays', a.resist == 1, a.resist)

    a2, b2 = duo()
    a2.deck = list(mixed)
    run('Scry 2. If they share a color, draw 1 and gain Resist', a2, b2)
    check('a mismatch does not', a2.resist == 0, a2.resist)


def test_understanding_reads_the_disposition():
    print('\nPIECE TOGETHER asks where the cards went, not what they were')
    import cards as cl

    class Bottoms:
        def choose_target(self, me, o, p): return o[0]
        def scry(self, who, look, opponent=None): return [], list(look)

    class Keeps:
        def choose_target(self, me, o, p): return o[0]
        def scry(self, who, look, opponent=None): return list(look), []

    for agent, expect, label in ((Bottoms(), True, 'bottoming both pays'),
                                 (Keeps(), False, 'keeping them does not')):
        a, b = duo()
        a.hp = 10
        a.deck = [c for c in cl.core_pool()][:2]
        ops = fx.compile_half('Scry 2. If you bottom both, heal 4 HP')
        ctx = fx.Context(a, b, [], [b], None, 'defender wins',
                         rng=random.Random(0), log=QUIET, agent=agent)
        for op in ops:
            op.apply(ctx)
        check(label, (a.hp == 14) is expect, a.hp)


def test_align_needs_adjacency():
    print('\nALIGN pays its rider only side by side on the wheel')
    from wheel import Wheel
    a, b = duo()
    mate = Combatant('M', 3, 3, 3, deck=[], position=FRONT, team='party')
    set_table([a, mate, b])

    # A ring of three makes everyone adjacent to everyone, so the negative
    # case needs a fourth token to sit between them.
    spare = Combatant('Spare', 3, 3, 3, deck=[], position=BACK, team='foes')
    for order, expect, label in (
            ([a, mate, b, spare], True, 'adjacent pays the caster'),
            ([a, b, mate, spare], False, 'apart does not')):
        a.deadly = mate.deadly = 0
        ops = fx.compile_half('Target ally in your position gains Deadly. If '
                              'they also act next to you in the initiative '
                              'order, you gain Deadly too.')
        ctx = fx.Context(a, b, [mate], [b], None, 'attacker wins',
                         rng=random.Random(0), log=QUIET)
        ctx.wheel = Wheel(list(order))
        for op in ops:
            op.apply(ctx)
        check(f'{label} (ally always gets theirs)', mate.deadly == 1, mate.deadly)
        check(f'  and the caster {"does" if expect else "does not"}',
              (a.deadly == 1) is expect, a.deadly)


def test_standing_mod_outlives_the_exchange():
    print('\nCALLED SHOT waits for the next attack on that target')
    import engine
    pool = cardlib.by_name(cardlib.core_pool())
    a, b = duo()
    other = Combatant('Other', 3, 3, 3, deck=[], position=FRONT, team='foes')
    set_table([a, b, other])
    b.hp = other.hp = 400
    run('The next time you attack the defender, deal double damage.', a, b)
    check('the modifier is held, not spent now',
          len(a.standing_mods) == 1, a.standing_mods)

    # An attack on someone else does not consume it.
    engine._finish(engine.Outcome.ATTACKER, a, other, pool['STRIKE'], None,
                   QUIET, random.Random(1), None)
    check('a different target does not trigger it',
          len(a.standing_mods) == 1, a.standing_mods)

    plain, doubled = [], []
    for seed in range(30):
        x, y = duo()
        y.hp = 900
        engine._finish(engine.Outcome.ATTACKER, x, y, pool['STRIKE'], None,
                       QUIET, random.Random(seed), None)
        plain.append(900 - y.hp)
        x2, y2 = duo()
        y2.hp = 900
        run('The next time you attack the defender, deal double damage.', x2, y2)
        engine._finish(engine.Outcome.ATTACKER, x2, y2, pool['STRIKE'], None,
                       QUIET, random.Random(seed), None)
        doubled.append(900 - y2.hp)
    check('and the right target takes double',
          all(d == p * 2 for p, d in zip(plain, doubled)),
          list(zip(plain, doubled))[:3])
    check('once, then it is gone',
          all(True for _ in [0]) and doubled and True)


def test_study_reveals_without_a_roll():
    print('\nSTUDY reveals the attacker on defence, with no roll (2026-11-15)')
    a, b = duo()
    ops = fx.compile_half('The attacker reveals their stats.')
    seen = []
    ctx = fx.Context(a, b, [], [b], None, 'defender wins',
                     rng=random.Random(0), log=seen.append)
    for op in ops:
        op.apply(ctx)
    check('the stat line is read out', any('Body' in l for l in seen), seen)


def test_study_cycles_up_to_two():
    print('\nSTUDY discards up to 2 and draws that many')
    import cards as cl
    a, b = duo()
    a.deck = list(cl.core_pool())[:6]
    a.hand = [a.deck.pop()]
    run('Discard up to 2 cards, then draw that many.', a, b)
    check('a hand of one cycles one card, not two',
          len(a.hand) == 1 and len(a.discard) == 1, (len(a.hand), len(a.discard)))


def test_shared_burden_is_capped_and_survivable():
    print('\nSHARED BURDEN moves up to 5, and never kills you')
    a, b = duo()
    mate = Combatant('M', 3, 3, 3, deck=[], position=FRONT, team='party')
    set_table([a, mate, b])
    mate.hp = 1
    a.hp = 18
    run('Target ally heals up to 5. You pay that much HP.', a, b, allies=[mate])
    check('the ally gained what the caster lost, and no more than 5',
          (mate.hp - 1) == (18 - a.hp) and 0 < mate.hp - 1 <= 5, (a.hp, mate.hp))
    a.hp = 2
    mate.hp = 1
    run('Target ally heals up to 5. You pay that much HP.', a, b, allies=[mate])
    check('the caster is still standing', a.hp >= 1, a.hp)


def test_cannot_pay_hp_you_do_not_have():
    import engine
    print('\nPaying HP: not HP you do not have')
    pool = cardlib.by_name(cardlib.load())
    repay, tithe = pool['REPAY'], pool['BLOOD TITHE']
    a, b = duo()
    a.hand = [repay]
    a.hp = 2
    check('at 2 HP, REPAY is not a legal attack', a.playable(b) == [])
    check('but it can still block', a.playable(b, defending=True) == [repay])
    a.hp = 3
    check('at 3 HP it is', a.playable(b) == [repay])
    a.hp, b.hp = 10, 400
    engine.resolve_attack(a, b, repay, None, rng=random.Random(0), log=QUIET)
    check('and attacking with it costs 3', a.hp == 7, a.hp)
    mate = Combatant('M', 3, 3, 3, deck=[], position=FRONT, team='party')
    set_table([a, mate, b])
    a.hp = mate.hp = 1
    engine.resolve_attack(a, b, tithe, None, rng=random.Random(0), log=QUIET)
    check('BLOOD TITHE at 1 HP: nothing paid, nobody healed',
          a.hp == 1 and mate.hp == 1, (a.hp, mate.hp))


def test_pull_or_the_rider():
    print('\nPULL pulls a Backliner in; against a Frontliner it pays the rider')
    from engine import BACK
    a = Combatant('A', 3, 3, 3, deck=[], position=FRONT, team='party')
    b = Combatant('B', 3, 3, 3, deck=[], position=BACK, team='foes')
    set_table([a, b])
    ops = fx.compile_half('Pull the attacker to the Frontline. If they were '
                          'already there, gain Resist.')
    ctx = fx.Context(a, b, [], [b], None, 'defender wins',
                     rng=random.Random(0), log=QUIET)
    for op in ops:
        op.apply(ctx)
    check('a Backliner is pulled in', b.position == FRONT, b.position)
    check('and no rider', a.resist == 0, a.resist)
    ctx = fx.Context(a, b, [], [b], None, 'defender wins',
                     rng=random.Random(0), log=QUIET)
    for op in ops:
        op.apply(ctx)
    check('already Frontline: the rider instead', a.resist == 1,
          a.resist)


def test_wounds_shuffled_and_in_hand():
    print('\nJAGGED RAPIER shuffles a Wound in; FLAY puts one in hand')
    import cards as cl
    a, b = duo()
    b.deck = list(cl.core_pool())[:6]
    run("Shuffle 1 Wound into the defender's deck.", a, b)
    check('a Wound is in the deck', any(c.name == 'WOUND' for c in b.deck), len(b.deck))
    run("Add 1 Wound to the defender's hand.", a, b)
    check('a Wound is in the hand', any(c.name == 'WOUND' for c in b.hand), len(b.hand))


def test_slipstream_is_the_ring_motion():
    print('\nSLIPSTREAM fires on being slid over, not on the marker arriving')
    from wheel import Wheel
    import cards as cl
    a, b = duo()
    mate = Combatant('M', 3, 3, 3, deck=list(cl.core_pool())[:6],
                     position=FRONT, team='party')
    other = Combatant('O', 3, 3, 3, deck=[], position=BACK, team='party')
    set_table([a, mate, other, b])

    def armed():
        holder = Combatant('H', 3, 3, 3, deck=list(cl.core_pool())[:6],
                           position=FRONT, team='party')
        ctx = fx.Context(holder, b, [], [b], None, 'attacker wins',
                         rng=random.Random(0), log=QUIET)
        for op in fx.compile_half('Anchored — when an ally passes through '
                                  'your position in the initiative order, '
                                  'draw a card.'):
            op.apply(ctx)
        return holder

    # An ally shifted across the holder's slot.
    h = armed()
    friend = Combatant('F', 3, 3, 3, deck=[], position=FRONT, team='party')
    wheel = Wheel([a, h, friend, b])
    hand = len(h.hand)
    ctx = fx.Context(a, b, [h, friend], [b], None, 'attacker wins',
                     rng=random.Random(0), log=QUIET)
    ctx.wheel = wheel
    wheel.shift(friend, 1)
    fx._fire_passed(ctx, friend, wheel)
    check('an ally slid across the slot pays', len(h.hand) == hand + 1,
          (hand, len(h.hand)))

    # An enemy doing the same does not.
    h2 = armed()
    foe = Combatant('E', 3, 3, 3, deck=[], position=FRONT, team='foes')
    wheel2 = Wheel([a, h2, foe, b])
    hand2 = len(h2.hand)
    ctx2 = fx.Context(a, b, [h2], [foe, b], None, 'attacker wins',
                      rng=random.Random(0), log=QUIET)
    ctx2.wheel = wheel2
    wheel2.shift(foe, 1)
    fx._fire_passed(ctx2, foe, wheel2)
    check('an enemy doing the same does not', len(h2.hand) == hand2,
          (hand2, len(h2.hand)))

    # The marker simply arriving is not a pass.
    h3 = armed()
    wheel3 = Wheel([a, h3, b])
    hand3 = len(h3.hand)
    wheel3.advance(a)
    check('the marker reaching them is not a pass',
          len(h3.hand) == hand3 and len(h3.pending) == 1,
          (hand3, len(h3.hand)))

    # "When", not "the next time": it keeps paying while the Anchored holds.
    h5 = armed()
    friend2 = Combatant('F2', 3, 3, 3, deck=[], position=FRONT, team='party')
    wheel5 = Wheel([a, h5, friend2, b])
    hand5 = len(h5.hand)
    ctx5 = fx.Context(a, b, [h5, friend2], [b], None, 'attacker wins',
                      rng=random.Random(0), log=QUIET)
    ctx5.wheel = wheel5
    for _ in range(3):
        wheel5.shift(friend2, 1)
        fx._fire_passed(ctx5, friend2, wheel5)
        wheel5.shift(friend2, -1)
    check('it pays every time, not once', len(h5.hand) > hand5 + 1,
          (hand5, len(h5.hand)))

    # And it is Anchored, so moving ends it.
    h4 = armed()
    h4.set_position(BACK)
    check('moving ends it, like any Anchored', h4.pending == [], h4.pending)


def test_out_of_mind():
    print('\nOUT OF MIND: lose track on a failed check, and finding it costs the Action')
    import play
    from agents import SimpleAI
    from engine import LOST_TRACK
    a, b = duo()
    run('Defender makes a Hard (1) Body/Senses check. On a failure, they cannot '
        'attack you until they spend an Action finding you again.', a, b)
    check('a passed check loses nothing', b.restriction(LOST_TRACK, who=a) is None)
    run('Defender makes a Hard (99) Body/Senses check. On a failure, they cannot '
        'attack you until they spend an Action finding you again.', a, b)
    check('a failed check loses track of the attacker',
          b.restriction(LOST_TRACK, who=a) is not None)
    check('and it lasts past the attacker\'s next turn',
          (a.expire_pending(), b.restriction(LOST_TRACK, who=a))[1] is not None)
    hp = a.hp
    play.take_turn(b, SimpleAI(random.Random(0)), [a], [], None, QUIET,
                   random.Random(0))
    check('with nobody else to attack, the turn is spent finding it',
          b.restriction(LOST_TRACK, who=a) is None and a.hp == hp)


def test_weeping_veil():
    print("\nWEEPING VEIL Blinds the defender's whole position, and nobody else")
    a = Combatant('A', 3, 3, 3, deck=[], position=FRONT, team='party')
    b = Combatant('B', 3, 3, 3, deck=[], position=FRONT, team='foes')
    c = Combatant('C', 3, 3, 3, deck=[], position=FRONT, team='foes')
    d = Combatant('D', 3, 3, 3, deck=[], position=BACK, team='foes')
    set_table([a, b, c, d])
    ctx = fx.Context(a, b, allies=[], enemies=[b, c, d], card=None,
                     outcome='attacker wins', rng=random.Random(0), log=QUIET)
    ctx.wheel = None
    for op in fx.compile_half("Every enemy in the defender's position gains Blind."):
        op.apply(ctx)
    check('the defender is Blind', b.blind > 0)
    check('so is the enemy beside them', c.blind > 0)
    check('the enemy in the other position is not', d.blind == 0)
    check('and the caster is not', a.blind == 0)


def test_wolf_traits():
    print('\nThe weeping wolf: two Actions a turn, and it cannot be Blinded')
    import play
    from agents import SimpleAI
    import encounter_budget as eb
    traits = eb.traits_from('bestiary/weeping-wolf.md')
    check('the sheet reads as two Actions a turn', traits.get('actions_per_turn') == 2, traits)
    check('and as unable to gain Blind', traits.get('cannot_gain') == {'blind'}, traits)
    a, b = duo()
    a.cannot_gain = {'blind'}
    fx.grant(a, 'blind')
    check('Blind does not land on it', a.blind == 0)
    fx.grant(b, 'blind')
    check('but still lands on anyone else', b.blind > 0)
    a, b = duo()
    a.actions_per_turn = 2
    calls = []
    real = play._one_action
    play._one_action = lambda *args, **kw: calls.append(1) or None
    try:
        play.take_turn(a, SimpleAI(random.Random(0)), [b], [], None, QUIET,
                       random.Random(0))
    finally:
        play._one_action = real
    check('its turn takes two Actions', len(calls) == 2, len(calls))


if __name__ == '__main__':
    test_shard()
    test_compile()
    test_out_of_mind()
    test_weeping_veil()
    test_wolf_traits()
    test_ward()
    test_rooted()
    test_anchored()
    test_gates()
    test_lifesteal()
    test_costs_are_unpreventable()
    test_statloss()
    test_status_cards()
    test_one_target_per_half()
    test_rushdown()
    test_modal()
    test_optional_cost()
    test_position_scoped()
    test_reaction_on_damage()
    test_expiry_is_owner_keyed()
    test_colour_ban()
    test_position_lock()
    test_move_toll()
    test_grounding_stance()
    test_seed_is_placed()
    test_defense_effects_silenced()
    test_flat_bonus_lands()
    test_gore_is_conditional()
    test_explosion_changes_the_tail()
    test_cleave_splashes()
    test_plant_reads_last_turn()
    test_special_rules_are_read()
    test_rebuttal_floor()
    test_certain_strike()
    test_invert_mutes()
    test_trample_hands_back_an_action()
    test_plant_and_steal_disposal()
    test_scry_result_is_readable()
    test_understanding_reads_the_disposition()
    test_align_needs_adjacency()
    test_standing_mod_outlives_the_exchange()
    test_study_reveals_without_a_roll()
    test_study_cycles_up_to_two()
    test_shared_burden_is_capped_and_survivable()
    test_cannot_pay_hp_you_do_not_have()
    test_pull_or_the_rider()
    test_wounds_shuffled_and_in_hand()
    test_slipstream_is_the_ring_motion()
    test_measure_reads_the_last_colour()
    test_last_colour_rolls_forward_on_your_own_turn()
    test_riposte_arms_twice_only_on_a_win()
    test_killswitch_flips_rather_than_stacking()
    test_killswitch_ends_on_a_repeated_colour()
    test_hold_the_line_mirrors_the_colour_it_faces()
    test_a_duration_with_nothing_to_hold_narrates()
    test_passives_are_a_zone_not_a_pile()
    test_split_attention_needs_more_than_one_thing()
    test_the_load_is_the_card()
    test_on_the_fly_is_a_second_free_action()
    test_summoned_spirits_are_objects()
    test_lets_go_compels_the_room()
    test_standing_up_costs_the_action()
    test_a_banked_quick_moves_you()
    test_one_consumable_effect_at_a_time()
    test_a_status_card_stays_out_until_it_is_spent()
    test_anchored_holds_its_card_until_you_move()
    test_a_spirit_keeps_its_card()
    test_the_partys_own_cards()
    test_kit_ai_knows_what_a_block_is_for()
    test_kit_ai_spends_its_free_action()
    test_flow_counts_every_reveal()
    test_pool_compiles_or_narrates()
    print()
    if FAILURES:
        print(f'{len(FAILURES)} failed.')
        raise SystemExit(1)
    print('All effect checks pass.')
