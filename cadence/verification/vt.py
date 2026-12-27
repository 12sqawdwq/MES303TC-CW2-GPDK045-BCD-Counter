from mesim import *
from mesjk import *
from mesbcd import *
import csv
def writer(name,fields):
 w=csv.writer(open(name+'.csv','w',buffering=1))
 w.writerow(fields.split())
 return w
def bench(d):
 src=W/d
 return (src/'tb.scs').read_text().split('\nsave ')[0]+'\n',({'dut.sp':(src/'dut.sp').read_text()} if (src/'dut.sp').exists() else {})
def sim(tag,body,extra,analysis='t.tran.tran'):
 return read(run(Path.cwd()/tag,body,extra)/analysis)
gates=[('INV','run5/tr_INV','run6/INV_W450'),('BUF','run5/tr_BUF','run6/post_BUF'),('NAND-A','run8/nand_A','run9/nand_A'),('NAND-B','run8/nand_B','run9/nand_B'),('STD','run5/tr_INV','run6/post_INV_STD')]
v=writer('vtc','case view vin y current')
for case,a,b in gates:
 for view,d in zip(['pre','post'],[a,b]):
  body,extra=bench(d)
  pin='B' if case=='NAND-B' else 'A'
  body=re.sub('V_'+pin+' .*','V_'+pin+' ('+pin+' 0) vsource dc=0',body)
  r=sim('vt',body+'save Y VDUT:p\nv dc dev=V_'+pin+' param=dc start=0 stop=1.1 step=1m\n',extra,'v.dc')
  for p in r:v.writerow([case,view,p['x'],p['Y'],-p['VDUT:p']])
  print(case,view,len(r))

