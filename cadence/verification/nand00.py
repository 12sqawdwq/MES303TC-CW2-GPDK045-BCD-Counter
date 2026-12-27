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
out=writer('nand_idle','view A B uW')
for view,d in [('pre','run8/nand_A'),('post','run9/nand_A')]:
 body,extra=bench(d)
 body=re.sub('V_A .*','V_A (A 0) vsource dc=0',body).replace('V_B (B 0) vsource dc=1.1','V_B (B 0) vsource dc=0')
 for x in sim('zero',body+'save Y VDUT:p\nv dc dev=V_A param=dc start=0 stop=1.1 step=1.1\n',extra,'v.dc'):
  out.writerow([view,int(x['x']>0),0,-x['VDUT:p']*1.1e6])

