"""Standard-cell layout generator: 3.2 um row, 0.2 um site pitch.

Leaf cells: NMOS below the well split at y = 1.6, PMOS above, M1 local routing, M2
vertical pins (y 0.2..3.0, inset from the cell edges so cells abut), taps in both rails.
Composite cells abut their children and route between M2 pins on horizontal M3 tracks.
usage: python3 genlay.py SPEC ...  (writes lay/<cell>.il and lay/<cell>.json)
"""
import json, sys
from pathlib import Path

LIB = 'MES303_INV'
LAY = Path('lay')
TRACKS = [1.4, 1.2, 1.6, 1.0, 1.8, 0.8, 2.0, 0.6, 2.2, 0.4, 2.4, 2.6, 0.2, 2.8, 3.0]
XS, XD, XS2 = -0.08, 0.125, 0.33      # PCell M1 columns relative to the device origin
GATE, PITCH = 0.0225, 0.205           # first gate centre and finger pitch

HEAD = '''procedure(mesR(l x0 y0 x1 y1) dbCreateRect(cv list(l "drawing") list(list(x0 y0) list(x1 y1))))
procedure(mesV(n x y rows cols) let((params)
  params = list(list("cutRows" rows) list("cutColumns" cols))
  when(member(n list("M1_PSUB" "M1_NWELL")) params = cons(list("cutSpacing" list(0.09 0.09)) params))
  dbCreateVia(cv techFindViaDefByName(tf n) list(x y) "R0" params)))
procedure(mesP(n l direction x0 y0 x1 y1) let((net term shape)
  net = dbMakeNet(cv n)
  term = dbFindTermByName(cv n) || dbCreateTerm(net n direction)
  shape = dbCreateRect(cv list(l "pin") list(list(x0 y0) list(x1 y1)))
  dbCreatePin(net shape)
  dbCreateLabel(cv list(l "drawing") list((x0+x1)/2.0 (y0+y1)/2.0) n "centerCenter" "R0" "roman" 0.05)))
'''


def f(v):
    return '%.4f' % v


def rect(layer, x0, y0, x1, y1):
    return 'mesR("%s" %s %s %s %s)' % (layer, f(x0), f(y0), f(x1), f(y1))


def via(name, x, y, rows=1, cols=1):
    return 'mesV("%s" %s %s %d %d)' % (name, f(x), f(y), rows, cols)


def pin(name, layer, direction, x0, y0, x1, y1):
    return 'mesP("%s" "%s" "%s" %s %s %s %s)' % (name, layer, direction, f(x0), f(y0), f(x1), f(y1))


def frame(width, cols):
    out = [rect('Nwell', 0, 1.6, width, 3.2), rect('Metal1', 0, 0, width, 0.4), rect('Metal1', 0, 2.8, width, 3.2),
           via('M1_PSUB', width / 2, 0.2, 2, cols), via('M1_NWELL', width / 2, 3.0, 2, cols),
           pin('VDD', 'Metal1', 'inputOutput', 0, 2.8, width, 3.2), pin('GND', 'Metal1', 'inputOutput', 0, 0, width, 0.4)]
    return out


def device(cell, x, y, fw, nf, name):
    return ('let((m) m = dbOpenCellViewByType("gpdk045" "%s" "layout" "" "r")\n'
            '  unless(dbCreateParamInst(cv m "%s" list(%s %s) "R0" 1 list(list("fw" "float" %.4g) '
            'list("l" "float" 45e-9) list("fingers" "float" %.1f))) error("pcell")))'
            % (cell, name, f(x), f(y), fw * 1e-6, nf))


def rows_for(width):
    return max(1, int((width + 0.01) / 0.14))


def m2pin(name, direction, x):
    return [rect('Metal2', x - 0.04, 0.2, x + 0.04, 3.0), pin(name, 'Metal2', direction, x - 0.04, 0.2, x + 0.04, 0.3)]


def inverter(cell, wn, wp, nf):
    """wn, wp are total widths in um."""
    x0, width = 0.375, 0.8 if nf == 1 else 1.0
    wnf, wpf = wn / nf, wp / nf
    yn, yp = 0.6, 2.0 if wpf <= 0.65 else round((2.65 - wpf) / 0.005) * 0.005
    assert yn + wnf <= 1.085 and yp >= 1.70 and yp + wpf <= 2.70, (wnf, wpf)
    out = frame(width, 3 if nf == 1 else 4)
    out += [device('nmos1v', x0, yn, wnf, nf, 'MN'), device('pmos1v', x0, yp, wpf, nf, 'MP')]
    for x in ([x0 + XS] if nf == 1 else [x0 + XS, x0 + XS2]):
        out += [rect('Metal1', x - 0.03, 0.2, x + 0.03, yn + 0.02), rect('Metal1', x - 0.03, yp + wpf - 0.02, x + 0.03, 3.0)]
    out += [via('M2_M1', x0 + XD, yn + wnf / 2, rows_for(wnf)), via('M2_M1', x0 + XD, yp + wpf / 2, rows_for(wpf))]
    if wnf < 0.34:   # a short drain column is below the Metal1 minimum area
        out.append(rect('Metal1', x0 + XD - 0.04, yn, x0 + XD + 0.04, yn + 0.30))
    gates = [x0 + GATE + PITCH * k for k in range(nf)]
    for k, xg in enumerate(gates):
        out += [rect('Poly', x0 + PITCH * k, yn + wnf, x0 + PITCH * k + 0.045, yp), via('M1_PO', xg, 1.4)]
    out += [rect('Metal1', 0.06, 1.36, gates[-1] + 0.03, 1.44), via('M2_M1', 0.1, 1.4)]
    out += m2pin('A', 'input', 0.1) + m2pin('Y', 'output', x0 + XD)
    return out, {'width': width, 'pins': {'A': 0.1, 'Y': x0 + XD}, 'used': {}}


def nand2(cell, wn, wp):
    """wn, wp per transistor in um: series NMOS (2 fingers), parallel PMOS (2 fingers)."""
    x0, width = 0.575, 1.2
    yn, yp = 0.6, 2.0
    out = frame(width, 4)
    out += [device('nmos1v', x0, yn, wn, 2, 'MN'), device('pmos1v', x0, yp, wp, 2, 'MP')]
    out += [rect('Metal1', x0 + XS - 0.03, 0.2, x0 + XS + 0.03, yn + 0.02)]
    for x in (x0 + XS, x0 + XS2):
        out += [rect('Metal1', x - 0.03, yp + wp - 0.02, x + 0.03, 3.0)]
    ymid = yp + wp / 2
    out += [via('M2_M1', x0 + XS2, yn + wn / 2, rows_for(wn)), via('M2_M1', x0 + XD, ymid, rows_for(wp)),
            rect('Metal2', x0 + XD - 0.04, ymid - 0.04, x0 + XS2 + 0.04, ymid + 0.04)]
    for k in range(2):
        out += [rect('Poly', x0 + PITCH * k, yn + wn, x0 + PITCH * k + 0.045, yp)]
    g1, g2 = x0 + GATE, x0 + GATE + PITCH
    out += [via('M1_PO', g1, 1.28), rect('Metal1', 0.06, 1.24, g1 + 0.03, 1.32), via('M2_M1', 0.1, 1.28),
            via('M1_PO', g2, 1.52), rect('Metal1', 0.26, 1.48, g2 + 0.03, 1.56), via('M2_M1', 0.3, 1.52)]
    out += m2pin('A', 'input', 0.3) + m2pin('B', 'input', 0.1) + m2pin('Y', 'output', x0 + XS2)
    return out, {'width': width, 'pins': {'A': 0.3, 'B': 0.1, 'Y': x0 + XS2}, 'used': {}}


def composite(cell, children, nets, ports, ties=()):
    """children: [(inst, cellname)]; nets: {net: [(inst, pin)]}; ports: {name: (direction, net)};
    ties: [(inst, pin)] input pins strapped to the VDD rail."""
    x, placed, used, out = 0.0, {}, {}, []
    for inst, sub in children:
        info = json.loads((LAY / (sub + '.json')).read_text())
        placed[inst] = (x, info)
        out.append('let((m) m = dbOpenCellViewByType("%s" "%s" "layout" "" "r")\n'
                   '  dbCreateInst(cv m "%s" list(%s 0) "R0"))' % (LIB, sub, inst, f(x)))
        for track, spans in info['used'].items():
            used.setdefault(track, []).extend([[a + x, b + x] for a, b in spans])
        x = round(x + info['width'], 4)
    width = x
    where = {n: [round(placed[i][0] + placed[i][1]['pins'][p], 4) for i, p in pts] for n, pts in nets.items()}
    deepest = 0
    for net in sorted(where, key=lambda n: (max(where[n]) - min(where[n]), min(where[n]))):
        xs = sorted(where[net])
        if len(xs) < 2:
            continue
        lo, hi = round(xs[0] - 0.07, 4), round(xs[-1] + 0.07, 4)
        for k, y in enumerate(TRACKS):
            key = '%.1f' % y
            if all(hi + 0.05 <= a or lo >= b + 0.05 for a, b in used.get(key, [])):
                break
        else:
            raise SystemExit('P ROUTE no free M3 track for %s in %s' % (net, cell))
        deepest = max(deepest, k + 1)
        used.setdefault(key, []).append([lo, hi])
        out.append(rect('Metal3', xs[0] - 0.04, y - 0.04, xs[-1] + 0.04, y + 0.04))
        out += [via('M3_M2', px, y) for px in xs]
    out += [rect('Nwell', 0, 1.6, width, 3.2), rect('Metal1', 0, 0, width, 0.4), rect('Metal1', 0, 2.8, width, 3.2),
            pin('VDD', 'Metal1', 'inputOutput', 0, 2.8, width, 3.2), pin('GND', 'Metal1', 'inputOutput', 0, 0, width, 0.4)]
    out += [via('M2_M1', round(placed[i][0] + placed[i][1]['pins'][p], 4), 2.9) for i, p in ties]
    pins = {}
    for name, (direction, net) in ports.items():
        px = where[net][0]
        pins[name] = px
        out.append(pin(name, 'Metal2', direction, px - 0.04, 0.2, px + 0.04, 0.3))
    print('P LAY %s width %.2f um, M3 nets %d, highest track index %d' % (
        cell, width, sum(len(v) > 1 for v in where.values()), deepest))
    return out, {'width': width, 'pins': pins, 'used': used}


def emit(cell, body, info):
    LAY.mkdir(exist_ok=True)
    text = [HEAD, 'let((cv tf)', 'cv = dbOpenCellViewByType("%s" "%s" "layout" "maskLayout" "w")' % (LIB, cell),
            'tf = techGetTechFile(cv)'] + body + [
            'dbSave(cv)', 'dbClose(cv)', 'printf("SHOT layout %s saved\\n" "' + cell + '"))', '']
    (LAY / (cell + '.il')).write_text('\n'.join(text))
    (LAY / (cell + '.json')).write_text(json.dumps(info))
