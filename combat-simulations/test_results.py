"""Areas 5 and 6: a seed repeats a fight, and every fight is counted.

A fight ends one of four ways: the party wins, the party loses, nobody has won
when time runs out, or both sides are Down at once.

There is no 5.7: that a different seed gives a different fight is checked inside
every other seed test.

    python3 test_results.py
"""

import contextlib
import io
import os
import random
import re
import subprocess
import sys
import unittest

import encounter_budget as budget
import fights
import play
from testkit import (POOL, Does, Regression, cardlib, fight, fighter, foe)

HERE = os.path.dirname(os.path.abspath(__file__))


class Seeds(Regression):

    def log_of(self, tool, seed, noise):
        """Every line of a fight, and whether anything touched Python's
        shared random source, which nothing seeds."""
        lines, original = [], play.run

        def run(party, foes, wheel, log, rng, **kw):
            return original(party, foes, wheel,
                            lambda *a: lines.append(' '.join(map(str, a))),
                            rng, **kw)
        kept = random.getstate()
        play.run = run
        try:
            random.seed(noise)
            before = random.getstate()
            tool(random.Random(seed))
            untouched = random.getstate() == before
        finally:
            play.run = original
            random.setstate(kept)
        self.assertGreater(len(lines), 10, 'no fight was logged')
        return lines, untouched

    def repeats(self, tool):
        one, untouched = self.log_of(tool, seed=5, noise=1)
        two, _ = self.log_of(tool, seed=5, noise=2)
        self.assertTrue(untouched, 'something rolled on the unseeded source')
        self.assertEqual(one, two)
        other, _ = self.log_of(tool, seed=6, noise=1)
        self.assertNotEqual(one, other, 'the seed makes no difference')

    def swept(self, ours):
        stats, _ = budget.find('wrack-spinner')
        cards = cardlib.load('wrack-spinner')
        return lambda rng: budget.one_fight(stats, 3, POOL, rng,
                                            foe_sig=cards, ours=ours)

    def test_5_1_sweep_with_the_generic_party(self):
        self.repeats(self.swept(ours=False))

    def test_5_2_sweep_with_our_party(self):
        self.repeats(self.swept(ours=True))

    def test_5_3_written_fights_with_our_party(self):
        self.repeats(lambda rng: fights.run(fights.claws(5), rng))

    def test_5_4_written_fights_with_stand_ins(self):
        self.repeats(lambda rng: fights.run(fights.claws(5), rng,
                                            stand_ins=True))

    def test_5_5_creatures_arriving_mid_fight(self):
        self.repeats(lambda rng: fights.run(fights.LOFT, rng))

    def test_5_6_the_demo_fight(self):
        def demo(rng):
            with contextlib.redirect_stdout(io.StringIO()):
                play.main(['--quiet', '--seed', str(rng.randint(1, 10 ** 6))])
        self.repeats(demo)

    def test_5_8_the_same_from_one_run_to_the_next(self):
        """Python shuffles its sets differently every time it starts."""
        out = [subprocess.run(
            [sys.executable, '-B', 'fights.py', 'Loft: the Spinner',
             '--runs', '5'], cwd=HERE, capture_output=True, text=True,
            check=True, env={**os.environ, 'PYTHONHASHSEED': h}).stdout
            for h in ('0', '77')]
        self.assertIn('Loft', out[0])
        self.assertEqual(out[0], out[1])


def both_down(party_attacks=True):
    """The last two standing drop each other: a blow that lands, and Thorns."""
    hitter = dict(hand=['STRIKE'], hp=2)
    struck = dict(hp=1, thorns=4)
    me = fighter(**(hitter if party_attacks else struck))
    them = foe(**(struck if party_attacks else hitter))
    first, second = (me, them) if party_attacks else (them, me)
    first._agent = Does(('attack', second))
    result = fight([me], [them], order=[first, second])
    assert me.down and them.down, 'the fight was meant to drop both'
    return result


class HowItEnded(Regression):

    def test_6_1_nobody_can_win(self):
        self.assertEqual(fight([fighter()], [foe()], rounds=2), 'draw')

    def last_blow(self, rounds):
        them = foe(hp=1)
        me = fighter(hand=['STRIKE'], agent=Does(('attack', them)))
        result = fight([me], [them], order=[them, me], rounds=rounds)
        self.assertTrue(them.down)
        return result

    def test_6_2_won_on_the_very_last_turn(self):
        self.assertEqual(self.last_blow(rounds=1), 'party')

    def test_6_3_won_with_time_to_spare(self):
        self.assertEqual(self.last_blow(rounds=2), 'party')

    def test_6_7_both_down_on_the_partys_attack(self):
        self.assertNotIn(both_down(), ('party', 'foes', 'draw'))

    def test_6_8_both_down_on_the_foes_attack(self):
        self.assertNotIn(both_down(party_attacks=False),
                         ('party', 'foes', 'draw'))


class HowItIsReported(Regression):
    """The fights are replaced by a list of results, so only the counting is
    being tested."""

    def report(self, tool, results):
        """What the tool prints for one row of fights that ended like so."""
        left = list(results)
        self.swap(play, 'run', lambda *a, **k: left.pop(0))
        # The fights table shares its rows between processes. Keep it here.
        self.swap(fights, 'Pool', InProcess)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            if tool == 'sweep':
                budget.sweep('wrackclaw', POOL, len(results), 1, 1)
            else:
                fights.main(['Five Wrackclaws', '--runs', str(len(results))])
        self.assertEqual(left, [], 'not every fight was run')
        return out.getvalue()

    def test_6_4_the_sweep_shows_draws(self):
        self.assertIn('draw', self.report('sweep', ['draw'] * 4).lower())

    def test_6_5_the_fights_table_shows_draws(self):
        self.assertIn('draw', self.report('fights', ['draw'] * 4).lower())

    def accounts_for_everything(self, tool):
        """Ten fights: four won, three lost, two drawn, one with both sides
        Down. All four shares are on the row, and they add up to all of it."""
        both = both_down()
        text = self.report(tool, ['party'] * 4 + ['foes'] * 3 + ['draw'] * 2
                           + [both])
        row = text.strip().split('\n')[-1]
        shares = [float(n) for n in re.findall(r'([\d.]+)%', row)]
        self.assertEqual(sorted(shares), [10, 20, 30, 40])

    def test_6_6__sweep(self):
        self.accounts_for_everything('sweep')

    def test_6_6__fights(self):
        self.accounts_for_everything('fights')


class CountingDowns(Regression):
    """A Down is somebody dropping, not somebody still on the floor when the
    fight stops."""

    def test_6_20_healed_and_dropped_again_is_two(self):
        def fight(side, foes, *a, **k):
            who = side[0]
            for _ in range(2):
                who.take(99, unpreventable=True)
                who.heal(5)
            side[1].take(99, unpreventable=True)
            return 'party'
        self.swap(play, 'run', fight)
        rng = random.Random(1)
        self.assertEqual(fights.run(fights.claws(1), rng)[2], 3)
        stats = dict(mind=1, body=1, soul=1)
        self.assertEqual(budget.one_fight(stats, 1, POOL, rng)[2], 3)


class InProcess:
    """Stands in for a pool of processes."""

    def __init__(self, *a):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def imap(self, fn, jobs):
        return map(fn, jobs)


if __name__ == '__main__':
    unittest.main()
