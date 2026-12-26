"""Run a fight.

    python3 play.py                 # a demo fight, scripted on both sides
    python3 play.py --human         # you play the first party member
    python3 play.py --seed 7        # reproducible
    python3 play.py --rounds 40     # safety cap on lap count

The turn loop follows `rules/combat.md`, Turn Structure: draw up, then one
Action plus one free action. Card Effects run where `effects.py` can
read them, and are printed for whoever is playing where it cannot.
"""

import argparse
import random
import sys

import cards as cardlib
from agents import HumanAgent, RandomAgent, SimpleAI
import engine
from engine import (BACK, FRONT, LOST_TRACK, MUST_TARGET, NO_ATTACK, NO_TARGET,
                    SKIP_DRAW, Combatant, Outcome, d, resolve_attack,
                    set_table)
from wheel import Wheel


def build_deck(pool, size, body, mind, soul, rng, colors=None):
    """Deck size equals total stats; colour counts default to the stats.

    **The colour match is a heuristic, not a law** (`rules/cards.md`, Deck
    Building). It is the right default and it is what almost everything in
    the repo runs, but a deck is allowed to be off-ratio — a player who
    drafts that way, or a creature built off-ratio on purpose and paid for
    with a mechanic that answers the imbalance.

    Pass `colors={'RED': n, 'BLUE': n, 'GREEN': n}` to say so explicitly.
    Without it the stats decide, exactly as before.

    Drawn **without** replacement. No written deck in the repo runs the same
    card twice — 43 decklists, checked by `agent-tools/check-references.py` —
    and this used to pick each slot independently, so it built creatures no
    bestiary entry could describe. It also let one Card object sit in two
    piles at once, which is the shape of bug that made FORGET file the same
    card twice.

    A colour with fewer distinct cards than the stat asks for takes what
    there is rather than padding with repeats.
    """
    want = dict(colors) if colors else {'RED': body, 'BLUE': mind, 'GREEN': soul}
    deck = []
    for color, n in want.items():
        avail = [c for c in pool if c.color == color]
        if not avail:
            continue
        deck += rng.sample(avail, min(n, len(avail)))
    return deck[:size] if size else deck


def take_turn(who, agent, foes, allies, wheel, log, rng):
    """One turn. A Blind held since before it began ends with it, used or not
    (`rules/card-glossary.md`, Blind); one picked up during it has until the
    end of the next."""
    who.blind_ending = who.blind
    _turn(who, agent, foes, allies, wheel, log, rng)
    if who.blind_ending:
        who.blind -= who.blind_ending
        who.blind_ending = 0
        log(f"{who.name}'s Blind wears off.")
    if who.at_turn_end is not None:
        who.at_turn_end()


def _turn(who, agent, foes, allies, wheel, log, rng):
    if not who.alive():
        return

    # Anything measured against this combatant's next turn ends now, before
    # anything else this turn reads it.
    if who.at_turn_start is not None:
        who.at_turn_start(who, wheel, log, rng)
    # An Object takes no turn (`rules/combat.md`, Objects). One only has a
    # token at all when a fight uses it as a clock, like an egg sac.
    if who.is_object or not who.alive():
        return

    who.expire_pending(log=log)
    engine.settle_tokens(log)

    # HEADLONG asks where you stood when your last turn began.
    who.began_last_turn_at, who.began_turn_at = who.began_turn_at, who.position
    who.moved_last_turn = who.moved_this_turn
    who.moved_this_turn = False

    # Same shape, and for the same reason: rolled forward once at the top of
    # the turn so every early return below still leaves it right. A turn
    # spent moving, taking cover, Staggered, or barred from attacking plays
    # no card at all, so there is no card you played last turn and MEASURE
    # finds nothing to be a different colour from.
    who.last_color = who.color_this_turn
    who.color_this_turn = None

    # A seed gains HP at the start of its owner's turn
    # (`campaign/chris.md`, Seeds), before the draw, so it is already at
    # its new size when the free action below can take it.
    engine.grow_objects(who, log=log)

    skip = who.restriction(SKIP_DRAW)
    if skip is not None:
        who.spend_restriction(skip, log=log)
        log(f'{who.name} skips their draw step.')
    else:
        who.draw_up(log=log)

    # `rules/card-glossary.md`, Anchored: triggers at the start of each of
    # your turns, for as long as you have held position. SEED and the other
    # start-of-turn reactions ride the same event.
    if who.pending:
        who.tick_anchors(foes[0] if foes else None, allies, foes, rng, log)

    # `rules/combat.md`, Free Actions: one per turn, on top of the Action,
    # capped regardless of how many are available. Activating your own gear,
    # eating and drinking all count — which is the whole of Kevin's tension
    # between reloading, drinking and throwing an orange.
    free = getattr(agent, 'choose_free_action', None)
    if free is not None:
        spend_free_action(who, free(who, foes, allies), log)

    # `rules/combat.md`, Standing Up: healed above 0, it costs the Action,
    # and they act normally from their next turn. Asked after the free
    # action, because one of those can be what healed them.
    if who.prone and not who.down:
        who.prone = False
        log(f'{who.name} spends their Action getting up.')
        return

    # A partitioned enemy is not a legal target, so it should never reach
    # the agent as one.
    foes = [f for f in foes if f.restriction(NO_TARGET) is None]

    # OUT OF MIND: a combatant you have lost track of is not somebody you
    # can attack. Finding it again costs your Action, so a character with
    # nobody else left to swing at spends the turn looking.
    lost = [f for f in foes if who.restriction(LOST_TRACK, who=f) is not None]
    if lost:
        seen = [f for f in foes if f not in lost]
        if not any(f.alive() and not f.down for f in seen):
            found = lost[0]
            for p in [p for p in who.pending
                      if p.kind == LOST_TRACK and p.data.get('who') is found]:
                who.pending.remove(p)
            log(f'{who.name} spends their Action finding {found.name} again.')
            return
        foes = seen

    who.extra_attacks = who.extra_actions = 0
    # A Trait that grants more than one Action a turn (the weeping wolf's
    # Never Still). One draw and one free action still; only the Action
    # repeats.
    who.extra_actions = max(0, getattr(who, 'actions_per_turn', 1) - 1)

    # One Action, plus anything a card hands back mid-turn. The cap is a
    # safety rail rather than a rule: DOUBLE DOWN can draw into a second
    # DOUBLE DOWN, and a turn that never ends is worse than one that stops.
    for _ in range(8):
        acted = _one_action(who, agent, foes, allies, wheel, log, rng)
        if who.extra_attacks > 0 and acted is not None and acted[0] == 'attack':
            who.extra_attacks -= 1
            log(f'{who.name} presses the attack.')
            continue
        if who.extra_actions > 0:
            who.extra_actions -= 1
            log(f'{who.name} takes another action.')
            continue
        break

    # ON THE FLY grants its free action from inside the exchange, so it only
    # exists once the card has resolved — which is after the Action, not
    # before it, where the ordinary free action is offered. Spend it here or
    # it is lost; a free action does not bank.
    if free is not None:
        while who.extra_free > 0 and who.alive():
            who.extra_free -= 1
            choice = free(who, foes, allies)
            if choice is None:
                break
            spend_free_action(who, choice, log)
    who.extra_free = 0


def spend_free_action(who, choice, log):
    """One free action, resolved. `choice` is what the agent asked for:
    ('reload', round) to put a prepared round in the grinder, ('drink',
    name) to drink one of your own, ('orange', position) to throw one,
    ('harvest',) to take back a seed you are standing with, ('consume',
    name) for any other consumable, ('quick',) to spend a banked Quick on a
    Move Position, ('quick', 'rushdown', target) to spend it on a Rushdown, or
    None to keep it.

    All of them are things `rules/combat.md` already names as free — gear
    you activate, eating or drinking, a Quick. A seed is eating
    (`campaign/chris.md`, Seeds).
    """
    if not choice:
        return
    kind = choice[0]
    if kind == 'harvest':
        engine.harvest_seed(who, log=log)
        return
    if kind == 'reload' and who.rounds:
        name = choice[1] if len(choice) > 1 else who.rounds[0]
        if name not in who.rounds:
            return
        who.rounds.remove(name)
        if who.load is not None:
            who.rounds.append(who.load)
        who.load = name
        log(f'{who.name} loads the {name}.')
    elif kind == 'drink' and who.drinks:
        import effects as fx
        name = choice[1] if len(choice) > 1 else who.drinks[0]
        if name not in who.drinks:
            return
        log(f'{who.name} drinks {name}.')
        who.drinks.remove(name)
        use_consumable(who, name, fx._drinks().get(name.lower()), log)
    elif kind == 'consume' and len(choice) > 1:
        held = next((c for c in who.consumables if c[0] == choice[1]), None)
        if held is None:
            return
        who.consumables.remove(held)
        log(f'{who.name} uses the {held[0]}.')
        use_consumable(who, held[0], held[1], log)
    elif kind == 'quick' and who.quick > 0 and not (who.down or who.prone):
        # `rules/card-glossary.md`, Quick. Spent whether or not a Root eats
        # the move: the move was made.
        who.quick -= 1
        log(f'{who.name} spends a Quick.')
        if choice[1:2] == ('rushdown',):
            who.rushdown(choice[2], log=log)
        else:
            who.set_position(BACK if who.position == FRONT else FRONT, log=log)
    elif kind == 'orange' and who.oranges > 0:
        where = choice[1] if len(choice) > 1 else FRONT
        who.oranges -= 1
        log(f'{who.name} throws an incendiary orange at the {where}.')
        for foe in engine.table():
            if foe.team != who.team and foe.alive() and foe.position == where:
                foe.take(2, unpreventable=True, source=who, log=log)


def use_consumable(who, name, text, log):
    """Resolve a consumable on the one using it.

    `rules/combat.md`, One consumable effect at a time: healing, a draw or a
    shift happen on the spot and leave nothing behind. Anything still unspent
    is an active effect, and using another that also leaves something replaces
    the oldest — two can run at once for somebody with Gluttony.
    """
    import effects as fx
    ops = fx.compile_half(text) if text else None
    if not ops:
        return
    attrs = sorted(set(fx.STATUS_ATTR.values()))
    before = {a: getattr(who, a) for a in attrs}
    ctx = fx.Context(who, None, allies=[], enemies=[], card=None,
                     outcome='none', rng=who.rng, log=log,
                     agent=getattr(who, '_agent', None))
    ctx.wheel = engine.wheel()
    ctx.acting = who
    for op in ops:
        op.apply(ctx)
    left = [[who, a, getattr(who, a) - before[a]] for a in attrs
            if getattr(who, a) > before[a]]
    if not left:
        return
    engine.settle_tokens(log)
    active = [t for t in who.tokens if t.card is None]
    while len(active) >= who.consumable_slots:
        old = active.pop(0)
        who.tokens.remove(old)
        for holder, attr, n in old.lots:
            setattr(holder, attr, max(0, getattr(holder, attr) - n))
        log(f'  what was left of the {old.name} is gone.')
    who.tokens.append(engine.Token(None, left, name=name))


def _one_action(who, agent, foes, allies, wheel, log, rng):
    """One Action from the turn structure. Returns the action taken."""
    if not who.alive():
        return None

    action = agent.choose_action(who, foes, allies)
    kind = action[0]

    if kind == 'attack':
        target = action[1]
        if who.restriction(NO_ATTACK) is not None:
            log(f'{who.name} cannot attack this turn.')
            return None
        # `rules/card-glossary.md`, Staggered: the next attack or defence,
        # whichever comes first, and nothing else about the turn.
        if who.staggered:
            who.staggered -= 1
            log(f'{who.name} is Staggered — their attack is skipped.')
            return None
        # MOCKERY, CHAIN, INTERCEPT: someone has to be answered first.
        forced = who.restriction(MUST_TARGET)
        if forced is not None:
            pull = forced.data.get('who')
            if pull is not None and pull.alive() and who.playable(pull):
                if pull is not target:
                    log(f'{who.name} is compelled to answer {pull.name}.')
                target = pull
            who.spend_restriction(forced, log=log)

        card = agent.choose_attack(who, target)
        if card is None:
            log(f'{who.name} has nothing legal to play.')
            return None
        # A Passive is played from its own zone, not from hand, so there is
        # nothing to remove and nothing to put back afterwards.
        if who.is_passive(card):
            log(f'{who.name} uses {card.name}.')
        else:
            who.hand.remove(card)

        target = engine.who_defends(target, log)

        # ANTICIPATE: "draw 1 card before defending" — the reaction has to
        # land while there is still a defence to choose.
        target.fire('attacked', who,
                    [c for c in allies + [who] if c.team == target.team],
                    [c for c in foes + [who] if c.team != target.team],
                    rng, log)

        dagent = target._agent
        dcard = dagent.choose_defense(target, who)
        if dcard is not None and target.staggered:
            target.staggered -= 1
            log(f'{target.name} is Staggered — their defence is skipped.')
            dcard = None
        if dcard is not None and not target.is_passive(dcard):
            target.hand.remove(dcard)

        if who.in_cover:
            who.in_cover = False
            log(f'{who.name} leaves cover to attack.')

        resolve_attack(who, target, card, dcard, rng=rng, log=log, wheel=wheel)

        # ON THE FLY on a Defense Effect: the defender is being attacked on
        # somebody else's turn, where no free action otherwise exists. It is
        # spent immediately or lost.
        if target.extra_free > 0 and target.alive():
            tfree = getattr(dagent, 'choose_free_action', None)
            while target.extra_free > 0:
                target.extra_free -= 1
                if tfree is None:
                    break
                choice = tfree(target, [who], [c for c in allies + foes
                                              if c.team == target.team])
                if choice is None:
                    break
                spend_free_action(target, choice, log)
            target.extra_free = 0
        return action

    if kind == 'move':
        who.set_position(BACK if who.position == FRONT else FRONT, log=log)
    elif kind == 'rushdown':
        who.rushdown(action[1], log=log)
    elif kind == 'free':
        # "Anything that uses a free action can be done with your Action
        # instead" (`rules/combat.md`, Free Actions).
        spend_free_action(who, action[1], log)
    elif kind == 'cover':
        who.in_cover = True
        log(f'{who.name} takes cover.')
    else:
        log(f'{who.name} passes.')
    return action


# How a fight can end: won, lost, still going when time ran out, or both sides
# Down at once, which is nobody's win (Drew, 2026-12-24).
ENDINGS = ('party', 'foes', 'draw', 'both down')


def shares(results):
    """What share of these fights ended each way, in `ENDINGS` order."""
    return [100 * results.count(e) / len(results) for e in ENDINGS]


def run(party, foes, wheel, log, rng, max_rounds=40, prepared=()):
    """`prepared` names the sides that had time and a reason to set up one
    Ongoing Effect before initiative (`rules/combat.md`, Setting one up
    before the fight) — ('party',), ('foes',), both, or nothing. Off by
    default, because walking round a corner into something is the case
    that needs no warning and the engine cannot judge which this was.

    Returns one of `ENDINGS`.
    """
    everyone = party + foes
    # The engine resolves "all allies" and "any enemy" against this, so it
    # has to be the fight actually being run. Set here rather than left to
    # the caller: a stale table silently points effects at combatants from
    # a previous fight, which is a wrong result rather than a crash.
    set_table(everyone)
    engine.set_wheel(wheel)
    for who in everyone:
        if who.team in prepared and not who.is_object:
            other = next((c for c in everyone if c.team != who.team), None)
            engine.set_up_before_the_fight(who, log=log, rng=rng, opponent=other)
    turns = 0
    cap = max_rounds * len(everyone)

    def beaten(side):
        """Whether everyone on one side is Down or dead.

        Objects do not count. A summoned spirit holds HP and can be
        attacked, but it is not a combatant (`campaign/pat.md`, Wild Magic
        Summoning) — a party whose last standing member is a totem has lost.
        """
        return all(c.down or not c.alive() for c in side if not c.is_object)

    def ending():
        """How it ended, or None while both sides are still in it.

        Reads the table rather than the opening line-up: something summoned
        mid-fight counts.
        """
        party_out = beaten([c for c in engine.table() if c.team == 'party'])
        foes_out = beaten([c for c in engine.table() if c.team != 'party'])
        if party_out and foes_out:
            log('\nBoth sides are Down.')
            return 'both down'
        if party_out:
            log('\nThe party is down.')
            return 'foes'
        if foes_out:
            log('\nThe party wins.')
            return 'party'
        return None

    current = wheel.order()[0]
    while turns < cap:
        turns += 1

        ended = ending()
        if ended:
            return ended

        # The table again, so an arrival is visible to everyone.
        everyone = list(engine.table())

        if current is not None and current.alive():
            allies = [c for c in everyone if c.team == current.team and c is not current]
            enemies = [c for c in everyone if c.team != current.team]
            log(f'\n--- {current.name}\'s turn ---')
            take_turn(current, current._agent, enemies, allies, wheel, log, rng)

        # A bonus turn is taken immediately, and spends the marker's slot
        # the same way an ordinary turn does — so the taker becomes the
        # actor the next advance is measured from.
        bonus = wheel.take_bonus()
        if bonus is not None:
            log(f'{bonus.name} takes an immediate extra turn.')
            current = bonus
            continue

        nxt = wheel.advance(current)
        while nxt is None:
            skipped = wheel.order()[0]
            log(f"{skipped.name}'s turn is skipped.")
            nxt = wheel.advance(skipped)
        current = nxt

        # "A combatant who leaves the fight entirely removes their slot, and
        # the wheel closes around it." The marker sits on `current`, so
        # pruning anyone else never moves it.
        for c in wheel.order():
            if c.dead and c is not current:
                wheel.remove(c)

    # The last turn allowed can be the one that wins it.
    ended = ending()
    if ended:
        return ended
    log('\nRound cap reached — calling it a draw.')
    return 'draw'


def main(argv=None):
    ap = argparse.ArgumentParser(description='Play out a Tales Untold fight.')
    ap.add_argument('--human', action='store_true',
                    help='play the first party member yourself')
    ap.add_argument('--seed', type=int, default=None)
    ap.add_argument('--rounds', type=int, default=40)
    ap.add_argument('--quiet', action='store_true')
    args = ap.parse_args(argv)

    rng = random.Random(args.seed)
    log = (lambda *a: None) if args.quiet else print

    pool = cardlib.core_pool()

    party = [
        Combatant('Vess', body=5, mind=4, soul=3,
                  deck=build_deck(pool, 12, 5, 4, 3, rng), position=FRONT,
                  team='party', rng=rng),
        Combatant('Corr', body=3, mind=5, soul=4,
                  deck=build_deck(pool, 12, 3, 5, 4, rng), position=BACK,
                  team='party', rng=rng),
    ]
    foes = [
        Combatant('Rootstalker', body=5, mind=2, soul=3,
                  deck=build_deck(pool, 10, 5, 2, 3, rng), position=FRONT,
                  team='foes', rng=rng),
        Combatant('Briarbundle', body=3, mind=3, soul=3,
                  deck=build_deck(pool, 9, 3, 3, 3, rng), position=BACK,
                  team='foes', rng=rng),
    ]

    for i, c in enumerate(party):
        c._agent = HumanAgent() if (args.human and i == 0) else SimpleAI(rng)
    for c in foes:
        c._agent = SimpleAI(rng)

    everyone = party + foes
    # Initiative: 1d6 + Soul, highest first; ties to higher Soul, then to
    # the player (`rules/combat.md`, Initiative).
    rolled = [(d(6, rng) + c.soul, c.soul, c.team == 'party', c) for c in everyone]
    rolled.sort(key=lambda t: (-t[0], -t[1], not t[2]))
    log('Initiative:')
    for total, _, _, c in rolled:
        log(f'  {total:>3}  {c.name}')

    wheel = Wheel([c for *_, c in rolled])
    set_table(everyone)
    for c in everyone:
        c.draw_up()

    log('\n' + '=' * 46)
    result = run(party, foes, wheel, log, rng, max_rounds=args.rounds)
    log('=' * 46)
    for c in everyone:
        state = 'dead' if c.dead else ('down' if c.down else f'{c.hp}/{c.max_hp}')
        log(f'  {c.name:<14} {state}')
    return result


if __name__ == '__main__':
    main()
