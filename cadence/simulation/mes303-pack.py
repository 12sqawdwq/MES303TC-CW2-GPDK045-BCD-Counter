import re, shutil, sys, tempfile
from pathlib import Path

sh, pv = sys.argv[1], Path(sys.argv[2])
root = Path.cwd()
out = Path(tempfile.mkdtemp(prefix='mes303-out.', dir='/tmp'))

for tag, run in (('pre', 'pre-site'), ('post', 'post-site')):
    rows = []
    for line in (root / run / 'raw/t.tran.tran').read_text().split('\nVALUE\n')[1].splitlines():
        p = line.split()
        if len(p) != 2:
            continue
        k = p[0].strip('"')
        if k == 'time':
            rows.append({})
        rows[-1][k] = float(p[1])
    assert rows[0]['time'] == 0 and abs(rows[-1]['time'] - 20e-9) < 1e-16
    grid = []
    i = 0
    for n in range(20001):
        t = n * 1e-12
        while i < len(rows) - 2 and rows[i + 1]['time'] < t:
            i += 1
        a, b = rows[i], rows[i + 1]
        f = (t - a['time']) / (b['time'] - a['time'])
        v = {k: a[k] + f * (b[k] - a[k]) for k in ('a', 'y', 'Vdut:p')}
        grid.append((t, v['a'], v['y'], -v['Vdut:p']))
    with (out / ('inv_%s.csv' % tag)).open('w') as fh:
        fh.write('time_s,vin_V,vout_V,ivdd_A\n')
        for r in grid:
            fh.write('%.6e,%.6e,%.6e,%.6e\n' % r)

    def cross(col, level, rise):
        xs = []
        for a, b in zip(grid[10000:], grid[10001:]):
            hit = a[col] < level <= b[col] if rise else a[col] > level >= b[col]
            if hit:
                xs.append((a[0] + (b[0] - a[0]) * (level - a[col]) / (b[col] - a[col])) * 1e12)
        assert len(xs) == 1, xs
        return xs[0]

    power = 1.1 * sum((a[3] + b[3]) / 2 for a, b in zip(grid[10000:], grid[10001:])) / 10000 * 1e6
    print('P CHECK %s tPHL %.3f tPLH %.3f tr %.3f tf %.3f uW %.5f' % (
        tag, cross(2, .55, False) - cross(1, .55, True), cross(2, .55, True) - cross(1, .55, False),
        cross(2, .99, True) - cross(2, .11, True), cross(2, .11, False) - cross(2, .99, False), power))

shutil.copyfile(str(pv / 'INV.gds'), str(out / 'INV.gds'))
shutil.copyfile(sh + '/gpdk045/gpdk045.layermap', str(out / 'gpdk045.layermap'))


def clean(line):
    return re.sub(r'(?<![\w.<])(/[\w.+\-]+){2,}/?', '<path>', line.rstrip())


def pick(path, pattern):
    return [clean(x) for x in path.read_text(errors='replace').splitlines() if re.search(pattern, x)]


checks = pick(pv / 'drc/result.sum', r'^\s*RULECHECK ')
nonzero = [x for x in checks if not re.search(r'Total Result\s+0\s', x)]
drc = ['PVS DRC summary, cell INV']
drc += pick(pv / 'drc/pvs.log', r'Total (DRC|ERC) Results|Design Rule Check Finished')
drc += ['Rule checks listed in result.sum: %d' % len(checks), 'Rule checks with nonzero results: %d' % len(nonzero)]
drc += nonzero
(out / 'drc_summary.txt').write_text('\n'.join(drc) + '\n')

lvs = ['PVS LVS summary, cell INV']
lvs += pick(pv / 'lvs/pvs.log', r'Run Result\s*:')
lvs += pick(pv / 'lvs/INV.lvsrpt.cls',
            r'MATCH\s+<<<|CELL (MATCH )?(STATISTICS|SUMMARY)|^\s*Cells (matched|which|with)|^\s*INV\s+\|')
(out / 'lvs_summary.txt').write_text('\n'.join(lvs) + '\n')
assert any('MATCH' in x for x in lvs)
assert any(re.search(r'Total DRC Results\s*:\s*0 ', x) for x in drc)
print('P OUTDIR', out)
