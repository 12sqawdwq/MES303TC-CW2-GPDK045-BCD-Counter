"""Post-layout run of one INV width variant on the INV testbench."""
import sys
from mespex import *

wp = int(sys.argv[1])
cell = 'INV_W%d' % wp
deck, extra = post_deck('TB_INV', cell)
raw = run('run6/' + cell, deck + 'save A Y VDUT:p\nt tran stop=20n maxstep=0.5p\n', extra)
rows = read(raw / 't.tran.tran')
phl, plh, tr, tf = gate_delays(rows, 'A', 'Y', True)
power = energy(rows, 'VDUT:p', 10e-9, 20e-9) / 10e-9
print('P SWEEP Wp %d tPHL %.3f tPLH %.3f diff %.3f tr %.3f tf %.3f P_uW %.4f' % (
    wp, phl, plh, phl - plh, tr, tf, power * 1e6))
