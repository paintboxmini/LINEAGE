"""Named fights: the mixed encounters the pages quote numbers for.

`encounter_budget.py` answers "how many of a creature is a fight". This
answers "how hard is Room 16", against the party that is actually playing
(`party.py`), with the Traits a page describes running rather than
approximated.

    python3 fights.py                      # every fight below
    python3 fights.py mother               # only the ones that match
    python3 fights.py --without Flint      # somebody couldn't make it
    python3 fights.py --warned             # each sets up one Ongoing first
    python3 fights.py --stand-ins          # three random drafts instead

Read a number here as a rough guide (`rules/gm-guide.md`, How many of them).
The party never retreats, never uses the room, and has no ideas, and some of
what a creature can do isn't run.

`downs` is how many times somebody goes Down in a fight, so a character who is
healed and dropped again is two. `any` is how many fights in a hundred have
one at all.
"""

import argparse
import os
import random
from multiprocessing import Pool

import cards as cardlib
import encounter_budget as budget
import engine
import party as real
import play
from agents import SimpleAI
from engine import BACK, FRONT, Combatant, d
from wheel import Wheel


_CARDS = {}


def _card(name):
    if not _CARDS:
        for c in cardlib.load():
            _CARDS.setdefault(c.name, c)
    return _CARDS[name]


def creature(name, st, deck, rng, position=FRONT, armour=0, hp=0):
    """`st` is Mind / Body / Soul; `deck` is card names; `hp` is a boss's own
    total, if its page states one."""
    c = Combatant(name, mind=st[0], body=st[1], soul=st[2],
                  deck=[_card(n) for n in deck], position=position,
                  team='foes', rng=rng)
    if hp:
        c.carry_hp(hp)
    c._agent = SimpleAI(rng)
    c.armour = armour
    return c


def blanks(st, blue, red, green):
    """A blank deck: one card per colour, as many copies as the stat
    (`rules/gm-guide.md`, Running simple creatures from a blank deck)."""
    return [blue] * st[0] + [red] * st[1] + [green] * st[2]


# ---- the creatures of the Sunken Run ------------------------------------

def wrackclaw(rng, i=0, position=None):
    st = (1, 1, 1)
    return creature(f'Wrackclaw {i}', st,
                    blanks(st, 'CARRION PULL', 'PINCH', 'SIDELONG SCUTTLE'),
                    rng, position or (FRONT if i % 2 == 0 else BACK))


def hauler(rng, i=0, armour=1):
    st = (2, 6, 2)
    return creature(f'Hauler {i}', st,
                    blanks(st, 'CARRION PULL', 'BREAKER CLAW', 'TAIL BARB'),
                    rng, armour=armour)


def _spinner(name, st, rng, hp=0, live=False):
    c = creature(name, st, blanks(st, 'WEB LINE', 'SPINE LEG', 'CEILING WALK'),
                 rng, BACK, hp=hp)
    c.live_web = live
    return c


def spinner(rng, i=0):
    return _spinner(f'Spinner {i}', (4, 2, 2), rng)


def grid_spinner(rng, i=0, live=True):
    st = budget.stat_block(os.path.join(budget.REPO, 'bestiary',
                                        'grid-spinner.md'))
    return _spinner(f'Grid Spinner {i}', (st['mind'], st['body'], st['soul']),
                    rng, live=live)


def join(new, after, wheel, log):
    """A combatant arriving mid-fight goes in right after whoever brought it
    (`rules/combat.md`, Initiative)."""
    engine.set_table(engine.table() + [new])
    wheel.add_after(new, after)
    new.draw_up()
    log(f'  {new.name} joins the fight.')


MOTHER = ('DRAW IN', 'NAILED', 'VEIL', 'TAINT', 'UNRAVEL', 'HELD UNDER',
          'IRON GRIP', 'GRAPPLE', 'REND', 'PULL', 'GORE', 'CLEAVE', 'SWADDLE',
          'BIND', 'PATIENCE OF STONE', 'HEAVE AND HAUL', 'CONSUME', 'BRISTLE')


def mother(rng, a_turn=0):
    """The Wrack Mother. Brood: `a_turn` Wrackclaws at the start of each of
    her turns, never more than four above 0 HP (`bestiary/wrack-mother.md`;
    Drew, 2026-12-24)."""
    c = creature('The Wrack Mother', (5, 7, 6), MOTHER, rng, hp=48)
    born = [100]

    def brood(who, wheel, log, rng):
        if who.down:
            return
        for _ in range(a_turn):
            out = sum(1 for f in engine.table()
                      if f.name.startswith('Wrackclaw') and f.hp > 0)
            if out >= 4:
                return
            born[0] += 1
            join(wrackclaw(rng, born[0], FRONT), who, wheel, log)
    if a_turn:
        c.at_turn_start = brood
    return c


def mutated(rng):
    return _spinner('The Mutated Grid Spinner', (4, 7, 5), rng, hp=50, live=True)


def hatchling(rng, i=0):
    return _spinner(f'Hatchling {i}', (1, 1, 1), rng, live=True)


def egg_sac(rng):
    """An Object, 20 HP, Frontline. Its token is only the clock: one more
    hatchling at the start of every round after the first, taking its place
    right after the Spinner (`bestiary/mutated-grid-spinner.md`)."""
    c = creature('The egg sac', (0, 0, 20), (), rng)
    c.is_object = True
    c.rounds_up = 0

    def hatch(who, wheel, log, rng):
        who.rounds_up += 1
        if who.rounds_up > 1:
            parent = next((f for f in wheel.order()
                           if f.name == 'The Mutated Grid Spinner'), who)
            join(hatchling(rng, who.rounds_up), parent, wheel, log)
    c.at_turn_start = hatch
    return c


# ---- running one --------------------------------------------------------

def _aim_at_the_sac(member, sac, boss, plan):
    """How the party handles the egg sac, which is a choice the page is
    about rather than something to leave to a default."""
    ordinary = member._agent._weakest

    def pick(options):
        now = {'at once': True,
               'once one hatches': sac.rounds_up > 1,
               'after the Spinner': not boss.alive() or boss.down,
               'never': False}[plan]
        if sac in options and sac.alive() and now:
            return sac
        return ordinary([o for o in options if o is not sac] or options)
    member._agent._weakest = pick
    # A stand-in would otherwise go for any Object it can reach, the way a
    # clever creature does (`agents.SimpleAI._pick_target`).
    member._agent._pick_target = lambda me, options: pick(options)


def _go_first_for(member, name):
    """The party deals with one kind of enemy before it looks at the rest."""
    ordinary = member._agent._weakest

    def pick(options):
        return ordinary([o for o in options if o.name.startswith(name)]
                        or options)
    member._agent._weakest = pick
    member._agent._pick_target = lambda me, options: pick(options)


def run(foes, rng, names=real.NAMES, warned=False, stand_ins=False, sac=None,
        log=None, new=0, first=None):
    """One fight. `foes` builds the other side fresh from an rng. Returns how
    it ended (`play.ENDINGS`), the party's HP left, how many times somebody went
    Down, and how many hatchlings there had been.

    `new` sends in that many brand-new characters instead (`budget.NEW_PARTY`).
    A creature with `meets` set gets to see the party before anyone rolls."""
    if new:
        pool = cardlib.core_pool()
        side = [budget.make(n, st, pool, pos, 'party', rng)
                for n, st, pos, _ in budget.NEW_PARTY[:new]]
    elif stand_ins:
        pool = cardlib.core_pool()
        side = [budget.make(n, st, pool, pos, 'party', rng)
                for (n, st, pos, _), who in zip(budget.PARTY,
                                                ('Code', 'Flint', 'Caine'))
                if who in names]
    else:
        side = real.party(rng, names)
    other = foes(rng)
    budget.string_the_web(side, other)
    for f in other:
        meets = getattr(f, 'meets', None)
        if meets is not None:
            meets(side, rng)
    clock = next((f for f in other if f.name == 'The egg sac'), None)
    if clock is not None:
        for c in side:
            _aim_at_the_sac(c, clock, other[0], sac or 'once one hatches')
    if first:
        for c in side:
            _go_first_for(c, first)
    everyone = side + other
    rolled = [(d(6, rng) + c.soul, c.soul, c.team == 'party', c)
              for c in everyone if c is not clock]
    rolled.sort(key=lambda t: (-t[0], -t[1], not t[2]))
    wheel = Wheel(([clock] if clock else []) + [c for *_, c in rolled])
    for c in everyone:
        c.draw_up()
    result = play.run(side, other, wheel, log or (lambda *a: None), rng,
                      max_rounds=30, prepared=('party',) if warned else ())
    return (result, sum(max(0, c.hp) for c in side),
            sum(c.collapses for c in side),
            sum(1 for c in engine.table() if c.name.startswith('Hatchling')))


def claws(n):
    return lambda rng: [wrackclaw(rng, i) for i in range(n)]


def mix(*makers):
    """Several creatures at once: a maker gives one creature or a list."""
    def build(rng):
        out = []
        for m in makers:
            got = m(rng)
            out += got if isinstance(got, list) else [got]
        return out
    return build


def two(maker, n=2):
    return lambda rng: [maker(rng, i) for i in range(n)]


LOFT = mix(mutated, hatchling, egg_sac)

FIGHTS = [
    ('Three Wrackclaws', claws(3), {}),
    ('Five Wrackclaws', claws(5), {}),
    ('One Hauler', hauler, {}),
    ('A Hauler + two Wrackclaws', mix(hauler, claws(2)), {}),
    ('Two Haulers', two(hauler), {}),
    ('One Spinner', spinner, {}),
    ('A Spinner + three Wrackclaws', mix(spinner, claws(3)), {}),
    ('Two Spinners + two Wrackclaws', mix(two(spinner), claws(2)), {}),
    ('A Hauler, a Spinner + two Wrackclaws',
     mix(hauler, spinner, claws(2)), {}),
    ('One Grid Spinner', grid_spinner, {}),
    ('A Grid Spinner + three Wrackclaws', mix(grid_spinner, claws(3)), {}),
    ('Two Grid Spinners + two Wrackclaws',
     mix(two(grid_spinner), claws(2)), {}),
    ('Three Grid Spinners', two(grid_spinner, 3), {}),
    ('Four Grid Spinners', two(grid_spinner, 4), {}),
    ('Loft: the sac at once', LOFT, {'sac': 'at once'}),
    ('Loft: the sac once one hatches', LOFT, {'sac': 'once one hatches'}),
    ('Loft: the Spinner first', LOFT, {'sac': 'after the Spinner'}),
    ('Loft: never the sac', LOFT, {'sac': 'never'}),
    ('The Mother, no brood', mother, {}),
    ('The Mother at Ebb, one a turn', lambda r: mother(r, 1), {}),
    ('The Mother at Flood, two a turn', lambda r: mother(r, 2), {}),
    ('The Mother at Ebb, clearing the Wrackclaws first',
     lambda r: mother(r, 1), {'first': 'Wrackclaw'}),
    ('The Mother at Flood, clearing the Wrackclaws first',
     lambda r: mother(r, 2), {'first': 'Wrackclaw'}),
    ('The Mother at Flood + a Spinner',
     mix(lambda r: mother(r, 2), spinner), {}),
    ('The Mother at Ebb + a Spinner',
     mix(lambda r: mother(r, 1), spinner), {}),
    ('The Mother at Ebb + a Grid Spinner',
     mix(lambda r: mother(r, 1), grid_spinner), {}),
    ('The Mother at Ebb + two Grid Spinners',
     mix(lambda r: mother(r, 1), two(grid_spinner)), {}),
    # The one straight fight on record to check against: won in five rounds,
    # nobody Down, seven HP left between them (`campaign/fight-record.md`,
    # fight 10). The Haulers' Armour was left off on the night.
    ('Session 7 as played, Code and Caine',
     mix(lambda r: [hauler(r, i, armour=0) for i in range(3)], two(spinner)),
     {'names': ('Code', 'Caine'), 'warned': True}),
]


def measure(job):
    label, runs, seed, options = job
    _, foes, extra = next(f for f in FIGHTS if f[0] == label)
    rng = random.Random(seed)
    results = []
    hp = downs = anybody = hatched = 0
    for _ in range(runs):
        r, h, dn, ht = run(mix(foes), rng, **{**options, **extra})
        results.append(r)
        hp += h
        downs += dn
        anybody += dn > 0
        hatched += ht
    return (label, play.shares(results), hp / runs, downs / runs,
            100 * anybody / runs, hatched / runs)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('match', nargs='*')
    ap.add_argument('--runs', type=int, default=600)
    ap.add_argument('--seed', type=int, default=11)
    ap.add_argument('--without', action='append', default=[])
    ap.add_argument('--warned', action='store_true')
    ap.add_argument('--stand-ins', action='store_true')
    args = ap.parse_args(argv)
    names = tuple(n for n in real.NAMES if n not in args.without)
    options = dict(names=names, warned=args.warned, stand_ins=args.stand_ins)
    jobs = [(label, args.runs, args.seed, options) for label, _, _ in FIGHTS
            if not args.match or any(m.lower() in label.lower()
                                     for m in args.match)]
    print(f"{', '.join(names)}. {args.runs} fights a row, seed {args.seed}"
          + (', one Ongoing Effect set up first' if args.warned else '')
          + (', stand-ins' if args.stand_ins else '') + '.')
    print(f'{"":<50} party wins  losses   draws  both Down  HP left  downs  '
          'any  hatched')
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        for label, (won, lost, drawn, both), hp, downs, anybody, hatched \
                in pool.imap(measure, jobs):
            print(f'{label:<50} {won:9.1f}% {lost:6.1f}% {drawn:6.1f}% '
                  f'{both:9.1f}% {hp:8.1f} {downs:6.2f} {anybody:4.0f}'
                  + (f' {hatched:8.1f}' if hatched else ''), flush=True)


if __name__ == '__main__':
    main()
