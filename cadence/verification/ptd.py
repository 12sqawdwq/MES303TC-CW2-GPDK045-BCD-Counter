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
v=writer('detector','view delay_ps width_ps peak_V avg_uW')
trace=writer('pulse_trace','view time_ps P')
for view in ['pre','post','three']:
 body,extra=bench('run8/jk3' if view=='three' else 'run8/jk5')
 body=body.split('V_J (')[0]
 body=body.replace('CLK GND P VDD) PTD','CLK GND P DET) PTD').replace('subckt JKFF CLK GND J K Q QB VDD','subckt JKFF CLK GND J K Q QB VDD DET').replace('Q QB VDD) JKFF','Q QB VDD DET) JKFF')
 if view=='post':
  body=re.sub('subckt PTD5.*?ends PTD5','include "dut.sp"',body,flags=re.S)
  extra={'dut.sp':(W/'pv/PTD5/pex/PTD5.pex.sp').read_text()}
 body+='VD (DET 0) vsource dc=1.1\nV_J (J 0) vsource dc=1.1\nV_K (K 0) vsource dc=1.1\nic XDUT.X=0 XDUT.XB=1.1\n'+CLOCK+'save CLK XDUT.P VD:p Q QB\nt tran stop=30n maxstep=2p\n'
 r=sim('detector',body,extra)
 k='XDUT.P'
 a=tcross(r,k,.55,True,14e-9,16e-9);b=tcross(r,k,.55,False,14e-9,16e-9)
 v.writerow([view,a-15000,b-a,max(x[k] for x in r if 14e-9<x['x']<16e-9),energy(r,'VD:p',10e-9,30e-9)*5e13])
 for x in r:
  if 14.95e-9<x['x']<15.4e-9:trace.writerow([view,x['x']*1e12-15000,x[k]])

