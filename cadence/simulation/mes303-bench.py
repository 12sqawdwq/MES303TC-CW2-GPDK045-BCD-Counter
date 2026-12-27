import os,sys,pathlib,re,subprocess
root=pathlib.Path.cwd(); out=root/'pre'; out.mkdir(exist_ok=True)
cdl=(root/'cdl/netlist').read_text()
m=re.search(r'^\.SUBCKT\s+INV\s+([^\n]+)',cdl,re.M|re.I)
ports=m.group(1).split(); assert set(ports)==set('A GND VDD Y'.split()) and len(ports)==4
nodes={'A':'a','GND':'0','VDD':'dd','Y':'y'}
(out/'inv.sp').write_text(cdl)
deck='''simulator lang=spectre
include "{kit}/models/spectre/gpdk045.scs" section=tt
include "inv.sp"
Vdut (dd 0) vsource dc=1.1
Vi (a 0) vsource type=pulse val0=0 val1=1.1 rise=20p fall=20p width=4.98n period=10n
Xinv ({nodes}) INV
Cload (y 0) capacitor c=10f
opts options temp=25 reltol=1e-5
save a y Vdut:p
t tran stop=20n maxstep=0.5p
'''.format(kit=pathlib.Path.home()/'MES303/pdk/gpdk045_v_6_0',nodes=' '.join(nodes[p] for p in ports))
(out/'tb.scs').write_text(deck)
with (out/'run.log').open('w') as log: rc=subprocess.call(['spectre','tb.scs','-format','psfascii','-raw','raw'],cwd=str(out),stdout=log,stderr=subprocess.STDOUT)
print('PRE_RC',rc);assert rc==0
rows=[]
for line in (out/'raw/t.tran.tran').read_text().split('\nVALUE\n')[1].splitlines():
 p=line.split()
 if len(p)!=2:continue
 k=p[0].strip('"');v=float(p[1])
 if k=='time':rows.append({})
 rows[-1][k]=v
def cross(k,level,rise):
 xs=[(a['time']+(b['time']-a['time'])*(level-a[k])/(b[k]-a[k]))*1e12 for a,b in zip(rows,rows[1:]) if 1e-8<=b['time']<=2e-8 and ((a[k]<level<=b[k]) if rise else (a[k]>level>=b[k]))];assert len(xs)==1;return xs[0]
energy=0.;duration=0.
for a,b in zip(rows,rows[1:]):
 t,u=a['time'],b['time'];left,right=max(t,1e-8),min(u,2e-8)
 if left>=right:continue
 avg=a['Vdut:p']+(b['Vdut:p']-a['Vdut:p'])*((left+right)/2-t)/(u-t)
 duration+=right-left;energy-=1.1*avg*(right-left)
assert abs(duration-1e-8)<1e-16
print('PRE ps/ps/ps/ps/uW',cross('y',.55,False)-cross('a',.55,True),cross('y',.55,True)-cross('a',.55,False),cross('y',.99,True)-cross('y',.11,True),cross('y',.11,False)-cross('y',.99,False),energy/duration*1e6)
