import sys, json, struct, hashlib, os, tempfile, datetime
from pathlib import Path
LIMIT=500_000
EXT={'.md','.txt','.json','.csv','.yaml','.yml','.py','.js','.ts','.html','.css','.xml'}
CONFIG=Path.home()/'.chatgpt-local-bridge'/'config.json'
def digest(b): return hashlib.sha256(b).hexdigest()
def target(root, name):
    p=Path(name)
    if p.is_absolute() or not p.parts or any(x in ('..','.') or x.startswith('.') or ':' in x for x in p.parts): raise ValueError('Invalid path')
    q=root
    for part in p.parts:
        q=q/part
        if q.is_symlink() or (hasattr(q,'is_junction') and q.is_junction()): raise ValueError('Links forbidden')
    if not q.resolve().is_relative_to(root) or q.suffix.lower() not in EXT: raise ValueError('Path or type forbidden')
    return q
def read_bytes(p):
    with p.open('rb') as f: b=f.read(LIMIT+1)
    if len(b)>LIMIT: raise ValueError('File too large')
    return b
def handle(root,m):
    op=m['op']
    if op=='list':
        result=[]
        for d,dirs,files in os.walk(root):
            dirs[:]=[x for x in dirs if not x.startswith('.') and not (Path(d)/x).is_symlink()]
            for f in files:
                p=Path(d)/f
                try:
                    rel=str(p.relative_to(root)); target(root,rel)
                    if p.is_file(): result.append(rel)
                except ValueError: pass
                if len(result)>=1000: break
            if len(result)>=1000: break
        return dict(files=sorted(result),root=str(root))
    p=target(root,m['path'])
    if op=='read':
        b=read_bytes(p); return dict(content=b.decode('utf-8'),version=digest(b))
    if op!='write': raise ValueError('Unknown operation')
    b=m['content'].encode('utf-8')
    if len(b)>LIMIT: raise ValueError('File too large')
    old=read_bytes(p) if p.exists() else None
    if m.get('version')!=(digest(old) if old is not None else None): raise ValueError('File changed or exists; read again first')
    p.parent.mkdir(parents=True,exist_ok=True)
    if old is not None:
        backup=Path.home()/'.chatgpt-local-bridge'/'backups'
        backup.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=backup,prefix=p.name+'.',delete=False) as f: f.write(old)
    with tempfile.NamedTemporaryFile(dir=p.parent,delete=False) as f:
        temp=Path(f.name); f.write(b)
    try: os.replace(temp,p)
    finally: temp.unlink(missing_ok=True)
    return dict(version=digest(b))
def main():
    try:
        root=Path(json.loads(CONFIG.read_text(encoding='utf-8'))['workspace']).resolve(strict=True)
        h=sys.stdin.buffer.read(4)
        if len(h)!=4: return
        n=struct.unpack('=I',h)[0]
        if n>4_000_000: raise ValueError('Message too large')
        m=json.loads(sys.stdin.buffer.read(n))
        result=dict(ok=True,**handle(root,m))
    except Exception as e: result=dict(ok=False,error=str(e))
    b=json.dumps(result,ensure_ascii=False).encode('utf-8')
    if len(b)>900_000: b=b'{"ok":false,"error":"Response too large"}'
    sys.stdout.buffer.write(struct.pack('=I',len(b))+b);sys.stdout.buffer.flush()
if __name__=='__main__': main()
