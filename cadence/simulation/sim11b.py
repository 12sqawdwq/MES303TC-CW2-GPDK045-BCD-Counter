from mesbcd import *

subs, top = split_tb(netlist('TB_BCD'))
top = '\n'.join(x for x in top.split('\n') if not x.startswith('V_CLK ')) + '\n'
nodes = [('XDUT.FF%d.X' % b, 'XDUT.FF%d.XB' % b) for b in range(4)]
for period in (0.206, 0.21, 0.23, 0.26, 0.31, 0.41, 0.62, 1.03):
    got = states(simulate('runb/pre_m', HEAD + subs + top, nodes, 0, 22, period, '', None, '2p'), period, 22)
    print('P MONO %d ps two_decades %s' % (round(period * 1000), 'PASS' if got == path(0, 22) else 'FAIL ' + ','.join(map(str, got))))
print('P DONE')
