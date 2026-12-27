"""Shared netlist, simulation and measurement helpers (runs on the server, python 3.6)."""
import os, re, subprocess
from pathlib import Path

W = Path(os.environ.get('MES303_WORK', str(Path.home() / 'MES303/work_gpdk045')))
SH = os.environ.get('GPDK045_HOME', str(Path.home() / 'MES303/pdk/gpdk045_v_6_0'))
STALE = r'\s+(as|ad|ps|pd|nrd|nrs|sa|sb|sd|sca|scb|scc)=\S+'
HEAD = ('simulator lang=spectre\nglobal 0\n'
        'include "' + SH + '/models/spectre/gpdk045.scs" section=tt\n'
        'opts options temp=25 reltol=1e-5\n')


def netlist(tb):
    """Schematic netlist of a testbench with the un-evaluated PCell defaults removed.

    PDK CDF callbacks cannot run from a script, so the netlist carries the default
    diffusion values of the cell. Without them the model derives them from w and nf.
    """
    text = (W / 'sim' / tb / 'spectre/schematic/netlist/netlist').read_text()
    text = re.sub(r'\s*\\\n\s*', ' ', text)
    out = []
    for line in text.split('\n'):
        if line.startswith('//') or not line.strip():
            continue
        if re.search(r'\bg45[np]1svt\b', line):
            line = re.sub(STALE, '', line)
        out.append(line)
    return '\n'.join(out) + '\n'


def split_tb(text):
    """(subcircuit definitions, testbench instance lines)"""
    subs, top, inside = [], [], False
    for line in text.split('\n'):
        if line.startswith('subckt '):
            inside = True
        (subs if inside else top).append(line)
        if line.startswith('ends'):
            inside = False
    return '\n'.join(subs) + '\n', '\n'.join(top) + '\n'


def run(rundir, deck, extra_files=None):
    d = W / rundir
    d.mkdir(parents=True, exist_ok=True)
    for name, body in (extra_files or {}).items():
        (d / name).write_text(body)
    (d / 'tb.scs').write_text(deck)
    with (d / 'run.log').open('w') as log:
        rc = subprocess.call(['spectre', 'tb.scs', '-format', 'psfascii', '-raw', 'raw'],
                             cwd=str(d), stdout=log, stderr=subprocess.STDOUT)
    log = (d / 'run.log').read_text()
    done = re.search(r'completes with (.*?)\.', log)
    codes = sorted(set(re.findall(r'WARNING \(([A-Z]+-\d+)\)', log)))
    if rc or codes:
        print('P RUN', rundir, 'rc', rc, done.group(1) if done else '', ' '.join(codes))
    if rc:
        for line in re.findall(r'(?:ERROR|FATAL) \([^\n]*(?:\n\s+[^\n]*)?', log)[:3]:
            print('P ERR', line.replace('\n', ' ')[:200])
        raise SystemExit(1)
    return d / 'raw'


def read(path):
    """Rows of a psfascii sweep or transient: list of dicts, sweep variable in key 'x'."""
    rows, first = [], None
    for line in path.read_text().split('\nVALUE\n')[1].splitlines():
        p = line.split()
        if len(p) != 2:
            continue
        k = p[0].strip('"')
        if first is None:
            first = k
        if k == first:
            rows.append({'x': float(p[1])})
        else:
            rows[-1][k] = float(p[1])
    return rows


def crossings(xs, ys, level, rising=None):
    out = []
    for x0, x1, a, b in zip(xs, xs[1:], ys, ys[1:]):
        up, down = a < level <= b, a > level >= b
        if (up and rising is not False) or (down and rising is not True):
            out.append(x0 + (x1 - x0) * (level - a) / (b - a))
    return out


def tcross(rows, key, level, rising, t0, t1):
    """Time in ps of the only crossing inside [t0, t1) seconds."""
    xs = [r['x'] for r in rows]
    found = [t for t in crossings(xs, [r[key] for r in rows], level, rising) if t0 <= t < t1]
    assert len(found) == 1, (key, level, rising, len(found))
    return found[0] * 1e12


def energy(rows, key, t0, t1, vdd=1.1):
    """Energy in J delivered by the supply whose branch current is `key`."""
    total = 0.0
    for a, b in zip(rows, rows[1:]):
        left, right = max(a['x'], t0), min(b['x'], t1)
        if left >= right:
            continue
        slope = (b[key] - a[key]) / (b['x'] - a['x'])
        total -= vdd * (a[key] + slope * ((left + right) / 2 - a['x'])) * (right - left)
    return total


def resample(rows, keys, t_end, step=1e-12):
    out, i = [], 0
    for n in range(int(round(t_end / step)) + 1):
        t = n * step
        while i < len(rows) - 2 and rows[i + 1]['x'] < t:
            i += 1
        a, b = rows[i], rows[i + 1]
        f = (t - a['x']) / (b['x'] - a['x'])
        out.append([t] + [a[k] + f * (b[k] - a[k]) for k in keys])
    return out


def csv(path, header, rows):
    path = W / path
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w') as fh:
        fh.write(header + '\n')
        for r in rows:
            fh.write(','.join('%.6e' % v for v in r) + '\n')


def gate_delays(rows, a, y, inverting, vdd=1.1):
    """tPHL, tPLH, tr(10-90), tf(90-10) in ps on the second 10 ns input cycle."""
    mid, lo, hi = vdd / 2, 0.1 * vdd, 0.9 * vdd
    ar = tcross(rows, a, mid, True, 10e-9, 14e-9)
    af = tcross(rows, a, mid, False, 14e-9, 19e-9)
    out_fall = tcross(rows, y, mid, False, *((10e-9, 14e-9) if inverting else (14e-9, 19e-9)))
    out_rise = tcross(rows, y, mid, True, *((14e-9, 19e-9) if inverting else (10e-9, 14e-9)))
    phl = out_fall - (ar if inverting else af)
    plh = out_rise - (af if inverting else ar)
    rise_win = (14e-9, 19e-9) if inverting else (10e-9, 14e-9)
    fall_win = (10e-9, 14e-9) if inverting else (14e-9, 19e-9)
    tr = tcross(rows, y, hi, True, *rise_win) - tcross(rows, y, lo, True, *rise_win)
    tf = tcross(rows, y, lo, False, *fall_win) - tcross(rows, y, hi, False, *fall_win)
    return phl, plh, tr, tf
