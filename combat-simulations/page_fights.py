"""Every fight a creature or place page quotes a number for.

`fights.py` holds the Sunken Run. This holds the rest, read off the pages:
stats, HP, Armour and decks come from the markdown, and the Traits a page
describes run where the engine can run them. When a card or a rule changes,
run this and copy the lines that moved.

    python3 page_fights.py                 # all of them, about a minute
    python3 page_fights.py toughs stiltjaw # only the pages that match
    python3 page_fights.py guide           # `rules/gm-guide.md`
    python3 page_fights.py redjaw --runs 1000   # what goes on a page

The party is the one playing (`party.py`) unless a line says otherwise:
"new x3" is three brand-new characters, which is what the GM guide means by
any table. A rough guide: nobody here retreats, uses the room or has an idea,
and some of what a creature can do isn't run either.

`downs` is how many times somebody goes Down in a fight, so a character who is
healed and dropped again is two. `any` is how many fights in a hundred have
one at all.
"""

import argparse
import os
import random
import time
from multiprocessing import Pool

import cards as cardlib
import encounter_budget as budget
import effects as fx
import engine
import fights
import play
from cards import status_card
from engine import BACK, FRONT, d
from fights import mix

POOL = cardlib.core_pool()


def sheet(slug, i=0, which=0, position=None, folder='bestiary', deck=None,
          name=None):
    """The `which`th creature on a page, as its page has it."""
    path = os.path.join(budget.REPO, folder, slug + '.md')
    st = budget.stat_block(path, which)
    page = budget.read_page(path, which)
    if deck:
        page['deck'] = [fights._card(n) for n in deck]
    def build(rng):
        c = budget.make(f'{name or slug} {i}', st, POOL, position or
                        (FRONT if i % 2 == 0 else BACK), 'foes', rng, **page)
        if which == 0:
            for k, v in budget.traits_from(os.path.join(folder, slug + '.md')).items():
                setattr(c, k, set(v) if isinstance(v, set) else v)
        return c
    return build


def herd(maker, n, *also):
    """`n` of a creature, first in front and then alternating, and whatever
    else is with them."""
    return mix(*also, *[maker(i) for i in range(n)])


def plain(slug, which=0, **kw):
    return lambda i=0: sheet(slug, i, which, **kw)


# ---- Traits the pages describe -----------------------------------------

def foulhaul(i=0, which=0):
    """Reek: every enemy in the same position has 1 Weak, always, and a second
    Foulhaul adds nothing (`bestiary/foulhaul.md`)."""
    def build(rng):
        c = sheet('foulhaul', i, which)(rng)

        def reek(who, wheel, log, rng):
            if not who.weak and any(f.name.startswith('foulhaul') and f.alive()
                                    and not f.down and f.position == who.position
                                    for f in engine.table()):
                fx.grant(who, 'weak', log=log)

        def meets(side, rng):
            for p in side:
                p.at_turn_start = reek
        c.meets = meets
        return c
    return build


GRANDFATHER = ('DISTRACT', 'ANTICIPATE', 'STUDY', 'THE LONG REACH', 'STRIKE',
               'BREAK', 'SUNDER', 'TRAMPLE', 'PAIN IS FUEL', 'STAND', 'REND',
               'PATIENCE', 'DELAY', 'WITNESS')


def grandfather(rng):
    """Armour 2 and his own deck. WHAT IS OWED is left out: it makes him take
    a body and stop, which nobody in here would offer him."""
    c = fights.creature('Grandfather', (3, 8, 4), GRANDFATHER, rng, armour=2)
    return c


def minotaur(i=0, bond=False):
    """Grapple, Relentless, and with the track at 5 or more Labyrinth Bond's
    extra d6 (`bestiary/minotaur.md`)."""
    def build(rng):
        c = sheet('minotaur', i)(rng)

        def start(who, wheel, log, rng):
            if who.down:
                return
            foes = [p for p in engine.table() if p.team != who.team
                    and p.alive() and not p.down and not p.is_object]
            for p in foes:
                if p.rooted:
                    p.take(1, unpreventable=True, log=log)
            near = [p for p in foes if p.position == who.position
                    and not p.rooted and p.alive() and not p.down]
            if near:
                p = rng.choice(near)
                if d(10, rng) + d(10, rng) + max(p.body, p.soul) < 13:
                    fx.grant(p, 'rooted', log=log)
            if bond:
                who.standing_mods = [m for m in who.standing_mods
                                     if m['text'] != 'Labyrinth Bond']
                who.standing_mods.append(
                    {'bonus': d(6, rng), 'mult': 1, 'color': None,
                     'target': None, 'uses': 1, 'text': 'Labyrinth Bond'})
        c.at_turn_start = start
        return c
    return build


BARRACUDA = ('FLAY', "GAMBLER'S FOLLY", 'DEAD HEAT', 'DOUBLE DOWN', 'PARRY',
             'PRESSURE', 'CALLED SHOT', 'DISTRACT', 'MOCKERY', 'INTIMIDATE',
             'CONFRONT', 'SHADE AWAY')


def barracuda(rng):
    """The Hooked Blade: his attack damage shuffles a Wound into the deck of
    whoever took it (`characters/barracuda.md`)."""
    st = budget.stat_block(os.path.join(budget.REPO, 'characters', 'barracuda.md'))
    c = fights.creature('Barracuda', (st['mind'], st['body'], st['soul']),
                        BARRACUDA, rng, hp=44)

    def meets(side, rng):
        for p in side:
            ordinary = p.take

            def take(amount, *a, _p=p, _was=ordinary, **kw):
                dealt = _was(amount, *a, **kw)
                if dealt > 0 and kw.get('source') is c:
                    _p.deck.insert(rng.randint(0, len(_p.deck)),
                                   status_card('Wound'))
                return dealt
            p.take = take
    c.meets = meets
    return c


OFFICERS = [dict(mind=2, body=3, soul=2), dict(mind=2, body=4, soul=1),
            dict(mind=3, body=3, soul=1)]


def officers(n):
    """Seven points each and one JAGGED RAPIER (`bestiary/barracudas-crew.md`)."""
    return lambda rng: [
        budget.make(f'Officer {i}', OFFICERS[i], POOL,
                    FRONT if i % 2 == 0 else BACK, 'foes', rng,
                    sig=[fights._card('JAGGED RAPIER')]) for i in range(n)]


def stonecoil(i=0):
    """One of the mated pair, on the deck its room gives it."""
    return sheet('hollow-below-briarwatch', i, folder='quests',
                 name='Stonecoil', position=FRONT, deck=(
                     ['DRAG', 'COIL LATCH', 'PULL', 'VIBRATION LOCK'] * 2
                     + ['STILL GROUND', 'PATIENCE OF STONE', 'DARK CORRIDOR',
                        'SHED SKIN']))


DECKHANDS = [dict(mind=2, body=2, soul=1), dict(mind=1, body=3, soul=1),
             dict(mind=1, body=2, soul=2)]


def deckhands(n):
    return lambda rng: [
        budget.make(f'Deckhand {i}', DECKHANDS[i % 3], POOL,
                    FRONT if i % 2 == 0 else BACK, 'foes', rng,
                    sig=[fights._card('JAGGED RAPIER')]) for i in range(n)]


def bather(i=0):
    """Unraveling State. The page has the GM choose for effect; here it is
    drawn, which is the middle of what a GM might do."""
    def build(rng):
        c = sheet('corrupted-bather', i)(rng)

        def start(who, wheel, log, rng):
            who.standing_mods = [m for m in who.standing_mods
                                 if m['text'] != 'unraveling']
            state = rng.choice(('fluid', 'grounded', 'surging'))
            if state == 'fluid':
                fx.grant(who, 'evade', log=log)
                return
            if state == 'grounded':
                fx.grant(who, 'resist', log=log)
            else:
                who.take(1, unpreventable=True, log=log)
            who.standing_mods.append(
                {'bonus': d(4 if state == 'grounded' else 6, rng), 'mult': 1,
                 'color': None, 'target': None, 'uses': 1,
                 'text': 'unraveling'})
        c.at_turn_start = start
        return c
    return build


def in_water(maker, bonus=2):
    """Better in the Water: +2 on every attack."""
    def make(i=0):
        def build(rng):
            c = maker(i)(rng)
            c.standing_mods.append({'bonus': bonus, 'mult': 1, 'color': None,
                                    'target': None, 'uses': None,
                                    'text': 'in the water'})
            return c
        return build
    return make


def bedded_in(maker):
    """Armour 2, gone the moment it changes position, and back once it has
    ended a turn without moving since that turn began
    (`bestiary/spooklight.md`)."""
    def make(i=0):
        def build(rng):
            c = maker(i)(rng)

            c.armour += 2
            settled = [True]

            def moved():
                if settled[0]:
                    c.armour -= 2
                    settled[0] = False

            def end():
                if not settled[0] and not c.moved_this_turn:
                    c.armour += 2
                    settled[0] = True
            c.on_moved, c.at_turn_end = moved, end
            return c
        return build
    return make


BEATEN_BY = {'RED': 'BLUE', 'GREEN': 'RED', 'BLUE': 'GREEN'}


def hoodwit(i=0):
    """Says It Out Loud: it knows the colour coming from one person, whoever
    hurt it most since its last turn. HOLD THAT THOUGHT keeps a card out of a
    hand until it goes Down (`bestiary/hoodwit.md`). Nobody here answers the
    listening by changing what they play, or goes quiet."""
    def build(rng):
        c = sheet('hoodwit', i, position=BACK)(rng)
        c.ear, held, hurt = None, [], {}

        def start(who, wheel, log, rng):
            up = [p for p in engine.table() if p.team != who.team
                  and p.alive() and not p.down and not p.is_object]
            if up:
                most = max(hurt.get(p.name, 0) for p in up)
                c.ear = rng.choice([p for p in up
                                    if hurt.get(p.name, 0) == most])
                hurt.clear()
        c.at_turn_start = start
        ordinary = c._agent.choose_defense

        def block(me, attacker):
            said = getattr(attacker, 'said', None)
            if attacker is c.ear and said:
                cards = me.playable(attacker, defending=True)
                for want in (BEATEN_BY[said], said):
                    for card in cards:
                        if card.color == want:
                            return card
            return ordinary(me, attacker)
        c._agent.choose_defense = block

        def meets(side, rng):
            for p in side:
                if not hasattr(p, 'said'):
                    p.said = None

                    def say(me, target, _p=p, _was=p._agent.choose_attack):
                        card = _was(me, target)
                        _p.said = card.color if card and card.color \
                            in BEATEN_BY else None
                        return card
                    p._agent.choose_attack = say

                def take(amount, *a, _p=p, _was=p.take, **kw):
                    dealt = _was(amount, *a, **kw)
                    if dealt > 0 and kw.get('source') is c and _p.hand \
                            and c.color_this_turn == 'BLUE':
                        held.append((_p, _p.hand.pop(
                            rng.randrange(len(_p.hand)))))
                    return dealt
                p.take = take

            def struck(amount, *a, _was=c.take, **kw):
                dealt = _was(amount, *a, **kw)
                by = kw.get('source')
                if by is not None and dealt:
                    hurt[by.name] = hurt.get(by.name, 0) + dealt
                if c.down or not c.alive():
                    while held:
                        whose, card = held.pop()
                        whose.hand.append(card)
                return dealt
            c.take = struck
        c.meets = meets
        return c
    return build


def fellworm(trees=True):
    """Timber, and THE NEXT TREE's extra one on a hit
    (`bestiary/fellworm.md`). Nobody steps out from under a tree or shoves
    one, and the worm never leaves."""
    def build(rng):
        c = sheet('fellworm')(rng)
        falling = []

        def start(who, wheel, log, rng):
            if not trees or who.down or not who.alive():
                return
            for spot in falling:
                hurt = d(8, rng)
                for p in list(engine.table()):
                    if p.alive() and not p.is_object and p.position == spot \
                            and (spot == FRONT or p.team != who.team):
                        p.take(hurt, unpreventable=True, log=log)
            falling[:] = [FRONT if d(6, rng) <= 3 else BACK]
        c.at_turn_start = start

        def meets(side, rng):
            for p in side:
                def take(amount, *a, _p=p, _was=p.take, **kw):
                    dealt = _was(amount, *a, **kw)
                    if trees and dealt > 0 and kw.get('source') is c \
                            and c.color_this_turn == 'BLUE':
                        falling.append(_p.position)
                    return dealt
                p.take = take
        c.meets = meets
        return c
    return build


VAUN = ('FROM THE WATER', 'GRAPPLE', 'SKEWER', 'ENDURE', 'DO THE SUM', 'NAILED',
        'MARKED', 'FOR THE REST', 'PATIENCE', 'INSTINCT')
AMELIA = ('STRIKE', 'GUARD', 'DART', 'GROUNDING STANCE', 'ANTICIPATE',
          'CALLED SHOT', 'MARKED', 'FORESEE', 'INSTINCT', 'SHADE AWAY',
          'MOCKERY', 'BRISTLE')
HAND = ('DISTRACT', 'STRIKE', 'GUARD', 'SHADE AWAY')
HARLOCK = ('BOARDING ACTION', 'STRIKE', 'BREAK', 'SUNDER', 'PAIN IS FUEL',
           'STAND', 'THE PRICE', 'DEAD RECKONING', 'DISTRACT', 'ANTICIPATE',
           'CUT THE LINE', 'SHADE AWAY', 'RELEASE')
GOWRA_FLAT = ('DISTRACT', 'TAIL BLADE', 'TUSKWORK', 'STRIKE', 'BREAK', 'SUNDER',
              'TRAMPLE', 'REND', 'PAIN IS FUEL', 'PATIENCE', 'DELAY',
              'SHADE AWAY')


def person(name, stats, deck, hp=0):
    return lambda i=0: lambda rng: fights.creature(
        f'{name} {i}', stats, deck, rng, FRONT if i % 2 == 0 else BACK, hp=hp)


def harlock(i=0):
    def build(rng):
        c = person('Harlock', (4, 6, 3), HARLOCK)(i)(rng)
        budget._arm_running_hot(c)
        return c
    return build


vaun, hand = person('Vaun', (3, 4, 3), VAUN), person('Hand', (1, 2, 1), HAND)
amelia = person('Amelia', (4, 4, 4), AMELIA)
tough, slinger, boss = (plain('toughs', w, name=n) for w, n in
                        enumerate(('Tough', 'Slinger', 'Boss')))
stiltjaw, redjaw, wolf = plain('stiltjaw'), plain('redjaw'), plain('weeping-wolf')
gollop, hunter, glassgut = (plain(s) for s in ('gollop', 'muirn-hunter',
                                               'spooklight'))
duskwick, snake = plain('duskwick'), plain('flower-snake')
rootstalker = plain('rootstalker')
gowra_flat, gowra_den = plain('gowra', deck=GOWRA_FLAT), plain('gowra')


def claw(i=0):
    return lambda rng: fights.wrackclaw(rng, i)


TWO = {'names': ('Code', 'Caine')}
NEW = {'new': 3}
FIGHTS = []


def page(slug, *rows):
    for label, foes, *extra in rows:
        FIGHTS.append((slug, label, foes, extra[0] if extra else {}))


def counts(what, maker, numbers, extra=None, tag=''):
    return [(f'{n} {what}{tag}', herd(maker, n), extra or {}) for n in numbers]


page('wrackclaw', *counts('Wrackclaws', claw, (3, 5, 6, 8, 14)),
     *counts('Wrackclaws', claw, (3, 6, 8, 10), NEW, ', new x3'))
page('foulhaul', *counts('Foulhauls', foulhaul, (1, 2, 3, 4, 5)),
     ('Grandfather', grandfather),
     *[(f'Grandfather + {n}', herd(foulhaul, n, grandfather)) for n in (1, 2, 3)],
     *counts('Foulhauls', foulhaul, (2, 3, 4), NEW, ', new x3'))
page('toughs',
     ('3 Toughs', herd(tough, 3)),
     ('2 Toughs + 1 Slinger', herd(tough, 2, slinger(1))),
     ('Boss + 1 Tough + 1 Slinger', mix(boss(), tough(), slinger(1))),
     ('3 Toughs + 1 Slinger', herd(tough, 3, slinger(1))),
     ('2 Toughs + 2 Slingers', mix(tough(0), tough(2), slinger(1), slinger(3))),
     ('Boss + 2 Toughs + 1 Slinger', herd(tough, 2, boss(), slinger(1))),
     ('Boss + 3 Toughs + 1 Slinger', herd(tough, 3, boss(), slinger(1))),
     ('Boss + 2 Toughs + 2 Slingers',
      mix(boss(), tough(0), tough(2), slinger(1), slinger(3))),
     ('Boss + 1 Tough, Code + Caine', mix(boss(), tough()), TWO))
page('stiltjaw',
     ('Stiltjaw', stiltjaw()),
     *[(f'Stiltjaw + {n} Wrackclaws', herd(claw, n, stiltjaw()))
       for n in (1, 2, 3, 6)],
     ('2 Stiltjaws', herd(stiltjaw, 2)),
     ('Stiltjaw, Code + Caine', stiltjaw(), TWO),
     *[(f'Stiltjaw + {n} Wrackclaws, Code + Caine', herd(claw, n, stiltjaw()),
        TWO) for n in (1, 2)])
page('redjaw', *counts('Redjaws', redjaw, (3, 4, 5, 6, 7)))
page('gowra', *counts('Gowras, flat ground', gowra_flat, (1, 2)),
     *counts('Gowras, in the den', gowra_den, (1, 2)),
     *counts('Gowras, flat ground', gowra_flat, (1, 2), NEW, ', new x3'),
     *counts('Gowras, in the den', gowra_den, (1,), NEW, ', new x3'))
page('weeping-wolf', *counts('Wolves', wolf, (1, 2)))
page('gollop', *counts('Gollops', gollop, (2, 3, 4, 5, 6)))
page('muirn-hunter', *counts('hunters', hunter, (3, 4, 6)),
     ('Vaun + 3 hunters', herd(hunter, 3, vaun())),
     ('Vaun + 3 hunters, in the water',
      herd(in_water(hunter), 3, in_water(vaun)())))
page('spooklight', *counts('Glassguts', glassgut, (1, 2, 3, 4)),
     *counts('Glassguts, Bedded In', bedded_in(glassgut), (1, 2, 3, 4)),
     *counts('Glassguts, Bedded In', bedded_in(glassgut), (1, 2, 3, 4), NEW,
             ', new x3'))
page('hoodwit', ('1 Hoodwit', hoodwit()),
     *[(f'Hoodwit + {n} Wrackclaws', herd(claw, n, hoodwit()))
       for n in (2, 4, 6, 8)],
     ('Hoodwit + 4 Wrackclaws, Code + Caine', herd(claw, 4, hoodwit()), TWO),
     ('Hoodwit, new x3', hoodwit(), NEW),
     ('Hoodwit + 2 Wrackclaws, new x3', herd(claw, 2, hoodwit()), NEW))
page('fellworm', ('Fellworm, among trees', fellworm()),
     ('Fellworm, open ground', fellworm(False)),
     ('Fellworm, among trees, Code + Caine', fellworm(), TWO),
     ('Fellworm, among trees, new x3', fellworm(), NEW))
page('duskwick', *counts('Duskwicks', duskwick, (2, 3, 4, 5, 6, 7)),
     ('The Large One', plain('duskwick', 1)()))
page('barracuda', ('Barracuda', barracuda),
     *[(f'Barracuda + {n} officers', mix(barracuda, officers(n)))
       for n in (1, 2, 3)],
     *[(f'Barracuda + 3 officers + {n} deckhands',
        mix(barracuda, officers(3), deckhands(n))) for n in (1, 2)])
page('hollow-below-briarwatch',
     ('The mated Stonecoils', herd(stonecoil, 2)),
     ('The mated Stonecoils, new x3', herd(stonecoil, 2), NEW),
     ('The mated Stonecoils, new x4', herd(stonecoil, 2), {'new': 4}))
page('amelia', ('Amelia', amelia()), ('2 hands', herd(hand, 2)),
     ('Amelia + 2 hands', herd(hand, 2, amelia())))
page('the-drowned-temple', *counts('Flower Snakes', snake, (3, 4)),
     *counts('drowned faithful', bather, (3, 4)))
page('the-coil', *[
    (f'{n} Minotaur, Labyrinth Bond', herd(lambda i=0: minotaur(i, True), n))
    for n in (1, 2)],
    ('1 Minotaur, Labyrinth Bond, Code + Caine', minotaur(0, True), TWO))
def ordinary(mind, body, soul):
    """A creature that is only its stats, on random core cards. What the
    formula is about, before anybody's own cards get in the way."""
    st = dict(mind=mind, body=body, soul=soul)
    return lambda i=0: lambda rng: budget.make(
        f'Creature {i}', st, POOL, FRONT if i % 2 == 0 else BACK, 'foes', rng)


tiny = ordinary(1, 1, 1)
page('guide',
     *counts('of CTR 3', tiny, (6, 7, 8, 9, 10), NEW),
     *counts('of CTR 4', ordinary(1, 2, 1), (4, 5, 6, 7, 8), NEW),
     *counts('of CTR 6', ordinary(2, 2, 2), (3, 4, 5, 6, 7), NEW),
     *counts('of CTR 7', ordinary(2, 3, 2), (2, 3, 4, 5, 6), NEW),
     *counts('of CTR 9', ordinary(3, 3, 3), (2, 3, 4), NEW),
     *counts('of CTR 13', ordinary(4, 5, 4), (1, 2, 3), NEW),
     *[(f'{n} of CTR 3, {seats} players', herd(tiny, n), {'new': seats})
       for seats, n in ((2, 6), (4, 10), (5, 12))],
     *counts('Wrackclaws', claw, (8, 10), NEW),
     *counts('Rootstalkers', rootstalker, (4, 5, 6), NEW),
     *counts('Minotaurs', minotaur, (1, 2, 3), NEW),
     *[(f'1 Minotaur + {n} of CTR 3', herd(tiny, n, minotaur()), NEW)
       for n in (1, 2, 3, 4, 5)],
     ('2 Harlocks', herd(harlock, 2), NEW),
     ('2 Harlocks, 4 players', herd(harlock, 2), {'new': 4}))


def measure(job):
    at, runs, seed = job
    slug, label, foes, extra = FIGHTS[at]
    rng = random.Random(seed)
    ended, hp, downs, anybody = [], 0, 0, 0
    for _ in range(runs):
        r, h, dn, _ = fights.run(mix(foes), rng, **extra)
        ended.append(r)
        hp += h
        downs += dn
        anybody += dn > 0
    return (slug, label, play.shares(ended), hp / runs, downs / runs,
            100 * anybody / runs)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('match', nargs='*', help='page names, or parts of them')
    ap.add_argument('--runs', type=int, default=300)
    ap.add_argument('--seed', type=int, default=11)
    args = ap.parse_args(argv)
    jobs = [(i, args.runs, args.seed) for i, f in enumerate(FIGHTS)
            if not args.match or any(m.lower() in f[0] for m in args.match)]
    print(f'{args.runs} fights a row, seed {args.seed}.')
    print(f'{"":<46} party wins  losses   draws  both Down  HP left  downs  any')
    last, began = None, time.time()
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        for slug, label, (won, lost, drawn, both), hp, downs, anybody \
                in pool.imap(measure, jobs):
            if slug != last:
                print(f'\n{slug}')
                last = slug
            print(f'  {label:<44} {won:9.1f}% {lost:6.1f}% {drawn:6.1f}% '
                  f'{both:9.1f}% {hp:8.1f} {downs:6.2f} {anybody:4.0f}', flush=True)
    print(f'\n{time.time() - began:.0f}s')


if __name__ == '__main__':
    main()
