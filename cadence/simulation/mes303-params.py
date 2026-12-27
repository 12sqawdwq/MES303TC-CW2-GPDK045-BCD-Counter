import math, os, re, subprocess, sys
from pathlib import Path

sh = sys.argv[1]
pex = Path(sys.argv[2]).resolve()
root = Path.cwd()
out = root / 'm1-params'
out.mkdir(exist_ok=True)
head = 'simulator lang=spectre\ninclude "{}/models/spectre/gpdk045.scs" section=tt\nopts options temp=25 reltol=1e-5\n'.format(sh)

# name: (type, width, vg, vd, ac terminal)
dev = {
    'N240a': ('n', '240n', 1.1, 1.1, None), 'N240b': ('n', '240n', 1.1, 0.55, None),
    'P450a': ('p', '450n', -1.1, -1.1, None), 'P450b': ('p', '450n', -1.1, -0.55, None),
}
for t, s in (('n', 1), ('p', -1)):
    T = t.upper()
    dev[T + 'sat'] = (t, '1u', s * 1.1, s * 1.1, 'g')
    dev[T + 'on'] = (t, '1u', s * 1.1, 0.0, 'g')
    dev[T + 'off'] = (t, '1u', 0.0, 0.0, 'g')
    dev[T + 'cdd'] = (t, '1u', 0.0, s * 0.55, 'd')

deck = head
for n, (t, w, vg, vd, ac) in dev.items():
    deck += 'Vg_{0} (g{0} 0) vsource dc={1} mag={2}\n'.format(n, vg, 1 if ac == 'g' else 0)
    deck += 'Vd_{0} (d{0} 0) vsource dc={1} mag={2}\n'.format(n, vd, 1 if ac == 'd' else 0)
    deck += '{0} (d{0} g{0} 0 0) g45{1}1svt w={2} l=45n\n'.format(n, t, w)
    deck += 'save Vd_{0}:p Vg_{0}:p {0}:ids {0}:cgg {0}:cdd {0}:cjd\n'.format(n)
deck += 'dcop dc\nac1 ac values=[1M]\n'
(out / 'dev.scs').write_text(deck)


def run(name):
    with (out / (name + '.log')).open('w') as log:
        rc = subprocess.call(['spectre', name + '.scs', '-format', 'psfascii', '-raw', name + '.raw'],
                             cwd=str(out), stdout=log, stderr=subprocess.STDOUT)
    text = (out / (name + '.log')).read_text()
    done = re.search(r'completes with (.*?)\.', text)
    print('P RUN', name, 'rc', rc, done.group(1) if done else 'no summary')
    codes = sorted(set(re.findall(r'WARNING \(([A-Z]+-\d+)\)', text)))
    if codes:
        print('P WARNCODES', name, ' '.join(codes))
    assert rc == 0
    return out / (name + '.raw')


raw = run('dev')
num = r'[-+]?[0-9][0-9.eE+-]*'
dc = {}
for line in (raw / 'dcop.dc').read_text().split('\nVALUE\n')[1].splitlines():
    m = re.match(r'"([^"]+)"\s+(?:"[^"]*"\s+)?(' + num + r')', line)
    if m:
        dc[m.group(1)] = float(m.group(2))
acv = {}
for line in (raw / 'ac1.ac').read_text().split('\nVALUE\n')[1].splitlines():
    m = re.match(r'"([^"]+)"\s+(?:"[^"]*"\s+)?\((' + num + r')\s+(' + num + r')\)', line)
    if m:
        acv[m.group(1)] = float(m.group(3))


def ids(n):
    return abs(dc['Vd_{}:p'.format(n)])


def cac(n, term):
    return -acv['V{}_{}:p'.format(term, n)] / (2 * math.pi * 1e6) * 1e15


def op(n, k):
    return dc.get('{}:{}'.format(n, k), float('nan'))


for n, width in (('N240a', 0.24), ('P450a', 0.45), ('Nsat', 1.0), ('Psat', 1.0)):
    print('P IDSAT {} uA {:.4f} uA_per_um {:.2f} op_ids_uA {:.4f}'.format(n, ids(n) * 1e6, ids(n) * 1e6 / width, abs(op(n, 'ids')) * 1e6))
for a, b in (('N240a', 'N240b'), ('P450a', 'P450b')):
    r1, r2 = 1.1 / ids(a), 0.55 / ids(b)
    print('P REQ {} I1.1_uA {:.4f} I0.55_uA {:.4f} R1_kohm {:.4f} R2_kohm {:.4f} avg_kohm {:.4f}'.format(
        a[:-1], ids(a) * 1e6, ids(b) * 1e6, r1 / 1e3, r2 / 1e3, (r1 + r2) / 2e3))
for T in 'NP':
    for s in ('on', 'off', 'sat'):
        n = T + s
        print('P CGG {} AC_fF_um {:.4f} op_cgg_fF_um {:.4f}'.format(n, cac(n, 'g'), abs(op(n, 'cgg')) * 1e15))
    n = T + 'cdd'
    print('P CDD {} AC_fF_um {:.4f} op_cdd {:.4f} op_cjd {:.4f}'.format(
        n, cac(n, 'd'), abs(op(n, 'cdd')) * 1e15, abs(op(n, 'cjd')) * 1e15))

for tag, net in (('sch', root / 'cdl-site/netlist'), ('pex', pex)):
    text = net.read_text()
    ports = re.search(r'^\.SUBCKT\s+INV\s+([^\n]+)', text, re.M | re.I).group(1).split()
    assert sorted(ports) == ['A', 'GND', 'VDD', 'Y']
    nodes = {'A': 'a', 'GND': '0', 'VDD': 'dd', 'Y': 'y'}
    (out / (tag + '.sp')).write_text(text)
    (out / (tag + '.scs')).write_text(
        head + 'include "{}.sp"\n'.format(tag) +
        'Vdut (dd 0) vsource dc=1.1\n'
        'Vi (a 0) vsource type=pulse val0=0 val1=1.1 rise=20p fall=20p width=4.98n period=10n\n'
        'Xinv ({}) INV\n'.format(' '.join(nodes[p] for p in ports)) +
        'Cload (y 0) capacitor c=10f\nsave a y Vi:p\nt tran stop=20n maxstep=0.5p\n')
    raw = run(tag)
    rows = []
    for line in (raw / 't.tran.tran').read_text().split('\nVALUE\n')[1].splitlines():
        p = line.split()
        if len(p) != 2:
            continue
        k = p[0].strip('"')
        if k == 'time':
            rows.append({})
        rows[-1][k] = float(p[1])

    def charge(t0, t1):
        total = 0.0
        for a, b in zip(rows, rows[1:]):
            left, right = max(a['time'], t0), min(b['time'], t1)
            if left >= right:
                continue
            slope = (b['Vi:p'] - a['Vi:p']) / (b['time'] - a['time'])
            total -= (a['Vi:p'] + slope * ((left + right) / 2 - a['time'])) * (right - left)
        return total

    idle_low = charge(9.5e-9, 10e-9) / 0.5e-9
    idle_high = charge(14.5e-9, 15e-9) / 0.5e-9
    rise = charge(10e-9, 15e-9) - idle_high * 5e-9
    fall = charge(15e-9, 20e-9) - idle_low * 5e-9
    print('P CIN {} Qrise_fC {:.5f} Qfall_fC {:.5f} Crise_fF {:.4f} Cfall_fF {:.4f} leak_nA {:.3g} {:.3g}'.format(
        tag, rise * 1e15, fall * 1e15, rise / 1.1 * 1e15, -fall / 1.1 * 1e15, idle_low * 1e9, idle_high * 1e9))
print('P DONE')
