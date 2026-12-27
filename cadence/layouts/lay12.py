from genlay import *

children = [('FF0', 'JKFF'), ('A1', 'NAND2'), ('B1', 'INV_STD'), ('FF1', 'JKFF'), ('A2', 'NAND2'), ('B2', 'INV_STD'),
            ('FF2', 'JKFF'), ('A3', 'NAND2'), ('B3', 'INV_STD'), ('FF3', 'JKFF')]
nets = {
    'CLK': [('FF0', 'CLK'), ('FF1', 'CLK'), ('FF2', 'CLK'), ('FF3', 'CLK')],
    'Q0': [('FF0', 'Q'), ('A1', 'A'), ('FF1', 'K'), ('A2', 'B'), ('FF3', 'K')],
    'Q3B': [('FF3', 'QB'), ('A1', 'B')], 'J1B': [('A1', 'Y'), ('B1', 'A')], 'J1': [('B1', 'Y'), ('FF1', 'J')],
    'Q1': [('FF1', 'Q'), ('A2', 'A')], 'J2B': [('A2', 'Y'), ('B2', 'A')],
    'J2': [('B2', 'Y'), ('FF2', 'J'), ('FF2', 'K'), ('A3', 'B')],
    'Q2': [('FF2', 'Q'), ('A3', 'A')], 'J3B': [('A3', 'Y'), ('B3', 'A')], 'J3': [('B3', 'Y'), ('FF3', 'J')],
    'Q3': [('FF3', 'Q')]}
ports = {'CLK': ('input', 'CLK')}
ports.update({'Q%d' % b: ('output', 'Q%d' % b) for b in range(4)})
emit('BCD', *composite('BCD', children, nets, ports, ties=[('FF0', 'J'), ('FF0', 'K')]))
print('P DONE')
