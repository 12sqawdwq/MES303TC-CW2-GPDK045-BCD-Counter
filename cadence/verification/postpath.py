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
body,extra=bench('runb/post_seq')
for p in [440,445]:
 deck=re.sub('V_CLK .*',clock(p/1000),body)+r'save CLK Q0 Q1 Q2 Q3 XDUT.11\#3 XDUT.65\#3 XDUT.75\#9 XDUT.63\#9'+'\nt tran stop=%dp maxstep=1p\n'%(9*p)
 r=sim('postpath',deck,extra)
 print(r[0].keys())
 probes=['CLK','Q0','Q1','Q2','Q3']+[next(k for k in r[0] if k.startswith('XDUT.'+n)) for n in ('11','65','75','63')]
 out=writer('path%d'%p,'x CLK Q0 Q1 Q2 Q3 XDUTJ3 XDUTFF3P XDUTFF3X XDUTFF3XB')
 for a in r:
  if 6*p<a['x']*1e12:out.writerow([a['x']]+[a[k] for k in probes])

