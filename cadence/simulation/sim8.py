import re, sys
from mesjk import *

# NAND2: one input switches while the other is high
subs, top = split_tb(netlist('TB_NAND2'))
top = '\n'.join(x for x in top.split('\n') if not re.match(r'V_[AB] ', x)) + '\n'
for active, other in (('A', 'B'), ('B', 'A')):
    deck = (HEAD + subs + top + 'V_%s (%s 0) vsource type=pulse val0=0 val1=1.1 rise=20p fall=20p width=4.98n period=10n\n'
            % (active, active) + 'V_%s (%s 0) vsource dc=1.1\n' % (other, other))
    raw = run('run8/nand_' + active, deck + 'save A B Y VDUT:p\nt tran stop=20n maxstep=0.5p\n')
    rows = read(raw / 't.tran.tran')
    phl, plh, tr, tf = gate_delays(rows, active, 'Y', True)
    print('P NAND2 input %s tPHL %.3f tPLH %.3f tpd %.3f tr %.3f tf %.3f P_uW %.4f' % (
        active, phl, plh, (phl + plh) / 2, tr, tf, energy(rows, 'VDUT:p', 10e-9, 20e-9) / 10e-9 * 1e6))
    if active == 'A':
        csv('out/8/tran_nand2_pre.csv', 'time_s,va_V,vy_V,ivdd_A',
            [r[:3] + [-r[3]] for r in resample(rows, ['A', 'Y', 'VDUT:p'], 20e-9)])

# pulse generator length, inside the real flip-flop
for n in (3, 5, 7):
    subs, top = jk_base(n)
    deck = sequence_deck(HEAD + subs + top)
    raw = run('run8/jk%d' % n, deck + 'save J K CLK Q QB XDUT.P XDUT.X XDUT.XB VDUT:p\nt tran stop=100n maxstep=1p\n')
    rows = read(raw / 't.tran.tran')
    xs, p = [r['x'] for r in rows], [r['XDUT.P'] for r in rows]
    up, down = crossings(xs, p, 0.55, True), crossings(xs, p, 0.55, False)
    widths = [(min(d for d in down if d > u) - u) * 1e12 for u in up if [d for d in down if d > u]]
    bad, rise, fall = check_sequence(rows)
    print('P PTD %d pulses %d width_ps %.2f..%.2f pmax_V %.3f pass %s %s' % (
        n, len(widths), min(widths) if widths else 0, max(widths) if widths else 0, max(p),
        'yes' if not bad else 'no', ' '.join(bad)))
    if not bad:
        toggle = energy(rows, 'VDUT:p', 50e-9, 70e-9) / 20e-9
        whole = energy(rows, 'VDUT:p', 0, 100e-9) / 100e-9
        print('P JK %d clkq_rise %s clkq_fall %s P_toggle_uW %.4f P_sequence_uW %.4f' % (
            n, '/'.join('%.2f' % v for v in rise), '/'.join('%.2f' % v for v in fall), toggle * 1e6, whole * 1e6))
        csv('out/8/tran_jkff_ptd%d.csv' % n, 'time_s,vclk_V,vj_V,vk_V,vp_V,vq_V,vqb_V,ivdd_A',
            [r[:7] + [-r[7]] for r in resample(rows, ['CLK', 'J', 'K', 'XDUT.P', 'Q', 'QB', 'VDUT:p'], 100e-9, 10e-12)])
print('P DONE')
