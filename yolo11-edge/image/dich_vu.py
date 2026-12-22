#!/usr/bin/env python3
"""Dich vu YOLO11 chay THUONG TRUC tren nut bien.
- Khoi dong: nap mo hinh, chay thu 1 khung hinh, roi moi bao san sang (/healthz = 200).
- Sau do cho video: nguoi dung mo http://<edge>:8090, dua video bat ky vao, nhan lai video da ve khung.
- Video o lai tren edge; len cloud chi co so doi tuong va so do. Mat cloud thi giu lai, co mang gui bu."""
import time
T_START = time.time()
import collections, http.client, json, os, re, shutil, signal, socket, subprocess, threading, urllib.parse, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import cv2, imageio_ffmpeg, numpy as np, onnxruntime as ort
T_IMPORT = time.time()

E = os.environ.get
CLOUD = E("CLOUD", "192.168.74.10:30800")
DATA, HERE, PORT = E("DATA", "/data"), os.path.dirname(os.path.abspath(__file__)), int(E("PORT", "8090"))
MODELS = E("MODEL_DIR", HERE)
THREADS, MAX_W, MAX_MB, GIU = int(E("THREADS", "2")), int(E("MAX_W", "1280")), int(E("MAX_MB", "500")), int(E("GIU", "20"))
CONF, IOU = float(E("CONF", "0.35")), float(E("IOU", "0.45"))
POD, NODE, VER = E("POD_NAME", socket.gethostname()), E("NODE_NAME", "?"), E("PHIEN_BAN", "?")
CLASSES = {0: ("person", (80, 200, 255)), 1: ("bicycle", (255, 200, 80)), 2: ("car", (80, 220, 80)),
           3: ("motorcycle", (255, 120, 200)), 5: ("bus", (60, 130, 255)), 7: ("truck", (240, 160, 60)),
           9: ("traffic light", (60, 230, 230)), 11: ("stop sign", (70, 70, 240))}
JID = r"(\d{8}-\d{6}-\d{3})"
ready, L, wake = threading.Event(), threading.RLock(), threading.Event()
JOBS, now_run = {}, {"id": None}


def log(*a):
    print(time.strftime("%H:%M:%S", time.gmtime(time.time() + 7 * 3600)), *a, flush=True)


# ---------------- gui so lieu len cloud (giu lai va gui bu) ----------------
class Gui(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.q, self.cv, self.ok, self.conn = collections.deque(), threading.Condition(), None, None
        self.stat = collections.defaultdict(lambda: {"rtt": [], "bytes": 0, "goi": 0, "loi": 0})

    def them(self, d, job=None):
        d = {"id": uuid.uuid4().hex, "pod": POD, "node": NODE, "phien_ban": VER, "luc_tao": time.time(), **d}
        with self.cv:
            self.q.append((d, job)); self.cv.notify()

    def goi(self, method, path, body=None):
        """Tra ve (ket qua, RTT ms). Giu mot ket noi HTTP mo san nen RTT khong gom bat tay TCP."""
        for lan in (0, 1):
            moi = self.conn is None
            try:
                if moi:
                    self.conn = http.client.HTTPConnection(CLOUD, timeout=3); self.conn.connect()
                t = time.perf_counter()
                self.conn.request(method, path, body, {"Content-Type": "application/json"})
                r = self.conn.getresponse(); b = r.read()
                ms = (time.perf_counter() - t) * 1000
                if r.status != 200:
                    raise OSError(f"HTTP {r.status}")
                return json.loads(b), ms
            except (OSError, http.client.HTTPException, ValueError):
                if self.conn:
                    self.conn.close()
                self.conn = None
                if moi or lan:
                    raise OSError("khong goi duoc cloud")

    def run(self):
        while True:
            with self.cv:
                while not self.q:
                    self.cv.wait()
                d, job = self.q[0]
            body = json.dumps(d, ensure_ascii=False).encode()
            try:
                _, ms = self.goi("POST", "/api/bao", body)
                if self.ok is not True:
                    log("da ket noi cloud", CLOUD)
                self.ok = True
                with self.cv:
                    self.q.popleft()
                if job:
                    s = self.stat[job]; s["rtt"].append(ms); s["bytes"] += len(body); s["goi"] += 1
            except OSError as e:
                if self.ok is not False:
                    log(f"mat ket noi cloud ({e}); giu so lieu lai de gui bu")
                self.ok = False
                if job:
                    self.stat[job]["loi"] += 1
                with self.cv:   # mau tai nguyen dinh ky thi bo, ket qua va so do thi giu
                    self.q = collections.deque(x for x in self.q if x[0]["type"] != "mau")
                time.sleep(3)

    def lech_gio(self):
        """Dong ho cloud tru dong ho edge (giay), theo cach cua NTP: lay lan do co RTT nho nhat."""
        best = None
        for _ in range(8):
            try:
                a = time.time(); r, ms = self.goi("GET", "/api/gio"); b = time.time()
                if best is None or b - a < best[0]:
                    best = (b - a, r["gio"] - (a + b) / 2)
            except OSError:
                return None
        return round(best[1], 4)


# ---------------- do tai nguyen moi giay ----------------
def rd(p):
    try:
        with open(p) as f:
            return f.read()
    except OSError:
        return ""


def do_container():
    st, mem = rd("/sys/fs/cgroup/cpu.stat"), rd("/sys/fs/cgroup/memory.current").strip()
    if "usage_usec" in st and mem:
        cache = [int(l.split()[1]) for l in rd("/sys/fs/cgroup/memory.stat").splitlines() if l.startswith("inactive_file ")]
        return int(st.split()[1]) / 1e6, (int(mem) - (cache or [0])[0]) / 1048576
    t = os.times()
    return t.user + t.system + t.children_user + t.children_system, int(re.search(r"VmRSS:\s+(\d+)", rd("/proc/self/status"))[1]) / 1024


def do_nut():
    v = list(map(int, rd("/proc/stat").split("\n")[0].split()[1:9]))
    m = {l.split(":")[0]: int(l.split()[1]) for l in rd("/proc/meminfo").splitlines() if ":" in l}
    return sum(v), v[3] + v[4], (m["MemTotal"] - m["MemAvailable"]) / 1024


class Mau(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.cuoi, self.ghi = {}, None      # ghi: danh sach mau cua video dang chay

    def run(self):
        c0, (a0, i0, _), t0 = do_container(), do_nut(), time.time()
        lo, tt0 = [], None
        while True:
            time.sleep(1)
            c1, (a1, i1, nm), t1 = do_container(), do_nut(), time.time()
            m = {"cpu_container": round((c1[0] - c0[0]) / (t1 - t0) * 100, 1), "ram_container": round(c1[1], 1),
                 "cpu_nut": round(100 * (1 - (i1 - i0) / max(1, a1 - a0)), 1), "ram_nut": round(nm)}
            c0, a0, i0, t0, self.cuoi = c1, a1, i1, t1, m
            g = self.ghi
            if g is not None:
                g.append(m)
            tt = "nhan_dien" if g is not None else "cho_video" if ready.is_set() and not now_run["id"] else None
            if tt != tt0:
                lo, tt0 = [], tt; continue       # bo mau nam vat giua hai trang thai
            if tt:
                lo.append(m)
                if len(lo) == 5:
                    gui.them({"type": "mau", "trang_thai": tt, **{k: round(sum(x[k] for x in lo) / 5, 1) for k in m}}); lo = []


gui, mau = Gui(), Mau()


# ---------------- YOLO11 ----------------
class Yolo:
    def __init__(self, size):
        o = ort.SessionOptions(); o.intra_op_num_threads = THREADS; o.inter_op_num_threads = 1
        self.size, self.ten = size, f"yolo11n-{size}"
        self.s = ort.InferenceSession(f"{MODELS}/{self.ten}.onnx", o, providers=["CPUExecutionProvider"])
        self.inp = self.s.get_inputs()[0].name

    def __call__(self, img):
        H, W = img.shape[:2]; z = self.size
        r = min(z / H, z / W); nw, nh = round(W * r), round(H * r); top, left = (z - nh) // 2, (z - nw) // 2
        c = np.full((z, z, 3), 114, np.uint8); c[top:top + nh, left:left + nw] = cv2.resize(img, (nw, nh))
        x = np.ascontiguousarray(c[:, :, ::-1].transpose(2, 0, 1)[None], dtype=np.float32) / 255
        t = time.perf_counter(); p = self.s.run(None, {self.inp: x})[0][0].T; ms = (time.perf_counter() - t) * 1000
        ids = np.array(list(CLASSES)); sc = p[:, 4:][:, ids]; k = sc.argmax(1); cf = sc[np.arange(len(k)), k]
        m = cf >= CONF; out = []
        if m.any():
            b, cf, cl = p[m, :4], cf[m], ids[k[m]]
            box = np.stack([(b[:, 0] - b[:, 2] / 2 - left) / r, (b[:, 1] - b[:, 3] / 2 - top) / r, b[:, 2] / r, b[:, 3] / r], 1)
            for i in np.array(cv2.dnn.NMSBoxesBatched(box.tolist(), cf.tolist(), cl.tolist(), CONF, IOU)).flatten():
                a, d, w, h = box[i]
                out.append((int(cl[i]), float(cf[i]), int(max(0, a)), int(max(0, d)), int(min(W - 1, a + w)), int(min(H - 1, d + h))))
        return out, ms


def ve(img, dets, chu):
    s, n = max(0.45, img.shape[1] / 1280 * 0.6), {}
    F = cv2.FONT_HERSHEY_SIMPLEX
    for c, cf, x1, y1, x2, y2 in dets:
        ten, mau_ = CLASSES[c]; n[ten] = n.get(ten, 0) + 1
        cv2.rectangle(img, (x1, y1), (x2, y2), mau_, 2)
        t = f"{ten} {cf:.2f}"; (tw, th), _ = cv2.getTextSize(t, F, s, 1); y = max(th + 6, y1)
        cv2.rectangle(img, (x1, y - th - 6), (x1 + tw + 6, y), mau_, -1)
        cv2.putText(img, t, (x1 + 3, y - 4), F, s, (20, 20, 20), 1, cv2.LINE_AA)
    t = "  ".join([chu] + [f"{k}: {v}" for k, v in sorted(n.items())]); (tw, th), _ = cv2.getTextSize(t, F, s, 1)
    cv2.rectangle(img, (0, 0), (tw + 20, th + 18), (30, 30, 30), -1)
    cv2.putText(img, t, (10, th + 9), F, s, (255, 255, 255), 1, cv2.LINE_AA)
    return n


def pct(xs, p):
    xs = sorted(xs)
    if not xs:
        return None
    k = (len(xs) - 1) * p / 100; f = int(k)
    return round(xs[f] + (xs[min(f + 1, len(xs) - 1)] - xs[f]) * (k - f), 1)


def tk(xs):
    return {"tb": round(sum(xs) / len(xs), 1) if xs else None, "p50": pct(xs, 50), "p95": pct(xs, 95), "max": round(max(xs), 1) if xs else None}


# ---------------- xu ly tung video ----------------
def p_(j, *a):
    return os.path.join(DATA, j, *a)


def luu(j):
    with L:
        with open(p_(j["id"], "job.tmp"), "w") as f:
            json.dump(j, f, ensure_ascii=False)
        os.replace(p_(j["id"], "job.tmp"), p_(j["id"], "job.json"))


def chay(j, yolo):
    jid = j["id"]; vao, ra = p_(jid, "vao"), p_(jid, "ra.mp4")
    enc = None
    try:
        j["trang_thai"] = "dang_chay"
        cap = cv2.VideoCapture(vao); ok, fr = cap.read()
        if not ok:
            raise ValueError("Không đọc được video: file hỏng hoặc định dạng không hỗ trợ")
        fps = cap.get(cv2.CAP_PROP_FPS); fps = fps if 1 <= fps <= 240 else 25.0
        h0, w0 = fr.shape[:2]; W = min(w0, MAX_W) // 2 * 2; H = round(h0 * W / w0 / 2) * 2
        j["tong_khung"] = max(0, int(cap.get(cv2.CAP_PROP_FRAME_COUNT)))
        gui.them({"type": "bat_dau", "video": jid, "ten": j["ten"], "mo_hinh": yolo.ten}, jid)
        enc = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                                "-r", f"{fps:.4f}", "-i", "-", "-an", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "26", "-threads", "1",
                                "-pix_fmt", "yuv420p", "-movflags", "+faststart", ra], stdin=subprocess.PIPE)
        inf, tong, mx, n, co = [], {}, {}, 0, 0
        gy_n, gy_max, gy_t = 0, {}, time.time()
        rows = mau.ghi = []
        t0 = time.time()
        while ok:
            if (w0, h0) != (W, H):
                fr = cv2.resize(fr, (W, H), interpolation=cv2.INTER_AREA)
            dets, ms = yolo(fr); inf.append(ms); n += 1
            el = time.time() - t0
            dem = ve(fr, dets, f"{yolo.ten} | {NODE} | {n / el if el > 0.5 else 0:.1f} fps")
            enc.stdin.write(fr); co += bool(dem); gy_n += 1
            for k, v in dem.items():
                tong[k] = tong.get(k, 0) + v; mx[k] = max(mx.get(k, 0), v); gy_max[k] = max(gy_max.get(k, 0), v)
            if time.time() - gy_t >= 1:      # moi giay gui ket qua nhan dien len cloud
                gui.them({"type": "ket_qua", "video": jid, "giay_video": round(n / fps, 1), "khung": gy_n, "doi_tuong": gy_max, "suy_luan_ms": round(sum(inf[-gy_n:]) / gy_n, 1)}, jid)
                gy_n, gy_max, gy_t = 0, {}, time.time()
            j["xong_khung"] = n
            ok, fr = cap.read()
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError("Nén video kết quả bị lỗi")
        wall = time.time() - t0; mau.ghi = None
        cot = lambda k: tk([x[k] for x in rows])
        for _ in range(30):                  # cho gui het ket qua cua video nay (toi da 3 giay)
            if not any(x[1] == jid for x in list(gui.q)):
                break
            time.sleep(0.1)
        s = gui.stat[jid]
        j["ket_qua"] = {"video": jid, "ten": j["ten"], "mo_hinh": yolo.ten, "rong": w0, "cao": h0, "rong_ra": W, "cao_ra": H, "video_fps": round(fps, 2),
                        "so_khung": n, "video_giay": round(n / fps, 1), "xu_ly_giay": round(wall, 1), "fps": round(n / wall, 2),
                        "thoi_gian_thuc": round(n / fps / wall, 2), "suy_luan_ms": tk(inf), "cpu_container": cot("cpu_container"), "ram_container": cot("ram_container"),
                        "cpu_nut": cot("cpu_nut"), "ram_nut": cot("ram_nut"), "rtt_ms": tk(s["rtt"]), "so_goi": s["goi"], "lan_loi": s["loi"],
                        "byte_len_cloud": s["bytes"], "byte_video": j["byte"], "byte_ra": os.path.getsize(ra), "khung_co_doi_tuong": co,
                        "doi_tuong": {k: {"nhieu_nhat_1_khung": mx[k], "tb_moi_khung": round(tong[k] / n, 2)} for k in sorted(tong)}}
        j.update(trang_thai="xong", luc_xong=time.time())
        gui.them({"type": "tong_ket", **j["ket_qua"]})
        log(f"xong {jid} {j['ten']}: {n} khung, {j['ket_qua']['fps']} khung/giay, suy luan {j['ket_qua']['suy_luan_ms']['tb']} ms")
    except Exception as e:
        log(f"LOI {jid}: {e!r}")
        j.update(trang_thai="loi", loi=str(e) or repr(e), luc_xong=time.time())
        if enc:
            enc.kill(); enc.wait()
        gui.them({"type": "loi", "video": jid, "ten": j["ten"], "loi": j["loi"]})
    finally:
        mau.ghi = None; gui.stat.pop(jid, None)
        if os.path.exists(vao):
            os.remove(vao)
        luu(j)
        with L:
            for x in sorted(k for k, v in JOBS.items() if v["trang_thai"] in ("xong", "loi"))[:-GIU]:
                shutil.rmtree(p_(x), ignore_errors=True); JOBS.pop(x)


def tho():
    """Luong chinh: nap mo hinh, bao san sang, roi lam lan luot tung video."""
    t = time.time(); yolo = {640: Yolo(640)}; t_model = time.time()
    yolo[640](np.zeros((720, 1280, 3), np.uint8)); t_ready = time.time()
    ready.set()
    log(f"SAN SANG: nap thu vien {T_IMPORT - T_START:.1f}s, nap mo hinh {t_model - t:.1f}s, chay thu {t_ready - t_model:.1f}s")
    lech = gui.lech_gio()
    gui.start()
    gui.them({"type": "san_sang", "t_bat_dau": T_START, "t_thu_vien": T_IMPORT, "t_mo_hinh": t_model, "t_san_sang": t_ready, "lech_gio": lech})
    while True:
        with L:
            cho = sorted(k for k, v in JOBS.items() if v["trang_thai"] == "cho")
        if not cho:
            wake.wait(2); wake.clear(); continue
        j = JOBS[cho[0]]; now_run["id"] = j["id"]
        try:
            if j["size"] not in yolo:
                yolo[j["size"]] = Yolo(j["size"])
            chay(j, yolo[j["size"]])
        finally:
            now_run["id"] = None


# ---------------- trang web ----------------
class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def tra(self, code, body=b"", ctype="application/json"):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        for k, v in (("Content-Type", ctype), ("Content-Length", str(len(body))), ("Cache-Control", "no-store")):
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/healthz":
            return self.tra(200 if ready.is_set() else 503, {"san_sang": ready.is_set()})
        if u.path == "/":
            with open(f"{HERE}/trang.html", "rb") as f:
                return self.tra(200, f.read(), "text/html; charset=utf-8")
        if u.path == "/api/video":
            with L:
                return self.tra(200, {"san_sang": ready.is_set(), "node": NODE, "phien_ban": VER, "cloud": gui.ok, "cho_gui": len(gui.q), "cloud_web": CLOUD,
                                      "tai_nguyen": mau.cuoi, "video": [JOBS[k] for k in sorted(JOBS)]})
        m = re.fullmatch(rf"/ket-qua/{JID}\.mp4", u.path)
        if m and os.path.exists(p_(m[1], "ra.mp4")) and JOBS.get(m[1], {}).get("trang_thai") == "xong":
            return self.file(p_(m[1], "ra.mp4"), f"ket-qua-{m[1]}.mp4" if u.query == "tai" else None)
        self.tra(404, {"loi": "không thấy"})
    do_HEAD = do_GET

    def file(self, p, ten):
        size = os.path.getsize(p); a, b, code = 0, size - 1, 200
        m = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        if m and (m[1] or m[2]):
            code = 206
            a, b = (int(m[1]), min(int(m[2]) if m[2] else b, b)) if m[1] else (max(0, size - int(m[2])), b)
            if a > b:
                return self.tra(416)
        self.send_response(code)
        self.send_header("Content-Type", "video/mp4"); self.send_header("Accept-Ranges", "bytes"); self.send_header("Content-Length", str(b - a + 1))
        if code == 206:
            self.send_header("Content-Range", f"bytes {a}-{b}/{size}")
        if ten:
            self.send_header("Content-Disposition", f'attachment; filename="{ten}"')
        self.end_headers()
        if self.command == "HEAD":
            return
        with open(p, "rb") as f:
            f.seek(a); con = b - a + 1
            while con > 0 and (c := f.read(min(con, 1 << 20))):
                self.wfile.write(c); con -= len(c)

    def do_POST(self):
        u = urllib.parse.urlparse(self.path); q = dict(urllib.parse.parse_qsl(u.query)); n = int(self.headers.get("Content-Length", 0))
        if u.path != "/api/video":
            self.close_connection = True; return self.tra(404, {"loi": "không thấy"})
        loi = "YOLO chưa sẵn sàng" if not ready.is_set() else f"Video phải nhỏ hơn {MAX_MB} MB" if not 0 < n <= MAX_MB * 10**6 else \
            "edge gần hết đĩa" if shutil.disk_usage(DATA).free < 2 * n + 300 * 10**6 else None
        if loi:
            self.close_connection = True; return self.tra(400, {"loi": loi})
        with L:
            while True:
                t = time.time(); jid = time.strftime("%Y%m%d-%H%M%S", time.gmtime(t + 7 * 3600)) + f"-{int(t * 1000) % 1000:03d}"
                if not os.path.exists(p_(jid)):
                    break
                time.sleep(0.002)
            os.makedirs(p_(jid))
        try:
            con = n
            with open(p_(jid, "vao"), "wb") as f:
                while con > 0:
                    b = self.rfile.read(min(con, 1 << 20))
                    if not b:
                        raise ConnectionError
                    f.write(b); con -= len(b)
        except OSError:
            shutil.rmtree(p_(jid), ignore_errors=True); self.close_connection = True; return
        j = {"id": jid, "ten": q.get("ten", "video")[:120], "size": 320 if q.get("size") == "320" else 640, "byte": n, "luc_nhan": time.time(), "trang_thai": "cho"}
        with L:
            JOBS[jid] = j; luu(j)
        wake.set(); self.tra(201, j)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *a: os._exit(0))   # PID 1 mac dinh bo qua SIGTERM: thoat ngay de cap nhat nhanh
    os.makedirs(DATA, exist_ok=True); cv2.setNumThreads(THREADS)
    for d in os.listdir(DATA):
        if re.fullmatch(JID, d):
            try:
                with open(p_(d, "job.json")) as f:
                    j = json.load(f)
                if j["trang_thai"] == "dang_chay":
                    j["trang_thai"] = "cho"
                if j["trang_thai"] == "cho" and not os.path.exists(p_(d, "vao")):
                    raise ValueError
                JOBS[d] = j
            except (OSError, ValueError, KeyError):
                shutil.rmtree(p_(d), ignore_errors=True)
    log(f"YOLO11 {VER} tren {NODE}, cong {PORT}")
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    mau.start()
    tho()
