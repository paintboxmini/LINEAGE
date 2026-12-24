"""Area 8: creature cards that say a familiar thing in their own words.

The bestiary writes "Apply Blind to the defender" where a core card writes
"Defender gains Blind". Each wording is tested once with its condition met
and, where it has one, once without.

    python3 test_creature_wording.py
"""

import random
import unittest

import fights
import page_fights
from engine import BACK, FRONT, set_table
from testkit import MaxDice, Regression, card, fighter, foe, hit, plain, turn
import engine
from wheel import Wheel
from cards import status_card


def beast(**kw):
    return foe('Beast', **{'body': 5, 'mind': 5, 'soul': 5, **kw})


def prey(**kw):
    return fighter('Prey', body=20, **kw)


def crowd(attacker, *others):
    """`hit` puts two on the table. This is for a card that reaches a third."""
    def go(played, block=None):
        set_table([attacker, *others])
        engine.resolve_attack(attacker, others[0], card(played),
                              block, rng=MaxDice(0), log=lambda *a: None)
    return go


class CreatureWording(Regression):

    def test_8_1_apply_to_the_defender(self):
        for name, status in (('SNUFF', 'blind'), ('LABYRINTH ECHO', 'blind'),
                             ('DARK CORRIDOR', 'blind'),
                             ('UNDERTOW', 'vulnerable')):
            you = prey()
            hit(beast(), you, name)
            self.assertEqual(getattr(you, status), 1, name)

    def test_8_2_the_roar_reaches_everyone_beside_it(self):
        you, near, far = prey(), prey(), prey(position=BACK)
        crowd(beast(), you, near, far)('THE ROAR')
        self.assertEqual([p.staggered for p in (you, near, far)], [1, 1, 0])

    def test_8_3_overbear_drags_and_holds(self):
        you = prey(position=BACK)
        hit(beast(), you, 'OVERBEAR')
        self.assertEqual((you.position, you.rooted), (FRONT, 1))

    def test_8_4_inevitability_staggers_only_the_rooted(self):
        free, held = prey(), prey(rooted=1)
        hit(beast(), free, 'INEVITABILITY')
        hit(beast(), held, 'INEVITABILITY')
        self.assertEqual([(p.weak, p.staggered) for p in (free, held)],
                         [(1, 0), (1, 1)])

    def test_8_5_the_easiest_shape_opens_them_not_itself(self):
        it, you = beast(), prey(rooted=1)
        hit(it, you, 'THE EASIEST SHAPE')
        self.assertEqual((it.vulnerable, you.vulnerable), (0, 1))

    def test_8_6_limb_snapper_hits_harder_into_the_backline(self):
        near, far = prey(), prey(position=BACK)
        less = hit(beast(position=BACK), near, 'LIMB-SNAPPER')
        more = hit(beast(position=BACK), far, 'LIMB-SNAPPER')
        self.assertEqual((more - less, far.position), (2, FRONT))

    def test_8_7_headlong_remembers_where_last_turn_began(self):
        it, you = beast(position=BACK), prey(position=BACK)
        turn(it, you)                       # last turn, begun in the Backline
        turn(it, you)
        still = hit(it, you, 'HEADLONG')
        fresh = hit(beast(position=BACK), prey(position=BACK), 'HEADLONG')
        self.assertEqual((still - fresh, you.position), (2, FRONT))

    def test_8_8_tail_blade_catches_one_more(self):
        you, near, far = prey(), prey(), prey(position=BACK)
        crowd(beast(), you, near, far)('TAIL BLADE')
        self.assertEqual((near.max_hp - near.hp, far.max_hp - far.hp), (5, 0))

    def test_8_9_tuskwork_pins_everyone_in_the_hole(self):
        it, you, near = beast(), prey(), prey()
        crowd(it, you, near)('TUSKWORK')
        for who in (it, you, near):
            self.assertIsNotNone(who.restriction(engine.NO_MOVE), who.name)

    def test_8_10_tuskwork_on_defence_is_armour_two(self):
        it = beast()
        hit(prey(), it, plain('GREEN'), 'TUSKWORK')
        self.assertEqual(it.armour, 2)

    def test_8_11_half_seen_takes_the_best_card(self):
        you = prey(hand=['STRIKE', 'BREAK'], mind=0)
        best = max(you.hand, key=lambda c: c.die).name
        hit(beast(), you, 'HALF-SEEN')
        self.assertNotIn(best, [c.name for c in you.hand])
        self.assertEqual(len(you.hand), 1)

    def test_8_12_guttering_waits_for_half(self):
        well, hurt = beast(), beast(hp=5)
        for it in (well, hurt):
            hit(prey(), it, plain('BLUE'), 'GUTTERING')
        self.assertEqual([(i.resist, i.evade) for i in (well, hurt)],
                         [(0, 0), (1, 1)])

    def test_8_13_cuts_both_ways_needs_somebody_beside_it(self):
        it, friend, you = beast(), foe('Friend'), prey()
        alone = hit(it, you, 'CUTS BOTH WAYS')
        you = prey()
        crowd(it, you, friend)('CUTS BOTH WAYS')
        self.assertEqual((you.max_hp - you.hp - alone,
                          friend.max_hp - friend.hp), (4, 2))

    def test_8_14_the_price_is_paid_in_blood_until_it_hurts(self):
        rich = prey(hand=['STRIKE'])
        poor = prey(hand=['STRIKE'], hp=17)
        plain_hit = hit(beast(), prey(), plain('BLUE'))
        self.assertEqual(hit(beast(), rich, 'THE PRICE') - plain_hit, 4)
        hit(beast(), poor, 'THE PRICE')
        self.assertEqual((len(rich.hand), len(poor.hand)), (1, 0))

    def test_8_15_boarding_action(self):
        it, you = beast(position=BACK), prey(position=BACK)
        hit(it, you, 'BOARDING ACTION')
        self.assertEqual((it.position, you.position, it.thorns),
                         (FRONT, FRONT, 2))

    def test_8_16_drag_pulls_or_hits_harder(self):
        near, far = prey(), prey(position=BACK)
        more = hit(beast(position=BACK), near, 'DRAG')
        less = hit(beast(), far, 'DRAG')
        self.assertEqual((more - less, far.position), (2, FRONT))

    def test_8_17_the_stonecoil_punishes_moving(self):
        for name, extra in (('COIL LATCH', 2), ('STILL GROUND', 1)):
            still, moved = prey(), prey()
            moved.moved_this_turn = True
            self.assertEqual(hit(beast(), moved, name)
                             - hit(beast(), still, name), extra, name)

    def test_8_18_vibration_lock_needs_the_match(self):
        for top, blind in (('STRIKE', 1), ('PATIENCE', 0)):
            you = prey()
            you.deck = [card(top)]
            hit(beast(), you, 'VIBRATION LOCK', plain('RED'))
            self.assertEqual((you.blind, len(you.deck)), (blind, 1), top)

    def test_8_19_shed_skin_destroys_a_wound_and_only_a_wound(self):
        it = beast()
        it.discard = [status_card('EXHAUST'), status_card('WOUND')]
        hit(it, prey(), 'SHED SKIN')
        self.assertIn('EXHAUST', [c.name for c in it.discard])
        self.assertNotIn('WOUND', [c.name for c in it.discard])
        self.assertEqual(it.evade, 1)


class BeddedIn(Regression):
    """`bestiary/spooklight.md`: Armour 2 while it has not moved position
    since the start of its last turn. The reward for moving one is that the
    Armour is off for the very next hit."""

    def one(self):
        return page_fights.bedded_in(page_fights.glassgut)()(random.Random(1))

    def test_8_20_moving_it_takes_the_armour_off_at_once(self):
        it = self.one()
        self.assertEqual(it.armour, 2)
        it.set_position(BACK if it.position == FRONT else FRONT, forced=True)
        self.assertEqual(it.armour, 0)

    def test_8_21_a_move_that_is_stopped_leaves_it_on(self):
        it = self.one()
        it.rooted = 1
        it.set_position(BACK if it.position == FRONT else FRONT, forced=True)
        self.assertEqual((it.rooted, it.armour), (0, 2))

    def test_8_22_it_settles_again_after_a_turn_standing_still(self):
        it, you = self.one(), prey(position=BACK)
        it.set_position(FRONT if it.position == BACK else BACK, forced=True)
        it.staggered = 1                    # a turn spent doing nothing
        turn(it, you)
        self.assertEqual(it.armour, 2)


class BroodCap(Regression):
    """Drew, 2026-12-24: only Wrackclaws above 0 HP count towards the four."""

    def calls(self, hps, down=False):
        rng = random.Random(1)
        boss = fights.mother(rng, 1)
        out = [fights.wrackclaw(rng, i) for i in range(len(hps))]
        for c, hp in zip(out, hps):
            if hp <= 0:
                c.take(c.hp, unpreventable=True)
        if down:
            boss.take(boss.hp, unpreventable=True)
        engine.set_table([boss, *out])
        boss.at_turn_start(boss, Wheel([boss, *out]), lambda *a: None, rng)
        return len(engine.table()) - 1 - len(out)

    def test_8_23_four_standing_is_the_cap(self):
        self.assertEqual(self.calls([6, 6, 6, 6]), 0)

    def test_8_25_she_calls_nobody_from_the_ground(self):
        self.assertEqual(self.calls([], down=True), 0)

    def test_8_24_one_on_the_ground_leaves_room(self):
        self.assertEqual(self.calls([6, 6, 6, 0]), 1)


if __name__ == '__main__':
    unittest.main()
