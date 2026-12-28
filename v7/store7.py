"""Authenticated local audit store. A checkpoint must be retained outside the database."""
import sqlite3,os,json,time,hashlib,threading
from pathlib import Path
from contextlib import closing
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
from cryptography.exceptions import InvalidSignature,InvalidTag
from planner import verify,require

def canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()

def digest(obj):
    return hashlib.sha256(canonical(obj)).hexdigest()

ROOT='0'*64
class Store:
    def __init__(self,path,secret,pin=None):
        self.path=Path(path)
        self.lock=threading.RLock()
        require(len(secret)==32)
        keys=HKDF(algorithm=hashes.SHA256(),length=64,salt=None,info=b'frontier-v7-plan').derive(secret)
        self.enc=AESGCM(keys[:32])
        self.signer=Ed25519PrivateKey.from_private_bytes(keys[32:])
        self.pub=self.signer.public_key()
        new=not self.path.exists()
        if new and pin is not None:raise ValueError('missing database')
        if new:
            self.path.touch(mode=0o600,exist_ok=False)
            with closing(self.db()) as db,db:
                db.executescript('''
                PRAGMA journal_mode=WAL;
                PRAGMA user_version=7;
                CREATE TABLE identity(pk BLOB NOT NULL);
                CREATE TABLE packages(project TEXT,id TEXT,body BLOB NOT NULL,PRIMARY KEY(project,id));
                CREATE TABLE events(seq INTEGER PRIMARY KEY,project TEXT NOT NULL,id TEXT NOT NULL,
                    actor TEXT NOT NULL,stamp INTEGER NOT NULL,kind TEXT NOT NULL,head TEXT NOT NULL,signature BLOB NOT NULL,
                    FOREIGN KEY(project,id) REFERENCES packages(project,id));
                CREATE INDEX timeline ON events(project,seq);
                ''')
                db.execute('INSERT INTO identity VALUES (?)',(self.pub.public_bytes_raw(),))
        self.head=self.inspect(pin)
    def db(self):
        db=sqlite3.connect(self.path,timeout=15)
        db.execute('PRAGMA foreign_keys=ON')
        return db
    def decode(self,db,project,key):
        row=db.execute('SELECT body FROM packages WHERE project=? AND id=?',(project,key)).fetchone()
        if row is None:raise LookupError
        blob=row[0]
        raw=self.enc.decrypt(blob[:12],blob[12:],canonical([project,key]))
        obj=json.loads(raw)
        require(canonical(obj)==raw and digest(obj)==key)
        validate(obj)
        return obj
    def read(self,project,key):
        with self.lock,closing(self.db()) as db:
            db.execute('BEGIN')
            self.check_snapshot(db,self.head)
            return self.decode(db,project,key)
    def inspect(self,pin=None):
        with self.lock,closing(self.db()) as db:
            db.execute('BEGIN')
            return self.check_snapshot(db,pin)
    def check_snapshot(self,db,pin):
        require(db.execute('PRAGMA user_version').fetchone()==(7,))
        require(db.execute('SELECT * FROM identity').fetchall()==[(self.pub.public_bytes_raw(),)])
        require(db.execute('PRAGMA integrity_check').fetchall()==[('ok',)])
        require(not db.execute('PRAGMA foreign_key_check').fetchall())
        prev=ROOT
        seen=set()
        for i,row in enumerate(db.execute('SELECT * FROM events ORDER BY seq'),1):
            seq,project,key,actor,stamp,kind,head,sig=row
            require(seq==i and head==digest([prev,*row[:6]]))
            self.pub.verify(sig,bytes.fromhex(head))
            seen.add((project,key))
            prev=head
        require(seen==set(db.execute('SELECT project,id FROM packages')))
        for project,key in seen:self.decode(db,project,key)
        require(pin is None or pin==prev)
        return prev
    def write(self,project,actor,obj,kind='create'):
        validate(obj)
        require(kind in ('create','import') and type(project)==str and type(actor)==str and project and actor)
        key=digest(obj)
        with self.lock,closing(self.db()) as db:
            with db:
                db.execute('BEGIN IMMEDIATE')
                self.check_snapshot(db,self.head)
                last=db.execute('SELECT seq,head FROM events ORDER BY seq DESC LIMIT 1').fetchone() or (0,ROOT)
                require(self.head==last[1])
                if db.execute('SELECT 1 FROM packages WHERE project=? AND id=?',(project,key)).fetchone():
                    self.decode(db,project,key)
                else:
                    nonce=os.urandom(12)
                    blob=nonce+self.enc.encrypt(nonce,canonical(obj),canonical([project,key]))
                    db.execute('INSERT INTO packages VALUES(?,?,?)',(project,key,blob))
                meta=[last[0]+1,project,key,actor,time.time_ns()//1000,kind]
                head=digest([self.head,*meta])
                sig=self.signer.sign(bytes.fromhex(head))
                db.execute('INSERT INTO events VALUES(?,?,?,?,?,?,?,?)',(*meta,head,sig))
            self.head=head
            return dict(id=key,head=head,signature=sig.hex(),previous=last[1],event=meta)
    def events(self,project,start,limit):
        require(0<=start and 1<=limit<=100)
        with self.lock,closing(self.db()) as db:
            db.execute('BEGIN')
            self.check_snapshot(db,self.head)
            return [dict(zip(('seq','id','actor','time_us','kind','head'),row)) for row in
                    db.execute('SELECT seq,id,actor,CAST(stamp AS TEXT),kind,head FROM events WHERE project=? AND seq>? ORDER BY seq LIMIT ?',(project,start,limit))]
    def backup(self,target):
        with self.lock:
            self.inspect(self.head)
            Path(target).touch(mode=0o600,exist_ok=False)
            with closing(self.db()) as src,closing(sqlite3.connect(target)) as dst:src.backup(dst)
            return self.head

validate=verify
