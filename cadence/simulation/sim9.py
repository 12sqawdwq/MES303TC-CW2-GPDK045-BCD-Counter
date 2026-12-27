import re, sys
from mesjk import *
from mespex import *


def devices(cell):
    """MOS cards of an extracted netlist: (model, d, g, s, gate node as written)."""
    text, _ = pex_ports(cell)
    joined = re.sub(r'\n\+', ' ', text)
    out = []
    for line in joined.split('\n'):
        p = line.split()
        if p and p[0].startswith('M') and len(p) > 5:
            base = lambda n: n.split('#')[0]
            out.append((p[5], base(p[1]), base(p[2]), base(p[3]), p[2]))
    return out


def internal_nodes():
    devs = devices('JKFF')
    drives = lambda net, model='g45': [d for d in devs if d[0].startswith(model) and net in (d[1], d[3])]
    gates_of = lambda net, model='g45': {d[2] for d in drives(net, model)}
    xb, = gates_of('Q')
    x, = gates_of('QB')
    sb, = gates_of(x) - {xb}
    rb, = gates_of(xb) - {x}
    p, = gates_of(sb, 'g45p') & gates_of(rb, 'g45p')
    node = lambda net: next(d[4] for d in devs if d[2] == net).replace('#', '\\#')
    return node(x), node(xb), node(p)


def post_jk():
    deck, extra = post_deck('TB_JKFF', 'JKFF')
    body = '\n'.join(l for l in deck.split('\n') if not re.match(r'V_(J|K|CLK) ', l)) + '\n'
    return body, extra


# NAND2
for active, other in (('A', 'B'), ('B', 'A')):
    deck, extra = post_deck('TB_NAND2', 'NAND2')
    body = '\n'.join(l for l in deck.split('\n') if not re.match(r'V_[AB] ', l)) + '\n'
    body += 'V_%s (%s 0) vsource type=pulse val0=0 val1=1.1 rise=20p fall=20p width=4.98n period=10n\n' % (active, active)
    body += 'V_%s (%s 0) vsource dc=1.1\n' % (other, other)
    raw = run('run9/nand_' + active, body + 'save A B Y VDUT:p\nt tran stop=20n maxstep=0.5p\n', extra)
    rows = read(raw / 't.tran.tran')
    phl, plh, tr, tf = gate_delays(rows, active, 'Y', True)
    print('P NAND2 post input %s tPHL %.3f tPLH %.3f tpd %.3f tr %.3f tf %.3f P_uW %.4f' % (
        active, phl, plh, (phl + plh) / 2, tr, tf, energy(rows, 'VDUT:p', 10e-9, 20e-9) / 10e-9 * 1e6))

# JKFF
x, xb, p = internal_nodes()
body, extra = post_jk()
deck = sequence_deck(body, 'XDUT.' + x, 'XDUT.' + xb)
raw = run('run9/jk', deck + 'save J K CLK Q QB XDUT.%s VDUT:p\nt tran stop=100n maxstep=1p\n' % p, extra)
rows = read(raw / 't.tran.tran')
key = [k for k in rows[0] if k.startswith('XDUT.')][0]
for r in rows:
    r['P'] = r[key]
xs, pv = [r['x'] for r in rows], [r['P'] for r in rows]
up, down = crossings(xs, pv, 0.55, True), crossings(xs, pv, 0.55, False)
widths = [(min(d for d in down if d > u) - u) * 1e12 for u in up if [d for d in down if d > u]]
bad, rise, fall = check_sequence(rows)
print('P PTD post pulses %d width_ps %.2f..%.2f pmax_V %.3f' % (len(widths), min(widths), max(widths), max(pv)))
print('P JK post pass %s %s' % ('yes' if not bad else 'no', ' '.join(bad)))
if not bad:
    print('P JK post clkq_rise %s clkq_fall %s P_toggle_uW %.4f P_sequence_uW %.4f' % (
        '/'.join('%.2f' % v for v in rise), '/'.join('%.2f' % v for v in fall),
        energy(rows, 'VDUT:p', 50e-9, 70e-9) / 20e-9 * 1e6, energy(rows, 'VDUT:p', 0, 100e-9) / 100e-9 * 1e6))
    csv('out/9/tran_jkff_post.csv', 'time_s,vclk_V,vj_V,vk_V,vp_V,vq_V,vqb_V,ivdd_A',
        [r[:7] + [-r[7]] for r in resample(rows, ['CLK', 'J', 'K', 'P', 'Q', 'QB', 'VDUT:p'], 100e-9, 10e-12)])
    if '--sh' in sys.argv:
        res = setup_hold('run9/sh', body, extra, 'XDUT.' + x, 'XDUT.' + xb)
        for direction in ('set', 'reset'):
            print('P SH post %s nominal_clkq %.2f setup %.1f hold %.1f' % (
                direction, res[(direction, 'nominal')], res[(direction, 'setup')], res[(direction, 'hold')]))
print('P DONE')
