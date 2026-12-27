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
out=writer('caps','cell net supply_fF signal_fF clk_fF total_fF')
for case,d,labels in [('BCD','runb/post_seq',{n:n for n in 'Q0 Q1 Q2 Q3 CLK'.split()}),('JK','run9/jk',dict(zip('17 18 19 20 21 22 4 9 1'.split(),'D1 D2 D3 D4 D5 PB P X XB'.split())))]:
 caps=[l.split()[1:4] for l in (W/d/'dut.sp').read_text().splitlines() if l.startswith('C')]
 for net,label in labels.items():
  c=[0.,0.,0.]
  for a,b,v in caps:
   a,b=a.split('#')[0],b.split('#')[0]
   if a==b or net not in (a,b):continue
   other=b if a==net else a
   c[int(other not in ('GND','VDD','0'))]+=float(v)*1e15
   if other=='CLK':c[2]+=float(v)*1e15
  out.writerow([case,label]+c+[sum(c[:2])])
out=writer('standard','view hl lh tr tf uW')
for view,d in [('pre','run5/tr_INV'),('post','run6/post_INV_STD')]:
 r=read(W/d/'raw/t.tran.tran')
 out.writerow([view]+list(gate_delays(r,'A','Y',True))+[energy(r,'VDUT:p',10e-9,20e-9)*1e14])
for file,dirs,signals,a,b in [('nand',['run8/nand_A','run9/nand_A','run8/nand_B','run9/nand_B'],'A B Y VDUT:p',10,15.4),('toggle',['run8/jk5','run9/jk'],'CLK Q QB VDUT:p',50,70),('ptd3',['run8/jk3'],'CLK XDUT.P Q QB',0,20)]:
 out=writer(file,'run time_ns '+signals)
 for d in dirs:
  r=read(W/d/'raw/t.tran.tran')
  for x in r:
   if a<=x['x']*1e9<=b and (file!='nand' or x['x']*1e9<10.4 or x['x']*1e9>=15):
    out.writerow([d,round(x['x']*1e9,8)]+['%.7g'%x[k] for k in signals.split()])

