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
import mesjk
out=writer('capture','view direction kind offset_ps tcq_ps')
for view,d in [('pre','run8/jk5'),('post','run9/jk')]:
 body,extra=bench(d)
 body=body.split('V_J (')[0]
 nodes=[x.split('=')[0] for x in re.search('ic (.*)',bench(d)[0])[1].split()]
 original=mesjk.setup_hold
 src=(W/'mesjk.py').read_text().split('def setup_hold')[1].replace("return measure_capture(read(raw / 't.tran.tran'), direction)","v=measure_capture(read(raw / 't.tran.tran'), direction)\n        record.writerow([view,direction,kind,offset,v])\n        return v")
 record=out
 exec('def sweep'+src)
 print(sweep(Path.cwd()/'sh',body,extra,*nodes))

