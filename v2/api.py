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


from history import read, append, export, initialize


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
            kind = 'import' if 'proof' in obj else 'create'
            if 'proof' not in obj:
                obj['proof'] = solve(obj['archive'])
            verify(obj['archive'],obj['proof'])
            key = digest(obj)
        except (ValueError,RecursionError):
            return self.reply(400,{'error':'invalid archive or proof'})
        try:
            with closing(sqlite3.connect(self.server.path)) as db, db:
                db.execute("BEGIN IMMEDIATE")
                export(db)
                new = db.execute('INSERT OR IGNORE INTO audits VALUES (?,?)',
                                 (key,encode(obj))).rowcount
                if not new:
                    read(db,key)
                head = append(db,key,kind)
        except (LookupError,ValueError,TypeError,RecursionError,sqlite3.Error):
            return self.reply(500,{'error':'storage integrity'})
        self.reply(201 if new else 200,{'id':key,'head':head})

    def do_GET(self):
        if self.path in ("/","/check.js","/view.js"):
            from pathlib import Path
            body=Path(__file__).with_name(self.path[1:] or "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type",("text/html" if self.path=="/" else "text/javascript")+"; charset=utf-8")
            self.send_header("Content-Length",str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path=='/history':
            try:
                with closing(sqlite3.connect(self.server.path)) as db:
                    db.execute('BEGIN')
                    data=export(db)
            except (ValueError,LookupError,TypeError,RecursionError,sqlite3.Error):
                return self.reply(500,{'error':'history integrity'})
            return self.reply(200,data)
        match = re.fullmatch('/audits/([a-f0-9]{64})(/conflicts)?',self.path)
        if not match:
            return self.reply(404,{})
        try:
            with closing(sqlite3.connect(self.server.path)) as db:
                obj = read(db,match[1])
        except LookupError:
            return self.reply(404,{})
        except (LookupError,ValueError,TypeError,RecursionError,sqlite3.Error):
            return self.reply(500,{'error':'storage integrity'})
        self.reply(200,obj['proof']['conflicts'] if match[2] else obj)


def server(path,port=0,*,allow_legacy=False):
    with closing(sqlite3.connect(path)) as db, db:
        initialize(db,allow_legacy=allow_legacy)
    http = HTTPServer(('127.0.0.1',port),Handler)
    http.path = path
    return http


if __name__=='__main__':
    with server(sys.argv[1],8080,allow_legacy=sys.argv[2:]==["--migrate-legacy"]) as http:
        http.serve_forever()
