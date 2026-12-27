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
out=writer('window','view initial width_ps step_ps q_edges x_edges q_end qb_end peakQ width_rx')
for view,d in [('post','run9/jk'),('pre','run8/jk5')]:
 body,extra=bench(d)
 body=body.split('XDUT (')[0]
 if view=='pre':
  body=body.replace('IPTD (CLK GND P VDD) PTD5','').replace('subckt JKFF CLK GND J K Q QB VDD','subckt JKFF CLK GND J K Q QB VDD P')
  x,xb,rx='X','XB','P'
 else:
  sp=extra['dut.sp']
  sp=re.sub(r'^(MX33/\S+\s+)4#(11|9)\s',r'\1isolated ',sp,flags=re.M)
  assert sp.count('isolated')==2
  extra={'dut.sp':sp.replace('.SUBCKT JKFF CLK GND J K Q QB VDD','.SUBCKT JKFF CLK GND J K Q QB VDD PIN').replace('4#9\t','PIN\t').replace('\t4#9\n','\tPIN\n') if False else re.sub(r'(?<!\S)4#9(?=\s)','PIN',sp.replace('.SUBCKT JKFF CLK GND J K Q QB VDD','.SUBCKT JKFF CLK GND J K Q QB VDD PIN'))}
  x,xb,rx='9\\#9','1\\#9','4\\#6'
 def batch(widths,step):
  deck=body+'VS (dd 0) vsource dc=1.1\n'
  names=[]
  for w in widths:
   for q in [0,1]:
    u=str(w)+'b'+str(q)
    deck+='X%s (0 0 dd dd q%s b%s dd p%s) JKFF\n'%(u,u,u,u)
    deck+='V%s (p%s 0) vsource type=pulse val0=0 val1=1.1 delay=300p rise=5p fall=5p width=%dp period=3n\n'%(u,u,w-5)
    deck+='C%s (q%s 0) capacitor c=10f\nCB%s (b%s 0) capacitor c=10f\n'%(u,u,u,u)
    deck+='ic X%s.%s=%g X%s.%s=%g\n'%(u,x,q*1.1,u,xb,(1-q)*1.1)
    probes=['q'+u,'b'+u,'X'+u+'.'+x,'X'+u+'.'+rx if view=='post' else 'p'+u]
    deck+='save '+' '.join(probes)+'\n'
    names.append((w,q,probes))
  r=sim('batch',deck+'t tran stop=1500p maxstep=%gp\n'%step,extra)
  keys={k.replace('\\',''):k for k in r[0]}
  t=[a['x'] for a in r]
  for w,q,probes in names:
   v,b,z,p=[[a[keys[k.replace('\\','')]] for a in r] for k in probes]
   assert abs(v[0]-q*1.1)<.11
   n,m=[len(crossings(t,a,.55)) for a in (v,z)]
   a,c=crossings(t,p,.55)
   out.writerow([view,q,w,step,n,m,v[-1],b[-1],max(v) if not q else min(v),(c-a)*1e12])
   yield q,w,(n,m)
 old={}
 fine=set()
 for start in range(10,311,50):
  for q,w,result in batch(range(start,min(start+50,311),10),1):
   print(view,q,w,result)
   if q in old and old[q]!=result:fine.update(range(w-10,w+1))
   old[q]=result
 for i in range(0,len(fine),7):
  list(batch(sorted(fine)[i:i+7],.5))

