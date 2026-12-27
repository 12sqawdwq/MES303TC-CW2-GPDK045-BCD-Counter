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
out=writer('tight','view direction kind offset_ps tcq_ps')
for view,d,limits in [('post','run9/jk',[(37.2,89.4),(21.4,99.9)]),('pre','run8/jk5',[(17,38.4),(14.4,40.1)])]:
 body,extra=bench(d)
 nodes=[x.split('=')[0] for x in re.search('ic (.*)',body)[1].split()]
 body=body.split('V_J (')[0]
 for direction,(a,b) in zip(('set','reset'),limits):
  for kind,offset in [('setup',-400),('setup',a-1),('setup',a+1),('hold',b-1),('hold',b+1)]:
   active='J' if direction=='set' else 'K'
   init=int(direction=='reset')
   deck=body+pwl('V_'+active,active,0,[(.6+offset*.001,1)] if kind=='setup' else [(.15,1),(.6+offset*.001,0)])
   deck+=('VK (K 0)' if active=='J' else 'VJ (J 0)')+' vsource dc=0\n'
   deck+='VCLK (CLK 0) vsource type=pulse val0=0 val1=1.1 delay=590p rise=20p fall=20p width=4.98n period=10n\nic %s=%g %s=%g\n'%(nodes[0],init*1.1,nodes[1],(1-init)*1.1)
   r=sim('tight',deck+'save Q CLK\nt tran stop=1.4n maxstep=1p\n',extra)
   edges=crossings([x['x'] for x in r],[x['Q'] for x in r],.55)
   out.writerow([view,direction,kind,offset,edges[0]*1e12-600 if len(edges)==1 and abs(r[-1]['Q']-1.1*(1-init))<.11 else None])

