# usage: bash netl.sh CELL... ; spectre netlist of each private cell into net/CELL/netlist
W="${MES303_WORK:-$HOME/MES303/work_gpdk045}"
[ -n "${CADENCE_ENV_SH:-}" ] && source "$CADENCE_ENV_SH" >/dev/null 2>&1
export CDS_Netlisting_Mode=Analog
for cell in "$@"; do
  d=$W/net/$cell
  rm -rf "$d"; mkdir -p "$d"; cd "$d" || exit 1
  printf '%s\n' 'simLibName = "MES303_INV"' "simCellName = \"$cell\"" 'simViewName = "schematic"' \
    'simSimulator = "spectre"' "simNotIncremental = 't" "simReNetlistAll = 't" \
    "simViewList = '(\"spectre\" \"cmos_sch\" \"cmos.sch\" \"schematic\" \"veriloga\")" \
    "simStopList = '(\"spectre\")" "simNetlistHier = 't" 'hnlNetlistFileName = "netlist"' > si.env
  si "$d" -batch -command netlist -cdslib "$W/cds.lib" > si.out 2>&1
  rc=$?
  echo "NETLIST $cell rc=$rc lines=$(cat netlist 2>/dev/null | wc -l)"
  grep -E "ERROR|Error \(|\*Error\*" si.out | head -3 | cut -c1-160
done
