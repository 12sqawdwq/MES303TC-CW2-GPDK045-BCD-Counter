; testbench schematic around a DUT symbol: pulse source per input, dedicated DUT supply, 10 fF per output
procedure(mesProps(inst alist)
  foreach(p alist dbReplaceProp(inst car(p) "string" cadr(p))))

procedure(mesTB(tb dut inputs outputs)
  let((cv x k inst xy)
    cv = mesSchOpen(tb)
    x = mesInst(cv dut "XDUT" list(0 0))
    foreach(n inputs
      mesStub(cv x n n -0.5 0))
    foreach(n outputs
      mesStub(cv x n n 0.5 0))
    mesStub(cv x "VDD" "VDD" 0 0.375)
    mesStub(cv x "GND" "gnd!" 0 -0.375)
    k = 0
    foreach(n inputs
      xy = list(-2.0 - 1.25 * k -1.75)
      inst = mesInst(cv "vpulse" strcat("V_" n) xy "analogLib")
      mesProps(inst list(list("vdc" "0") list("v1" "0") list("v2" "1.1") list("td" "0")
        list("tr" "20p") list("tf" "20p") list("pw" "4.98n") list("per" "10n")))
      mesStub(cv inst "PLUS" n 0 0.25)
      mesStub(cv inst "MINUS" "gnd!" 0 -0.25)
      k = k + 1)
    inst = mesInst(cv "vdc" "VDUT" list(2.75 1.5) "analogLib")
    mesProps(inst list(list("vdc" "1.1")))
    mesStub(cv inst "PLUS" "VDD" 0 0.25)
    mesStub(cv inst "MINUS" "gnd!" 0 -0.25)
    k = 0
    foreach(n outputs
      inst = mesInst(cv "cap" strcat("C_" n) list(2.75 + 1.25 * k -1.75) "analogLib")
      mesProps(inst list(list("c" "10f")))
      mesStub(cv inst "PLUS" n 0 0.25)
      mesStub(cv inst "MINUS" "gnd!" 0 -0.25)
      k = k + 1)
    mesSchDone(cv)
    dbClose(cv)))
printf("SHOT mes-tb loaded\n")
