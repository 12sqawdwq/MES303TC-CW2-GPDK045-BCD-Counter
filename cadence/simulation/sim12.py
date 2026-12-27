import re
from mesbcd import *
from mespex import *

deck, extra = post_deck('TB_BCD', 'BCD')
body = '\n'.join(l for l in deck.split('\n') if not l.startswith('V_CLK ')) + '\n'
text = re.sub(r'\n\+', ' ', pex_ports('BCD')[0])
devs = [l.split() for l in text.split('\n') if l.startswith('M')]
base = lambda n: n.split('#')[0]
pmos = [(base(p[1]), base(p[2]), base(p[3]), p[2]) for p in devs if len(p) > 5 and p[5] == 'g45p1svt']
gates_of = lambda net: {g for d, g, s, _ in pmos if net in (d, s)}
outputs_of = lambda gate: {n for d, g, s, _ in pmos if g == gate for n in (d, s)} - {'VDD'}
node = lambda net: 'XDUT.' + next(p[2] for p in devs if base(p[2]) == net).replace('#', '\\#')
nodes = []
for bit in range(4):
    xb, = gates_of('Q%d' % bit)
    x, = outputs_of(xb) & gates_of(xb)
    nodes.append((node(x), node(xb)))
# clock gate terminals, grouped by top-level instance (one group per flip-flop)
clk = {}
for p in devs:
    if base(p[2]) == 'CLK' and '#' in p[2]:
        clk.setdefault(p[0].split('/')[0], []).append(p[2])
assert len(clk) == 4, sorted(clk)
taps = sorted({n for v in clk.values() for n in v})
save = ' ' + ' '.join('XDUT.' + n.replace('#', '\\#') for n in taps)
rows = report('post', body, nodes, extra, save, '5p', 2.0)
csv('out/12/tran_bcd_post.csv', 'time_s,vclk_V,vq3_V,vq2_V,vq1_V,vq0_V', state_rows(rows))
keys = {k.replace('\\', '').split('XDUT.')[-1]: k for k in rows[0] if 'CLK#' in k.replace('\\', '')}
t_ref = tcross(rows, 'CLK', 0.55, True, 100e-9, 110e-9)
arrive = {n: tcross(rows, keys[n], 0.55, True, 100e-9, 110e-9) - t_ref for n in taps}
per = sorted((sum(arrive[n] for n in v) / len(v), min(arrive[n] for n in v), max(arrive[n] for n in v))
             for v in clk.values())
for k, (mean, lo, hi) in enumerate(per):
    print('P SKEW ff_by_distance %d mean_ps %.3f range_ps %.3f..%.3f' % (k, mean, lo, hi))
print('P SKEW max_minus_min_ps %.3f between_ff_means_ps %.3f' % (
    max(arrive.values()) - min(arrive.values()), per[-1][0] - per[0][0]))
print('P DONE')
