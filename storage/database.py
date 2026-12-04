import sqlite3,json
from pathlib import Path
class Database:
    def __init__(self,path):
        self.path=str(path); Path(self.path).parent.mkdir(parents=True,exist_ok=True); self._init()
    def connect(self): return sqlite3.connect(self.path)
    def _init(self):
        with self.connect() as c:
            c.execute("CREATE TABLE IF NOT EXISTS messages (id TEXT PRIMARY KEY, payload TEXT NOT NULL, extraction TEXT NOT NULL)")
            c.execute("CREATE TABLE IF NOT EXISTS state (id INTEGER PRIMARY KEY CHECK(id=1), payload TEXT NOT NULL)")
            c.execute("CREATE TABLE IF NOT EXISTS traces (id INTEGER PRIMARY KEY AUTOINCREMENT, payload TEXT NOT NULL)")
            c.execute("INSERT OR IGNORE INTO state(id,payload) VALUES(1,?)",(json.dumps({"messages":[],"facts":[],"constraints":[],"conflicts":[],"plan":{},"validation":[],"traces":[],"camps":[]}),))
    def load_state(self):
        with self.connect() as c: row=c.execute("SELECT payload FROM state WHERE id=1").fetchone()
        return json.loads(row[0])
    def save_state(self,state):
        with self.connect() as c: c.execute("UPDATE state SET payload=? WHERE id=1",(json.dumps(state,ensure_ascii=False,default=str),))
    def add_message(self,message,extraction):
        with self.connect() as c:
            c.execute("INSERT OR REPLACE INTO messages(id,payload,extraction) VALUES(?,?,?)",(message["message_id"],json.dumps(message,ensure_ascii=False),json.dumps(extraction,ensure_ascii=False,default=str)))
    def list_messages(self):
        with self.connect() as c: rows=c.execute("SELECT payload,extraction FROM messages ORDER BY rowid").fetchall()
        return [(json.loads(a),json.loads(b)) for a,b in rows]
