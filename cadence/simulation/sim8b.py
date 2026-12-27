from mesjk import *

subs, top = jk_base(5)
res = setup_hold('run8/sh', HEAD + subs + top)
for direction in ('set', 'reset'):
    print('P SH %s nominal_clkq %.2f setup %.1f hold %.1f' % (
        direction, res[(direction, 'nominal')], res[(direction, 'setup')], res[(direction, 'hold')]))
print('P DONE')
