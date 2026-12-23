"""The party that is actually playing, as fighters.

The difficulty figures used to be measured with three stand-ins: the right
stats, a random draft of core cards, and none of what makes the characters
themselves — no signatures, no Passives, no gear. Measured 2026-12-23, that
was worth more than any rule the engine was missing: three Wrack Haulers
went from a coin flip to a fight the party nearly always wins.

So this reads the real thing out of the campaign files. **The markdown is
the source of truth here too**, and the table of who holds what is
`campaign/card-picks.md`, What each of them holds now. Add an advancement
there and the next measurement has it.

Two things the files do not know, and how they are handled:

- **Which ten of their cards are in the deck tonight.** Every character owns
  more than the deck holds, and swaps are free at advancement
  (`rules/character-creation.md`, One Advancement Deck Per Player). So each
  fight deals a different legal deck: the three signatures always, and the
  rest at random from what they own. A real player picks better than that,
  so it reads a little low.
- **What is left in Flint's bag.** Nobody tracks it at the table. He starts
  with about four fights' worth (`campaign/kevin.md`, What he starts with),
  so a fight gets one fight's share of it: two special rounds, an orange
  and a drink.
"""

import os
import re

import cards as cardlib
from agents import KitAI
from engine import FRONT, Combatant

CAMPAIGN = os.path.join(cardlib.REPO, 'campaign')
HOLDINGS = os.path.join(CAMPAIGN, 'card-picks.md')

# Player character -> the file their sheet lives in.
SHEETS = {'Code': 'chris.md', 'Caine': 'pat.md', 'Flint': 'kevin.md'}
NAMES = tuple(SHEETS)

# One fight's share of Flint's bag (the note above).
ROUNDS = ('cinder flake', 'leadfoot')
DRINKS = ('bitter shot',)
ORANGES = 1

_COLOR = re.compile(r'^(BLUE|RED|GREEN)\s*[—\-]+\s*(\w+)')
_FIELDS = (('Attack:', 'attack'), ('Special Rule:', 'special_rule'),
           ('Effect:', 'effect'), ('Defense Effect:', 'defense_effect'),
           ('Range:', 'range'))
_NAME = r"[A-Z][A-Z0-9 '’\-]{2,}"


def _read(name):
    with open(os.path.join(CAMPAIGN, name), encoding='utf-8') as fh:
        return fh.read()


def _card(name, lines, source):
    """A card out of the lines under its name, or None if they are not one."""
    kw = {'name': name, 'source': source}
    for line in lines:
        line = line.strip()
        m = _COLOR.match(line)
        if m:
            kw['color'], kw['stat'] = m.group(1), m.group(2)
            continue
        if line == 'COLORLESS':
            kw['color'] = 'COLORLESS'
            continue
        for label, key in _FIELDS:
            if line.startswith(label):
                kw[key] = line[len(label):].strip()
                break
    if not kw.get('color') or not kw.get('attack'):
        return None
    kw['die'] = cardlib._die_of(kw['attack'])
    return cardlib.Card(**kw)


def campaign_cards(filename):
    """Cards written in a campaign file: {(name, own copy?): Card}.

    Two shapes. A fenced block whose first line is the name, which is how a
    character's own file argues for one — "MEND (Code's, upgraded)" is that
    character's copy and nobody else's. And a bold name with a note after it,
    which is how `campaign/session-1-cards.md` lists a printing.
    """
    text = _read(filename)
    out = {}
    for block in re.findall(r'```\n(.*?)\n```', text, re.S):
        lines = [l for l in block.split('\n') if l.strip()]
        m = lines and re.match(rf"^({_NAME}?)\s*(\([^)]*\))?$", lines[0].strip())
        if not m:
            continue
        card = _card(m.group(1).strip(), lines[1:], filename)
        if card:
            out[(card.name, bool(m.group(2)))] = card
    lines = text.split('\n')
    for i, line in enumerate(lines):
        m = re.match(rf"^\*\*({_NAME})\*\*(?:\s|$)", line)
        if not m or i + 1 >= len(lines) or not _COLOR.match(lines[i + 1].strip()):
            continue
        body = []
        for l in lines[i + 1:]:
            if not l.strip():
                break
            body.append(l)
        card = _card(m.group(1), body, filename)
        if card:
            out[(card.name, False)] = card
    return out


def holdings():
    """{character: {'signatures': [...], 'drafted': [...], 'taken': [...],
    'passives': [...]}} from `campaign/card-picks.md`."""
    with open(HOLDINGS, encoding='utf-8') as fh:
        rows = cardlib._md_table(fh.read(), 'Who holds it')
    out = {}
    for r in rows:
        name = r[0].strip('* ')
        cols = [[c.strip() for c in cell.split(',') if c.strip()]
                for cell in r[1:5]]
        out[name] = dict(zip(('signatures', 'drafted', 'taken', 'passives'),
                             cols))
    return out


def stats(name):
    """Mind / Body / Soul off the sheet's own HP line."""
    text = _read(SHEETS[name])
    for line in text.split('\n'):
        if not re.search(r'HP \d+', line):
            continue
        # First mention wins: a stat increase quotes the old number after it.
        got = {}
        for s, n in re.findall(r'\b(Mind|Body|Soul) (\d+)', line.split('HP')[0]):
            got.setdefault(s.lower(), int(n))
        if len(got) == 3:
            return got
    raise ValueError(f'no stat line for {name} in campaign/{SHEETS[name]}')


_CACHE = {}


def sheet(name):
    """Everything fixed about a character: stats, the cards they own with
    their own printings in them, and their Passives."""
    if name in _CACHE:
        return _CACHE[name]
    held = holdings()[name]
    own = campaign_cards(SHEETS[name])
    shared = campaign_cards('session-1-cards.md')
    drafts = {} if name != 'Caine' else campaign_cards('pat-cards.md')
    landed = {c.name: c for c in cardlib.load()}

    def find(card):
        # Their own marked-up copy first, then the card as printed, then the
        # table's printing, then a custom that only its owner's file carries.
        for got in (own.get((card, True)), landed.get(card),
                    shared.get((card, False)), own.get((card, False)),
                    drafts.get((card, False))):
            if got is not None:
                return got
        raise KeyError(f'{name} holds {card}, and no file has its text')

    passives = cardlib.load_passives()
    _CACHE[name] = {
        'stats': stats(name),
        'signatures': [find(c) for c in held['signatures']],
        'rest': [find(c) for c in held['drafted'] + held['taken']],
        'passives': [passives[p] for p in held['passives']],
    }
    return _CACHE[name]


def build(name, rng, position=FRONT):
    """One character, ready to fight."""
    s = sheet(name)
    st = s['stats']
    size = sum(st.values())
    room = size - len(s['signatures'])
    deck = s['signatures'] + rng.sample(s['rest'], min(room, len(s['rest'])))
    c = Combatant(name, body=st['body'], mind=st['mind'], soul=st['soul'],
                  deck=deck, position=position, team='party', rng=rng)
    c._agent = KitAI(rng)
    c.passives = list(s['passives'])
    _GEAR[name](c)
    return c


def _code(c):
    # The Filigree Dagger, +1 attack damage (`campaign/chris.md`, Gear).
    c.standing_mods.append({'bonus': 1, 'mult': 1, 'color': None,
                            'target': None, 'uses': None,
                            'text': 'the Filigree Dagger'})


def _caine(c):
    # The barbed-wire gauntlets, Thorns 1 (`campaign/pat.md`, Gear and coin).
    c.thorns += 1


def _flint(c):
    # The grinder can start with a round chambered (`campaign/kevin.md`).
    c.load, c.rounds = ROUNDS[0], list(ROUNDS[1:])
    c.drinks = list(DRINKS)
    c.oranges = ORANGES
    c.consumable_slots = 2      # the Gluttony Trait, `campaign/kevin.md`


_GEAR = {'Code': _code, 'Caine': _caine, 'Flint': _flint}


def party(rng, names=NAMES):
    return [build(n, rng) for n in names]


if __name__ == '__main__':
    import engine
    import effects as fx
    for who in NAMES:
        s = sheet(who)
        st = s['stats']
        deck = s['signatures'] + s['rest']
        print(f"{who}  M{st['mind']}/B{st['body']}/S{st['soul']} — "
              f"{len(deck)} cards for a deck of {sum(st.values())}")
        for c in deck:
            gaps = []
            for half, side in (('effect', 'attack'),
                               ('defense_effect', 'defense')):
                text = (getattr(c, half) or '').strip().lower()
                if text in ('', 'none', 'none.'):
                    continue
                if engine.compiled(c, half) is None \
                        and not fx.traits(c, side).any():
                    gaps.append(half.replace('_', ' '))
            print(f'  {c.name:<16} {c.color:<9} {c.attack:<34} {c.range:<7}'
                  f' {c.source}' + (f'   READ AT THE TABLE: {", ".join(gaps)}'
                                    if gaps else ''))
