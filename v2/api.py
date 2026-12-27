"""Loopback-only research service. Only synthetic archives should be stored."""
import json
import re
import sqlite3
import sys
from contextlib import closing
from http.server import BaseHTTPRequestHandler, HTTPServer
from frontier import solve, encode, digest
from replay import verify


def unique(items):
    data = dict(items)
    if len(data)!=len(items):
        raise ValueError('duplicate field')
    return data


def read(db, key):
    row = db.execute('SELECT body FROM audits WHERE id=?',(key,)).fetchone()
    if row is None:
        raise LookupError
    obj = json.loads(row[0],object_pairs_hook=unique)
    if digest(obj)!=key or row[0]!=encode(obj):
        raise ValueError('integrity')
    verify(obj['archive'],obj['proof'])
    return obj


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, obj):
        body = encode(obj)
        self.send_response(status)
        self.send_header('Content-Type','application/json')
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path!='/audits':
            return self.reply(404,{})
        if self.headers.get_content_type()!='application/json':
            return self.reply(415,{})
        try:
            length = int(self.headers.get('Content-Length','0'))
            if not 0<length<=65536 or 'Transfer-Encoding' in self.headers:
                raise ValueError
            obj = json.loads(self.rfile.read(length),object_pairs_hook=unique)
            if type(obj)!=dict or set(obj) not in ({'archive'},{'archive','proof'}):
                raise ValueError
            if 'proof' not in obj:
                obj['proof'] = solve(obj['archive'])
            verify(obj['archive'],obj['proof'])
            key = digest(obj)
        except (ValueError,RecursionError):
            return self.reply(400,{'error':'invalid archive or proof'})
        try:
            with closing(sqlite3.connect(self.server.path)) as db, db:
                new = db.execute('INSERT OR IGNORE INTO audits VALUES (?,?)',
                                 (key,encode(obj))).rowcount
                if not new:
                    read(db,key)
        except (ValueError,TypeError,RecursionError,sqlite3.Error):
            return self.reply(500,{'error':'storage integrity'})
        self.reply(201 if new else 200,{'id':key})

    def do_GET(self):
        match = re.fullmatch('/audits/([a-f0-9]{64})(/conflicts)?',self.path)
        if not match:
            return self.reply(404,{})
        try:
            with closing(sqlite3.connect(self.server.path)) as db:
                obj = read(db,match[1])
        except LookupError:
            return self.reply(404,{})
        except (ValueError,TypeError,RecursionError,sqlite3.Error):
            return self.reply(500,{'error':'storage integrity'})
        self.reply(200,obj['proof']['conflicts'] if match[2] else obj)


def server(path,port=0):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS audits(id TEXT PRIMARY KEY, body BLOB NOT NULL)')
    http = HTTPServer(('127.0.0.1',port),Handler)
    http.path = path
    return http


if __name__=='__main__':
    with server(sys.argv[1],8080) as http:
        http.serve_forever()
