#!/usr/bin/env python3
"""Agent tren edge. Co hai duong dua video vao:
1. Cong 8090: trang tai video len edge. Pod san sang roi agent moi phat video, phat lap cho toi khi bam Dung.
2. Cong 8554: camera gui luong RTSP. Hinh den lien tuc nen khong cho duoc: hinh den truoc luc pod san sang thi bo qua.
Co video moi:
- Pod dang co tren edge van la lua chon tot nhat -> dung ngay, khong hoi cloud, chi bao lai sau de ghi so.
- Chua co, hoac video can model khac            -> xin cloud mot model, cho pod san sang.
- Can hoi ma khong goi duoc cloud               -> pod dang co kip toc do thi dung tam.
Het video: giu pod them GIU giay cho video sau, qua han moi bao cloud go.
MediaMTX goi lai chinh file nay khi luong camera den hoac het:  agent.py den | het"""
import time
T0 = time.monotonic()
import collections, glob, json, os, re, shutil, signal, socket, subprocess, sys, threading, urllib.error, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from socketserver import TCPServer

E = os.environ.get
HERE = os.path.dirname(os.path.abspath(__file__))
CLOUD, EDGE, NOI_BO = E("CLOUD", "http://192.168.74.10:30810"), E("EDGE", "?"), int(E("CONG_NOI_BO", "8555"))
CHO, FPS = float(E("CHO_QUAY_LAI", "10")), float(E("FPS_MAC_DINH", "4"))
WEB, KHO, TAI_LEN, TOI_DA = int(E("CONG_WEB", "8090")), E("KHO_VIDEO", "/video"), "tai-len", 300      # video dai hon 300 giay thi chi dung 300 giay dau
GIU = float(E("GIU_MODEL", "600"))
L, SONG, TAI = threading.RLock(), {}, {"cpu": None, "ram": 0}


def log(*a):
    print(time.strftime("%H:%M:%S", time.gmtime(time.time() + 7 * 3600)), *a, flush=True)


def post(url, d=None, cho=10):                                  # khong co d thi la GET
    r = urllib.request.Request(url, d and json.dumps(d).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=cho) as f:
        return json.load(f)


def hoi_pod():
    """Pod nhan dang tren chinh may nay: dang chay model gi, so do giay gan nhat. None neu chua san sang."""
    try:
        with urllib.request.urlopen("http://127.0.0.1:8091/healthz", timeout=2) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def do_tai():
    """CPU, RAM con trong cua ca nut, trung binh khoang 3 giay gan nhat."""
    def cpu():
        with open("/proc/stat") as f:
            v = list(map(int, f.readline().split()[1:9]))
        return sum(v), v[3] + v[4]
    ls = [cpu()]
    while True:
        time.sleep(1); ls = (ls + [cpu()])[-4:]; (a0, i0), (a1, i1) = ls[0], ls[-1]
        with open("/proc/meminfo") as f:
            m = {l.split(":")[0]: int(l.split()[1]) for l in f if ":" in l}
        TAI.update(cpu=round(os.cpu_count() * (i1 - i0) / max(1, a1 - a0), 2), ram=round(m["MemAvailable"] / 1024))


# ---------------- goi cloud ----------------
NOI = {"luc": -99, "ok": False}


def noi_duoc(cu=0):
    """Goi duoc cloud khong. Thu mo cong, 3 giay khong duoc la biet, khoi treo cho lau. cu: lay lai ket qua cua may giay truoc cung duoc."""
    if time.monotonic() - NOI["luc"] > cu:
        u = urllib.parse.urlsplit(CLOUD)
        try:
            socket.create_connection((u.hostname, u.port), timeout=3).close(); NOI["ok"] = True
        except OSError:
            NOI["ok"] = False
        NOI["luc"] = time.monotonic()
    return NOI["ok"]


def hoi(luong, phien):
    """Yeu cau nay tren cloud dang toi dau."""
    return post(f"{CLOUD}/api/yeu-cau?edge={EDGE}&luong={luong}&phien={phien}", cho=3)


def tu_buoc_1(t0):
    """So mili giay tu buoc 1 (edge co luong video) toi luc nay."""
    return round((time.monotonic() - t0) * 1000)


def xin(luong, phien, md, fps, t0, con, cb=None):
    """Xin cloud mot model, hoi toi khi co. con(): video nay con can khong. t0: luc edge co luong (buoc 1). cb: so giay cac viec chuan bi, chi co khi tai file len.
    Tra ve (model, "cloud"); (model, "tam") neu khong goi duoc cloud ma pod dang co kip toc do; None neu thoi khong can nua."""
    lan, ly_do = 0, None
    while con():
        if TAI["cpu"] is None:
            time.sleep(0.1); continue
        d = {"edge": EDGE, "luong": luong, "muc_dich": md, "fps_can": fps, "cpu_tong": os.cpu_count(), "cpu_trong": TAI["cpu"], "ram_trong_mb": TAI["ram"],
             "phien": phien, "chuan_bi": cb}
        nghi, loi = 3, None
        if not noi_duoc():
            m = SAN.hop(luong, md, fps, tam=True)
            if m:
                return m, "tam"
            loi = "khong noi duoc"
        else:
            try:
                r = post(CLOUD + "/api/yeu-cau", {**d, "cho_ms": tu_buoc_1(t0)}, 30)
                if r.get("model"):
                    log(f"cloud chon {r['model']} ({r['image']}) cho {luong}"); SAN.nho(r); return r["model"], "cloud"
                nghi = r["hoi_lai"]
                if r.get("ly_do") != ly_do:
                    ly_do = r.get("ly_do"); log(f"cloud bao khong co model cho {luong}: {ly_do}. {nghi} giay nua hoi lai")
            except urllib.error.HTTPError as e:
                loi = f"HTTP {e.code} {e.read()[:200].decode(errors='replace')}"
                if e.code == 400:
                    log("cloud khong nhan yeu cau:", loi); return None
            except Exception as e:
                loi = repr(e)
        lan = lan + 1 if loi else 0
        if lan % 5 == 1:
            log("chua hoi duoc cloud-control, se thu lai:", loi)
        het = time.monotonic() + nghi
        while con() and time.monotonic() < het:
            time.sleep(0.3)


# ---------------- model co san tren edge ----------------
class CoSan:
    """Nho cau tra loi gan nhat cua cloud: model nao, muc dich gi, la lua chon tot nhat cho video can tren `tu` va khong qua `den` khung/giay.
    Ghi ra file de agent hay ca may khoi dong lai, mat noi voi cloud, van dung duoc pod dang co."""
    FILE = KHO + "/co-san.json"

    def __init__(self):
        try:
            with open(self.FILE) as f:
                self.c = json.load(f)
        except (OSError, ValueError):
            self.c = None

    def nho(self, r):
        self.c = {k: r[k] for k in ("model", "muc_dich", "tu", "den")}
        with open(self.FILE + ".tam", "w") as f:
            json.dump(self.c, f)
        os.replace(self.FILE + ".tam", self.FILE)

    def quen(self):
        self.c = None
        if os.path.exists(self.FILE):
            os.remove(self.FILE)

    def hop(self, luong, md, fps, tam=False):
        """Pod dang chay tren may nay co hop voi video moi khong, hop thi tra ve ten model. tam: chi can dung muc dich va kip toc do, co the khong phai model chinh xac nhat."""
        c, p = self.c, hoi_pod() or {}
        if c and p.get("model") == c["model"] and p.get("luong", "").endswith("/" + luong) and c["muc_dich"] == md and (tam or fps > c["tu"]) and fps <= c["den"]:
            return c["model"]


SAN, SO = CoSan(), collections.deque()


def ghi_so():
    """Edge tu dung pod co san thi bao cloud sau, cho cloud ghi so. Mat noi thi giu lai, co mang gui bu."""
    while True:
        if not SO or not noi_duoc(5):
            time.sleep(0.2 if not SO else 3); continue
        d = SO[0]
        try:
            r = post(CLOUD + "/api/tu-dung", {**{k: v for k, v in d.items() if k not in ("con", "luc")}, "edge": EDGE, "da": round(time.monotonic() - d["luc"], 3), "con": bool(d["con"]())}, 10)
            if SAN.c and SAN.c["model"] == r["model"]:
                SAN.nho(r)                                     # registry vua co model tot hon thi khoang nay hep lai, video sau se hoi cloud
        except urllib.error.HTTPError as e:
            log("cloud khong ghi so:", e.code, e.read()[:200].decode(errors="replace"))
            if e.code >= 500:
                time.sleep(5); continue
        except Exception as e:
            log("chua bao duoc cloud:", repr(e)); time.sleep(5); continue
        SO.popleft()


def giu_model():
    """Het video thi giu pod them GIU giay, qua han thi bao cloud go cho nhe may. Agent moi bat ma khong ro pod nao dang chay thi go sau CHO giay."""
    moc, xong = time.monotonic(), False
    while True:
        time.sleep(1); ban = bool(SONG) or V.dang_lam()
        if ban:
            moc, xong = time.monotonic(), False
        con = (GIU if SAN.c else CHO) - (time.monotonic() - moc); V.con_giu = None if ban or xong else max(0, con)
        if not ban and not xong and con <= 0:
            xong = V.go()
            if not xong:
                time.sleep(5)


def camera(luong, phien, q, t0):
    """Phuc vu mot luong camera. Moi 5 giay xem pod con do khong; mat han thi hoi cloud, cloud khong con giu yeu cau nay thi xin lai."""
    con = lambda: SONG.get(luong, {}).get("phien") == phien; md, fps = q.get("muc_dich", "doi-tuong"), FPS
    try:
        fps = float(q.get("fps") or FPS)
    except ValueError:
        log(f"fps={q['fps']} khong phai so, dung mac dinh {FPS:g}")
    while con():
        m = SAN.hop(luong, md, fps); kq = (m, "edge") if m else xin(luong, phien, md, fps, t0, con)
        if not kq:
            return
        if kq[1] != "cloud":
            log(f"{luong}: dung {kq[0]} co san tren edge" + (", tam vi khong goi duoc cloud" if kq[1] == "tam" else ", khong hoi cloud")); SO.append({"luong": luong, "phien": phien, "muc_dich": md, "fps_can": fps, "model": kq[0], "noi_chon": kq[1], "cho_ms": tu_buoc_1(t0), "luc": time.monotonic(), "con": con})
        lan = 0
        while con():
            time.sleep(5); lan = 0 if hoi_pod() else lan + 1
            if lan < 6 or not noi_duoc(5):
                continue
            try:
                y = hoi(luong, phien)
            except Exception:
                continue
            if not y or y["trang_thai"] not in ("trien_khai", "da_thay"):
                break
        t0 = time.monotonic()                                  # pod mat han nen xin lai: do tre lan nay tinh tu day, khong tinh tu luc luong moi den


def tra(luong, phien):
    time.sleep(CHO)
    with L:
        s = SONG.get(luong)
        if s and s["phien"] == phien and s["het"] is not None:
            SONG.pop(luong); log(f"luong {luong} da het")      # pod van giu, ham giu_model se go khi qua han


def su_kien(d):
    luong, q = d["luong"], d.get("query", "")
    if luong == TAI_LEN:
        return                                                 # video tai len do class Video tu lo
    q = dict(urllib.parse.parse_qsl(q if "=" in q else urllib.parse.unquote(q)))    # MediaMTX dua sang dang fps%3D5%26muc_dich%3D...
    with L:
        s = SONG.get(luong)
        if d["loai"] == "den":
            if s and s["het"] is not None and s["q"] == q:
                s["het"] = None; return log(f"luong {luong} quay lai, giu model dang chay")
            phien = (s["phien"] if s else round(time.time() * 1000)) + 1; SONG[luong] = {"phien": phien, "q": q, "het": None, "t0": d["t0"]}
            log(f"co luong {luong}, yeu cau {q or 'mac dinh'}"); threading.Thread(target=camera, args=(luong, phien, q, d["t0"]), daemon=True).start()
        elif s and s["het"] is None and d["t0"] > s["t0"]:     # tin het cua lan truoc den muon thi bo qua
            s["het"] = time.time(); log(f"luong {luong} ngat"); threading.Thread(target=tra, args=(luong, s["phien"]), daemon=True).start()


class May(ThreadingHTTPServer):
    def server_bind(self):                                     # http.server von hoi DNS ten may o buoc nay, mat mang thi treo hon 10 giay
        TCPServer.server_bind(self); self.server_name, self.server_port = "", self.server_address[1]


# ---------------- video tai len: luu file -> doi ve dang nhe -> xin model -> cho pod san sang -> phat lap thanh luong tai-len ----------------
class Video:
    def __init__(self):
        self.khoa, self.viec, self.p, self.tt, self.yc, self.con_giu = threading.RLock(), 0, None, {"buoc": "trong", **self.nho()}, None, None
        self.khoa_go = threading.Lock()                        # dang go model thi video moi phai cho go xong roi moi xet co san hay khong

    @staticmethod
    def nho(**d):
        """Ten, dung luong, do dai cua video dang luu. Ghi ra file de agent khoi dong lai van biet."""
        try:
            with open(KHO + "/ten.json") as f:
                cu = json.load(f)
        except (OSError, ValueError):
            cu = {}
        if d:
            cu.update(d)
            with open(KHO + "/ten.json", "w") as f:
                json.dump(cu, f)
        return cu

    def moi(self, **tt):
        """Bat dau viec moi: viec cu thay so viec doi thi tu dung. Pod dang co cu de do cho viec moi."""
        with self.khoa:
            self.viec += 1; self.yc = None; self.tt = {k: v for k, v in self.tt.items() if k in ("ten", "mb", "giay", "cat")} | tt
            if self.p:
                self.p.kill()                                  # khong dung terminate: ffmpeg dang phat lap se khong thoat ma chay mai, an het CPU
            return self.viec

    def dat(self, v, **d):
        with self.khoa:
            if self.viec == v:
                self.tt.update(d)
            return self.viec == v

    def nhan(self, f, n, ten):
        if n <= 0:
            raise ValueError("Chưa chọn video")
        bd = time.monotonic(); v = self.moi(buoc="nhan"); tam = f"{KHO}/{v}.tam"
        tin = {"ten": ten, "mb": round(n / 1e6, 1), "giay": None, "cat": None}; self.dat(v, **tin); con = n
        try:
            if shutil.disk_usage(KHO).free < 2 * n + (1 << 29):
                raise ValueError("Ổ đĩa của edge không đủ chỗ cho video này")
            with open(tam, "wb") as g:
                while con:
                    b = f.read(min(con, 1 << 20))
                    if not b or self.viec != v:
                        raise ValueError("Tải lên bị ngắt giữa chừng")
                    g.write(b); con -= len(b)
        except Exception as e:
            if os.path.exists(tam):
                os.remove(tam)
            log("video:", repr(e)); self.dat(v, buoc="loi", loi=str(e)); raise
        with self.khoa:
            if self.viec != v:
                os.remove(tam); raise ValueError("Có video khác vừa được tải lên")
            for x in glob.glob(KHO + "/phat-*.mp4"):
                os.remove(x)
            self.nho(**tin); os.replace(tam, KHO + "/goc")
        log(f"da nhan video {ten}, {n / 1e6:.1f} MB"); return round(time.monotonic() - bd, 2)

    def chay(self, fps, md, tai_len=None):
        t0 = time.monotonic()                                  # buoc 1: edge da co du video. Thoi gian tai len ghi rieng
        if not os.path.exists(KHO + "/goc"):
            raise ValueError("edge chưa có video nào, hãy chọn một video")
        v = self.moi(buoc="chuan_bi", phan_tram=0, fps=fps, muc_dich=md, **self.nho())
        threading.Thread(target=self.lam, args=(v, fps, md, t0, {"tai_len": tai_len}), daemon=True).start()

    def dang_lam(self):
        return self.tt["buoc"] not in ("trong", "dung", "loi")

    def lam(self, v, fps, md, t0, cb):
        con = lambda: self.viec == v
        try:
            r = 15 if fps <= 15 else 30; f = f"{KHO}/phat-{r}.mp4"
            if not os.path.exists(f):
                self.doi_dang(v, r, f); cb["doi_dang"] = tu_buoc_1(t0) / 1000
            phien = round(time.time() * 1000)
            with self.khoa_go:
                model, noi = SAN.hop(TAI_LEN, md, fps), "edge"
            if not model:
                kq = self.xin_model(v, phien, fps, md, con, t0, cb)
                if not kq:
                    return
                model, noi = kq
            if not self.dat(v, buoc="phat", phien=phien, model=model, noi_chon=noi):
                return
            log(f"phat video, model {model}" + {"edge": " co san tren edge, khong hoi cloud", "tam": " co san tren edge, dung tam vi khong goi duoc cloud"}.get(noi, ""))
            if noi != "cloud":
                SO.append({"luong": TAI_LEN, "phien": phien, "muc_dich": md, "fps_can": fps, "model": model, "noi_chon": noi, "chuan_bi": cb, "cho_ms": tu_buoc_1(t0), "luc": time.monotonic(), "con": con})
            while con():
                with self.khoa:
                    if not con():
                        return
                    self.p = p = subprocess.Popen([FF, "-hide_banner", "-loglevel", "error", "-nostdin", "-re", "-stream_loop", "-1", "-i", f, "-c", "copy", "-f", "rtsp", "-rtsp_transport", "tcp", f"rtsp://127.0.0.1:8554/{TAI_LEN}"])
                p.wait()
                if con():
                    log("phat video bi ngat, phat lai"); time.sleep(1)
        except Exception as e:
            log("video:", repr(e)); self.dat(v, buoc="loi", loi=str(e))

    def xin_model(self, v, phien, fps, md, con, t0, cb):
        """Edge chua co model hop: do CPU, RAM con trong, xin cloud, cho pod san sang. Tra ve (model, noi chon)."""
        if not self.dat(v, buoc="do_tai"):
            return None
        if not noi_duoc():                                     # mat noi voi cloud ma pod dang co kip toc do: khoi do, dung tam luon
            m = SAN.hop(TAI_LEN, md, fps, tam=True)
            if m:
                return m, "tam"
        bd = time.monotonic(); time.sleep(2.5); cu = -1        # cho CPU ranh lai roi moi hoi cloud, de so CPU con trong la so that
        for _ in range(9):
            if TAI["cpu"] - cu < 0.05:
                break
            cu = TAI["cpu"]; time.sleep(1)
        cb["do_cpu"] = tu_buoc_1(bd) / 1000
        while self.dat(v, buoc="xin", phien=phien):
            kq = xin(TAI_LEN, phien, md, fps, t0, con, cb)
            if not kq or kq[1] == "tam":
                return kq
            if not self.dat(v, buoc="cho_pod"):
                return None
            model = self.cho_pod(phien, kq[0], con)
            if model:
                return model, "cloud"
            time.sleep(5)

    def cho_pod(self, phien, model, con):
        """Cho toi khi pod cua dung model do san sang ngay tren may nay. Pod loi hoac qua lau thi cloud-control tu doi model, nen vua cho vua hoi lai ten model.
        Tra ve ten model dang san sang, None neu cloud khong tim duoc model nao chay duoc."""
        while con():
            for _ in range(3):
                p = hoi_pod() or {}
                if p.get("model") == model and p.get("luong", "").endswith("/" + TAI_LEN):
                    return model
                time.sleep(0.4)
            try:
                y = hoi(TAI_LEN, phien)
            except Exception:
                continue
            if not y or not y["model"] or y["trang_thai"] == "loi":
                return None
            if y["model"] != model:
                model = y["model"]; SAN.nho(y); log(f"cloud doi sang {model}")

    def go(self):
        """Bao cloud go model khoi edge. Khong goi duoc cloud thi thoi, pod van do va video sau van dung duoc."""
        with self.khoa_go:
            if SONG or self.dang_lam():
                return False
            try:
                if post(CLOUD + "/api/het-luong", {"edge": EDGE, "luong": "*"}).get("go"):
                    log("da bao cloud go model")
                SAN.quen(); return True
            except Exception as e:
                log("chua bao duoc cloud go model:", repr(e)); return False

    def doi_dang(self, v, r, f):
        """Toi da 960 diem anh, r khung/giay, moi giay mot khung goc, khong tieng: luc phat chi viec chep, gan nhu khong ton CPU."""
        t = subprocess.run([FF, "-hide_banner", "-nostdin", "-i", KHO + "/goc"], capture_output=True, text=True, errors="replace").stderr
        m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", t); giay = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) if m else None
        if "Video:" not in t or giay is not None and giay < 0.5:      # anh cung duoc ffmpeg doc la video, nhung chi dai mot khung
            raise ValueError("File này không phải video, hoặc edge không đọc được")
        tin = {"giay": giay, "cat": TOI_DA if giay and giay > TOI_DA else None}; self.nho(**tin); self.dat(v, **tin); tam = f"{KHO}/{v}.tam"
        vf = "scale=w='if(gt(iw,ih),trunc(min(960,iw)/2)*2,-2)':h='if(gt(iw,ih),-2,trunc(min(960,ih)/2)*2)'"
        with open(KHO + "/loi.txt", "w+", errors="replace") as loi:
            p = subprocess.Popen([FF, "-y", "-hide_banner", "-loglevel", "error", "-nostdin", "-i", KHO + "/goc", "-map", "0:V:0", "-t", str(TOI_DA), "-vf", vf, "-r", str(r), "-c:v", "libx264", "-preset", "ultrafast",
                                  "-tune", "zerolatency", "-pix_fmt", "yuv420p", "-g", str(r), "-b:v", "3M", "-an", "-progress", "pipe:1", "-f", "mp4", tam], stdout=subprocess.PIPE, stderr=loi, text=True)
            with self.khoa:
                self.p = p
            for l in p.stdout:
                if self.viec != v:
                    p.kill()
                elif l.startswith("out_time_us=") and l[12:].strip().isdigit() and giay:
                    self.dat(v, phan_tram=min(99, round(int(l[12:]) / 1e4 / min(giay, TOI_DA))))
            ma = p.wait(); loi.seek(0); ly = loi.read().strip().split("\n")[-1][:200]
        with self.khoa:
            if ma or self.viec != v or not os.path.getsize(tam):
                if os.path.exists(tam):
                    os.remove(tam)
                raise ValueError("Không đổi được video này: " + (ly or "video trống"))
            os.replace(tam, f)

    def dung(self):
        self.moi(buoc="dung")


V = Video()


def trang_thai():
    """Cho trang web: viec cua edge, kem yeu cau dang xu ly tren cloud. Mat noi voi cloud thi dua ban nho lan truoc."""
    with V.khoa:
        d = {"edge": EDGE, "cloud": CLOUD, "video": dict(V.tt), "co_video": os.path.exists(KHO + "/goc"), "cpu_trong": TAI["cpu"], "camera": list(SONG)}; v = V.viec
    b = d["video"]["buoc"]
    if b in ("xin", "cho_pod", "phat"):
        d["mat_cloud"] = not noi_duoc(5)
    if b in ("xin", "cho_pod") or b == "phat" and d["video"]["noi_chon"] == "cloud":
        try:
            y = None if d["mat_cloud"] else hoi(TAI_LEN, d["video"]["phien"])
            if y and V.viec == v:
                V.yc = y
        except Exception:
            pass
        d["yeu_cau"] = V.yc
    if b == "phat" or V.con_giu:
        d["pod"] = hoi_pod()
    if V.con_giu and SAN.c and d["pod"]:
        d["giu"] = {"model": SAN.c["model"], "con": round(V.con_giu)}
    return d


class Trang(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def tra(self, code, d, kieu="application/json; charset=utf-8"):
        b = d if isinstance(d, bytes) else json.dumps(d, ensure_ascii=False).encode()
        self.send_response(code); self.send_header("Content-Type", kieu); self.send_header("Content-Length", str(len(b))); self.send_header("Cache-Control", "no-store")
        if code >= 400:
            self.send_header("Connection", "close"); self.close_connection = True
        self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/":
            with open(HERE + "/trang.html", "rb") as f:
                return self.tra(200, f.read(), "text/html; charset=utf-8")
        if p == "/healthz":
            return self.tra(200, {"ok": True})
        if p == "/api/trang-thai":
            return self.tra(200, trang_thai())
        self.tra(404, {"loi": "khong co duong dan nay"})

    def do_POST(self):
        u = urllib.parse.urlsplit(self.path); q = dict(urllib.parse.parse_qsl(u.query)); n = int(self.headers.get("Content-Length") or 0)
        try:
            if u.path == "/api/dung":
                V.dung(); return self.tra(200, {"ok": True})
            if u.path == "/api/go":
                return self.tra(200, {"ok": True}) if V.go() else self.tra(503, {"loi": "Chưa gỡ được model, có thể đang mất kết nối với cloud"})
            if u.path not in ("/api/video", "/api/chay"):
                return self.tra(404, {"loi": "khong co duong dan nay"})
            fps, md = float(q["fps"]), q["muc_dich"]
            if not 0 < fps <= 30 or not re.fullmatch(r"[a-z0-9-]{1,40}", md):
                raise ValueError("Số khung/giây phải từ 1 đến 30")
            giay = V.nhan(self.rfile, n, os.path.basename(q.get("ten", "video"))[:120]) if u.path == "/api/video" else None
            V.chay(fps, md, giay); self.tra(200, {"ok": True})
        except (ValueError, KeyError) as e:
            self.tra(400, {"loi": str(e)})
        except OSError as e:
            self.tra(500, {"loi": f"Edge không ghi được video: {e}"})


def mo_trang():
    while True:
        try:
            May(("0.0.0.0", WEB), Trang).serve_forever()
        except OSError as e:
            log(f"chua mo duoc cong {WEB}, co the KB7 van dang chay: {e}"); time.sleep(5)


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        su_kien(json.loads(self.rfile.read(int(self.headers["Content-Length"])))); self.send_response(200); self.send_header("Content-Length", "0"); self.end_headers()


def luc_sinh():
    """Luc tien trinh nay duoc sinh ra: MediaMTX sinh no ngay khi luong den, nen day la moc buoc 1. Som hon T0 vi tinh ca thoi gian Python khoi dong."""
    try:
        with open("/proc/self/stat") as f:
            sinh = int(f.read().rsplit(")", 1)[1].split()[19]) / os.sysconf("SC_CLK_TCK")
        return min(T0, time.monotonic() - (time.clock_gettime(time.CLOCK_BOOTTIME) - sinh))
    except (OSError, ValueError, IndexError):
        return T0


def goi_noi_bo(loai):
    d = json.dumps({"loai": loai, "luong": E("MTX_PATH", ""), "query": E("MTX_QUERY", ""), "t0": luc_sinh()}).encode()
    for _ in range(30):
        try:
            urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{NOI_BO}/", d), timeout=3).read(); return
        except OSError:
            time.sleep(1)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        signal.signal(signal.SIGINT, signal.SIG_IGN); goi_noi_bo(sys.argv[1]); sys.exit()
    threading.Thread(target=do_tai, daemon=True).start()
    threading.Thread(target=May(("127.0.0.1", NOI_BO), H).serve_forever, daemon=True).start()
    os.makedirs(KHO, exist_ok=True); [os.remove(x) for x in glob.glob(KHO + "/*.tam")]
    import imageio_ffmpeg; FF = imageio_ffmpeg.get_ffmpeg_exe()
    for f in (mo_trang, giu_model, ghi_so):
        threading.Thread(target=f, daemon=True).start()
    log(f"agent {EDGE}: tai video len o http://<IP cua {EDGE}>:{WEB}, hoac camera o rtsp://<IP cua {EDGE}>:8554/cam1. cloud-control {CLOUD}")
    dung = threading.Event(); p = None
    for s in (signal.SIGTERM, signal.SIGINT):
        signal.signal(s, lambda *_: (dung.set(), V.moi(buoc="dung"), p and p.terminate()))
    while not dung.is_set():
        p = subprocess.Popen([E("MEDIAMTX", HERE + "/mediamtx"), E("MEDIAMTX_YML", HERE + "/mediamtx.yml")]); ma = p.wait()
        if not dung.is_set():
            log("MediaMTX dung, ma", ma, "- bat lai sau 2 giay"); V.p and V.p.kill(); [su_kien({"loai": "het", "luong": x, "t0": time.monotonic()}) for x in list(SONG)]; time.sleep(2)
