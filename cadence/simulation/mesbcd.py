"""BCD counter checks, shared by pre- and post-layout runs."""
import re
from mesim import *

PERIOD = 10e-9


def clock(period_ns):
    edge = 0.02
    return ('V_CLK (CLK 0) vsource type=pulse val0=0 val1=1.1 delay=%.5fn rise=20p fall=20p width=%.5fn period=%.5fn\n'
            % (period_ns / 2 - edge / 2, period_ns / 2 - edge, period_ns))


def ics(nodes, state):
    """nodes: [(X node, XB node)] for bits 0..3; Q = INV(XB)."""
    out = []
    for bit, (x, xb) in enumerate(nodes):
        q = (state >> bit) & 1
        out.append('%s=%s %s=%s' % (x, '1.1' if q else '0', xb, '0' if q else '1.1'))
    return 'ic ' + ' '.join(out) + '\n'


def states(rows, period_ns, edges):
    """Counter value just before each rising edge (edge k at period/2 + k*period) and after the last."""
    out, i = [], 0
    for k in range(edges + 1):
        t = (period_ns / 2 + k * period_ns - 0.01) * 1e-9
        while i < len(rows) - 1 and rows[i + 1]['x'] <= t:
            i += 1
        r = rows[i]
        values = [r['Q%d' % b] for b in range(4)]
        if any(0.22 < v < 0.88 for v in values):
            out.append(-1)
        else:
            out.append(sum(1 << b for b, v in enumerate(values) if v > 0.55))
    return out


def next_state(s):
    """Next state from the JK equations of the design (defines the expected path, illegal states included)."""
    q = [(s >> b) & 1 for b in range(4)]
    j2 = q[1] & q[0]
    jk = [(1, 1), (q[0] & (1 - q[3]), q[0]), (j2, j2), (q[2] & j2, q[0])]
    out = 0
    for b, (j, k) in enumerate(jk):
        n = (j & (1 - q[b])) | ((1 - k) & q[b])
        out |= n << b
    return out


def path(start, edges):
    out = [start]
    for _ in range(edges):
        out.append(next_state(out[-1]))
    return out


def simulate(rundir, body, nodes, start, edges, period_ns, save_extra='', extra=None, maxstep='2p'):
    stop = period_ns / 2 + edges * period_ns + period_ns / 2
    deck = (body + clock(period_ns) + ics(nodes, start) + 'save CLK Q0 Q1 Q2 Q3 VDUT:p%s\n' % save_extra +
            't tran stop=%.5fn maxstep=%s\n' % (stop, maxstep))
    raw = run(rundir, deck, extra)
    return read(raw / 't.tran.tran')


def report(tag, body, nodes, extra=None, save_extra='', step='2p', start_period=10.0):
    """Two full decades, illegal-state recovery, power, maximum frequency. Returns the 10 ns rows."""
    rows = simulate('runb/%s_seq' % tag, body, nodes, 0, 22, 10.0, save_extra, extra, step)
    got = states(rows, 10.0, 22)
    print('P %s sequence %s %s' % (tag, ','.join(str(v) for v in got), 'PASS' if got == path(0, 22) else 'FAIL'))
    for start in range(10, 16):
        got = states(simulate('runb/%s_i%d' % (tag, start), body, nodes, start, 6, 10.0, '', extra, step), 10.0, 6)
        legal = next((k for k, v in enumerate(got) if 0 <= v <= 9), None)
        print('P %s illegal %d path %s legal_after %s matches_equations %s' % (
            tag, start, ','.join(str(v) for v in got), legal, got == path(start, 6)))
    # ten periods from a settled 0 to the next settled 0, same clock phase
    e = energy(rows, 'VDUT:p', 100e-9, 200e-9)
    print('P %s power_uW %.4f energy_per_count_fJ %.3f' % (tag, e / 100e-9 * 1e6, e / 10 * 1e15))

    def works(period_ns):
        got = states(simulate('runb/%s_f' % tag, body, nodes, 0, 12, period_ns, '', extra, step), period_ns, 12)
        return got == path(0, 12)

    good, bad = start_period, 0.1
    assert works(good) and not works(bad)
    while good - bad > 0.005:
        mid = (good + bad) / 2
        if works(mid):
            good = mid
        else:
            bad = mid
    print('P %s min_period_ps %.0f fmax_GHz %.3f' % (tag, good * 1000, 1 / good))
    longer = [(k, works(good * k)) for k in (1.1, 1.25, 1.5, 2.0, 3.0, 5.0)]
    print('P %s longer_periods_pass %s' % (tag, ' '.join('%.0fps:%s' % (good * k * 1000, v) for k, v in longer)))
    return rows


def state_rows(rows):
    return [r[:6] for r in resample(rows, ['CLK', 'Q3', 'Q2', 'Q1', 'Q0'], 220e-9, 20e-12)]
