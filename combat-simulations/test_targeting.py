"""Area 1: who gets attacked when somebody is Down.

`rules/gm-guide.md`, Who they go for when somebody is Down. These are tests of
choices, so they ask the ordinary agents what they want to do and stop there.

    python3 test_targeting.py
"""

import collections
import os
import random
import unittest

import agents
import encounter_budget as budget
import fights
import play
from engine import BACK, FRONT, MUST_TARGET, Pending
from testkit import (QUIET, REPO, Does, Regression, card, engine, fighter, floored,
                     foe, sweep_sides, turn)

TRIES = 60


def wants(chooser, *options):
    """What it asks to do: a target's name, or the action's."""
    engine.set_table([chooser, *options])
    action = chooser._agent.choose_action(chooser, list(options), [])
    return action[1].name if action[0] == 'attack' else action[0]


class AttackingTheDown(Regression):

    def choices(self, make):
        """The same choice, many seeds over: one target Down and well beaten,
        one standing and fresh."""
        got = collections.Counter()
        for seed in range(TRIES):
            got[wants(make(seed), floored(fighter('down')),
                      fighter('standing'))] += 1
        return dict(got)

    def test_1_1_low_mind_moves_on(self):
        got = self.choices(lambda s: foe(
            mind=1, hand=['PATIENCE'], agent=agents.SimpleAI(random.Random(s))))
        self.assertEqual(got, {'standing': TRIES})

    def test_1_2_high_mind_moves_on(self):
        got = self.choices(lambda s: foe(
            mind=5, hand=['PATIENCE'], agent=agents.SimpleAI(random.Random(s))))
        self.assertEqual(got, {'standing': TRIES})

    def test_1_3_party_moves_on(self):
        got = self.choices(lambda s: foe(
            hand=['PATIENCE'], agent=agents.KitAI(random.Random(s))))
        self.assertEqual(got, {'standing': TRIES})

    def test_1_4_loft_plan_moves_on(self):
        rng = random.Random(4)
        sac, boss = fights.egg_sac(rng), fights.mutated(rng)
        fallen = floored(fights.hatchling(rng, 1))
        fresh = fights.hatchling(rng, 2)
        me = fighter(hand=['PATIENCE'], agent=agents.KitAI(rng))
        engine.set_table([me, sac, boss, fallen, fresh])
        fights._aim_at_the_sac(me, sac, boss, 'never')
        self.assertNotEqual(wants(me, boss, fallen, fresh), fallen.name)

    def test_1_5_foulhaul_leaves_the_down(self):
        """`bestiary/foulhaul.md`, Carries Off: it does not finish them."""
        me = sweep_sides('foulhaul')[1][0]
        me.hand = [card('PATIENCE')]
        self.assertEqual(wants(me, floored(fighter('down')),
                               fighter('standing')), 'standing')

    def test_1_6_clever_creature_takes_the_spirit(self):
        spirit = fighter('spirit', is_object=True)
        me = foe(mind=4, hand=['PATIENCE'],
                 agent=agents.SimpleAI(random.Random(1)))
        self.assertEqual(wants(me, floored(fighter('down')), spirit), 'spirit')

    def test_1_7_a_compelled_attack_still_lands_where_it_must(self):
        bait, other = fighter('bait'), fighter('other')
        me = foe(hand=['STRIKE'], agent=Does(('attack', other)))
        me.add_pending(Pending(None, bait, kind=MUST_TARGET, uses=1,
                               data={'who': bait}))
        turn(me, bait, other)
        self.assertLess(bait.hp, bait.max_hp)
        self.assertEqual(other.hp, other.max_hp)

    def test_1_8_healed_but_not_up_is_fair_game(self):
        rising = fighter('rising', hp=3, prone=True, seen_damage=20)
        me = foe(hand=['PATIENCE'], agent=agents.SimpleAI(random.Random(1)))
        self.assertEqual(wants(me, rising), 'rising')

    def test_1_9_closes_in_rather_than_hit_the_down(self):
        """Only the Down one is in reach. How it closes in is not tested."""
        me = foe(hand=['STRIKE'], agent=agents.SimpleAI(random.Random(1)))
        self.assertNotIn(wants(me, floored(fighter('down')),
                               fighter('standing', position=BACK)),
                         ('down', 'pass'))

    def test_1_10_the_abomination_stays_out_of_hunger(self):
        """`bestiary/gluttony-abomination.md`, It stays on the Down."""
        me = sweep_sides('gluttony-abomination')[1][0]
        me.hand = [card('PATIENCE')]
        self.assertEqual(wants(me, floored(fighter('down')),
                               fighter('standing')), 'down')

    def test_1_13_only_the_abomination_stays(self):
        """Every other page is silent, so everything else moves on."""
        stays = {f[:-3] for f in os.listdir(os.path.join(REPO, 'bestiary'))
                 if f.endswith('.md') and budget.traits_from(
                     os.path.join('bestiary', f)).get('stays_on_the_down')}
        self.assertEqual(stays, {'gluttony-abomination'})

    def test_1_11_high_mind_leaves_more_readily(self):
        self.skipTest('a creature has no way to carry a grudge or a hunger '
                      'yet, so there is nothing for Mind to work against')

    def test_1_12_whole_fights(self):
        """Twenty fights, counting attacks on somebody Down while somebody
        standing was in reach."""
        wasted = collections.Counter()

        def watched(original):
            def choose(agent, me, others, allies):
                action = original(agent, me, others, allies)
                if action[0] == 'attack' and action[1].down \
                        and not action[1].is_object \
                        and any(o.alive() and not o.down and me.playable(o)
                                for o in others):
                    wasted[me.team] += 1
                return action
            return choose

        for kind in (agents.SimpleAI, agents.KitAI):
            self.swap(kind, 'choose_action', watched(vars(kind)['choose_action']))
        rng = random.Random(1)
        for _ in range(20):
            fights.run(fights.claws(5), rng)
        self.assertEqual(dict(wasted), {})


if __name__ == '__main__':
    unittest.main()
