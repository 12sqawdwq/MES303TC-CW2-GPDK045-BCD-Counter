; Shared helpers for the private MES303 library.
mesLibName = "MES303_INV"

procedure(mesLine(cv pts) dbCreateLine(cv list("device" "drawing") pts))

procedure(mesText(cv xy text just)
  dbCreateLabel(cv list("pin" "label") xy text just "R0" "stick" 0.0625))

procedure(mesPinS(cv name dir xy)
  let((net term fig x y)
    x = car(xy) y = cadr(xy)
    net = dbMakeNet(cv name)
    term = dbCreateTerm(net name dir)
    fig = dbCreateRect(cv list("pin" "drawing") list(list(x-0.025 y-0.025) list(x+0.025 y+0.025)))
    dbCreatePin(net fig name)))

procedure(mesArc(cv cx cy r a0 a1)
  let((pts n i a)
    n = 16
    pts = nil
    for(i 0 n
      a = (a0 + (a1 - a0) * i / float(n)) * 3.14159265358979 / 180.0
      pts = cons(list(cx + r * cos(a) cy + r * sin(a)) pts))
    mesLine(cv reverse(pts))))

procedure(mesSymFinish(cv order box)
  let((sel lab)
    sel = dbCreateRect(cv list("instance" "drawing") box)
    lab = dbCreateLabel(cv list("instance" "label") list(car(car(box)) cadr(cadr(box))+0.0625)
      "[@instanceName]" "lowerLeft" "R0" "stick" 0.0625)
    lab~>labelType = "NLPLabel"
    lab = dbCreateLabel(cv list("instance" "label") list(car(car(box)) cadr(car(box))-0.0625)
      "[@partName]" "upperLeft" "R0" "stick" 0.0625)
    lab~>labelType = "NLPLabel"
    cv~>portOrder = order
    dbSave(cv)
    printf("SHOT symbol %s %L\n" cv~>cellName cv~>terminals~>name)
    dbClose(cv)))

procedure(mesSymOpen(cell) dbOpenCellViewByType(mesLibName cell "symbol" "schematicSymbol" "w"))

; inverter (bubble) or buffer (no bubble) triangle: A left, Y right, VDD top, GND bottom
procedure(mesSymGate1(cell bubble)
  let((cv tip)
    cv = mesSymOpen(cell)
    tip = 0.75
    mesLine(cv list(list(0 0.5) list(tip 0) list(0 -0.5) list(0 0.5)))
    if(bubble then
      mesArc(cv tip+0.0625 0 0.0625 0 360)
      mesLine(cv list(list(tip+0.125 0) list(1.25 0)))
    else mesLine(cv list(list(tip 0) list(1.25 0))))
    mesLine(cv list(list(-0.25 0) list(0 0)))
    mesLine(cv list(list(0.375 0.25) list(0.375 0.625)))
    mesLine(cv list(list(0.375 -0.25) list(0.375 -0.625)))
    mesPinS(cv "A" "input" list(-0.25 0))
    mesPinS(cv "Y" "output" list(1.25 0))
    mesPinS(cv "VDD" "inputOutput" list(0.375 0.625))
    mesPinS(cv "GND" "inputOutput" list(0.375 -0.625))
    mesText(cv list(-0.1875 0.0625) "A" "lowerLeft")
    mesText(cv list(1.1875 0.0625) "Y" "lowerRight")
    mesText(cv list(0.4375 0.5) "VDD" "centerLeft")
    mesText(cv list(0.4375 -0.5) "GND" "centerLeft")
    mesSymFinish(cv list("A" "Y" "VDD" "GND") list(list(-0.25 -0.625) list(1.25 0.625)))))

procedure(mesSymNand2(cell)
  let((cv y)
    cv = mesSymOpen(cell)
    mesLine(cv list(list(0.5 0.5) list(0 0.5) list(0 -0.5) list(0.5 -0.5)))
    mesArc(cv 0.5 0 0.5 -90 90)
    mesArc(cv 1.0625 0 0.0625 0 360)
    mesLine(cv list(list(1.125 0) list(1.375 0)))
    foreach(y '(0.25 -0.25) mesLine(cv list(list(-0.25 y) list(0 y))))
    mesLine(cv list(list(0.375 0.5) list(0.375 0.75)))
    mesLine(cv list(list(0.375 -0.5) list(0.375 -0.75)))
    mesPinS(cv "A" "input" list(-0.25 0.25))
    mesPinS(cv "B" "input" list(-0.25 -0.25))
    mesPinS(cv "Y" "output" list(1.375 0))
    mesPinS(cv "VDD" "inputOutput" list(0.375 0.75))
    mesPinS(cv "GND" "inputOutput" list(0.375 -0.75))
    mesText(cv list(0.0625 0.25) "A" "centerLeft")
    mesText(cv list(0.0625 -0.25) "B" "centerLeft")
    mesText(cv list(0.9375 0.0625) "Y" "lowerRight")
    mesText(cv list(0.4375 0.625) "VDD" "centerLeft")
    mesText(cv list(0.4375 -0.625) "GND" "centerLeft")
    mesSymFinish(cv list("A" "B" "Y" "VDD" "GND") list(list(-0.25 -0.75) list(1.375 0.75)))))

; box symbol: inputs left (top to bottom), outputs right, VDD top, GND bottom
procedure(mesSymBox(cell ins outs)
  let((cv n h w y name)
    cv = mesSymOpen(cell)
    n = max(length(ins) length(outs))
    h = 0.375 * n + 0.25
    w = 1.5
    mesLine(cv list(list(0 0) list(w 0) list(w h) list(0 h) list(0 0)))
    y = h - 0.3125
    foreach(name ins
      mesLine(cv list(list(-0.25 y) list(0 y)))
      mesPinS(cv name "input" list(-0.25 y))
      mesText(cv list(0.0625 y) name "centerLeft")
      y = y - 0.375)
    y = h - 0.3125
    foreach(name outs
      mesLine(cv list(list(w y) list(w+0.25 y)))
      mesPinS(cv name "output" list(w+0.25 y))
      mesText(cv list(w-0.0625 y) name "centerRight")
      y = y - 0.375)
    mesLine(cv list(list(0.75 h) list(0.75 h+0.25)))
    mesLine(cv list(list(0.75 0) list(0.75 -0.25)))
    mesPinS(cv "VDD" "inputOutput" list(0.75 h+0.25))
    mesPinS(cv "GND" "inputOutput" list(0.75 -0.25))
    mesText(cv list(0.8125 h+0.125) "VDD" "centerLeft")
    mesText(cv list(0.8125 -0.125) "GND" "centerLeft")
    mesSymFinish(cv append(append(ins outs) list("VDD" "GND"))
      list(list(-0.25 -0.25) list(w+0.25 h+0.25)))))

; ---- schematic helpers
procedure(mesSchOpen(cell)
  let((cv)
    cv = dbOpenCellViewByType(mesLibName cell "schematic" "schematic" "w")
    cv))

; inst at xy from a symbol in lib (default: the private library)
procedure(mesInst(cv cell name xy @optional (lib mesLibName) (orient "R0"))
  let((m inst)
    m = dbOpenCellViewByType(lib cell "symbol" "" "r")
    unless(m error("no symbol %s/%s\n" lib cell))
    inst = dbCreateInst(cv m name xy orient)
    inst))

procedure(mesTermXY(inst tname)
  let((term fig b)
    term = car(setof(it inst~>master~>terminals it~>name == tname))
    fig = car(term~>pins)~>fig
    b = fig~>bBox
    dbTransformPoint(list((car(car(b)) + car(cadr(b))) / 2.0 (cadr(car(b)) + cadr(cadr(b))) / 2.0) inst~>transform)))

procedure(mesWire(cv pts)
  car(schCreateWire(cv "draw" "full" pts 0.0625 0.0625 0.0)))

; short stub from a terminal in direction (dx dy) carrying the net label
procedure(mesStub(cv inst tname net dx dy)
  let((p q w)
    p = mesTermXY(inst tname)
    q = list(car(p)+dx cadr(p)+dy)
    w = mesWire(cv list(p q))
    schCreateWireLabel(cv w q net "lowerCenter" "R0" "stick" 0.16 nil)))

procedure(mesPinI(cv kind name dir xy)
  schCreatePin(cv dbOpenCellViewByType("basic" kind "symbol" "" "r") name dir nil xy "R0"))

procedure(mesSchDone(cv)
  let((r)
    r = schCheck(cv)
    dbSave(cv)
    printf("SHOT sch %s check=%L\n" cv~>cellName r)
    foreach(i setof(x cv~>instances x~>purpose != "pin")
      printf("SHOT conn %s %s %L\n" cv~>cellName i~>name
        mapcar(lambda((it) list(it~>name it~>net~>name)) i~>instTerms)))
    r))

procedure(mesFitW(w m)
  let((b)
    b = w~>cellView~>bBox
    hiZoomIn(w list(list(car(car(b))-m cadr(car(b))-m) list(car(cadr(b))+m cadr(cadr(b))+m)))
    hiRedraw(w)))

; show a view in the VNC session, then export it with the built-in image export
procedure(mesShow(cell view)
  let((w)
    w = geOpen(?lib mesLibName ?cell cell ?view view ?mode "r")
    when(w
      hiResizeWindow(w list(60:60 1400:1000))
      hiRaiseWindow(w)
      when(view == "layout" leSetStopLevelToMaxHierDepth())
      mesFitW(w if(view == "layout" then 0.2 else 0.25)))
    w))

procedure(mesExport(w path)
  printf("SHOT export %s %L\n" path errset(hiExportImage(?fileName path ?window w) t)))

procedure(mesCloseAll()
  foreach(w hiGetWindowList()
    unless(w == hiGetCIWindow() errset(hiCloseWindow(w) t))))
printf("SHOT mes-lib loaded\n")
