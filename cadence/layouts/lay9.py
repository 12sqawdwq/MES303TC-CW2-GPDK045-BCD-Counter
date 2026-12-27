from genlay import *

emit('NAND2', *nand2('NAND2', 0.48, 0.45))

chain = [('I%d' % k, 'INV_STD') for k in range(1, 6)]
nets = {'CLK': [('I1', 'A'), ('N1', 'A')], 'CLKD': [('I5', 'Y'), ('N1', 'B')], 'PB': [('N1', 'Y'), ('IOUT', 'A')],
        'PULSE': [('IOUT', 'Y')]}
for k in range(1, 5):
    nets['D%d' % k] = [('I%d' % k, 'Y'), ('I%d' % (k + 1), 'A')]
emit('PTD5', *composite('PTD5', chain + [('N1', 'NAND2'), ('IOUT', 'INV_STD')], nets,
                        {'CLK': ('input', 'CLK'), 'PULSE': ('output', 'PULSE')}))

children = [('N1', 'NAND2'), ('I1', 'INV_STD'), ('N2', 'NAND2'), ('IPTD', 'PTD5'), ('N4', 'NAND2'), ('I2', 'INV_STD'),
            ('N3', 'NAND2'), ('N5', 'NAND2'), ('N6', 'NAND2'), ('I3', 'INV_STD'), ('I4', 'INV_STD')]
nets = {
    'J': [('N1', 'A')], 'K': [('N3', 'A')], 'CLK': [('IPTD', 'CLK')],
    'JA': [('N1', 'Y'), ('I1', 'A')], 'JB': [('I1', 'Y'), ('N2', 'A')], 'P': [('IPTD', 'PULSE'), ('N2', 'B'), ('N4', 'B')],
    'SB': [('N2', 'Y'), ('N5', 'A')], 'KA': [('N3', 'Y'), ('I2', 'A')], 'KB': [('I2', 'Y'), ('N4', 'A')],
    'RB': [('N4', 'Y'), ('N6', 'A')], 'X': [('N5', 'Y'), ('N3', 'B'), ('N6', 'B'), ('I4', 'A')],
    'XB': [('N6', 'Y'), ('N1', 'B'), ('N5', 'B'), ('I3', 'A')], 'Q': [('I3', 'Y')], 'QB': [('I4', 'Y')]}
emit('JKFF', *composite('JKFF', children, nets,
                        {p: (('input' if p in ('J', 'K', 'CLK') else 'output'), p) for p in ('J', 'K', 'CLK', 'Q', 'QB')}))
print('P DONE')
