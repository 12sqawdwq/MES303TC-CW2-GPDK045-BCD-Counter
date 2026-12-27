from genlay import *

emit('INV_STD', *inverter('INV_STD', 0.24, 0.45, 1))
emit('INVX4', *inverter('INVX4', 0.96, 1.80, 2))
emit('BUF', *composite('BUF', [('I0', 'INV_STD'), ('I1', 'INVX4')],
                       {'A': [('I0', 'A')], 'N1': [('I0', 'Y'), ('I1', 'A')], 'Y': [('I1', 'Y')]},
                       {'A': ('input', 'A'), 'Y': ('output', 'Y')}))
print('P DONE')
