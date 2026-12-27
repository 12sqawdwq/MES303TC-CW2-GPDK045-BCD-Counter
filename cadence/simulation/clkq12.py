"""CLK->Q delays of every output transition in the 22-edge sequence runs."""
from mesim import *

for tag in ('pre', 'post'):
    rows = read(W / ('runb/%s_seq' % tag) / 'raw/t.tran.tran')
    xs = [r['x'] for r in rows]
    for bit in range(4):
        q = [r['Q%d' % bit] for r in rows]
        for name, rising in (('rise', True), ('fall', False)):
            d = [((t - 5e-9) % 10e-9) * 1e12 for t in crossings(xs, q, 0.55, rising) if t > 5e-9]
            print('P CLKQ %s Q%d %s n %d mean %.1f min %.1f max %.1f' % (
                tag, bit, name, len(d), sum(d) / len(d), min(d), max(d)))
