"""One event per accepted POST, including duplicate submissions."""
from contextlib import closing
import json
import sqlite3
import sys
from frontier import digest, encode
from replay import verify

ROOT='0'*64


def initialize(db, *, allow_legacy=False):
    version=db.execute('PRAGMA user_version').fetchone()[0]
    tables={row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    required={'audits','events'}
    if version not in (0,2) or (version==2 and not required<=tables):
        raise ValueError('missing tables or unsupported version')
    migrate='audits' in tables and 'events' not in tables
    if migrate and not allow_legacy:
        raise ValueError('unversioned archive needs explicit legacy migration')
    if 'events' in tables and 'audits' not in tables:
        raise ValueError('missing audits')
    if not db.in_transaction:
        db.execute('BEGIN IMMEDIATE')
    db.execute('CREATE TABLE IF NOT EXISTS audits(id TEXT PRIMARY KEY, body BLOB NOT NULL)')
    db.execute('CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY, audit TEXT NOT NULL, kind TEXT NOT NULL, head TEXT NOT NULL)')
    if migrate:
        for key, in db.execute('SELECT id FROM audits ORDER BY rowid'):
            read(db,key)
            append(db,key,'legacy')
    export(db)
    db.execute('PRAGMA user_version=2')


def read(db,key):
    row=db.execute('SELECT body FROM audits WHERE id=?',(key,)).fetchone()
    if row is None:
        raise LookupError
    obj=json.loads(row[0])
    if digest(obj)!=key or row[0]!=encode(obj) or set(obj)!={'archive','proof'}:
        raise ValueError('integrity')
    verify(obj['archive'],obj['proof'])
    return obj


def append(db,key,kind):
    seq,prev=db.execute('SELECT seq,head FROM events ORDER BY seq DESC LIMIT 1').fetchone() or (0,ROOT)
    head=digest([seq+1,prev,key,kind])
    db.execute('INSERT INTO events VALUES (?,?,?,?)',(seq+1,key,kind,head))
    return head


def export(db):
    events=[]
    objects={}
    prev=ROOT
    for seq,key,kind,head in db.execute('SELECT * FROM events ORDER BY seq'):
        if seq!=len(events)+1 or kind not in ('legacy','create','import') or head!=digest([seq,prev,key,kind]):
            raise ValueError('history')
        if key not in objects:
            objects[key]=read(db,key)
        events.append([seq,key,kind,head])
        prev=head
    if len(objects)!=db.execute('SELECT count(*) FROM audits').fetchone()[0]:
        raise ValueError('orphan audit')
    return dict(events=events,objects=objects,head=prev)


def restore(path,data,pinned):
    with closing(sqlite3.connect(path)) as db, db:
        initialize(db)
        # Preserve a validated empty schema even if the following import rolls back.
        db.commit()
        db.execute("BEGIN IMMEDIATE")
        if export(db)['events']:
            raise ValueError('destination must be empty')
        for key,obj in data['objects'].items():
            db.execute('INSERT INTO audits VALUES (?,?)',(key,encode(obj)))
        db.executemany('INSERT INTO events VALUES (?,?,?,?)',data['events'])
        actual=export(db)
        if actual['head']!=pinned or encode(actual)!=encode(data):
            raise ValueError('checkpoint')


if __name__=='__main__':
    restore(sys.argv[1],json.load(sys.stdin),sys.argv[2])
