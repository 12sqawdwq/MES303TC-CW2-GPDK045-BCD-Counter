set +H
export W="${MES303_WORK:-$HOME/MES303/work_gpdk045}"
export SH="${GPDK045_HOME:-$HOME/MES303/pdk/gpdk045_v_6_0}"
export Q="${QRC_HOME:-/opt/cadence/QUANTUS231}"
cd "$W"
G=$(cat vnc.latest)
vsk() {
  local n s i m c
  n=$(grep -c '^\\o MESCMD_DONE' "$G/gui.log")
  s=$(wc -l < "$G/gui.log")
  m=$(grep -c 'modal dbox "_icLicLicenseQuestionDBox"' "$G/gui.log")
  cp "$1" "$G/cmd.tmp" && mv "$G/cmd.tmp" "$G/cmd.il"
  for i in $(seq 1 ${2:-90}); do
    sleep 1
    [ "$(grep -c '^\\o MESCMD_DONE' "$G/gui.log")" -gt "$n" ] && break
    c=$(grep -c 'modal dbox "_icLicLicenseQuestionDBox"' "$G/gui.log")
    if [ "$c" -gt "$m" ]; then
      # layout windows ask for a higher licence tier on every open: answer Skip
      sleep 2; DISPLAY=:17 XAUTHORITY="$G/xauth" python3 "$W/xclick.py" 930 560 >/dev/null; m=$c
    fi
  done
  tail -n +$((s + 1)) "$G/gui.log" | grep -E '^\\o (SHOT|MESCMD)|^\\e |^\\w \*WARNING\* .*(SCH-|DB-2[0-9]*:.*fail)|modal dbox' | cut -c1-250
}
xg() { DISPLAY=:17 XAUTHORITY="$G/xauth" "$@"; }
echo ENV_OK
