"""JKFF testbench helpers shared by the pre- and post-layout runs."""
import re
from mesim import *

J_SEQ = [0, 1, 0, 0, 1, 1, 1, 1, 0, 0]
K_SEQ = [0, 0, 0, 1, 0, 1, 1, 1, 1, 0]
Q_EXP = [0, 1, 1, 0, 1, 0, 1, 0, 0, 0]
CLOCK = 'V_CLK (CLK 0) vsource type=pulse val0=0 val1=1.1 delay=4.99n rise=20p fall=20p width=4.98n period=10n\n'


def pwl(name, node, start, changes):
    """changes: [(t50 in ns, new level 0/1)], 20 ps ramps."""
    pts, level = ['0', '%.3f' % (1.1 * start)], start
    for t, new in changes:
        if new != level:
            pts += ['%.4fn' % (t - 0.01), '%.3f' % (1.1 * level), '%.4fn' % (t + 0.01), '%.3f' % (1.1 * new)]
            level = new
    return '%s (%s 0) vsource type=pwl wave=[%s]\n' % (name, node, ' '.join(pts))


def jk_base(ptd):
    """(subcircuits with PTD<n> as the pulse generator, testbench lines without input sources)"""
    subs, top = split_tb(netlist('TB_JKFF'))
    if ptd != 5:
        other, _ = split_tb(netlist('TB_PTD%d' % ptd))
        block = re.search(r'^subckt PTD%d .*?^ends PTD%d$' % (ptd, ptd), other, re.M | re.S).group(0)
        subs = re.sub(r'^subckt PTD5 .*?^ends PTD5$', lambda m: block, subs, flags=re.M | re.S)
        subs = re.sub(r'\bPTD5$', 'PTD%d' % ptd, subs, flags=re.M)
    top = '\n'.join(x for x in top.split('\n') if not re.match(r'V_(J|K|CLK) ', x)) + '\n'
    return subs, top


def sequence_deck(body, x='XDUT.X', xb='XDUT.XB'):
    changes = lambda seq: [(10.0 * k, seq[k]) for k in range(1, 10)]
    return (body + pwl('V_J', 'J', J_SEQ[0], changes(J_SEQ)) + pwl('V_K', 'K', K_SEQ[0], changes(K_SEQ)) + CLOCK +
            'ic %s=0 %s=1.1\n' % (x, xb))


def check_sequence(rows):
    """(failed edge numbers, clk->q rise delays ps, clk->q fall delays ps)"""
    xs = [r['x'] for r in rows]
    q = [r['Q'] for r in rows]
    edges = crossings(xs, q, 0.55)
    bad, rise, fall, previous = [], [], [], 0
    if [t for t in edges if t < 5e-9]:
        bad.append('before_e0')
    for k, want in enumerate(Q_EXP):
        t0, t1 = (5 + 10 * k) * 1e-9, min((15 + 10 * k) * 1e-9, 100e-9)
        inside = [t for t in edges if t0 <= t < t1]
        end = [v for t, v in zip(xs, q) if t < t1][-1]
        if len(inside) != (1 if want != previous else 0) or abs(end - 1.1 * want) > 0.11:
            bad.append('e%d(%d toggles)' % (k, len(inside)))
        elif inside:
            (rise if want else fall).append((inside[0] - t0) * 1e12)
        previous = want
    return bad, rise, fall


def capture(body, direction, offset_ps, kind, x, xb):
    """One capture at the 15 ns edge. direction 'set'|'reset', kind 'setup'|'hold'.

    Returns the CLK->Q delay in ps, or None when the flip-flop does not switch cleanly.
    """
    active = 'J' if direction == 'set' else 'K'
    d = offset_ps * 1e-3
    if kind == 'setup':
        changes = [(15 + d, 1)]
    else:
        changes = [(14.0, 1), (15 + d, 0)]
    deck = (body + pwl('V_' + active, active, 0, changes) +
            pwl('V_K' if active == 'J' else 'V_J', 'K' if active == 'J' else 'J', 0, []) + CLOCK +
            ('ic %s=0 %s=1.1\n' % (x, xb) if direction == 'set' else 'ic %s=1.1 %s=0\n' % (x, xb)))
    return deck


def measure_capture(rows, direction):
    xs = [r['x'] for r in rows]
    edges = [t for t in crossings(xs, [r['Q'] for r in rows], 0.55) if t >= 14e-9]
    final = rows[-1]['Q']
    ok = len(edges) == 1 and abs(final - (1.1 if direction == 'set' else 0.0)) < 0.11 and edges[0] > 15e-9
    return (edges[0] - 15e-9) * 1e12 if ok else None


def setup_hold(rundir, body, extra=None, x='XDUT.X', xb='XDUT.XB'):
    """Setup and hold times (ps) by bisection; limit = +10 % CLK->Q delay or failure."""
    def delay(direction, offset, kind):
        deck = capture(body, direction, offset, kind, x, xb)
        raw = run(rundir, deck + 'save CLK Q J K\nt tran stop=20n maxstep=2p\n', extra)
        return measure_capture(read(raw / 't.tran.tran'), direction)

    out = {}
    for direction in ('set', 'reset'):
        nominal = delay(direction, -1000, 'setup')
        assert nominal is not None
        for kind, good, bad in (('setup', -600.0, 300.0), ('hold', 600.0, -300.0)):
            limit = 1.1 * nominal
            first = delay(direction, good, kind)
            assert first is not None and first <= limit, (direction, kind, first)
            last = delay(direction, bad, kind)
            assert last is None or last > limit, (direction, kind, 'no failure in range')
            while abs(good - bad) > 1.0:
                mid = (good + bad) / 2
                got = delay(direction, mid, kind)
                if got is not None and got <= limit:
                    good = mid
                else:
                    bad = mid
            out[(direction, kind)] = -good if kind == 'setup' else good
        out[(direction, 'nominal')] = nominal
    return out
