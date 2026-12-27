"""Post-layout runs: the schematic testbench with the DUT replaced by the Quantus netlist."""
import re
from mesim import *


def pex_ports(cell):
    text = (W / 'pv' / cell / 'pex' / (cell + '.pex.sp')).read_text()
    joined = re.sub(r'\n\+', ' ', text)
    ports = re.search(r'^\.SUBCKT\s+%s\s+([^\n]+)' % cell, joined, re.M | re.I).group(1).split()
    return text, ports


def post_deck(tb, cell):
    """HEAD + PEX include + testbench sources with XDUT rewired in PEX port order."""
    subs, top = split_tb(netlist(tb))
    text, ports = pex_ports(cell)
    match = re.search(r'^XDUT \(([^)]*)\) (\S+)$', top, re.M)
    nodes = match.group(1).split()
    order = re.search(r'^subckt %s (.+)$' % match.group(2), subs, re.M).group(1).split()
    wire = dict(zip(order, nodes))
    line = 'XDUT (%s) %s' % (' '.join(wire[p] for p in ports), cell)
    return HEAD + 'include "dut.sp"\n' + top.replace(match.group(0), line), {'dut.sp': text}
