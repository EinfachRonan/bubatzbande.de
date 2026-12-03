"""Lädt ./site per SFTP auf STRATO hoch (wie lftp mirror -R --delete).
Geänderte Dateien (andere Größe oder neuer) werden hochgeladen, entfernte gelöscht.
rooms/ und data/ auf dem Server bleiben unangetastet."""
import os, sys, stat, posixpath, paramiko, hashlib, json, time, io

host = os.environ['STRATO_HOST']; user = os.environ['STRATO_USER']; pw = os.environ['STRATO_PASSWORD']
port = int(os.environ.get('STRATO_PORT') or 22)
root = os.environ.get('STRATO_PATH') or '/'
if root in ('', '.'): root = '/'
if not root.startswith('/'): root = '/' + root
SKIP = {'rooms', 'data', '.deploy-manifest.json'}
MAN = '.deploy-manifest.json'  # Hashes der zuletzt hochgeladenen Dateien → nur Geändertes hochladen
LOCAL = 'site'

t = paramiko.Transport((host, port)); t.connect(username=user, password=pw)
sf = paramiko.SFTPClient.from_transport(t)
up = dl = 0
R0 = root.rstrip('/') or '/'
try:
    with sf.open(posixpath.join(R0, MAN)) as f: OLD = json.loads(f.read().decode())
except Exception: OLD = {}
NEW = {}
def h(path):
    with open(path, 'rb') as f: return hashlib.sha1(f.read()).hexdigest()
def put(l, r):
    for i in range(4):
        try: sf.put(l, r); return
        except Exception as e:
            print('nochmal', r, e); time.sleep(2 + i * 3)
    sf.put(l, r)

def rlist(path):
    try: return {a.filename: a for a in sf.listdir_attr(path)}
    except IOError: return None

def sync(lp, rp):
    global up, dl
    remote = rlist(rp)
    if remote is None: sf.mkdir(rp); remote = {}
    local = set(os.listdir(lp))
    for name in sorted(local):
        l, r = os.path.join(lp, name), posixpath.join(rp, name)
        if os.path.isdir(l):
            if name in SKIP: continue
            sync(l, r)
        else:
            st = os.stat(l); a = remote.get(name); hv = h(l); NEW[r] = hv
            if a is None or a.st_size != st.st_size or OLD.get(r) != hv:
                put(l, r); up += 1; print('hoch', r)
    for name, a in remote.items():
        if name in local or name in SKIP: continue
        r = posixpath.join(rp, name)
        if stat.S_ISDIR(a.st_mode): rmtree(r)
        else: sf.remove(r)
        dl += 1; print('weg', r)

def rmtree(p):
    for a in sf.listdir_attr(p):
        q = posixpath.join(p, a.filename)
        rmtree(q) if stat.S_ISDIR(a.st_mode) else sf.remove(q)
    sf.rmdir(p)

sync(LOCAL, R0)
with sf.open(posixpath.join(R0, MAN), 'w') as f: f.write(json.dumps(NEW).encode())
print(f'fertig: {up} hochgeladen, {dl} gelöscht')
sf.close(); t.close()
