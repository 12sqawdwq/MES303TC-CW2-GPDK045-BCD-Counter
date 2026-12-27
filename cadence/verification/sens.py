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
out=writer('coupling','mode time_ps clk q0 q1 q2 q3')
body=body.replace('4.99000n','0.49000n')
for tag in ['original','shunt']:
 if tag=='shunt':
  lines=[]
  for line in extra['dut.sp'].splitlines():
   p=line.split()
   if line.startswith('C') and {n.split('#')[0] for n in p[1:3]}=={'CLK','Q0'}:
    lines.extend(['%s%s %s 0 %s'%(p[0],k,n,p[3]) for k,n in zip('ab',p[1:3])])
   else:lines.append(line)
  extra={'dut.sp':'\n'.join(lines)+'\n'}
 r=sim('sens',body+'save CLK Q0 Q1 Q2 Q3\nt tran stop=1n maxstep=1p\n',extra)
 for x in r:
  if x['x']>450e-12:out.writerow([tag,x['x']*1e12-500]+[x[k] for k in ['CLK','Q0','Q1','Q2','Q3']])

