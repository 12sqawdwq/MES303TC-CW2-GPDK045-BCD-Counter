# usage: bash verify.sh CELL [SCHEMATIC_CELL] ; CDL, stream out, PVS DRC and LVS, Quantus typical
W="${MES303_WORK:-$HOME/MES303/work_gpdk045}"
K="${GPDK045_HOME:-$HOME/MES303/pdk/gpdk045_v_6_0}"
P="${PVS_HOME:-/opt/cadence/PVS231}"
Q="${QRC_HOME:-/opt/cadence/QUANTUS231}"
[ -n "${CADENCE_ENV_SH:-}" ] && source "$CADENCE_ENV_SH" >/dev/null 2>&1
export CDS_Netlisting_Mode=Analog
cell=$1
sch=${2:-$1}
out=$W/pv/$cell
rm -rf "$out"; mkdir -p "$out/cdl" "$out/drc" "$out/lvs" "$out/pex"
cd "$out/cdl" || exit 1
if [ -f "$sch" ]; then
  # an explicit source netlist instead of a schematic cell; third argument is its top subcircuit
  cp "$sch" netlist
  sch=$3
else
printf '%s\n' 'simLibName = "MES303_INV"' "simCellName = \"$sch\"" 'simViewName = "schematic"' \
  'simSimulator = "auCdl"' "simNotIncremental = 't" "simReNetlistAll = 't" \
  "simViewList = '(\"auCdl\" \"schematic\")" "simStopList = '(\"auCdl\")" "simNetlistHier = 't" \
  'hnlNetlistFileName = "netlist"' > si.env
si "$PWD" -batch -command netlist -cdslib "$W/cds.lib" > si.out 2>&1
fi
[ -s netlist ] || { echo "PV $cell CDL_FAILED"; grep -E "ERROR|\*Error\*" si.out | head -3; exit 1; }
cd "$W" || exit 1
strmout -library MES303_INV -topCell "$cell" -view layout -strmFile "$out/$cell.gds" \
  -layerMap "$K/gpdk045/gpdk045.layermap" -logFile "$out/stream.log" > "$out/stream.out" 2>&1
[ -s "$out/$cell.gds" ] || { echo "PV $cell STREAM_FAILED"; exit 1; }
cd "$out/drc" || exit 1
"$P/bin/pvs" -drc -gds "$out/$cell.gds" -top_cell "$cell" -run_dir "$PWD" -ascrdb "$PWD/$cell.rdb" \
  -log pvs.log -license_timeout 120 "$K/pvs/pvlDRC.rul" > run.out 2>&1
drc=$(sed -n 's/^Total DRC Results *: *\([0-9]*\).*/\1/p' pvs.log | tail -1)
echo "PV $cell DRC=${drc:-DID_NOT_FINISH}"
[ "$drc" = 0 ] || grep -E "Total Result +[1-9]" result.sum | awk '{print "PV violation",$2,$(NF-2),$(NF-1),$NF}' | head -12
cd "$out/lvs" || exit 1
cp "$K/pvs/pvs_control_file" .
"$P/bin/pvs" -lvs -rc_data -gds "$out/$cell.gds" -top_cell "$cell" -source_cdl "$out/cdl/netlist" \
  -source_top_cell "$sch" -spice "$cell.layout.spi" -run_dir "$PWD" -log pvs.log -license_timeout 120 \
  "$K/pvs/pvlLVS.rul" > run.out 2>&1
lvs=$(grep -m1 "Run Result" pvs.log | sed 's/.*: *//; s/[# ]//g')
echo "PV $cell LVS=${lvs:-DID_NOT_FINISH}"
[ "$lvs" = MATCH ] || { grep -iE "^ *(incorrect|unmatched|open|short|mismatch)|Cells which mismatch|parameter" "$cell.lvsrpt.cls" | head -12 | cut -c1-150; exit 1; }
[ "$drc" = 0 ] || exit 1
cd "$out/pex" || exit 1
printf '%s\n' "process_technology -technology_directory $K/qrc/typical -temperature 25" \
  "input_db -type pvs -directory_name $out/lvs/svdb -run_name $cell" "extract -selection all -type rc_coupled" \
  "extraction_setup -net_name_space schematic" "output_db -type spice -include_cap_model true -include_res_model true" \
  "output_setup -file_name $cell.pex.sp -temporary_directory_name qrc_tmp" "log_file -file_name qrc.log" > qrc.cmd
QRC_HOME="$Q" "$Q/bin/qrc" -cmd qrc.cmd > qrc.out 2>&1
rc=$?
echo "PV $cell PEX_rc=$rc errors=$(cat qrc.out qrc.log | grep -ciE '^[[:space:]]*(error|fatal)([[:space:]:(]|$)') netlist=$(test -s $cell.pex.sp && echo ok || echo missing)"
