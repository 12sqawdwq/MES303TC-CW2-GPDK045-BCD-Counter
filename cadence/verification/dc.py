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
out=writer('idle','case view state clk j k uW')
for case,a,b in [('JK','run8/jk5','run9/jk'),('BCD','runb/pre_seq','runb/post_seq')]:
 for view,d in zip(['pre','post'],[a,b]):
  body,extra=bench(d)
  deck,top=body.split('\nXDUT ')
  pins=top.split(')')[0].strip('(').split()
  nodes=re.search('ic (.*)',top)[1].split()
  states=[(s,c,j,k) for s in range(2) for c in range(2) for j in range(2) for k in range(2)] if case=='JK' else [(s,c,0,0) for s in range(10) for c in range(2)]
  deck+='\nVREF (ref 0) vsource dc=0\n'
  outputs=['Q','QB'] if case=='JK' else ['Q0','Q1','Q2','Q3']
  for i,(s,c,j,k) in enumerate(states):
   u=str(i)
   deck+='X'+u+' ('+' '.join(x+u if x!='0' else x for x in pins)+') '+('JKFF' if case=='JK' else 'BCD')+'\n'
   for x,z in [('VDD',1),('CLK',c),('J',j),('K',k)]:
    if x in pins:deck+='V'+x+u+' ('+x+u+' 0) vsource dc=%g\n'%(z*1.1)
   deck+='nodeset '+' '.join(x.split('=')[0].replace('XDUT','X'+u)+'='+str(1.1*(((s>>(m//2))&1)^(m%2))) for m,x in enumerate(nodes))+'\n'
   deck+='save VVDD'+u+':p '+' '.join(x+u for x in outputs)+'\n'
  r=sim('idle',deck+'v dc dev=VREF param=dc start=0 stop=0.001 step=0.001\n',extra,'v.dc')[0]
  for i,(s,c,j,k) in enumerate(states):
   bits=[int(r[x+str(i)]>.55) for x in outputs]
   assert bits==([s,1-s] if case=='JK' else [(s>>m)&1 for m in range(4)]),(s,bits)
   assert all(min(abs(r[x+str(i)]-z) for z in (0,1.1))<.11 for x in outputs)
   out.writerow([case,view,s,c,j,k,-1.1e6*r['VVDD'+str(i)+':p']])

