#!/bin/bash
umask 077
W=$PWD
K="${GPDK045_HOME:-$HOME/MES303/pdk/gpdk045_v_6_0}"
P="${PVS_HOME:-/opt/cadence/PVS231}"
[ -n "${CADENCE_ENV_SH:-}" ] && source "$CADENCE_ENV_SH" >/dev/null 2>&1
export CDS_Netlisting_Mode=Analog
out=$(mktemp -d "$W/pv.XXXXXX") || exit 1
printf '%s\n' "$out" > "$W/pv.latest"
mkdir "$out/drc" "$out/lvs" || exit 1
strmout -library MES303_INV -topCell INV -view layout -strmFile "$out/INV.gds" -layerMap "$K/gpdk045/gpdk045.layermap" -logFile "$out/stream.log" > "$out/stream.out" 2>&1
echo STREAM_RC=$?
test -s "$out/INV.gds" || exit 1
cd "$out/drc" || exit 1
"$P/bin/pvs" -drc -gds "$out/INV.gds" -top_cell INV -run_dir "$PWD" -ascrdb "$PWD/INV.rdb" -log pvs.log -license_timeout 30 "$K/pvs/pvlDRC.rul" >run.out 2>&1
echo DRC_RC=$?
cd "$out/lvs" || exit 1
cp "$K/pvs/pvs_control_file" .
"$P/bin/pvs" -lvs -rc_data -gds "$out/INV.gds" -top_cell INV -source_cdl "$W/cdl/netlist" -source_top_cell INV -spice INV.layout.spi -run_dir "$PWD" -log pvs.log -license_timeout 30 "$K/pvs/pvlLVS.rul" >run.out 2>&1
echo LVS_RC=$?
