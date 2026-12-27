import re
from mesbcd import *

subs, top = split_tb(netlist('TB_BCD'))
top = '\n'.join(x for x in top.split('\n') if not x.startswith('V_CLK ')) + '\n'
nodes = [('XDUT.FF%d.X' % b, 'XDUT.FF%d.XB' % b) for b in range(4)]
rows = report('pre', HEAD + subs + top, nodes)
csv('out/11/tran_bcd_pre.csv', 'time_s,vclk_V,vq3_V,vq2_V,vq1_V,vq0_V', state_rows(rows))
print('P DONE')
