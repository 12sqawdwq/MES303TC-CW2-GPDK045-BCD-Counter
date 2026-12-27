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
out=writer('limits','view period_ps time_ps clk q0 q1 q2 q3')
for view,periods in [('pre',[201,206,207,210]),('post',[440,445,446,450])]:
 body,extra=bench('runb/'+view+'_seq')
 for p in periods:
  deck=re.sub('V_CLK .*',clock(p/1000),body)+'save CLK Q0 Q1 Q2 Q3 VDUT:p'+(' XDUT.J3 XDUT.FF3.P XDUT.FF3.X XDUT.FF3.XB' if view=='pre' else '')+'\nt tran stop=%dp maxstep=1p\n'%(13*p)
  r=sim('freq',deck,extra)
  print(view,p,states(r,p/1000,12))
  for x in r:out.writerow([view,p,x['x']*1e12]+[x[k] for k in ['CLK','Q0','Q1','Q2','Q3']])
  if view=='pre':
   with open('path%d.csv'%p,'w') as f:
    w=csv.writer(f);w.writerow(list(r[0]));w.writerows([x.values() for x in r])

