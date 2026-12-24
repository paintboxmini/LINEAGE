"""Shared pieces for the regression tests. Holds no state between tests.

The tests are numbered, and the number is in the method's name: `test_6_2_…`
is test 6.2. The first figure is the area:

    1  who gets attacked           test_targeting.py
    2  WEB LINE and Live Web       test_spinner_web.py
    3  Attack-line text            test_attack_lines.py
    4  creatures match their page  test_creature_pages.py
    5  seeds, 6  counting results  test_results.py
    7  differences from the rules  test_rules_gaps.py

**KNOWN_GAPS below is the regression baseline.** A test listed there describes
the right behaviour and fails today, so it is expected to fail and the suite
still passes. When a repair makes one pass, the suite goes red and names it:
delete its line here. That is the only place a gap is recorded.

A listed test may only fail by its assertion. One that crashes instead has
stopped testing anything, and is reported rather than excused.
"""

import collections
import copy
import functools
import os
import random
import re
import sys
import traceback
import unittest

import cards as cardlib
import encounter_budget as budget
import engine
import play
from agents import Agent, SimpleAI
from cards import Card
from engine import BACK, FRONT, Combatant, resolve_attack
from wheel import Wheel

REPO = cardlib.REPO
QUIET = lambda *a, **k: None

# number: why it fails today. `4.3 hauler` style keys are one creature each.
KNOWN_GAPS = {
    '1.1': 'creatures go for whoever has soaked the most, Down or not',
    '1.2': 'the same at high Mind',
    '1.3': 'party members do the same',
    '1.4': 'the Loft plan picks its own targets and does the same',
    '1.5': 'the Foulhaul keeps hitting somebody it should carry off',
    '1.9': 'a creature settles for the Down one rather than closing in',
    '1.12': 'the same, counted over whole fights',

    '2.1': "WEB LINE's Effect cannot be read past its second sentence",
    '2.2': 'so it never leaves anyone Rooted',
    '2.3': 'so it never leaves anyone Rooted',
    '2.5': 'so Ward has nothing to stop',
    '2.13': 'so the web never bites',
    '2.14': "CARRION PULL's Effect wraps, and only its first line is loaded",

    '3.2': 'TWIN STRIKE hits once',
    '3.3': "OVERCOMMIT's extra d8 is never rolled",
    '3.4': "OVERCOMMIT's Vulnerable never arrives",
    '3.5': "OVERCOMMIT's Vulnerable never arrives",
    '3.6': "TRACE's extra dice are never rolled",
    '3.8': "RHYTHM BREAK's extra die is never rolled",
    '3.10': 'PIECE TOGETHER never discards and never rolls the extra die',
    '3.12': "GUTTERING's extra die is never rolled",
    '3.14': "STILL COUNTING's extra die is never rolled",
    '3.18': 'TWIN STRIKE hits once',
    '3.19': 'TWIN STRIKE hits once',
    '3.20 deadly': 'TWIN STRIKE hits once',
    '3.20 weak': 'TWIN STRIKE hits once',
    '3.20 resist': 'TWIN STRIKE hits once',
    '3.20 vulnerable': 'TWIN STRIKE hits once',
}


def _gaps(number, why, slugs):
    for slug in slugs.split():
        KNOWN_GAPS[f'{number} {slug}'] = why


_gaps('4.1', "a boss's own HP total is ignored",
      'mutated-grid-spinner root-heart the-patient-host wrack-mother')
_gaps('4.2', 'Armour on the page is never put on',
      'blowback-beetle bone-collector delve-roller gluttony-abomination gowra '
      'stiltjaw trisect wrack-hauler')
_gaps('4.3', 'random cards stand in for the blank deck',
      'blowback-beetle bone-collector borrower briar-scratcher briarbundles '
      'briarwatch-jackalope chitterer corrupted-bather delve-roller duskwick '
      'flapjack-octopus flower-snake fogcaller foulhaul gene-thief-tardigrade '
      'gollop kiwi-bird minotaur muirn-hunter ocellus phase-leach redjaw '
      'rootstalker shockquills skeinwing spooklight stiltjaw stonecoil '
      'the-descended tollbird toughs void-runner wall-reader wallows-slime '
      'wrack-hauler wrack-spinner')
_gaps('4.4', 'random cards stand in for the written deck',
      'alignment-marshal ashgrazer fermata gluttony-abomination gowra '
      'grid-spinner hullback mutated-grid-spinner the-first-bundle '
      'the-patient-host tithe-engine trisect weeping-wolf wrack-mother')

KNOWN_GAPS.update({
    '4.5': "the Minotaur's own cards live in a file of another name",
    '4.8': 'one tool gives the Hauler its Armour and deck, the other does not',
    '4.9': 'the sweep leaves Live Web off',

    '5.1': 'the generic party rolls on an unseeded source',
    '5.2': 'the creatures roll on an unseeded source',
    '5.4': 'the stand-ins roll on an unseeded source',

    '6.2': 'the winner is only checked before a turn, never after the last',
    '6.4': 'the sweep has nowhere to show a draw',
    '6.5': 'the fights table has nowhere to show a draw',
    '6.6 sweep': 'only wins are shown',
    '6.6 fights': 'only wins are shown',
    '6.7': 'both sides Down is counted as a party loss',
    '6.8': 'both sides Down is counted as a party loss',

    '7.1': 'Rushdown only exists on cards, not as an Action',
    '7.2': 'Quick cannot Rushdown',
    '7.3': 'Staggered never skips a defence',
    '7.4': 'Staggered eats the whole turn, even with nothing to attack',
    '7.5': 'Blind nobody uses never ends',
    '7.7': 'Resist and Vulnerable cancel but neither is used up',
    '7.8': 'cover comes along to the Frontline',
    '7.9': 'cover comes along to the Frontline',
    '7.10': 'temporary HP does not exist yet',
    '7.11': 'Thorns only bites when the hit does damage',
    '7.12': 'Thorns only bites when the hit does damage',
    '7.14': 'nothing checks for a maximum HP of 0',
    '7.15': "a creature that can't attack loses its whole Action",
    '7.17': 'creatures never think of a Rushdown',
    '7.18': 'creatures never think of a Rushdown on a Quick',
})

SEEN = {}     # number -> test id, filled as the test classes are built


def _numbered(name, fn):
    """`test_4_3__wrack_mother` -> ('4.3 wrack-mother', the wrapped test)."""
    m = re.match(r'test_(\d+)_(\d+)(?:__(\w+)|_[a-z]\w*)$', name)
    if not m:
        raise ValueError(f'{name} has no test number in it')
    number = f'{m[1]}.{m[2]}'
    if m[3]:
        number += ' ' + m[3].replace('_', '-')
    if number in SEEN:
        raise ValueError(f'two tests are numbered {number}')
    SEEN[number] = name

    @functools.wraps(fn)
    def test(self):
        gap = number in KNOWN_GAPS
        try:
            fn(self)
        except (AssertionError, unittest.SkipTest):
            raise
        except Exception:
            if not gap:
                raise
            # Returning makes this an unexpected success, which is red.
            traceback.print_exc()
            print(f'\n{number} crashed instead of failing. It is a known gap, '
                  'but it is not testing anything until that is fixed.',
                  file=sys.stderr)
            return
        if gap:
            print(f'\n{number} passes now. If that is a repair, delete '
                  f"'{number}' from KNOWN_GAPS in testkit.py.",
                  file=sys.stderr)
    test.number = number
    return unittest.expectedFailure(test) if number in KNOWN_GAPS else test


class Regression(unittest.TestCase):
    """Numbers every test, and clears the state the engine shares."""

    def __init_subclass__(cls, **kw):
        super().__init_subclass__(**kw)
        for name, fn in list(vars(cls).items()):
            if name.startswith('test_'):
                setattr(cls, name, _numbered(name, fn))

    def setUp(self):
        engine.set_table([])
        engine.set_wheel(None)

    def swap(self, owner, name, value):
        """Replace something for one test and put it back afterwards."""
        self.addCleanup(setattr, owner, name, getattr(owner, name))
        setattr(owner, name, value)


def one_each(cls, prefix, slugs, body):
    """One numbered test per creature, so each is repaired on its own."""
    for slug in slugs:
        name = f'{prefix}__{slug.replace("-", "_")}'
        setattr(cls, name, _numbered(name, lambda self, s=slug: body(self, s)))


# ---- dice ---------------------------------------------------------------

class MaxDice(random.Random):
    """Every die shows its highest face."""
    def randint(self, a, b):
        return b


class MinDice(random.Random):
    """Every die shows a 1."""
    def randint(self, a, b):
        return a


class Rolls(random.Random):
    """These rolls, in this order."""
    def __new__(cls, *rolls):
        return super().__new__(cls, 0)

    def __init__(self, *rolls):
        super().__init__(0)
        self.rolls = list(rolls)

    def randint(self, a, b):
        assert self.rolls, f'asked for a d{b} nobody planned for'
        return self.rolls.pop(0)


# ---- cards --------------------------------------------------------------

_BY_NAME = {}


def card(name):
    """A private copy: the originals are shared between fights."""
    if not _BY_NAME:
        for c in cardlib.load():
            _BY_NAME.setdefault(c.name, c)
    return copy.copy(_BY_NAME[name])


def plain(color):
    """A card with nothing on it but its colour, reaching anywhere."""
    stat = {'RED': 'BODY', 'BLUE': 'MIND', 'GREEN': 'SOUL'}[color]
    return Card(name=f'PLAIN {color}', color=color, stat=stat, die=6,
                attack=f'{stat.title()} + d6', effect='None.',
                defense_effect='None.', range='Both')


# ---- combatants ---------------------------------------------------------

class Does(Agent):
    """Does as it is told, in order, then passes.

    The mechanical tests use this so a poor choice by the ordinary agent
    can't hide whether the rule itself works, or the reverse.
    """

    def __init__(self, *actions, free=None, blocks=True):
        super().__init__(random.Random(0))
        self.actions, self.free, self.blocks = list(actions), free, blocks

    def choose_action(self, me, foes, allies):
        return self.actions.pop(0) if self.actions else ('pass',)

    def choose_free_action(self, me, foes, allies):
        free, self.free = self.free, None
        return free

    def choose_attack(self, me, target):
        return next(iter(me.playable(target)), None)

    def choose_defense(self, me, attacker):
        opts = me.playable(attacker, defending=True)
        return opts[0] if opts and self.blocks else None


def fighter(name='A', team='party', body=3, mind=3, soul=3, position=FRONT,
            hand=(), agent=None, seed=1, **state):
    """`hand` takes card names or Cards. `state` sets anything else, like
    `hp=1` or `rooted=1`."""
    who = Combatant(name, body, mind, soul, [], position=position, team=team,
                    rng=random.Random(seed))
    who._agent = agent or Does()
    who.hand = [card(c) if isinstance(c, str) else c for c in hand]
    for key, value in state.items():
        assert hasattr(who, key), f'a combatant has no {key}'
        setattr(who, key, value)
    return who


def foe(name='B', **kw):
    return fighter(name, team='foes', **kw)


def floored(who, soaked=20):
    """Down, having visibly taken more than anybody else."""
    who.hp, who.down, who.seen_damage = 0, True, soaked
    return who


def hit(attacker, defender, played, block=None, dice=None):
    """One exchange. Returns the HP the defender lost."""
    engine.set_table([attacker, defender])
    before = defender.hp
    resolve_attack(attacker, defender,
                   card(played) if isinstance(played, str) else played,
                   card(block) if isinstance(block, str) else block,
                   rng=dice or MaxDice(0), log=QUIET)
    return before - defender.hp


def turn(who, *others, dice=None):
    """`who` takes one whole turn."""
    engine.set_table([who, *others])
    play.take_turn(who, who._agent, [o for o in others if o.team != who.team],
                   [o for o in others if o.team == who.team],
                   Wheel([who, *others]), QUIET, dice or random.Random(1))


def fight(party, foes, order=None, rounds=5, dice=None):
    """A whole fight. Returns what `play.run` calls the result."""
    return play.run(party, foes, Wheel(order or party + foes), QUIET,
                    dice or random.Random(1), max_rounds=rounds)


# How an agent asks to Rushdown. The rules name the move; these two shapes are
# only this suite's guess at how the engine will spell it. If a repair spells
# it differently, change it here and nowhere else.
def rushdown(target):
    return ('rushdown', target)


def quick_rushdown(target):
    return ('quick', 'rushdown', target)


# ---- creatures, as the sweep really builds them -------------------------

_BUILT = {}
POOL = cardlib.core_pool()


def sweep_sides(slug, **kw):
    """Both sides of the fight `encounter_budget.py` sets up for a creature,
    caught at the moment it would start. Goes through the tool's own front
    door, so a repair can be made anywhere inside it."""
    caught = []

    def stop(party, foes, *a, **k):
        caught.append((party, foes))
        return 'party'

    real, play.run = play.run, stop
    out, sys.stdout = sys.stdout, open(os.devnull, 'w')
    try:
        budget.sweep(slug, POOL, 1, 1, 1, **kw)
    finally:
        sys.stdout.close()
        play.run, sys.stdout = real, out
    return caught[0]


def swept(slug):
    """One creature from the sweep. Cached, so look and don't touch."""
    if slug not in _BUILT:
        _BUILT[slug] = sweep_sides(slug)[1][0]
    return _BUILT[slug]


def deck_of(who):
    """Every card it owns and how many, wherever they are now."""
    return collections.Counter(
        c.name for c in who.deck + who.hand + who.discard + who.exiled)
