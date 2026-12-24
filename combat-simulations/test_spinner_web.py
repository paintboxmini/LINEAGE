"""Area 2: WEB LINE leaves people Rooted, and Live Web bites the Rooted.

The web and the card are tested apart, and joined once in 2.13.

    python3 test_spinner_web.py
"""

import random
import unittest

import effects as fx
import encounter_budget as budget
import engine
import fights
from engine import BACK, FRONT
from testkit import (Does, Regression, card, fighter, floored, foe, hit, plain,
                     turn)

# Card halves in the written fights that still have to be read out loud. Add a
# card that can't be read and this fails; teach the simulator one and take it
# off the list.
READ_OUT = {'CARRION PULL / effect', 'HELD UNDER / effect',
            'CONSUME / defense_effect', 'HEAVE AND HAUL / effect',
            'HEAVE AND HAUL / defense_effect'}


class WebLine(Regression):

    def shot(self, block=None, **state):
        """A Spinner in the Backline shoots somebody."""
        target = fighter(body=20, **state)
        hit(foe(position=BACK), target, 'WEB LINE', block)
        return target

    def test_2_1_effect_can_be_read(self):
        self.assertIsNotNone(engine.compiled(card('WEB LINE'), 'effect'))

    def test_2_2_landing_it_roots(self):
        self.assertEqual(self.shot().rooted, 1)

    def test_2_3_a_tie_roots(self):
        self.assertEqual(self.shot(plain('BLUE')).rooted, 1)

    def test_2_4_losing_does_not_root(self):
        self.assertEqual(self.shot(plain('GREEN')).rooted, 0)

    def test_2_5_ward_stops_it(self):
        target = self.shot(ward=1)
        self.assertEqual((target.rooted, target.ward), (0, 0))

    def test_2_14_carrion_pull_loads_whole(self):
        text = card('CARRION PULL').effect
        self.assertTrue(text.rstrip().endswith('.'), f'cut off: {text!r}')

    def test_2_16_draw_in_pulls(self):
        target = fighter(body=20, position=BACK)
        hit(foe(position=BACK), target, 'DRAW IN')
        self.assertEqual(target.position, FRONT)

    def test_2_15_every_other_card_in_the_written_fights_runs(self):
        found = set()
        rng = random.Random(1)
        for _, foes, _ in fights.FIGHTS:
            for who in fights.mix(foes)(rng):
                for c in who.deck:
                    for half, side in (('effect', 'attack'),
                                       ('defense_effect', 'defense')):
                        text = (getattr(c, half) or 'none').strip(' .').lower()
                        if text not in ('none', '—') \
                                and engine.compiled(c, half) is None \
                                and not fx.traits(c, side).any():
                            found.add(f'{c.name} / {half}')
        self.assertEqual(found, READ_OUT)


class LiveWeb(Regression):
    """`bestiary/grid-spinner.md`, Live Web."""

    def bitten(self, *spinners, agent=None, **state):
        """Somebody starts a turn with these Spinners about."""
        target = fighter(agent=agent, **state)
        target.at_turn_start = budget.live_web
        turn(target, *spinners)
        return target, target.max_hp - target.hp

    def spinner(self, i=0):
        return fights.grid_spinner(random.Random(i), i)

    def test_2_6_bites_the_rooted_and_leaves_them_rooted(self):
        target, lost = self.bitten(self.spinner(), rooted=1)
        self.assertEqual((lost, target.rooted), (2, 1))

    def test_2_7_two_spinners_bite_once(self):
        _, lost = self.bitten(self.spinner(0), self.spinner(1), rooted=1)
        self.assertEqual(lost, 2)

    def test_2_8_a_down_spinner_does_not_bite(self):
        _, lost = self.bitten(floored(self.spinner()), rooted=1)
        self.assertEqual(lost, 0)

    def test_2_9_an_ordinary_spinner_does_not_bite(self):
        _, lost = self.bitten(fights.spinner(random.Random(1)), rooted=1)
        self.assertEqual(lost, 0)

    def test_2_10_only_the_rooted(self):
        _, lost = self.bitten(self.spinner())
        self.assertEqual(lost, 0)

    def test_2_11_nothing_reduces_it(self):
        target, lost = self.bitten(self.spinner(), rooted=1, armour=3, resist=1)
        self.assertEqual((lost, target.resist), (2, 1))

    def test_2_12_pulling_free_ends_it(self):
        """The bite, then the move Rooted eats. The turn after is clean."""
        target, first = self.bitten(self.spinner(), rooted=1,
                                    agent=Does(('move',)))
        turn(target, self.spinner())
        self.assertEqual((first, target.rooted, target.position,
                          target.max_hp - target.hp), (2, 0, FRONT, 2))

    def test_2_13_web_line_then_the_bite(self):
        target = fighter(body=20)
        target.at_turn_start = budget.live_web
        spinner = self.spinner()
        hit(spinner, target, 'WEB LINE')
        before = target.hp
        turn(target, spinner)
        self.assertEqual(before - target.hp, 2)


if __name__ == '__main__':
    unittest.main()
