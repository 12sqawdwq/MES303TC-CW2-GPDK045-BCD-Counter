"""Output excursions beyond the rails after layout, and CLK-to-Qn coupling capacitance in the PEX netlist."""
import re
from mesim import *

rows = read(W / 'runb/post_seq/raw/t.tran.tran')
for bit in range(4):
    k = 'Q%d' % bit
    # quiet-low bump: samples right after a CLK rising edge, before the output has started to switch
    low = [r[k] for r in rows if 0 <= (r['x'] - 4.99e-9) % 10e-9 < 0.05e-9 and r[k] < 0.55]
    print('P GLITCH Q%d max_V %.3f min_V %.3f bump_on_low_at_clk_rise_V %.3f' % (
        bit, max(r[k] for r in rows), min(r[k] for r in rows), max(low)))

units = {'': 1.0, 'f': 1e-15, 'a': 1e-18, 'p': 1e-12}
text = re.sub(r'\n\+', ' ', (W / 'pv/BCD/pex/BCD.pex.sp').read_text())
total, clk = {}, {}
for line in text.split('\n'):
    p = line.split()
    if len(p) < 4 or not p[0].startswith('C'):
        continue
    m = re.match(r'([0-9.eE+-]+)([fap]?)', p[3])
    if not m:
        continue
    c = float(m.group(1)) * units[m.group(2)] * 1e15
    a, b = p[1].split('#')[0], p[2].split('#')[0]
    for x, y in ((a, b), (b, a)):
        if re.match(r'Q[0-3]$', x):
            total[x] = total.get(x, 0) + c
            if y == 'CLK':
                clk[x] = clk.get(x, 0) + c
for q in sorted(total):
    print('P CAP %s total_fF %.2f to_CLK_fF %.2f' % (q, total[q], clk.get(q, 0)))
