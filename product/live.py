"""Bounded temporary telemetry; no verified vehicle identity or fault diagnosis."""
import hashlib,json,math,os,re,secrets,sqlite3,time
from contextlib import contextmanager
DB=os.getenv("HEALTHCAR_LIVE_DB","/tmp/healthcar-live-v08.sqlite3")
TTL,MAX_SESSIONS,MAX_ROWS,MAX_BODY=1800,30,600,4096
CREATE_WINDOW,MAX_CREATES=60,6
class Rejected(Exception):
    def __init__(self,status,message): self.status,self.message=status,message
def require(ok,message,status="400 Bad Request"):
    if not ok: raise Rejected(status,message)
def digest(token): return hashlib.sha256(token.encode()).hexdigest()
@contextmanager
def connect(path):
    c=sqlite3.connect(path,timeout=3,isolation_level=None)
    try:
        c.execute("PRAGMA foreign_keys=ON")
        c.execute("PRAGMA secure_delete=ON")
        c.execute("CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY,reader TEXT NOT NULL,writer TEXT NOT NULL,kind TEXT NOT NULL,expires REAL NOT NULL,last_t REAL,last_wall REAL,total INTEGER NOT NULL DEFAULT 0)")
        c.execute("CREATE TABLE IF NOT EXISTS samples(sid TEXT NOT NULL,seq INTEGER NOT NULL,t REAL NOT NULL,values_json TEXT NOT NULL,PRIMARY KEY(sid,seq),FOREIGN KEY(sid) REFERENCES sessions(id) ON DELETE CASCADE)")
        c.execute("CREATE TABLE IF NOT EXISTS creation_budget(created REAL NOT NULL)")
        c.execute("BEGIN IMMEDIATE")
        try:
            yield c
            c.execute("COMMIT")
        except BaseException:
            c.execute("ROLLBACK"); raise
    finally: c.close()
def body(env):
    require(env.get("CONTENT_TYPE","").split(";")[0]=="application/json","Expected JSON")
    n=int(env.get("CONTENT_LENGTH","0"))
    require(0<n<=MAX_BODY,"Request size limit","413 Payload Too Large")
    raw=env["wsgi.input"].read(n)
    require(len(raw)==n,"Incomplete body")
    def unique(pairs):
        out={}
        for k,v in pairs:
            require(k not in out,"Duplicate JSON key")
            out[k]=v
        return out
    p=json.loads(raw,object_pairs_hook=unique);require(isinstance(p,dict),"Expected object");return p
def auth(env,expected):
    token=env.get("HTTP_AUTHORIZATION","")
    require(re.fullmatch(r"Bearer [A-Za-z0-9_-]{43}",token) is not None,"Invalid session or key","403 Forbidden")
    require(secrets.compare_digest(digest(token[7:]),expected),"Invalid session or key","403 Forbidden")
def route(env,channels,path,now):
    method=env.get("REQUEST_METHOD");url=env.get("PATH_INFO","")
    require(env.get("HTTP_SEC_FETCH_SITE")!="cross-site","Cross-site browser request rejected","403 Forbidden")
    with connect(path) as c:
        c.execute("DELETE FROM sessions WHERE expires<=?",(now,))
        c.execute("DELETE FROM creation_budget WHERE created<=?",(now-CREATE_WINDOW,))
        if url=="/api/live/sessions" and method=="POST":
            p=body(env)
            require(set(p)=={"kind"} and p["kind"] in ("illustrative","external_unverified"),"Invalid source kind")
            require(c.execute("SELECT count(*) FROM sessions").fetchone()[0]<MAX_SESSIONS,"Session capacity reached","429 Too Many Requests")
            require(c.execute("SELECT count(*) FROM creation_budget").fetchone()[0]<MAX_CREATES,"Shared creation rate limit; retry in one minute","429 Too Many Requests")
            c.execute("INSERT INTO creation_budget VALUES(?)",(now,))
            sid=secrets.token_hex(16);reader=secrets.token_urlsafe(32);writer=secrets.token_urlsafe(32)
            c.execute("INSERT INTO sessions(id,reader,writer,kind,expires) VALUES(?,?,?,?,?)",(sid,digest(reader),digest(writer),p["kind"],now+TTL))
            return "201 Created",{"session_id":sid,"read_key":reader,"write_key":writer,"expires_at":now+TTL,"kind":p["kind"],"max_samples":MAX_ROWS}
        m=re.fullmatch(r"/api/live/sessions/([a-f0-9]{32})(/samples|/credentials)?",url)
        require(m is not None,"Not found","404 Not Found")
        sid,suffix=m.groups()
        s=c.execute("SELECT reader,writer,kind,expires,last_t,last_wall,total FROM sessions WHERE id=?",(sid,)).fetchone()
        require(s is not None,"Session unavailable","404 Not Found")
        reader,writer,kind,expires,last_t,last_wall,total=s
        if method=="POST" and suffix=="/credentials":
            # A session writer is the capability owner; readers cannot rotate.
            # The transaction serializes concurrent writes and key rotation.
            auth(env,writer);p=body(env)
            require(set(p)=={"rotate"} and type(p["rotate"]) is str and p["rotate"] in ("reader","writer","both"),"Invalid credential rotation")
            result={"expires_at":expires,"kind":kind,"rotated":p["rotate"]}
            if p["rotate"] in ("reader","both"):
                key=secrets.token_urlsafe(32)
                c.execute("UPDATE sessions SET reader=? WHERE id=?",(digest(key),sid))
                result["read_key"]=key
            if p["rotate"] in ("writer","both"):
                key=secrets.token_urlsafe(32)
                c.execute("UPDATE sessions SET writer=? WHERE id=?",(digest(key),sid))
                result["write_key"]=key
            return "200 OK",result
        if method=="POST" and suffix=="/samples":
            auth(env,writer);p=body(env)
            require(set(p)=={"t_s","values"} and isinstance(p["values"],dict),"Invalid sample")
            t=p["t_s"];require(type(t) in (float,int) and math.isfinite(t) and 0<=t<=1e9 and (last_t is None or t>last_t),"Timestamp must increase")
            vals=p["values"];require(bool(vals) and set(vals)<=set(channels),"Unknown or empty channels")
            for k,v in vals.items():
                lo,hi=channels[k][2:];require(v is None or (type(v) in (int,float) and math.isfinite(v) and lo<=v<=hi),"Invalid measurement")
            require(total<MAX_ROWS,"Session sample limit","429 Too Many Requests")
            require(last_wall is None or now-last_wall>=0.2,"Maximum five samples per second","429 Too Many Requests")
            c.execute("INSERT INTO samples VALUES(?,?,?,?)",(sid,total+1,t,json.dumps(vals,allow_nan=False)))
            c.execute("UPDATE sessions SET last_t=?,last_wall=?,total=? WHERE id=?",(t,now,total+1,sid))
            return "201 Created",{"accepted":True,"sequence":total+1}
        if method=="GET" and suffix=="/samples":
            auth(env,reader)
            samples=[{"seq":seq,"t_s":t,"values":json.loads(v)} for seq,t,v in c.execute("SELECT seq,t,values_json FROM samples WHERE sid=? ORDER BY seq",(sid,))]
            return "200 OK",{"kind":kind,"expires_at":expires,"samples":samples,"last_received_age_s":None if last_wall is None else max(0,now-last_wall),"trained_model_inference":False,"field_validated":False}
        if method=="DELETE" and suffix is None:
            auth(env,writer);c.execute("DELETE FROM sessions WHERE id=?",(sid,));return "200 OK",{"deleted":True}
        raise Rejected("404 Not Found","Not found")
def live_request(env,channels,db=None,now=None):
    try:return route(env,channels,db or DB,time.time() if now is None else now)
    except Rejected as e:return e.status,{"error":e.message}
    except (ValueError,TypeError,KeyError,OverflowError):return "400 Bad Request",{"error":"Invalid request"}
    except sqlite3.Error:return "503 Service Unavailable",{"error":"Temporary session storage unavailable"}
