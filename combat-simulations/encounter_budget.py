"""How many of a thing is a fight?

The balance lever in Tales Untold is the number of opponents, not the
opponents' numbers — a weak creature is only weak alone. So this sweeps
count rather than stats: it runs the party against 1, 2, 3 ... copies of a
creature and reports where the fight stops being free and starts being
lethal.

    python3 encounter_budget.py                    # the default early roster
    python3 encounter_budget.py --runs 800
    python3 encounter_budget.py rootstalker ocellus
    python3 encounter_budget.py --max-count 8
    python3 encounter_budget.py wrackclaw --ours   # the party actually playing
    python3 encounter_budget.py wrackclaw --new 3  # three brand-new characters

Three parties can stand in the ring. `--ours` is the table that is playing,
on their own cards, Passives and gear (`party.py`). `--new N` is N characters
on their first night, nine stats each on random drafts, which is what
`rules/gm-guide.md` quotes and what "how hard is this for any table" means.
The default sits between: the current party's stats with random cards.
Mixed fights and the ones with special Traits live in `fights.py` and
`page_fights.py`.

Caveat that governs every number below: not every card is acted out. About nine in ten Effect halves in the core pool are modelled, and under two
thirds of everybody else's (`python3 effects.py` prints both). The rest are
read out and do nothing here, so a creature whose own cards are among them
measures easier than it is. Check before quoting a number. Treat a 50% line
as "a real fight" rather than a precise coin flip.
"""

import argparse
import io
import os
import random
import re
import sys

import cards as cardlib
import engine
import play
from engine import BACK, FRONT, Combatant, d
from agents import SimpleAI
from wheel import Wheel

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# The party's stats as they stand now, ten each: the stand-ins are the current
# party with random cards instead of their own.
PARTY = [
    ('Chris', dict(mind=4, body=3, soul=3), FRONT, 'campaign/chris.md'),
    ('Kevin', dict(mind=3, body=5, soul=2), FRONT, 'campaign/kevin.md'),
    ('Pat',   dict(mind=3, body=3, soul=4), BACK,  'campaign/pat.md'),
]

# Three characters on their first night, and a fourth and fifth for asking what
# another seat does: nine stats each (`rules/character-creation.md`, Starting
# Deck). The first three are this party before anybody advanced. **The GM
# guide's numbers are these**, because they are for any table.
NEW_PARTY = [
    ('Chris', dict(mind=4, body=3, soul=2), FRONT, 'campaign/chris.md'),
    ('Kevin', dict(mind=3, body=4, soul=2), FRONT, 'campaign/kevin.md'),
    ('Pat',   dict(mind=2, body=3, soul=4), BACK,  'campaign/pat.md'),
    ('Fourth', dict(mind=3, body=3, soul=3), BACK, None),
    ('Fifth', dict(mind=3, body=3, soul=3), FRONT, None),
]

STATS = re.compile(
    r'\*\*?(?:Mind (?P<m1>\d+) / Body (?P<b1>\d+) / Soul (?P<s1>\d+)'
    r'|Body (?P<b2>\d+) / Mind (?P<m2>\d+) / Soul (?P<s2>\d+))')


def stat_block(path, which=0):
    """Pull Mind/Body/Soul out of a bestiary or character file. `which` picks
    the second or third creature on a page that has more than one."""
    with open(path, encoding='utf-8') as fh:
        text = fh.read()
    found = list(STATS.finditer(text))
    if which >= len(found):
        return None
    g = found[which].groupdict()
    if g['m1'] is not None:
        return dict(mind=int(g['m1']), body=int(g['b1']), soul=int(g['s1']))
    return dict(mind=int(g['m2']), body=int(g['b2']), soul=int(g['s2']))


# Armour that is on from the start is stated at the head of a line: "Armour 2.",
# "**Trait — Shell:** Armour 1, permanently." Armour that arrives later or
# hangs on a condition is written inside a sentence, and is left out
# (Drew, 2026-12-24: only if the page has it on from the start).
ARMOUR = re.compile(r'(?m)^(?:\*\*)?(?:Trait — (?:[^*\n]*?:\*\*\s*)?)?'
                    r'(?:\*\*)?Armour (\d+)(?=[.,:*\n]|\s*$)')
NAME = r"[A-Z][A-Z'’\- ]+[A-Z]"
_CARDS = {}


def read_page(path, which=0):
    """HP, Armour and deck from one stat block on a page (the first, unless
    `which` says otherwise), as arguments for `make`. Anything the page
    doesn't state is left out.

    **A page with a Blank deck line runs from blanks**: one card per colour, as
    many copies as that colour's stat. Everything else runs the deck written
    out on its Deck line (`rules/gm-guide.md`, Running simple creatures from a
    blank deck). A page that names no cards gives no deck, and `make` falls
    back on its signature cards and a random fill.
    """
    if not _CARDS:
        for c in cardlib.load():
            _CARDS.setdefault(c.name, c)
    with open(path, encoding='utf-8') as fh:
        text = fh.read()
    blocks = list(STATS.finditer(text))
    text = text[blocks[which].start():
                blocks[which + 1].start() if len(blocks) > which + 1 else None]
    out = {}

    hp = re.search(r'HP (\d+)', text.split('\n')[0])
    if hp:
        out['hp'] = int(hp[1])
    armour = ARMOUR.search(text)
    if armour:
        out['armour'] = int(armour[1])

    blank = re.search(r'\*\*Blank deck[^\n]*', text)
    deck = re.search(r'\*\*Deck \(\d+[^\n]*', text)
    if blank:
        names = re.findall(rf'(?:Blue|Red|Green) — ({NAME})', blank[0])
    elif deck:
        names = re.findall(NAME, deck[0])
    else:
        return out
    named = [_CARDS[n] for n in names if n in _CARDS]
    if blank or 'blanks only' in deck[0].lower():
        st = stat_block(path, which)
        named = [c for c in named for _ in range(st[c.stat.lower()])]
    if named:
        out['deck'] = named
    return out


def find(slug):
    """A creature by slug, from bestiary/ first and then characters/."""
    for folder in ('bestiary', 'characters'):
        path = os.path.join(REPO, folder, slug + '.md')
        if os.path.exists(path):
            st = stat_block(path)
            if st:
                return st, os.path.join(folder, slug + '.md')
    return None, None


def make(name, st, pool, position, team, rng, sig=None, colors=None,
         deck=None, armour=0, hp=None):
    """Build the creature. `deck`, `armour` and `hp` are what its page says
    (`read_page`).

    Without a `deck`: signatures first and the rest filled by colour.

    The fill used to be `sig + deck[len(sig):]` — prepend the signatures and
    keep the tail of a correctly-coloured random deck. That silently broke
    the one rule every deck in the world obeys: **deck size equals total
    stats and each colour's count equals its matching stat** (`CLAUDE.md`,
    Derived math). Measured 2026-09-21 on the Wrackclaw, whose four cards
    should be 1 Blue / 2 Red / 1 Green: **none of five hundred builds were
    legal**, and the slot that should always have been Red came up Green
    about half the time.

    The slot matters more than it sounds on a small creature. A Wrackclaw
    holds four cards, so the fill *is* a quarter of everything it does, and
    the bestiary names the card that belongs there. Getting it wrong made
    the creature measurably safer than the one a table would actually face.

    **The colour match is a heuristic, not a law.** It is the default and
    almost everything runs it, but `colors={'RED': n, 'BLUE': n, 'GREEN': n}`
    overrides it for a deck built off-ratio on purpose — which is the only
    way to measure whether the mechanic paying for that imbalance actually
    pays for it. Deck size still comes out of the counts given.
    """
    if deck is None:
        sig = list(sig or ())
        want = dict(colors) if colors else {
            'RED': st['body'], 'BLUE': st['mind'], 'GREEN': st['soul']}
        for c in sig:
            want[c.color] = want.get(c.color, 0) - 1
        deck = list(sig)
        for color, n in want.items():
            if n <= 0:
                continue
            avail = [c for c in pool if c.color == color and c not in deck]
            deck += rng.sample(avail, min(n, len(avail)))
    c = Combatant(name, body=st['body'], mind=st['mind'], soul=st['soul'],
                  deck=deck, position=position, team=team, rng=rng)
    c.armour = armour
    if hp is not None:
        c.carry_hp(hp)
    c._agent = SimpleAI(rng)
    return c


_WORDS = {'two': 2, 'three': 3, 'four': 4}


def traits_from(path):
    """The Traits the engine has to be told about, read off the sheet's own
    prose so the markdown stays the source: "takes two Actions each turn",
    "cannot gain Blind", Live Web, and "stays on the Down"."""
    with open(os.path.join(REPO, path), encoding='utf-8') as fh:
        text = fh.read()
    out = {}
    m = re.search(r'takes (two|three|four) Actions each turn', text, re.I)
    if m:
        out['actions_per_turn'] = _WORDS[m.group(1).lower()]
    banned = {s.lower() for s in re.findall(r'cannot gain (\w+)', text, re.I)}
    if banned:
        out['cannot_gain'] = banned
    if '**Trait — Live Web' in text:
        out['live_web'] = True
    if '**It stays on the Down' in text:
        out['stays_on_the_down'] = True
    return out


def live_web(who, wheel, log, rng):
    """Anyone Rooted takes 2 at the start of their turn while a Grid Spinner
    is up, unpreventable (`bestiary/grid-spinner.md`)."""
    if who.rooted and any(getattr(f, 'live_web', False) and f.alive()
                          and not f.down for f in engine.table()):
        log(f'  The web bites {who.name}.')
        who.take(2, unpreventable=True, log=log)


def string_the_web(party, foes):
    """If any of them carries Live Web, the party has to live with it."""
    if any(getattr(f, 'live_web', False) for f in foes):
        for c in party:
            c.at_turn_start = live_web


def one_fight(foe_st, count, pool, rng, foe_sig=None, running_hot=False,
              traits=None, ours=False, page=None, new=0):
    if ours:
        import party as real
        party = real.party(rng)
    else:
        party = [make(n, st, pool, pos, 'party', rng)
                 for n, st, pos, _ in (NEW_PARTY[:new] or PARTY)]
    foes = []
    for i in range(count):
        f = make(f'foe{i+1}', foe_st, pool,
                 FRONT if i % 2 == 0 else BACK, 'foes', rng, sig=foe_sig,
                 **(page or {}))
        if running_hot:
            _arm_running_hot(f)
        for k, v in (traits or {}).items():
            setattr(f, k, set(v) if isinstance(v, set) else v)
        foes.append(f)
    string_the_web(party, foes)

    everyone = party + foes
    rolled = [(d(6, rng) + c.soul, c.soul, c.team == 'party', c) for c in everyone]
    rolled.sort(key=lambda t: (-t[0], -t[1], not t[2]))
    wheel = Wheel([c for *_, c in rolled])
    for c in everyone:
        c.draw_up()

    result = play.run(party, foes, wheel, lambda *a: None, rng, max_rounds=30)
    hp = sum(max(0, c.hp) for c in party)
    return result, hp, sum(c.collapses for c in party), sum(1 for c in party if c.dead)


def _arm_running_hot(c):
    """Trait — Running Hot: each time he takes damage he gains 1 Deadly
    (`characters/harlock.md`). A Trait is prose on a sheet rather than a
    card, so it is wired on by hand here."""
    original = c.take

    def take(amount, **kw):
        dealt = original(amount, **kw)
        if dealt > 0:
            c.deadly += 1
        return dealt

    c.take = take


def sweep(slug, pool, runs, max_count, seed, ours=False, new=0):
    st, src = find(slug)
    if st is None:
        print(f'  ?  {slug}: no stat block found')
        return
    try:
        sig = cardlib.load(slug) or None
    except FileNotFoundError:
        sig = None  # creature with no signature cards; core fill only
    hot = slug == 'harlock'
    traits = traits_from(src)
    page = read_page(os.path.join(REPO, src))
    total = sum(st.values())
    hp = page.get('hp', 4 * st['body'] + st['soul'] + st['mind'])
    label = f"{slug}  (M{st['mind']}/B{st['body']}/S{st['soul']}, HP {hp}, CTR {total})"
    print(f'\n{label}')
    print(f'  {"n":>2}  {"party wins":>10}  {"losses":>7}  {"draws":>6}  '
          f'{"both Down":>9}  {"avg HP left":>11}  {"downs":>6}  {"deaths":>7}')
    for n in range(1, max_count + 1):
        rng = random.Random(seed)
        results = []
        hps = downs = deaths = 0
        for _ in range(runs):
            r, h, dn, dd = one_fight(st, n, pool, rng, foe_sig=sig, running_hot=hot,
                                     traits=traits, ours=ours, page=page,
                                     new=new)
            results.append(r)
            hps += h
            downs += dn
            deaths += dd
        pct, lost, drawn, both = play.shares(results)
        print(f'  {n:>2}  {pct:>9.1f}%  {lost:>6.1f}%  {drawn:>5.1f}%  '
              f'{both:>8.1f}%  {hps/runs:>11.1f}  '
              f'{downs/runs:>6.2f}  {deaths/runs:>7.2f}')
        if pct < 5:
            break


DEFAULT = ['ocellus', 'harlock', 'briarbundles', 'rootstalker', 'duskwick',
           'chitterer', 'tollbird', 'wrackclaw', 'hullback', 'minotaur']


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('slugs', nargs='*', default=None)
    ap.add_argument('--runs', type=int, default=300)
    ap.add_argument('--max-count', type=int, default=6)
    ap.add_argument('--seed', type=int, default=11)
    ap.add_argument('--ours', action='store_true',
                    help='the party actually playing, not three random drafts')
    ap.add_argument('--new', type=int, default=0, metavar='N',
                    help='N brand-new characters, two to five: the GM guide')
    args = ap.parse_args(argv)

    pool = cardlib.core_pool()
    side = NEW_PARTY[:args.new] or PARTY
    party_hp = sum(4 * st['body'] + st['soul'] + st['mind'] for _, st, _, _ in side)
    print(f'Party: ' + ', '.join(
        f"{n} (M{st['mind']}/B{st['body']}/S{st['soul']})" for n, st, _, _ in side))
    print(f'Total party HP {party_hp}. {args.runs} runs per row, seed {args.seed}.')
    print('Their own cards, Passives and gear (`party.py`).' if args.ours
          else 'Generic characters on random drafts.')

    for slug in (args.slugs or DEFAULT):
        sweep(slug, pool, args.runs, args.max_count, args.seed, args.ours,
              args.new)


if __name__ == '__main__':
    main()
