from mesim import *
import csv
f=open('pulse.csv','w',buffering=1)
out=csv.writer(f)
out.writerow('view initial width_ps step_ps edges finalQ finalQB result'.split())
for view,d in [('pre','run8/jk5'),('post','run9/jk')]:
 src=W/d
 body=(src/'tb.scs').read_text().split('V_J (')[0]
 extra={}
 if view=='pre':
  body=body.replace('IPTD (CLK GND P VDD) PTD5','VP (P GND) vsource type=pulse val0=0 val1=1.1 delay=500p rise=5p fall=5p width=WIDTHp period=3n')
  x,xb='X','XB'
 else:
  sp=(src/'dut.sp').read_text()
  sp=re.sub(r'^(MX33/\S+\s+)4#(11|9)\s',r'\1isolated ',sp,flags=re.M)
  assert sp.count('isolated')==2
  extra={'dut.sp':sp}
  body+='VP (XDUT.4\\#9 0) vsource type=pulse val0=0 val1=1.1 delay=500p rise=5p fall=5p width=WIDTHp period=3n\n'
  x,xb='9\\#9','1\\#9'
 body+='V_J (J 0) vsource dc=1.1\nV_K (K 0) vsource dc=1.1\nV_CLK (CLK 0) vsource dc=0\n'
 for q in [0,1]:
  def test(w,step=1):
   deck=body.replace('WIDTH',str(w-5))+'ic XDUT.%s=%g XDUT.%s=%g\nsave Q QB\nt tran stop=2n maxstep=%gp\n'%(x,q*1.1,xb,(1-q)*1.1,step)
   r=read(run(Path.cwd()/'p',deck,extra)/'t.tran.tran')
   n=len(crossings([a['x'] for a in r],[a['Q'] for a in r],.55))
   assert abs(r[0]['Q']-1.1*q)<.11
   a,b=r[-1]['Q'],r[-1]['QB']
   result=2 if n>=2 else int(n==1 and abs(a-1.1*(1-q))<.11 and abs(b-q*1.1)<.11)
   out.writerow([view,q,w,step,n,a,b,result])
   return result
  last,prev=0,6
  for w in [6,20,40,60,90,130,180,250,350,500,800]:
   v=test(w)
   for threshold in range(last+1,v+1):
    lo,hi=prev,w
    while hi-lo>1:
     m=(hi+lo)//2
     if test(m)>=threshold:hi=m
     else:lo=m
    test(lo,.5);test(hi,.5)
   last,prev=v,w
   if v==2:break
