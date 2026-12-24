"""Every numbered regression test at once, and the baseline they set.

    python3 test_regressions.py          # run them; quiet unless something moved
    python3 test_regressions.py --gaps   # also list every known gap and why

Red means one of three things: something that worked has broken, a known gap
has been repaired and its line in `testkit.KNOWN_GAPS` should go, or a known
gap is listed that no test covers.
"""

import sys
import unittest

import testkit

AREAS = {
    '1': ('Attacking the Down', 'test_targeting'),
    '2': ('WEB LINE and Live Web', 'test_spinner_web'),
    '3': ('Attack-line text', 'test_attack_lines'),
    '4': ('Creatures match their page', 'test_creature_pages'),
    '5': ('Seeds', 'test_results'),
    '6': ('Counting results', 'test_results'),
    '7': ('Differences from the rules', 'test_rules_gaps'),
    '8': ('Creature card wording', 'test_creature_wording'),
}


def order(number):
    head, _, rest = number.partition(' ')
    area, _, n = head.partition('.')
    return int(area), int(n), rest


def number_of(test):
    test = getattr(test, 'test_case', test)     # a subTest knows its parent
    return getattr(test, test._testMethodName).number


def main():
    suite = unittest.defaultTestLoader.loadTestsFromNames(
        sorted({module for _, module in AREAS.values()}))
    result = unittest.TextTestRunner(verbosity=0).run(suite)

    known = {number_of(t) for t, _ in result.expectedFailures}
    skipped = {number_of(t): why for t, why in result.skipped}
    moved = {number_of(t) for t, _ in result.failures + result.errors} \
        | {number_of(t) for t in result.unexpectedSuccesses}
    right = set(testkit.SEEN) - known - set(skipped) - moved

    print(f'\n{"":<30} tests  right  known gaps  waiting  moved')
    for area, title in [(a, t) for a, (t, _) in AREAS.items()] + [('', 'All')]:
        counts = [sum(n.startswith(area + '.' if area else '') for n in group)
                  for group in (testkit.SEEN, right, known, skipped, moved)]
        print(f'{area:<2} {title:<27} {counts[0]:>5} {counts[1]:>6} '
              f'{counts[2]:>11} {counts[3]:>8} {counts[4]:>6}')

    if '--gaps' in sys.argv:
        print()
        for number in sorted(known, key=order):
            print(f'  {number:<28} {testkit.KNOWN_GAPS[number]}')
        for number, why in sorted(skipped.items()):
            print(f'  {number:<28} waiting: {why}')

    orphans = sorted(set(testkit.KNOWN_GAPS) - set(testkit.SEEN), key=order)
    if orphans:
        print('\nListed as gaps, with no test: ' + ', '.join(orphans))
    return 0 if result.wasSuccessful() and not orphans else 1


if __name__ == '__main__':
    sys.exit(main())
