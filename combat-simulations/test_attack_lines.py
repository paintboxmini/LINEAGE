"""Area 3: everything an Attack line can say besides a stat and a die.

`rules/cards.md`, The Attack line. The attacker has 3 in every stat. Each
bonus is tested with its condition met and with it not met, because a bonus
that always applies is as wrong as one that never does.

    python3 test_attack_lines.py
"""

import re
import unittest

import cards as cardlib
from engine import BACK, FRONT
from testkit import (MaxDice, MinDice, Regression, Rolls, fighter, foe, hit,
                     plain)

# Every card whose Attack line says more than a stat and a die. A new one has
# to be added here, and given tests above if a simulated deck can hold it.
EXTRA = {'AFTERIMAGE', 'BECOMING', 'FOLLOW-UP', 'GUTTERING', 'HOLD THE LINE',
         'OVERCOMMIT', 'PIECE TOGETHER', 'REPAY', 'RHYTHM BREAK',
         'STILL COUNTING', 'TRACE', 'TWIN STRIKE'}


def big(**kw):
    """Somebody who can take any of these without going Down."""
    return foe(body=20, **kw)


def far(**kw):
    return big(position=BACK, **kw)


def spread(name, **kw):
    """The most and the least a card does."""
    return (hit(fighter(), big(**kw), name, dice=MaxDice(0)),
            hit(fighter(), big(**kw), name, dice=MinDice(0)))


class AttackLines(Regression):

    def test_3_1_an_ordinary_card(self):
        self.assertEqual(spread('STRIKE'), (13, 4))

    def test_3_3_overcommit_adds_its_d8(self):
        self.assertEqual(spread('OVERCOMMIT'), (21, 5))

    def test_3_4_overcommit_costs_when_it_lands(self):
        me = fighter()
        hit(me, big(), 'OVERCOMMIT')
        self.assertEqual(me.vulnerable, 1)

    def test_3_5_overcommit_costs_when_it_loses(self):
        me = fighter()
        lost = hit(me, big(), 'OVERCOMMIT', plain('BLUE'))
        self.assertEqual((lost, me.vulnerable), (0, 1))

    def test_3_21_overcommit_costs_when_blind_makes_it_miss(self):
        me = fighter(blind=1)
        lost = hit(me, big(), 'OVERCOMMIT', dice=MinDice(0))
        self.assertEqual((lost, me.vulnerable), (0, 1))

    def test_3_22_overcommit_costs_when_it_is_evaded(self):
        me = fighter()
        lost = hit(me, big(evade=1), 'OVERCOMMIT', dice=MinDice(0))
        self.assertEqual((lost, me.vulnerable), (0, 1))

    def test_3_23_ward_stops_overcommits_price(self):
        me = fighter(ward=1)
        hit(me, big(), 'OVERCOMMIT')
        self.assertEqual((me.ward, me.vulnerable), (0, 0))

    def test_3_24_overcommit_stays_out_until_the_vulnerable_is_used(self):
        """A card that hands out a status is its token
        (`rules/card-glossary.md`), win or lose."""
        me = fighter(body=20)
        hit(me, big(), 'OVERCOMMIT', plain('BLUE'))
        self.assertEqual([c.name for c in me.in_play], ['OVERCOMMIT'])
        hit(big(), me, 'STRIKE')
        self.assertEqual((me.vulnerable, me.in_play,
                          [c.name for c in me.discard]), (0, [], ['OVERCOMMIT']))

    def test_3_6_trace_on_a_repeat(self):
        them = far(discard=[plain('RED'), plain('RED')])
        self.assertEqual(hit(fighter(), them, 'TRACE', plain('RED')), 21)

    def test_3_7_trace_on_something_new(self):
        them = far(discard=[plain('GREEN'), plain('GREEN')])
        self.assertEqual(hit(fighter(), them, 'TRACE', plain('RED')), 9)

    def test_3_8_rhythm_break_on_a_mover(self):
        them = far()
        them.set_position(FRONT)
        them.set_position(BACK)
        self.assertEqual(hit(fighter(), them, 'RHYTHM BREAK'), 17)

    def test_3_9_rhythm_break_on_somebody_still(self):
        self.assertEqual(hit(fighter(), far(), 'RHYTHM BREAK'), 11)

    def test_3_10_piece_together_with_a_card_to_spend(self):
        me = fighter(hand=['STRIKE'])
        self.assertEqual((hit(me, far(), 'PIECE TOGETHER'), len(me.hand)),
                         (17, 0))

    def test_3_11_piece_together_with_an_empty_hand(self):
        self.assertEqual(hit(fighter(), far(), 'PIECE TOGETHER'), 11)

    def test_3_12_guttering_below_half(self):
        self.assertEqual(hit(fighter(hp=8), big(), 'GUTTERING'), 17)

    def test_3_13_guttering_at_exactly_half(self):
        me = fighter(hp=9)
        self.assertEqual(me.max_hp, 18)
        self.assertEqual(hit(me, big(), 'GUTTERING'), 11)

    def test_3_14_still_counting_having_never_moved(self):
        self.assertEqual(hit(fighter(), big(), 'STILL COUNTING'), 15)

    def test_3_15_still_counting_after_moving_and_coming_back(self):
        me = fighter()
        me.set_position(BACK)
        me.set_position(FRONT)
        self.assertEqual(hit(me, big(), 'STILL COUNTING'), 9)

    def test_3_25_still_counting_after_being_reached(self):
        """A Rushdown moves the line, not the one it reaches."""
        me = fighter(position=BACK)
        foe().rushdown(me)
        self.assertEqual(hit(me, big(), 'STILL COUNTING'), 15)

    def test_3_16_repay_is_paid_up_front(self):
        me = fighter()
        self.assertEqual((hit(me, big(), 'REPAY'), me.max_hp - me.hp), (13, 3))

    def test_3_17_the_list_of_cards_with_extra_text(self):
        ordinary = re.compile(r'(Body|Mind|Soul) \+ d\d+\.?', re.I)
        found = {c.name for c in cardlib.load()
                 if c.attack and c.attack.strip() != '—'
                 and not ordinary.fullmatch(c.attack.strip())}
        self.assertEqual(found, EXTRA)


class TwinStrike(Regression):
    """`rules/combat.md`, An attack that hits twice."""

    def test_3_2_two_hits(self):
        self.assertEqual(spread('TWIN STRIKE'), (14, 8))

    def test_3_18_armour_comes_off_each_hit(self):
        """One hit doubled would do 12 and 6 here."""
        self.assertEqual(spread('TWIN STRIKE', armour=2), (10, 4))

    def test_3_19_each_hit_rolls_its_own_die(self):
        self.assertEqual(hit(fighter(), big(), 'TWIN STRIKE',
                             dice=Rolls(1, 4)), 11)

    def test_3_20__deadly(self):
        """Two stacks held: one goes on one of the two rolls, one is left."""
        me = fighter(deadly=2)
        self.assertEqual((hit(me, big(), 'TWIN STRIKE'), me.deadly), (20, 1))

    def test_3_20__weak(self):
        me = fighter(weak=2)
        self.assertEqual((hit(me, big(), 'TWIN STRIKE'), me.weak), (8, 1))

    def test_3_20__resist(self):
        """Hits of 5 and 5: half the total is 5, two halves would be 4."""
        them = big(resist=2)
        self.assertEqual((hit(fighter(), them, 'TWIN STRIKE',
                              dice=Rolls(2, 2)), them.resist), (5, 1))

    def test_3_20__vulnerable(self):
        """Hits of 5 and 5: 15 on the total, two apart would be 14."""
        them = big(vulnerable=2)
        self.assertEqual((hit(fighter(), them, 'TWIN STRIKE',
                              dice=Rolls(2, 2)), them.vulnerable), (15, 1))

    def test_3_20__immunity(self):
        them = big(immunity=2)
        self.assertEqual((hit(fighter(), them, 'TWIN STRIKE'), them.immunity),
                         (0, 1))

    def test_3_20__thorns(self):
        me = fighter()
        hit(me, big(thorns=2), 'TWIN STRIKE')
        self.assertEqual(me.max_hp - me.hp, 2)


if __name__ == '__main__':
    unittest.main()
