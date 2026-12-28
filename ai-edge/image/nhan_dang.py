#!/usr/bin/env python3
"""Pod nhan dang tren edge. Moi image chua MOT model (/app/model.onnx) va chuong trinh nay.
CHE_DO=luong : nap model, bao san sang (/healthz), roi doc luong video tren edge va nhan dang; moi giay gui so dem va so do len cloud-control.
               Video dung thi pod van cho: video sau dung cung model thi khong phai trien khai lai.
CHE_DO=do    : do toc do va RAM cua model tren chinh edge nay, ghi vao model registry roi thoat"""
import time
T0 = time.monotonic()
import ast, collections, json, os, re, signal, sys, threading, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from socketserver import TCPServer
# analyzeduration, probesize nho: mo luong mat 0,6 giay thay vi 2,6 giay
os.environ.update(OPENCV_FFMPEG_CAPTURE_OPTIONS="rtsp_transport;tcp|fflags;nobuffer|flags;low_delay|analyzeduration;200000|probesize;200000", OPENCV_FFMPEG_LOGLEVEL="-8", OPENCV_LOG_LEVEL="ERROR")
import cv2, numpy as np, onnxruntime as ort

E = os.environ.get
HERE = os.path.dirname(os.path.abspath(__file__))
MODEL_ID, FILE, DAU_VAO = E("MODEL_ID", "?"), E("MODEL_FILE", HERE + "/model.onnx"), int(E("DAU_VAO", "640"))
LUONG, EDGE = E("LUONG", ""), E("EDGE", "?")
CLOUD, REGISTRY = E("CLOUD", "http://192.168.74.10:30810"), E("REGISTRY", "http://192.168.74.10:30820")
THREADS, PORT, CONF, IOU = int(E("THREADS", "2")), int(E("PORT", "8091")), float(E("CONF", "0.35")), float(E("IOU", "0.45"))
# chi ve cac lop hay gap tren duong pho; LOP=all thi lay du 80 lop cua COCO
LOP = None if E("LOP") == "all" else {0, 1, 2, 3, 5, 7, 9, 11}
MAU = [(80, 200, 255), (255, 200, 80), (80, 220, 80), (255, 120, 200), (200, 160, 255), (60, 130, 255), (120, 220, 220), (240, 160, 60), (160, 200, 160), (60, 230, 230)]
XUONG = [(5, 7), (7, 9), (6, 8), (8, 10), (5, 6), (5, 11), (6, 12), (11, 12), (11, 13), (13, 15), (12, 14), (14, 16)]
san_sang, CUOI = threading.Event(), {}                          # CUOI: so do giay gan nhat, agent hoi qua /healthz


def log(*a):
    print(time.strftime("%H:%M:%S", time.gmtime(time.time() + 7 * 3600)), *a, flush=True)


def gui(url, d, cho=5):
    r = urllib.request.Request(url, json.dumps(d).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=cho) as f:
        return json.load(f)


# ---------------- do tai nguyen ----------------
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
    return t.user + t.system, int(re.search(r"VmRSS:\s+(\d+)", rd("/proc/self/status"))[1]) / 1024


def do_nut():
    v = list(map(int, rd("/proc/stat").split("\n")[0].split()[1:9]))
    m = {l.split(":")[0]: int(l.split()[1]) for l in rd("/proc/meminfo").splitlines() if ":" in l}
    return sum(v), v[3] + v[4], (m["MemTotal"] - m["MemAvailable"]) / 1024


class TaiNguyen(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True); self.cuoi = {}

    def run(self):
        c0, n0, t0 = do_container(), do_nut(), time.monotonic()
        while True:
            time.sleep(1); c, n, t = do_container(), do_nut(), time.monotonic()
            self.cuoi = {"cpu_container": round((c[0] - c0[0]) / (t - t0) * 100, 1), "ram_container": round(c[1], 1),
                         "cpu_nut": round(100 * (1 - (n[1] - n0[1]) / max(1, n[0] - n0[0])), 1), "ram_nut": round(n[2])}
            c0, n0, t0 = c, n, t


# ---------------- model ----------------
class Model:
    """Doc duoc ba kieu dau ra: YOLOv8/YOLO11 (84 dong), YOLO11-pose (56 dong), YOLO26 (300 x 6, khong can loc trung)."""
    def __init__(self, f, z):
        o = ort.SessionOptions(); o.intra_op_num_threads = THREADS; o.inter_op_num_threads = 1
        self.s = ort.InferenceSession(f, o, providers=["CPUExecutionProvider"]); i = self.s.get_inputs()[0]
        self.inp, self.z = i.name, i.shape[2] if isinstance(i.shape[2], int) else z
        md = self.s.get_modelmeta().custom_metadata_map
        self.ten, self.pose = ast.literal_eval(md.get("names") or "{}"), md.get("task") == "pose"

    def __call__(self, img):
        H, W = img.shape[:2]; z = self.z; r = min(z / H, z / W); nw, nh = round(W * r), round(H * r); top, left = (z - nh) // 2, (z - nw) // 2
        c = np.full((z, z, 3), 114, np.uint8); c[top:top + nh, left:left + nw] = cv2.resize(img, (nw, nh))
        x = np.ascontiguousarray(c[:, :, ::-1].transpose(2, 0, 1)[None], dtype=np.float32) / 255
        t = time.perf_counter(); p = self.s.run(None, {self.inp: x})[0][0]; ms = (time.perf_counter() - t) * 1000
        kp = None
        if p.shape[-1] == 6:                                   # YOLO26: x1 y1 x2 y2 diem lop
            p = p[p[:, 4] >= CONF]; b, cf, cl = p[:, :4], p[:, 4], p[:, 5].astype(int)
        else:
            p = p.T; sc = p[:, 4:5] if self.pose else p[:, 4:]; k = sc.argmax(1); cf = sc[np.arange(len(k)), k]; m = cf >= CONF
            p, cf, cl = p[m], cf[m], k[m]; xy, wh = p[:, :2], p[:, 2:4]; b = np.concatenate([xy - wh / 2, xy + wh / 2], 1)
            if len(b):
                g = np.array(cv2.dnn.NMSBoxesBatched(np.concatenate([b[:, :2], wh], 1).tolist(), cf.tolist(), cl.tolist(), CONF, IOU)).flatten().astype(int)
                p, b, cf, cl = p[g], b[g], cf[g], cl[g]
            if self.pose:
                kp = p[:, 5:].reshape(-1, 17, 3).copy(); kp[:, :, :2] = (kp[:, :, :2] - (left, top)) / r
        b = (b - (left, top, left, top)) / r; ra = []
        for i in range(len(b)):
            if LOP is None or self.pose or int(cl[i]) in LOP:
                x1, y1, x2, y2 = b[i]
                ra.append((int(cl[i]), float(cf[i]), int(max(0, x1)), int(max(0, y1)), int(min(W - 1, x2)), int(min(H - 1, y2)), kp[i] if kp is not None else None))
        return ra, ms

    def dem(self, ds):
        return dict(collections.Counter(self.ten.get(d[0], str(d[0])) for d in ds))

    def ve(self, img, ds, chu):
        F, s = cv2.FONT_HERSHEY_SIMPLEX, max(0.45, img.shape[1] / 1280 * 0.6)
        for c, cf, x1, y1, x2, y2, kp in ds:
            m = MAU[c % len(MAU)]; cv2.rectangle(img, (x1, y1), (x2, y2), m, 2); t = f"{self.ten.get(c, c)} {cf:.2f}"
            (tw, th), _ = cv2.getTextSize(t, F, s, 1); y = max(th + 6, y1)
            cv2.rectangle(img, (x1, y - th - 6), (x1 + tw + 6, y), m, -1); cv2.putText(img, t, (x1 + 3, y - 4), F, s, (20, 20, 20), 1, cv2.LINE_AA)
            for a, b in XUONG if kp is not None else ():
                if kp[a][2] > 0.5 and kp[b][2] > 0.5:
                    cv2.line(img, tuple(map(int, kp[a][:2])), tuple(map(int, kp[b][:2])), (60, 230, 230), 2)
        t = "  ".join([chu] + [f"{k}: {v}" for k, v in sorted(self.dem(ds).items())]); (tw, th), _ = cv2.getTextSize(t, F, s, 1)
        cv2.rectangle(img, (0, 0), (tw + 20, th + 18), (30, 30, 30), -1); cv2.putText(img, t, (10, th + 9), F, s, (255, 255, 255), 1, cv2.LINE_AA)
        return img


# ---------------- doc luong ----------------
class Doc(threading.Thread):
    """Chi giu khung moi nhat: model cham thi bo qua khung cu, nen hinh khong bi tre dan."""
    def __init__(self, nguon, lap=False):
        super().__init__(daemon=True); self.nguon, self.lap, self.cv, self.khung, self.so, self.luc, self.phien = nguon, lap, threading.Condition(), None, 0, 0, 0

    def run(self):
        bao = 0
        while True:
            cap = cv2.VideoCapture(self.nguon, cv2.CAP_FFMPEG, [cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 5000, cv2.CAP_PROP_READ_TIMEOUT_MSEC, 5000])
            fps, t = min(max(cap.get(cv2.CAP_PROP_FPS), 1), 60) if self.lap else 0, time.monotonic(); n = 0
            while cap.isOpened():
                ok, fr = cap.read()
                if not ok:
                    break
                n += 1; self.phien += n == 1                     # moi lan mo duoc luong la mot video moi
                if self.lap:                                   # file mau: phat dung toc do that nhu camera
                    time.sleep(max(0, t + n / fps - time.monotonic()))
                with self.cv:
                    self.khung, self.luc = fr, time.monotonic(); self.so += 1; self.cv.notify_all()
            cap.release()
            if not self.lap:
                if time.monotonic() - bao > 60:
                    log("chua co video o", self.nguon, "- dang cho"); bao = time.monotonic()
                time.sleep(0.3)

    def moi(self, sau, cho=5):
        with self.cv:
            self.cv.wait_for(lambda: self.so > sau, cho)
            return self.khung, self.so, self.luc


# ---------------- gui len cloud, mat mang thi giu lai cac moc quan trong ----------------
class Gui(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True); self.q, self.cv, self.ok = collections.deque(), threading.Condition(), None

    def them(self, loai, **d):
        with self.cv:
            self.q.append({"loai": loai, "edge": EDGE, "model": MODEL_ID, "t": round(time.monotonic() - T0, 3), **d}); self.cv.notify()

    def run(self):
        while True:
            with self.cv:
                self.cv.wait_for(lambda: self.q); d = self.q[0]
            try:
                gui(CLOUD + "/api/bao", {**d, "t_gui": round(time.monotonic() - T0, 3)})
                if self.ok is not True:
                    log("da noi voi cloud-control")
                self.ok = True
                with self.cv:
                    self.q.popleft()
            except Exception as e:
                if self.ok is not False:
                    log("chua gui duoc len cloud-control, van nhan dang tiep:", e)
                self.ok = False
                with self.cv:
                    self.q = collections.deque(x for x in self.q if x["loai"] != "moi_giay")
                time.sleep(3)


# ---------------- trang xem truc tiep: http://<edge>:8091 ----------------
class Xem:
    cv, jpg, nguoi = threading.Condition(), None, 0


class May(ThreadingHTTPServer):
    def server_bind(self):                                     # http.server von hoi DNS ten may o buoc nay, mat mang thi treo hon 10 giay
        TCPServer.server_bind(self); self.server_name, self.server_port = "", self.server_address[1]


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def tra(self, code, body, kieu):
        self.send_response(code); self.send_header("Content-Type", kieu); self.send_header("Content-Length", str(len(body))); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/healthz":                                    # Kubernetes hoi de biet pod san sang, agent hoi de biet khi nao duoc phat video
            return self.tra(200 if san_sang.is_set() else 503, json.dumps({"model": MODEL_ID, "luong": LUONG, "cuoi": CUOI}).encode(), "application/json")
        if p == "/":
            return self.tra(200, f"""<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{MODEL_ID} trên {EDGE}</title><link rel="icon" href="data:,">
<style>body{{margin:0;background:#141816;color:#e6ebe8;font:16px/1.5 system-ui,sans-serif}}main{{max-width:1000px;margin:auto;padding:20px}}img{{width:100%;border-radius:6px;background:#000;min-height:200px}}a{{color:#5fc7a3}}</style>
<main><h1 style="font-size:22px;margin:0 0 4px">Xem trực tiếp trên {EDGE}</h1><p style="margin:0 0 14px">Model đang chạy: {MODEL_ID}. Hình chỉ nằm trên edge, không gửi lên cloud.</p><img src="/xem" alt="Luồng video đã nhận dạng"><p><a href="/anh.jpg" download="{MODEL_ID}.jpg">Tải khung hình hiện tại</a></p></main></html>""".encode(), "text/html; charset=utf-8")
        if p not in ("/xem", "/anh.jpg"):
            return self.tra(404, b"khong co", "text/plain")
        with Xem.cv:
            Xem.nguoi += 1
        try:
            if p == "/anh.jpg":
                with Xem.cv:
                    Xem.jpg = None; ok = Xem.cv.wait_for(lambda: Xem.jpg, 10); j = Xem.jpg
                return self.tra(200, j, "image/jpeg") if ok else self.tra(503, b"chua co hinh", "text/plain")
            self.send_response(200); self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=khung"); self.end_headers(); cu = None
            while True:
                with Xem.cv:
                    Xem.cv.wait_for(lambda: Xem.jpg is not None and Xem.jpg is not cu, 10); cu = Xem.jpg
                if cu:
                    self.wfile.write(b"--khung\r\nContent-Type: image/jpeg\r\nContent-Length: " + str(len(cu)).encode() + b"\r\n\r\n" + cu + b"\r\n")
        except OSError:
            pass
        finally:
            with Xem.cv:
                Xem.nguoi -= 1


def mo_trang():
    while True:
        try:
            May(("0.0.0.0", PORT), H).serve_forever()
        except OSError:                                        # pod cu chua tat han nen con giu cong
            time.sleep(0.5)


# ---------------- hai che do ----------------
def chay_luong():
    g, tn = Gui(), TaiNguyen(); g.start(); tn.start(); g.them("bat_dau")
    threading.Thread(target=mo_trang, daemon=True).start()
    d = Doc(LUONG); d.start()                                  # mo luong song song voi nap model cho nhanh
    m = Model(FILE, DAU_VAO); m(np.zeros((540, 960, 3), np.uint8)); san_sang.set(); g.them("san_sang"); log("SAN SANG", MODEL_ID, "dau vao", m.z)
    so, phien, inf, tre, mx, t1 = 0, 0, [], [], {}, time.monotonic(); fps = 0.0
    while True:
        fr, moi, luc = d.moi(so)
        if moi > so:
            so = moi; ds, ms = m(fr); xong = time.monotonic(); inf.append(ms); tre.append((xong - luc) * 1000)
            for k, v in m.dem(ds).items():
                mx[k] = max(mx.get(k, 0), v)
            if d.phien != phien:
                phien = d.phien; g.them("khung_dau", doi_tuong=m.dem(ds), suy_luan_ms=round(ms, 1)); log("khung dau tien:", m.dem(ds) or "chua thay doi tuong", f"{ms:.0f} ms"); t1, inf, tre, mx = time.monotonic(), [], [], {}
            if Xem.nguoi:
                ok, j = cv2.imencode(".jpg", m.ve(fr.copy(), ds, f"{MODEL_ID} | {EDGE} | {fps:.1f} fps"), [cv2.IMWRITE_JPEG_QUALITY, 80])
                with Xem.cv:
                    Xem.jpg = j.tobytes(); Xem.cv.notify_all()
        t = time.monotonic()
        if phien and t - t1 >= 1:
            n = len(inf); fps = n / (t - t1); sd = {"fps": round(fps, 2), "doi_tuong": mx}; CUOI.clear(); CUOI.update(sd if t - t1 < 3 else {})      # qua 3 giay khong co hinh la video da dung
            g.them("moi_giay", **sd, suy_luan_ms=round(sum(inf) / n, 1) if n else None, tre_ms=round(sum(tre) / n, 1) if n else None, **tn.cuoi)
            inf, tre, mx, t1 = [], [], {}, t


def do_toc_do():
    tn = TaiNguyen(); tn.start(); m = Model(FILE, DAU_VAO); d = Doc(E("MAU", HERE + "/mau.mp4"), lap=True); d.start(); fr, _, _ = d.moi(0, 20)
    if fr is None:
        sys.exit("khong doc duoc video mau")
    het = time.monotonic() + 3
    while time.monotonic() < het:                              # chay am may 3 giay
        m(d.khung)
    inf, tai, t0, t1 = [], [], time.monotonic(), time.monotonic()
    while time.monotonic() - t0 < float(E("GIAY", "20")):
        inf.append(m(d.khung)[1])
        if time.monotonic() - t1 >= 1:
            t1 = time.monotonic(); tai.append(tn.cuoi)
    giay = time.monotonic() - t0; inf.sort(); ram = int(re.search(r"MemTotal:\s+(\d+)", rd("/proc/meminfo"))[1]) / 1048576
    kq = {"edge": EDGE, "cau_hinh": f"{os.cpu_count()} vCPU, {ram:.0f} GB RAM", "cpu_nhan": float(E("CPU_CAP", "0")) or None, "fps": round(len(inf) / giay, 2), "suy_luan_ms": round(sum(inf) / len(inf), 1), "suy_luan_p95_ms": round(inf[int(len(inf) * 0.95)], 1),
          "ram_mb": round(max(x["ram_container"] for x in tai)), "cpu": round(sum(x["cpu_container"] for x in tai) / len(tai)), "khung": len(inf)}
    log("KET QUA", MODEL_ID, json.dumps(kq))
    for _ in range(20):
        try:
            gui(f"{REGISTRY}/api/models/{MODEL_ID}/do", kq); return log("da ghi vao model registry")
        except Exception as e:
            log("chua ghi duoc vao registry:", e); time.sleep(3)
    sys.exit(1)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: os._exit(0))      # tat ngay khi Kubernetes bao dung, khoi cho het thoi gian an han
    do_toc_do() if E("CHE_DO") == "do" else chay_luong()
