# usage: bash sweep.sh WP...  (PMOS width in nm, INV layout variants INV_W<wp>)
cd "$HOME/MES303/work_gpdk045" || exit 1
for wp in "$@"; do
  sed -E "s/^(M[^ ]* .*g45p1svt.*)w=450n/\\1w=${wp}n/I" pv/INV_STD/cdl/netlist > inv_w$wp.cdl
  res=$(bash verify.sh INV_W$wp "$PWD/inv_w$wp.cdl" INV 2>&1)
  echo "$res" | grep -E "^PV " | tr '\n' ' '; echo
  echo "$res" | grep -q "PEX_rc=0 errors=0 netlist=ok" || continue
  python3 wsim.py $wp 2>&1 | grep -E "^(P SWEEP|Traceback|  File|[A-Za-z]*Error)"
done
