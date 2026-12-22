import json, sqlite3
from .config import DB_PATH
SCHEMA='''CREATE TABLE IF NOT EXISTS documents(id TEXT PRIMARY KEY,title TEXT,author TEXT,category TEXT,context TEXT,privacy_mode TEXT,content TEXT,telemetry_json TEXT,updated_at TEXT,consent_accepted INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS certificates(cert_id TEXT PRIMARY KEY,document_id TEXT,created_at TEXT,title TEXT,author TEXT,category TEXT,context TEXT,privacy_mode TEXT,final_text TEXT,text_sha256 TEXT,telemetry_json TEXT,telemetry_sha256 TEXT,snapshots_json TEXT,timeline_json TEXT,total_score INTEGER,verdict_code TEXT,breakdown_json TEXT,flags_json TEXT,metrics_json TEXT,signature TEXT,status TEXT DEFAULT 'ACTIVE');'''

def connect(path=None):
 c=sqlite3.connect(str(path or DB_PATH)); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON'); return c

def init_db(path=None):
 c=connect(path); c.executescript(SCHEMA); c.commit(); c.close()

def get_document(i,path=None):
 c=connect(path); r=c.execute('SELECT * FROM documents WHERE id=?',(i,)).fetchone(); c.close(); return r

def get_certificate(i,path=None):
 c=connect(path); r=c.execute('SELECT * FROM certificates WHERE cert_id=?',(i,)).fetchone(); c.close(); return r

def list_certificates(path=None):
 c=connect(path); r=c.execute('SELECT * FROM certificates ORDER BY created_at DESC').fetchall(); c.close(); return r

def list_documents(path=None):
 c=connect(path); r=c.execute('SELECT * FROM documents ORDER BY updated_at DESC').fetchall(); c.close(); return r
