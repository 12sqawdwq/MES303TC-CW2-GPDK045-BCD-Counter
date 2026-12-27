from mespex import *

for cell, tb, inverting in (('BUF', 'TB_BUF', False), ('INV_STD', 'TB_INV', True)):
    deck, extra = post_deck(tb, cell)
    raw = run('run6/post_' + cell, deck + 'save A Y VDUT:p\nt tran stop=20n maxstep=0.5p\n', extra)
    rows = read(raw / 't.tran.tran')
    phl, plh, tr, tf = gate_delays(rows, 'A', 'Y', inverting)
    power = energy(rows, 'VDUT:p', 10e-9, 20e-9) / 10e-9
    print('P POST %s tPHL %.3f tPLH %.3f tpd %.3f diff %.3f tr %.3f tf %.3f P_uW %.4f' % (
        cell, phl, plh, (phl + plh) / 2, phl - plh, tr, tf, power * 1e6))
    if cell == 'BUF':
        csv('out/6/tran_buf_post.csv', 'time_s,va_V,vy_V,ivdd_A',
            [r[:3] + [-r[3]] for r in resample(rows, ['A', 'Y', 'VDUT:p'], 20e-9)])
print('P DONE')
