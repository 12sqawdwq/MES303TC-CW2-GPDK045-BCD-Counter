import sys
from mesim import *


def vtc(raw, name, inverting):
    rows = read(raw / name)
    x = [r['x'] for r in rows]
    y = [r['Y'] for r in rows]
    g = [(y[i + 1] - y[i - 1]) / (x[i + 1] - x[i - 1]) for i in range(1, len(x) - 1)]
    gx = x[1:-1]
    vm = [v for v in crossings(x, [b - a for a, b in zip(x, y)], 0.0) if 0.1 < v < 1.0]
    assert len(vm) == 1, vm
    unity = crossings(gx, g, -1.0 if inverting else 1.0)
    assert len(unity) == 2, unity
    return x, y, vm[0], unity[0], unity[1], max(abs(v) for v in g)


wp = sys.argv[1] if len(sys.argv) > 1 else None
for cell, inverting in (('INV', True), ('BUF', False)):
    subs, top = split_tb(netlist('TB_' + cell))
    save = 'save A Y VDUT:p' + (' XDUT.N1' if cell == 'BUF' else '') + '\n'
    deck = HEAD + subs + top + save
    raw = run('run5/dc_' + cell, deck + 'vtc dc dev=V_A param=dc start=0 stop=1.1 step=1m\n'
              'fine dc dev=V_A param=dc start=0.4 stop=0.7 step=0.02m\n')
    x, y, vm, vil, vih, gmax = vtc(raw, 'vtc.dc', inverting)
    fine = read(raw / 'fine.dc')
    fx, fy = [r['x'] for r in fine], [r['Y'] for r in fine]
    gfine = max(abs((fy[i + 1] - fy[i - 1]) / (fx[i + 1] - fx[i - 1])) for i in range(1, len(fx) - 1))
    voh, vol = (y[0], y[-1]) if inverting else (y[-1], y[0])
    print('P VTC %s VM %.4f VIL %.4f VIH %.4f VOL %.3e VOH %.6f NML %.4f NMH %.4f gmax %.2f gmax_fine %.2f' % (
        cell, vm, vil, vih, vol, voh, vil - vol, voh - vih, gmax, gfine))
    csv('out/5/vtc_%s.csv' % cell.lower(), 'vin_V,vout_V', zip(x, y))
    raw = run('run5/tr_' + cell, deck + 't tran stop=20n maxstep=0.5p\n')
    rows = read(raw / 't.tran.tran')
    phl, plh, tr, tf = gate_delays(rows, 'A', 'Y', inverting)
    power = energy(rows, 'VDUT:p', 10e-9, 20e-9) / 10e-9
    print('P TRAN %s tPHL %.3f tPLH %.3f tpd %.3f diff %.3f tr %.3f tf %.3f P_uW %.4f' % (
        cell, phl, plh, (phl + plh) / 2, phl - plh, tr, tf, power * 1e6))
    if cell == 'BUF':
        n1 = 'XDUT.N1'
        a1 = gate_delays(rows, 'A', n1, True)
        nf = tcross(rows, n1, 0.55, False, 10e-9, 14e-9)
        nr = tcross(rows, n1, 0.55, True, 14e-9, 19e-9)
        yf = tcross(rows, 'Y', 0.55, False, 14e-9, 19e-9)
        yr = tcross(rows, 'Y', 0.55, True, 10e-9, 14e-9)
        print('P N1 A_to_N1 tPHL %.3f tPLH %.3f tr %.3f tf %.3f N1_to_Y tPHL %.3f tPLH %.3f' % (
            a1[0], a1[1], a1[2], a1[3], yf - nr, yr - nf))
        csv('out/5/tran_buf_pre.csv', 'time_s,va_V,vn1_V,vy_V,ivdd_A',
            [r[:4] + [-r[4]] for r in resample(rows, ['A', n1, 'Y', 'VDUT:p'], 20e-9)])
print('P DONE')
