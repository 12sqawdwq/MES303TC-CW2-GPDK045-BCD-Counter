; run the PDK CDF callbacks so derived device parameters (w, as, ad, ps, pd) are not stale.
; The gpdk045 init/done procedures take the instance itself.
procedure(mesCdf(inst names)
  let((cdfgData cdfgForm p cb)
    cdfgData = cdfGetInstCDF(inst)
    cdfgForm = cdfgData
    printf("SHOT cdfinit %L\n" errset(funcall(concat(cdfgData~>formInitProc) cdfgData) t))
    foreach(n names
      p = get(cdfgData n)
      cb = p~>callback
      when(cb && cb != "" unless(errset(evalstring(cb) t) printf("SHOT cdf callback failed %s\n" n))))
    errset(funcall(concat(cdfgData~>doneProc) inst) t)))

; devices: list of (instName totalW fingerW fingers)
procedure(mesSize(cell devices)
  let((cv inst cdf)
    cv = dbOpenCellViewByType(mesLibName cell "schematic" "schematic" "a")
    foreach(d devices
      inst = car(setof(i cv~>instances i~>name == car(d)))
      dbReplaceProp(inst "fingers" "string" cadddr(d))
      dbReplaceProp(inst "fw" "string" caddr(d))
      dbReplaceProp(inst "w" "string" cadr(d))
      mesCdf(inst list("fingers" "fw" "l"))
      cdf = cdfGetInstCDF(inst)
      printf("SHOT size %s %s w=%L fw=%L fingers=%L ad=%L as=%L pd=%L\n" cell car(d)
        cdf~>w~>value cdf~>fw~>value cdf~>fingers~>value cdf~>ad~>value cdf~>as~>value cdf~>pd~>value))
    schCheck(cv)
    dbSave(cv)
    dbClose(cv)))
printf("SHOT mes-cdf loaded\n")
