"""Area 4: a creature in a fight is the creature on its page.

Each page in `bestiary/` is read here and compared with what the sweep really
puts on the table, one test per creature, so one repaired creature shows up by
itself.

Only the first creature on a page is checked: the sweep reads no further, and
seven pages describe more than one.

    python3 test_creature_pages.py
"""

import collections
import os
import random
import re
import unittest

import encounter_budget as budget
import fights
import play
from testkit import (POOL, QUIET, Does, Regression, card, cardlib, deck_of,
                     engine, one_each, sweep_sides, swept)

PAGES = os.path.join(cardlib.REPO, 'bestiary')
STATS = re.compile(r'\*\*(?:Mind|Body) \d+ / \w+ \d+ / Soul \d+ — HP (\d+)')
CARD = {}
for _c in cardlib.load():
    CARD.setdefault(_c.name, _c)

# Armour that is always on, with the words that say so. Kept by hand because
# pages mention Armour in too many other ways to search for: a stage it gains
# later, a condition, an old comparison table.
ARMOUR = {
    'blowback-beetle': (2, '**Trait — Armour 2'),
    'bone-collector': (2, '**Trait — Stitched Armor:** Armour 2'),
    'delve-roller': (1, '**Armour 1'),
    'gluttony-abomination': (2, '\nArmour 2.'),
    'gowra': (2, '**Trait — Plated:** Armour 2'),
    'stiltjaw': (2, '**Trait — Shell:** Armour 2'),
    'trisect': (2, '**Armour 2**'),
    'wrack-hauler': (1, '**Trait — Shell:** Armour 1'),
}


class Page:
    """What the first stat block on a page promises."""

    def __init__(self, slug, which=0):
        with open(os.path.join(PAGES, slug + '.md'), encoding='utf-8') as fh:
            text = fh.read()
        self.whole = text
        blocks = list(STATS.finditer(text))
        self.hp = int(blocks[which][1])
        end = blocks[which + 1].start() if which + 1 < len(blocks) else None
        self.text = text[blocks[which].start():end]
        self.stats = {k.lower(): int(v) for k, v in re.findall(
            r'(Mind|Body|Soul) (\d+)', blocks[which][0])}
        self.blank = re.search(r'\*\*Blank deck[^\n]*', self.text)
        self.deck = re.search(r'\*\*Deck \((\d+)[^\n]*', self.text)

    def copies(self, names):
        """One card per colour, as many copies as that colour's stat
        (`rules/gm-guide.md`, Running simple creatures from a blank deck)."""
        out = collections.Counter()
        for name in names:
            out[name] += self.stats[CARD[name].stat.lower()]
        return +out

    def named(self, line):
        return [n for n in re.findall(r"[A-Z][A-Z'’\- ]+[A-Z]", line)
                if n in CARD]

    def expected_deck(self):
        if self.blank:
            return self.copies(re.findall(
                r"(?:Blue|Red|Green) — ([A-Z][A-Z'’\- ]+[A-Z])", self.blank[0]))
        names = self.named(self.deck[0])
        if 'blanks only' in self.deck[0].lower():
            return self.copies(names)
        return collections.Counter(names)


SLUGS = [f[:-3] for f in sorted(os.listdir(PAGES))
         if f.endswith('.md') and f != 'README.md'
         and budget.stat_block(os.path.join(PAGES, f))]
PAGE = {slug: Page(slug) for slug in SLUGS}
BLANK = [s for s in SLUGS if PAGE[s].blank]
WRITTEN = [s for s in SLUGS if PAGE[s].deck and not PAGE[s].blank]


class CreaturePages(Regression):

    def hp(self, slug):
        who = swept(slug)
        self.assertEqual((who.max_hp, who.hp), (PAGE[slug].hp, PAGE[slug].hp))

    def armour(self, slug):
        value, words = ARMOUR[slug]
        self.assertIn(words, PAGE[slug].whole, 'the page has changed')
        self.assertEqual(swept(slug).armour, value)

    def deck(self, slug):
        self.assertEqual(deck_of(swept(slug)), PAGE[slug].expected_deck())

    def deck_line(self, slug):
        """Every name on the line is a real card: counting only the real ones
        gives the number the page says."""
        page = PAGE[slug]
        if page.deck and 'blanks only' not in page.deck[0].lower():
            self.assertEqual(len(page.named(page.deck[0])), int(page.deck[1]))
        if page.blank or not page.deck:
            self.assertEqual(sum(page.expected_deck().values()),
                             sum(page.stats.values()))

    def test_4_5_the_minotaur_has_its_own_cards(self):
        self.assertLessEqual({'CORNER', 'HEADLONG', 'INEVITABILITY'},
                             set(deck_of(swept('minotaur'))))

    def test_4_8_both_tools_build_the_same_hauler(self):
        self.assertEqual(sheet(swept('wrack-hauler')),
                         sheet(fights.hauler(random.Random(1))))

    def test_4_9_a_swept_grid_spinner_has_live_web(self):
        party, foes = sweep_sides('grid-spinner')
        me = party[0]
        me.rooted, me._agent = 1, Does()
        engine.set_table(party + foes)
        play.take_turn(me, me._agent, foes, party[1:], None, QUIET,
                       random.Random(1))
        self.assertEqual(me.max_hp - me.hp, 2)

    def test_4_11_a_boss_still_pays_for_a_lost_stat(self):
        """Its own HP total, and a point of Body is still worth 4 of it
        (`rules/card-glossary.md`, Stat Change)."""
        boss = fights.mother(random.Random(1))
        boss.body -= 1
        self.assertEqual(boss.max_hp, PAGE['wrack-mother'].hp - 4)

    def test_4_10_extra_actions_and_what_it_cannot_gain(self):
        wolf = swept('weeping-wolf')
        self.assertEqual((wolf.actions_per_turn, wolf.cannot_gain),
                         (2, {'blind'}))


def sheet(who):
    return ((who.mind, who.body, who.soul), who.max_hp, who.armour,
            deck_of(who))


SUNKEN_RUN = {
    'wrackclaw': (fights.wrackclaw, 'wrackclaw', 0, 0),
    'hauler': (fights.hauler, 'wrack-hauler', 0, 1),
    'spinner': (fights.spinner, 'wrack-spinner', 0, 0),
    'grid-spinner': (fights.grid_spinner, 'grid-spinner', 0, 0),
    'mother': (fights.mother, 'wrack-mother', 0, 0),
    'mutated': (fights.mutated, 'mutated-grid-spinner', 0, 0),
    'hatchling': (fights.hatchling, 'mutated-grid-spinner', 1, 0),
}


def written_fight(self, name):
    build, slug, which, armour = SUNKEN_RUN[name]
    page = Page(slug, which)
    who = build(random.Random(1))
    # The hatchling's block points back at the Spinner's cards.
    deck = (page if page.blank or page.deck else Page(slug)).expected_deck()
    if which:
        deck = page.copies(deck)
    self.assertEqual(sheet(who), (tuple(page.stats[s] for s in (
        'mind', 'body', 'soul')), page.hp, armour, deck))


one_each(CreaturePages, 'test_4_1', SLUGS, CreaturePages.hp)
one_each(CreaturePages, 'test_4_2', ARMOUR, CreaturePages.armour)
one_each(CreaturePages, 'test_4_3', BLANK, CreaturePages.deck)
one_each(CreaturePages, 'test_4_4', WRITTEN, CreaturePages.deck)
one_each(CreaturePages, 'test_4_6', BLANK + WRITTEN, CreaturePages.deck_line)
one_each(CreaturePages, 'test_4_7', SUNKEN_RUN, written_fight)


if __name__ == '__main__':
    unittest.main()
