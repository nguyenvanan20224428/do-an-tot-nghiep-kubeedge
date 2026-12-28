#!/usr/bin/env python3
"""Model registry: so ghi thong tin cua tung model. KHONG chua image; image nam o Model repo (cong 5000).
Hai bang: models = thong tin model, khong doi theo edge;  do_kiem = so do cua tung model tren tung edge.
GET  /api/models            danh sach            GET /api/models/<id>   mot model
PUT  /api/models/<id>       them hoac sua        DELETE /api/models/<id>
POST /api/models/<id>/do    ghi so do cua model tren mot edge: {"edge": "edge2", "fps": ..., "ram_mb": ...}
Du lieu: /data/registry.db (SQLite)"""
import json, os, re, sqlite3, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from socketserver import TCPServer

HERE, DB, PORT = os.path.dirname(os.path.abspath(__file__)), os.environ.get("DB", "/data/registry.db"), int(os.environ.get("PORT", "8080"))
# Bang models. Dong dau la metadata thay yeu cau; cac dong sau de cloud-control co can cu chon. Them cot moi: them vao day la xong
COT = {"id": "TEXT PRIMARY KEY", "muc_dich": "TEXT", "phien_ban": "TEXT", "image": "TEXT", "dung_luong_mb": "REAL", "ten_cau_hinh": "TEXT", "cau_hinh": "TEXT",
       "ten": "TEXT", "dau_vao": "INTEGER", "do_chinh_xac": "REAL", "mAP_uoc": "INTEGER", "cpu_can": "REAL", "fps_uoc": "REAL", "ram_uoc": "REAL", "image_mb": "REAL",
       "cap_nhat": "REAL"}
# Bang do_kiem. cau_hinh: may do co gi; cpu_nhan: so nhan CPU cap cho pod luc do; trien_khai_s: lan trien khai gan nhat mat may giay
DO = {"id": "TEXT", "edge": "TEXT", "cau_hinh": "TEXT", "cpu_nhan": "REAL", "fps": "REAL", "suy_luan_ms": "REAL", "suy_luan_p95_ms": "REAL", "ram_mb": "REAL", "cpu": "REAL", "khung": "INTEGER", "luc": "REAL", "trien_khai_s": "REAL"}
L = threading.RLock()
C = sqlite3.connect(DB, check_same_thread=False); C.row_factory = sqlite3.Row
for ten, cot, them in (("models", COT, ""), ("do_kiem", DO, ", PRIMARY KEY (id, edge)")):
    C.execute(f"CREATE TABLE IF NOT EXISTS {ten} (" + ", ".join(f"{k} {v}" for k, v in cot.items()) + them + ")")
    for k in set(cot) - {r["name"] for r in C.execute(f"PRAGMA table_info({ten})")}:
        C.execute(f"ALTER TABLE {ten} ADD COLUMN {k} {cot[k]}")


def ghi_do(i, edge, d):
    d = {k: v for k, v in d.items() if k in DO and k not in ("id", "edge")}
    with L:
        C.execute("INSERT OR IGNORE INTO do_kiem(id, edge) VALUES(?, ?)", (i, edge))
        if d:
            C.execute("UPDATE do_kiem SET " + ", ".join(f"{k}=?" for k in d) + " WHERE id=? AND edge=?", (*d.values(), i, edge))
        C.commit()


if "do_tren_edge" in {r["name"] for r in C.execute("PRAGMA table_info(models)")}:      # ban v1 de so do chung mot cot: chuyen sang bang do_kiem
    for r in C.execute("SELECT id, do_tren_edge FROM models WHERE do_tren_edge IS NOT NULL").fetchall():
        for edge, d in json.loads(r["do_tren_edge"]).items():
            ghi_do(r["id"], edge, d)
    C.execute("UPDATE models SET do_tren_edge=NULL")
C.commit()


def ra(r):
    d = {k: r[k] for k in COT}; d["do_tren_edge"] = {x["edge"]: {k: x[k] for k in DO if k not in ("id", "edge")} for x in C.execute("SELECT * FROM do_kiem WHERE id=? ORDER BY edge", (r["id"],))}; return d


def lay(i=None):
    with L:
        if i:
            r = C.execute("SELECT * FROM models WHERE id=?", (i,)).fetchone(); return ra(r) if r else None
        return [ra(r) for r in C.execute("SELECT * FROM models ORDER BY muc_dich DESC, ten, dau_vao DESC").fetchall()]


def ghi(i, d):
    d = {k: v for k, v in d.items() if k in COT and k not in ("id", "cap_nhat")}; d["cap_nhat"] = time.time()
    with L:
        C.execute("INSERT OR IGNORE INTO models(id) VALUES(?)", (i,)); C.execute("UPDATE models SET " + ", ".join(f"{k}=?" for k in d) + " WHERE id=?", (*d.values(), i)); C.commit()
    return lay(i)


class May(ThreadingHTTPServer):
    def server_bind(self):                                     # http.server von hoi DNS ten may o buoc nay, mat mang thi treo hon 10 giay
        TCPServer.server_bind(self); self.server_name, self.server_port = "", self.server_address[1]


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def tra(self, code, d, kieu="application/json; charset=utf-8"):
        b = d if isinstance(d, bytes) else json.dumps(d, ensure_ascii=False).encode()
        self.send_response(code); self.send_header("Content-Type", kieu); self.send_header("Content-Length", str(len(b))); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(b)

    def xu_ly(self):
        n = int(self.headers.get("Content-Length") or 0); than = self.rfile.read(n) if n else b"{}"
        p = self.path.split("?")[0]; m = re.fullmatch(r"/api/models/([a-z0-9][a-z0-9.-]{0,60})(/do)?", p)
        try:
            if self.command == "GET" and p == "/":
                with open(HERE + "/trang.html", "rb") as f:
                    return self.tra(200, f.read(), "text/html; charset=utf-8")
            if self.command == "GET" and p == "/healthz":
                return self.tra(200, {"ok": True})
            if self.command == "GET" and p == "/api/models":
                return self.tra(200, lay())
            if not m:
                return self.tra(404, {"loi": "khong co duong dan nay"})
            i, do = m[1], m[2]; cu = lay(i)
            if self.command == "PUT" and not do:
                return self.tra(200, ghi(i, json.loads(than)))
            if not cu:
                return self.tra(404, {"loi": f"registry khong co model {i}"})
            if self.command == "GET" and not do:
                return self.tra(200, cu)
            if self.command == "POST" and do:
                d = json.loads(than); edge = str(d.pop("edge")); print("do", i, edge, d, flush=True)
                ghi_do(i, edge, {**d, "luc": time.time()} if "fps" in d else d)      # chi co trien_khai_s thi khong tinh la mot lan do
                return self.tra(200, lay(i))
            if self.command == "DELETE" and not do:
                with L:
                    C.execute("DELETE FROM models WHERE id=?", (i,)); C.execute("DELETE FROM do_kiem WHERE id=?", (i,)); C.commit()
                return self.tra(200, {"da_xoa": i})
            return self.tra(405, {"loi": "khong ho tro"})
        except (ValueError, KeyError, TypeError) as e:
            return self.tra(400, {"loi": repr(e)})

    do_GET = do_PUT = do_POST = do_DELETE = xu_ly


if __name__ == "__main__":
    print("model registry: cong", PORT, "du lieu", DB, flush=True); May(("0.0.0.0", PORT), H).serve_forever()
