; report style for this session only: white background, large fonts, thick traces
procedure(mesStyle()
  let((font)
    font = "Default,19,-1,5,50,0,0,0,0,0"
    foreach(x list("viva.rectGraph" "viva.graphFrame" "viva.axis")
      envSetVal(x "background" 'string "white"))
    foreach(x list(list("viva.axis" "font") list("viva.traceLegend" "font") list("viva.traceLegend" "printSaveImageFont") list("viva.graph" "titleFont")
        list("viva.graph" "subTitleFont") list("viva.vertMarker" "font") list("viva.horizMarker" "font")
        list("viva.pointMarker" "font") list("viva.interceptMarker" "font") list("viva.graphLabel" "font"))
      envSetVal(car(x) cadr(x) 'string font))
    envSetVal("viva.trace" "lineThickness" 'string "thick")))

; waves: list of (label waveform color); xr: (lo hi) or nil
procedure(mesGraph(path title waves @optional (xr nil) (marker nil))
  let((w n)
    w = awvCreatePlotWindow()
    n = length(waves)
    awvPlotWaveform(w mapcar('cadr waves) ?expr mapcar('car waves) ?color mapcar('caddr waves)
      ?lineThickness mapcar(lambda((it) "thick") waves))
    when(marker awvPlaceXMarker(w car(marker) ?label cadr(marker)))
    hiResizeWindow(w list(60:60 1200:760))
    when(xr awvSetXLimit(w xr))
    printf("SHOT graph %s %L\n" title errset(saveGraphImage(?window w ?fileName path ?width 1000 ?height 620
      ?enableTitle nil ?enableLegend t) t) != nil)
    w))
mesStyle()
printf("SHOT mes-viva loaded\n")
