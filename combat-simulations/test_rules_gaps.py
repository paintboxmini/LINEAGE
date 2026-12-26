"""Area 7: places the simulator and `rules/` disagreed when it was audited.

**Whether a rule works, and whether a creature thinks to use it, are tested
apart.** `TheRules` hands every combatant its orders, so nothing there depends
on how an agent chooses. `TheirChoices` asks the agents and resolves nothing.

    python3 test_rules_gaps.py
"""

import random
import unittest

import agents
import effects as fx
import play
from engine import BACK, FRONT, NO_ATTACK, Pending
from testkit import (QUIET, Does, MaxDice, Regression, engine, fighter, foe,
                     hit, plain, quick_rushdown, rushdown, turn)


class TheRules(Regression):

    # ---- Rushdown: rules/combat.md, Positioning -> Rushdown --------------

    def test_7_1_rushdown_as_an_action(self):
        them = fighter(position=BACK)
        me = foe(agent=Does(rushdown(them)))
        turn(me, them)
        self.assertEqual((me.position, them.position), (FRONT, FRONT))

    def test_7_2_rushdown_on_a_quick(self):
        """Closes in for free, and still has the Action to attack with."""
        them = fighter(position=BACK)
        me = foe(hand=['STRIKE'], quick=1,
                 agent=Does(('attack', them), free=quick_rushdown(them)))
        turn(me, them)
        self.assertEqual((me.quick, me.position, them.position), (0, FRONT, FRONT))
        self.assertLess(them.hp, them.max_hp)

    def test_7_21_rooted_cancels_a_rushdown(self):
        them = fighter(position=BACK)
        me = foe(rooted=1, agent=Does(rushdown(them)))
        turn(me, them)
        self.assertEqual((me.rooted, them.position), (0, BACK))

    def test_7_22_being_reached_is_not_being_moved(self):
        """Their Rooted is unspent. They are out of the Backline, so out of
        cover."""
        them = fighter(position=BACK, rooted=1, in_cover=True)
        turn(foe(agent=Does(rushdown(them))), them)
        self.assertEqual((them.position, them.rooted, them.in_cover),
                         (FRONT, 1, False))

    def test_7_23_no_rushdown_from_the_backline(self):
        them = fighter(position=BACK)
        me = foe(position=BACK, agent=Does(rushdown(them)))
        turn(me, them)
        self.assertEqual((me.position, them.position), (BACK, BACK))

    # ---- Protect: rules/card-glossary.md ---------------------------------

    def _attack_on_an_ally(self, protector, ally, played='STRIKE'):
        them = foe(hand=[played], agent=Does(('attack', ally)))
        turn(them, ally, protector)
        return them

    def test_7_30_the_protector_plays_the_block(self):
        """Blue beats Red, so the protector's card stops it. The ally keeps
        theirs, which would have lost."""
        ally = fighter('Ally', hand=[plain('GREEN')])
        protector = fighter('Protector', hand=[plain('BLUE')], protect=1)
        self._attack_on_an_ally(protector, ally)
        self.assertEqual((len(ally.hand), len(protector.hand)), (1, 0))
        self.assertEqual((ally.hp, protector.hp),
                         (ally.max_hp, protector.max_hp))
        self.assertEqual(protector.protect, 0)

    def test_7_31_the_protectors_vulnerable_is_the_one_used(self):
        ally = fighter('Ally', vulnerable=1)
        protector = fighter('Protector', vulnerable=1, protect=1)
        self._attack_on_an_ally(protector, ally)
        self.assertEqual((ally.vulnerable, protector.vulnerable), (1, 0))
        self.assertEqual(ally.hp, ally.max_hp)
        self.assertLess(protector.hp, protector.max_hp)

    def test_7_32_the_block_is_legal_from_where_the_protector_stands(self):
        """A Melee card can't block from the Backline."""
        ally = fighter('Ally')
        protector = fighter('Protector', hand=['STRIKE'], protect=1,
                            position=BACK)
        self._attack_on_an_ally(protector, ally)
        self.assertEqual(len(protector.hand), 1)
        self.assertLess(protector.hp, protector.max_hp)

    def test_7_33_protect_is_not_for_the_holder(self):
        ally = fighter('Ally')
        protector = fighter('Protector', protect=1)
        self._attack_on_an_ally(ally, protector)
        self.assertEqual((protector.protect, ally.hp), (1, ally.max_hp))

    # ---- Staggered: rules/card-glossary.md -------------------------------

    def test_7_3_staggered_skips_a_defence(self):
        them = foe(hand=[plain('BLUE')], staggered=1)
        me = fighter(hand=['STRIKE'], agent=Does(('attack', them)))
        turn(me, them)
        self.assertEqual((them.staggered, len(them.hand)), (0, 1))
        self.assertLess(them.hp, them.max_hp)

    def test_7_4_staggered_waits_for_an_attack_or_a_defence(self):
        me = foe(staggered=1, agent=Does(('move',)))
        turn(me, fighter())
        self.assertEqual((me.position, me.staggered), (BACK, 1))

    def test_7_20_staggered_skips_an_attack(self):
        them = fighter()
        me = foe(hand=['STRIKE'], staggered=1, agent=Does(('attack', them)))
        turn(me, them)
        self.assertEqual((me.staggered, them.hp), (0, them.max_hp))

    # ---- Blind: rules/card-glossary.md -----------------------------------

    def test_7_5_blind_nobody_uses_still_ends(self):
        me = foe(blind=1)
        turn(me, fighter())
        self.assertEqual(me.blind, 0)

    def test_7_24_blind_gained_on_your_own_turn_lasts_through_the_next(self):
        me = foe(agent=Does(('move',)))
        me.set_position = lambda *a, **k: setattr(me, 'blind', 1)
        turn(me, fighter())
        self.assertEqual(me.blind, 1)
        del me.set_position
        turn(me, fighter())
        self.assertEqual(me.blind, 0)

    def test_7_6_one_attack_or_block_uses_blind_up(self):
        """Every die shows its high face, so a Blind that rolls doesn't miss.
        The second block is where a Blind still there would roll again."""
        with self.subTest('blocking'):
            them = foe(blind=1, body=20)
            hit(fighter(), them, 'STRIKE', plain('GREEN'))
            self.assertEqual(them.blind, 0)
            counted = CountingDice()
            hit(fighter(), them, 'STRIKE', plain('GREEN'), dice=counted)
            self.assertEqual(counted.coins, 0)
        with self.subTest('attacking'):
            me = fighter(blind=1)
            hit(me, foe(body=20), 'STRIKE')
            self.assertEqual(me.blind, 0)

    def test_7_16_being_hit_does_not_use_blind_up(self):
        them = foe(blind=1, body=20)
        hit(fighter(), them, 'STRIKE')
        self.assertEqual(them.blind, 1)

    # ---- damage: rules/combat.md, Damage Pipeline ------------------------

    def test_7_7_resist_and_vulnerable_use_each_other_up(self):
        them = foe(body=20, resist=1, vulnerable=1)
        self.assertEqual((hit(fighter(), them, 'STRIKE'), them.resist,
                          them.vulnerable), (13, 0, 0))

    def test_7_10_temporary_hp_goes_first(self):
        """Asked for in the words an item would use."""
        ops = fx.compile_half('Gain 5 temporary HP.')
        self.assertTrue(ops, 'there is no such thing as temporary HP yet')
        me = fighter()
        engine.set_table([me])
        ctx = fx.Context(me, None, allies=[], enemies=[], card=None,
                         outcome='none', rng=random.Random(0), log=QUIET)
        for op in ops:
            op.apply(ctx)
        me.take(3)
        self.assertEqual(me.hp, me.max_hp)
        me.take(4)
        self.assertEqual(me.max_hp - me.hp, 2)

    def test_7_28_temporary_hp_takes_unpreventable_damage(self):
        me = fighter(temp_hp=2)
        engine.set_table([me])
        me.take(3, unpreventable=True)
        self.assertEqual((me.temp_hp, me.max_hp - me.hp), (0, 1))

    def test_7_29_temporary_hp_never_pays_a_cost(self):
        me = fighter(temp_hp=5)
        hit(me, foe(body=20), 'REPAY')
        self.assertEqual((me.temp_hp, me.max_hp - me.hp), (5, 3))

    # ---- Thorns: rules/card-glossary.md ----------------------------------

    def pricked(self, **state):
        me = fighter()
        lost = hit(me, foe(thorns=2, **state), 'STRIKE')
        return lost, me.max_hp - me.hp

    def test_7_11_thorns_when_armour_stops_it_all(self):
        self.assertEqual(self.pricked(armour=50), (0, 2))

    def test_7_12_thorns_when_immunity_stops_it_all(self):
        self.assertEqual(self.pricked(immunity=1), (0, 2))

    def test_7_13_thorns_on_an_ordinary_hit(self):
        self.assertEqual(self.pricked(), (13, 2))

    # ---- cover: rules/combat.md, Positioning -> Cover --------------------

    def leaves_cover(self, **how):
        me = fighter(position=BACK, in_cover=True)
        engine.set_table([me])
        me.set_position(FRONT, **how)
        self.assertEqual((me.position, me.in_cover), (FRONT, False))

    def test_7_8_walking_out_of_cover(self):
        self.leaves_cover()

    def test_7_9_being_dragged_out_of_cover(self):
        self.leaves_cover(forced=True)

    # ---- the rest --------------------------------------------------------

    def test_7_14_no_hp_left_to_have(self):
        """`rules/card-glossary.md`, Stat Change: a maximum of 0 Collapses."""
        me = foe(body=0, mind=1, soul=0)
        engine.set_table([me])
        fx.StatLoss(fx.SELF, 'mind', 1).apply(fx.Context(
            me, me, [], [], None, 'none', rng=random.Random(0), log=QUIET))
        self.assertEqual((me.max_hp, me.down), (0, True))

    def barred(self, order):
        """PARTITION: cannot attack until next turn."""
        them = fighter()
        me = foe(hand=['STRIKE'], agent=Does(order(them)))
        me.add_pending(Pending(None, them, expires='owner_next_turn',
                               kind=NO_ATTACK))
        turn(me, them)
        return me, them

    def test_7_15_barred_from_attacking_can_still_move(self):
        me, _ = self.barred(lambda them: ('move',))
        self.assertEqual(me.position, BACK)

    def test_7_19_barred_from_attacking_cannot_attack(self):
        _, them = self.barred(lambda them: ('attack', them))
        self.assertEqual(them.hp, them.max_hp)


class CountingDice(MaxDice):
    """Counts the coin flips, which is what Blind and Evade roll."""
    coins = 0

    def randint(self, a, b):
        self.coins += b == 2
        return b


class TheirChoices(Regression):
    """A creature with only Melee cards, and somebody hanging back."""

    def brute(self, **state):
        return foe(hand=['STRIKE'], agent=agents.SimpleAI(random.Random(1)),
                   **state)

    def test_7_17_a_brute_asks_to_rushdown(self):
        me, them = self.brute(), fighter(position=BACK)
        engine.set_table([me, them])
        self.assertEqual(me._agent.choose_action(me, [them], []),
                         rushdown(them))

    def test_7_18_a_brute_with_a_quick_asks_to_rushdown_on_it(self):
        me, them = self.brute(quick=1), fighter(position=BACK)
        engine.set_table([me, them])
        self.assertEqual(me._agent.choose_free_action(me, [them], []),
                         quick_rushdown(them))

    def test_7_25_a_party_member_asks_to_rushdown(self):
        me = foe(hand=['STRIKE'], agent=agents.KitAI(random.Random(1)))
        them = fighter(position=BACK)
        engine.set_table([me, them])
        self.assertEqual(me._agent.choose_action(me, [them], []),
                         rushdown(them))

    def test_7_26_rooted_with_nothing_in_reach_tears_free(self):
        """The cancelled move is what uses the Rooted up."""
        me, them = self.brute(rooted=1), fighter(position=BACK)
        turn(me, them)
        self.assertEqual((me.rooted, them.position), (0, BACK))
        turn(me, them)
        self.assertEqual(them.position, FRONT)

    def test_7_27_barred_from_attacking_does_not_ask_to(self):
        for agent in (agents.SimpleAI, agents.KitAI):
            with self.subTest(agent.__name__):
                them = fighter()
                me = foe(hand=['STRIKE'], agent=agent(random.Random(1)))
                me.add_pending(Pending(None, them, kind=NO_ATTACK))
                engine.set_table([me, them])
                self.assertNotEqual(
                    me._agent.choose_action(me, [them], [])[0], 'attack')


if __name__ == '__main__':
    unittest.main()
