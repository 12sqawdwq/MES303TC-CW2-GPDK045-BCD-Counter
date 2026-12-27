import hashlib,os,sys,subprocess,collections
from pathlib import Path
a,b=map(Path,sys.argv[1:]); tracked=subprocess.check_output(['git','ls-files','-z'],cwd=str(b)).decode().split('\0');B=set(filter(None,tracked)); A=set()
for root,dirs,files in os.walk(str(a)):
 for n in files:A.add(str((Path(root)/n).relative_to(a)))
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 return h.digest()
diff={x for x in A&B if digest(a/x)!=digest(b/x)}
for tag,items in [('SHARED_ONLY',A-B),('PIN_ONLY',B-A),('CONTENT_DIFF',diff)]:print(tag,dict(collections.Counter(x.split('/')[0] if '/' in x else '(root)' for x in items)))
for x in ['docs/VERSION','docs/RELEASE_NOTES','cds.lib','models/spectre/gpdk045.scs']: print('EXACT',x,x in A&B and x not in diff)
for x in ['assura','pvs','models/spectre']: print('TREE_EXACT',x,not any(p.startswith(x+'/') for p in (A^B)|diff))
for corner in ('typical','rcbest','rcworst'):
 p=a/'qrc'/corner/'qrcTechFile'; print('TECH',corner,p.is_file() and p.stat().st_size>0 and os.access(str(p),os.R_OK))
