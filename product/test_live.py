import io,json,tempfile,unittest,sqlite3
from pathlib import Path
from live import live_request
from app import CHANNELS,application
class LiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.db=str(Path(self.tmp.name)/"test.sqlite")
    def tearDown(self):self.tmp.cleanup()
    def call(self,path,method="GET",p=None,key=None,now=1000):
        raw=json.dumps(p).encode() if p is not None else b""
        env={"PATH_INFO":path,"REQUEST_METHOD":method,"CONTENT_TYPE":"application/json","CONTENT_LENGTH":str(len(raw)),"wsgi.input":io.BytesIO(raw)}
        if key:env["HTTP_AUTHORIZATION"]="Bearer "+key
        return live_request(env,CHANNELS,self.db,now)
    def create(self,now=1000):
        code,s=self.call("/api/live/sessions","POST",{"kind":"illustrative"},now=now);self.assertEqual(code,"201 Created");return s
    def test_isolation(self):
        a,b=self.create(),self.create();path="/api/live/sessions/"+a["session_id"]+"/samples";p={"t_s":0,"values":{"battery_v":370,"coolant_temp_c":None}}
        self.assertEqual(self.call(path,"POST",p,a["read_key"])[0],"403 Forbidden")
        self.assertEqual(self.call(path,"POST",p,a["write_key"])[0],"201 Created")
        self.assertEqual(self.call(path,key=b["read_key"])[0],"403 Forbidden")
        self.assertEqual(self.call(path,key=a["write_key"])[0],"403 Forbidden")
        self.assertEqual(self.call(path,key=a["read_key"])[1]["samples"][0]["values"],p["values"])
    def test_clock_rate(self):
        s=self.create();path="/api/live/sessions/"+s["session_id"]+"/samples"
        def post(t,n):return self.call(path,"POST",{"t_s":t,"values":{"battery_v":370}},s["write_key"],n)[0]
        self.assertEqual(post(0,1000),"201 Created");self.assertEqual(post(1,1000.1),"429 Too Many Requests");self.assertEqual(post(0,1001),"400 Bad Request");self.assertEqual(post(1,1001),"201 Created")
    def test_expiry_delete(self):
        s=self.create();path="/api/live/sessions/"+s["session_id"]
        self.assertEqual(self.call(path,"DELETE",key=s["read_key"])[0],"403 Forbidden")
        self.assertEqual(self.call(path,"DELETE",key=s["write_key"])[0],"200 OK")
        self.assertEqual(self.call(path+"/samples",key=s["read_key"])[0],"404 Not Found")
        s=self.create();self.assertEqual(self.call("/api/live/sessions/"+s["session_id"]+"/samples",key=s["read_key"],now=2800)[0],"404 Not Found")
    def test_invalid_channels(self):
        s=self.create();path="/api/live/sessions/"+s["session_id"]+"/samples"
        for v in ({"vin":"x"},{"battery_v":True},{"battery_v":99999},{}):self.assertEqual(self.call(path,"POST",{"t_s":0,"values":v},s["write_key"])[0],"400 Bad Request")
    def test_cap(self):
        for i in range(30):self.create(now=1000+61*(i//6))
        self.assertEqual(self.call("/api/live/sessions","POST",{"kind":"illustrative"},now=1400)[0],"429 Too Many Requests")
    def test_creation_budget(self):
        for _ in range(6):self.create()
        self.assertEqual(self.call("/api/live/sessions","POST",{"kind":"illustrative"})[0],"429 Too Many Requests")
        self.create(now=1061)
    def test_cross_site_and_duplicate_json(self):
        raw=b'{"kind":"illustrative","kind":"external_unverified"}'
        env={"PATH_INFO":"/api/live/sessions","REQUEST_METHOD":"POST","CONTENT_TYPE":"application/json","CONTENT_LENGTH":str(len(raw)),"wsgi.input":io.BytesIO(raw)}
        self.assertEqual(live_request(env,CHANNELS,self.db,1000)[0],"400 Bad Request")
        env["HTTP_SEC_FETCH_SITE"]="cross-site"
        self.assertEqual(live_request(env,CHANNELS,self.db,1000)[0],"403 Forbidden")
    def test_freshness(self):
        s=self.create();path="/api/live/sessions/"+s["session_id"]+"/samples"
        self.assertIsNone(self.call(path,key=s["read_key"])[1]["last_received_age_s"])
        self.call(path,"POST",{"t_s":0,"values":{"battery_v":370}},s["write_key"])
        self.assertEqual(self.call(path,key=s["read_key"],now=1012)[1]["last_received_age_s"],12)
    def test_hashed_keys(self):
        s=self.create()
        with sqlite3.connect(self.db) as c:r,w=c.execute("SELECT reader,writer FROM sessions").fetchone()
        self.assertNotEqual(r,s["read_key"]);self.assertNotEqual(w,s["write_key"]);self.assertEqual(len(r),64)
    def test_page(self):
        status=[];body=b"".join(application({"PATH_INFO":"/live","REQUEST_METHOD":"GET"},lambda s,h:status.append(s)))
        self.assertEqual(status,["200 OK"]);self.assertIn(b"Unverified measurements only",body)
    def test_rotate_reader_preserves_history_and_writer(self):
        s=self.create();path="/api/live/sessions/"+s["session_id"]
        p={"t_s":0,"values":{"battery_v":370}}
        self.assertEqual(self.call(path+"/samples","POST",p,s["write_key"])[0],"201 Created")
        code,new=self.call(path+"/credentials","POST",{"rotate":"reader"},s["write_key"],1001)
        self.assertEqual(code,"200 OK");self.assertNotIn("write_key",new)
        self.assertEqual(new["expires_at"],s["expires_at"])
        self.assertEqual(self.call(path+"/samples",key=s["read_key"],now=1001)[0],"403 Forbidden")
        self.assertEqual(self.call(path+"/samples",key=new["read_key"],now=1001)[1]["samples"][0]["values"],p["values"])
        self.assertEqual(self.call(path+"/samples","POST",{"t_s":1,"values":{"battery_v":371}},s["write_key"],1001)[0],"201 Created")
    def test_rotate_writer_revokes_mutation_capability(self):
        s=self.create();path="/api/live/sessions/"+s["session_id"]
        code,new=self.call(path+"/credentials","POST",{"rotate":"writer"},s["write_key"])
        self.assertEqual(code,"200 OK");self.assertNotIn("read_key",new)
        p={"t_s":0,"values":{"battery_v":370}}
        for suffix,method,body in (("/samples","POST",p),("/credentials","POST",{"rotate":"both"}),("","DELETE",None)):
            self.assertEqual(self.call(path+suffix,method,body,s["write_key"])[0],"403 Forbidden")
        self.assertEqual(self.call(path+"/samples","POST",p,new["write_key"])[0],"201 Created")
        self.assertEqual(self.call(path+"/samples",key=s["read_key"])[1]["samples"][0]["seq"],1)
    def test_rotate_both_and_cross_session_isolation(self):
        a,b=self.create(),self.create();path="/api/live/sessions/"+a["session_id"]
        for key in (a["read_key"],b["write_key"],b["read_key"],None):
            self.assertEqual(self.call(path+"/credentials","POST",{"rotate":"both"},key)[0],"403 Forbidden")
        code,new=self.call(path+"/credentials","POST",{"rotate":"both"},a["write_key"])
        self.assertEqual(code,"200 OK")
        self.assertEqual(self.call(path+"/samples",key=a["read_key"])[0],"403 Forbidden")
        self.assertEqual(self.call(path,"DELETE",key=a["write_key"])[0],"403 Forbidden")
        self.assertEqual(self.call(path+"/samples",key=new["read_key"])[0],"200 OK")
        self.assertEqual(self.call("/api/live/sessions/"+b["session_id"]+"/samples",key=b["read_key"])[0],"200 OK")
        self.assertEqual(self.call("/api/live/sessions/"+b["session_id"]+"/samples",key=new["read_key"])[0],"403 Forbidden")
    def test_rotation_rejects_invalid_and_expired_requests(self):
        s=self.create();path="/api/live/sessions/"+s["session_id"]
        for p in ({},{"rotate":"all"},{"rotate":[]},{"rotate":"both","expires":9999}):
            self.assertEqual(self.call(path+"/credentials","POST",p,s["write_key"])[0],"400 Bad Request")
        self.assertEqual(self.call(path+"/samples",key=s["read_key"])[0],"200 OK")
        self.assertEqual(self.call(path+"/credentials","POST",{"rotate":"both"},s["write_key"],2800)[0],"404 Not Found")
    def test_rotation_stores_only_hashes_and_preserves_budget(self):
        s=self.create();path="/api/live/sessions/"+s["session_id"]
        self.call(path+"/samples","POST",{"t_s":5,"values":{"battery_v":370}},s["write_key"])
        code,new=self.call(path+"/credentials","POST",{"rotate":"both"},s["write_key"],1000.1)
        self.assertEqual(code,"200 OK")
        from live import digest
        with sqlite3.connect(self.db) as c:
            self.assertEqual(c.execute("SELECT reader,writer,total,last_t,expires FROM sessions").fetchone(),(digest(new["read_key"]),digest(new["write_key"]),1,5,s["expires_at"]))
        self.assertEqual(self.call(path+"/samples","POST",{"t_s":6,"values":{"battery_v":370}},new["write_key"],1000.1)[0],"429 Too Many Requests")
        self.assertEqual(self.call(path+"/samples","POST",{"t_s":5,"values":{"battery_v":370}},new["write_key"],1001)[0],"400 Bad Request")
