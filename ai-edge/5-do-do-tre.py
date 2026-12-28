#!/usr/bin/env python3
"""cloud: tu dong do do tre tu buoc 1 (edge2 co luong video) toi buoc 8 (cloud nhan goi so dem dau tien cua model vua trien khai).
  ./5-do-do-tre.py            do 5 truong hop, moi truong hop 5 lan, khoang 15 phut
  ./5-do-do-tre.py 1          moi truong hop 1 lan, de thu truoc
  ./5-do-do-tre.py 5 A D      chi do truong hop A va D
May cloud dong vai camera: phat video thanh luong RTSP vao edge2. Rieng truong hop E tai file len trang 8090 cua edge2, giong lam bang tay.
Co file ~/traffic.mp4 thi dung file do, khong co thi dung video mau (chi co hinh thu nen so dem se trong).
Trong luc do dung mo video nao khac va dung chay JMeter. Muon ngung giua chung thi bam Ctrl+C."""
import csv, hashlib, io, json, os, subprocess, sys, time, urllib.error, urllib.request, zipfile

os.chdir(os.path.dirname(os.path.abspath(__file__)))
EDGE, IP, CLOUD = "edge2", "192.168.74.12", "http://192.168.74.10:30810"
AGENT, V, KQ = f"http://{IP}:8090", open("PHIEN_BAN").read().strip(), os.path.expanduser("~/ket-qua/kb8-do-tre")
FPS, FPS_KHAC, CPU_RANH = 4, 1, 1.85                           # 4 khung/giay ra yolo11n-640, 1 khung/giay ra yolo11s-640; edge2 co 2 nhan CPU, con trong tu 1,85 la ranh
TH = {"A": "chua co image", "B": "co image, chua co pod", "C": "dang chay model khac", "D": "dang chay dung model", "E": "tai file len edge2"}
FF, FF_URL = "./ffmpeg", "https://files.pythonhosted.org/packages/a0/2d/43c8522a2038e9d0e7dbdf3a61195ecc31ca576fb1527a528c877e87d973/imageio_ffmpeg-0.6.0-py3-none-manylinux2014_x86_64.whl"
FF_MA = "c7e46fcec401dd990405049d2e2f475e2b397779df2519b544b8aab515195282"
CAM = None                                                     # tien trinh dang phat luong


def goi(url, d=None, cho=10):
    """GET, hoac POST neu co d."""
    r = urllib.request.Request(url, d if isinstance(d, bytes) else d and json.dumps(d).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=cho) as f:
        return json.load(f)


def thu(viec, lan=5):
    """Goi lai vai lan neu mang chap chon."""
    for i in range(lan):
        try:
            return viec()
        except OSError:
            if i == lan - 1:
                raise
            time.sleep(1)


def agent():
    return thu(lambda: goi(AGENT + "/api/trang-thai"))


def dang_ban(a):
    """edge2 dang co luong camera hoac dang phat video tai len."""
    return bool(a["camera"]) or a["video"]["buoc"] not in ("trong", "dung", "loi")


def so_ghi():
    return thu(lambda: goi(CLOUD + "/api/trang-thai"))["yeu_cau"]


def kubectl(*a, vao=None, duoc_loi=False):
    r = subprocess.run(["kubectl", "-n", "ai-edge", *a], input=vao, capture_output=True, text=True)
    if r.returncode and not duoc_loi:
        raise RuntimeError(f"kubectl {' '.join(a)}: {r.stderr.strip()[-300:]}")
    return r.stdout.strip()


# ---------------- camera gia ----------------
def chuan_bi_video():
    """Lay ffmpeg, doi video ve dang camera hay gui: 960 diem anh, 15 khung/giay, moi giay mot khung goc. Doi san de luc phat khong ton CPU."""
    if not os.access(FF, os.X_OK):
        print("Tai ffmpeg, 29 MB, chi lan dau...", flush=True)
        with urllib.request.urlopen(FF_URL, timeout=60) as f:
            b = f.read()
        if hashlib.sha256(b).hexdigest() != FF_MA:
            sys.exit("LOI: file ffmpeg tai ve bi hong, chay lai lenh nay")
        z = zipfile.ZipFile(io.BytesIO(b))
        with open(FF, "wb") as f:
            f.write(z.read(next(n for n in z.namelist() if "/binaries/ffmpeg-" in n)))
        os.chmod(FF, 0o755)
    goc = next((f for f in (os.path.expanduser("~/traffic.mp4"), "traffic.mp4") if os.path.exists(f)), "image/mau.mp4")
    ra, dau = KQ + "/camera.mp4", f"{goc} {os.path.getsize(goc)}"
    if not os.path.exists(ra) or not os.path.exists(ra + ".goc") or open(ra + ".goc").read() != dau:
        print("Doi video", goc, "ve dang camera...", flush=True)
        subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error", "-nostdin", "-i", goc, "-t", "60", "-an", "-vf", "scale=960:-2", "-r", "15", "-c:v", "libx264", "-preset", "ultrafast", "-tune", "zerolatency",
                        "-pix_fmt", "yuv420p", "-g", "15", "-b:v", "3M", ra], check=True)
        with open(ra + ".goc", "w") as f:
            f.write(dau)
    return goc, ra


def phat(video, fps):
    global CAM
    with open(KQ + "/ffmpeg.log", "w") as f:
        CAM = subprocess.Popen([FF, "-hide_banner", "-loglevel", "error", "-nostdin", "-re", "-stream_loop", "-1", "-i", video, "-c", "copy", "-f", "rtsp", "-rtsp_transport", "tcp", f"rtsp://{IP}:8554/cam1?fps={fps}&muc_dich=doi-tuong"], stderr=f)


def ngung():
    global CAM
    if CAM:
        CAM.kill(); CAM.wait(); CAM = None


# ---------------- dua edge2 ve dung trang thai can do ----------------
def cho_ranh():
    """Doi toi khi edge2 khong con luong nao va CPU ranh hai lan lien tiep."""
    dat, het = 0, time.time() + 90
    while time.time() < het:
        a = agent(); dat = dat + 1 if not dang_ban(a) and (a["cpu_trong"] or 0) >= CPU_RANH else 0
        if dat == 2:
            return
        time.sleep(1.5)
    print(f"  (edge2 chua ranh han: CPU con trong {a['cpu_trong']} nhan, van do tiep)")


def go_model():
    """Go model dang chay tren edge2, doi pod tat han."""
    for _ in range(30):
        try:
            goi(AGENT + "/api/go", b"", 30); break
        except urllib.error.HTTPError:                         # 503: luong cu chua het han
            time.sleep(1.5)
    for _ in range(90):
        if not kubectl("get", "pods", "-l", f"app=nhan-dang,edge={EDGE}", "--no-headers", duoc_loi=True):
            return
        time.sleep(1)
    raise RuntimeError("pod nhan dang cu khong tat duoc")


def viec_edge(viec):
    """Chay mot Job ngan tren edge2. Tra ve (xong khong, nhat ky)."""
    kubectl("delete", "job", "don-image", "--ignore-not-found")
    with open("k8s/don-image.yaml") as f:
        kubectl("apply", "-f", "-", vao=f.read().replace("{{EDGE}}", EDGE).replace("{{V}}", V).replace("{{VIEC}}", viec))
    xong = False
    for _ in range(100):
        s = kubectl("get", "job", "don-image", "-o", "jsonpath={.status.succeeded}/{.status.failed}", duoc_loi=True)
        if s in ("1/", "/1"):
            xong = s == "1/"; break
        time.sleep(1)
    nk = kubectl("logs", "job/don-image", "--tail=20", duoc_loi=True); kubectl("delete", "job", "don-image", "--ignore-not-found")
    return xong, nk


def xoa_image():
    xong, nk = viec_edge("xoa")
    if not xong:
        print("  Khong tu xoa duoc image tren edge2:", nk[-300:] or "Job khong chay")
        print(f"  Mo mot cua so cloud khac, chay:\n    scp ~/ai-edge/xoa-image.sh an@{IP}:~ && ssh -t an@{IP} 'bash ~/xoa-image.sh'")
        input("  Xong thi quay lai day bam Enter: ")


# ---------------- do ----------------
def cho_ket_qua(luong, cu):
    """Doi cloud nhan goi so dem dau tien cua luong vua phat. cu: cac yeu cau da co tu truoc. Tra ve (yeu cau, loi)."""
    y, het = None, time.time() + 200
    while time.time() < het:
        y = next((y for y in so_ghi() if y["ma"] not in cu and y["edge"] == EDGE and y["luong"] == luong), None)
        if y and y["do_tre"]["tong_b8"] is not None:
            return y, None
        if y and y["trang_thai"] in ("khong_co", "loi"):
            return y, y["ly_do"]
        if CAM and CAM.poll() is not None:
            with open(KQ + "/ffmpeg.log") as f:
                return y, "luong bi ngat: " + f.read()[-300:]
        time.sleep(0.5)
    return y, "qua 200 giay chua co ket qua"


def chay(luong, bat_dau, dung):
    """Phat mot luong, doi goi so dem dau tien, de chay them 2 giay roi dung."""
    cu = {y["ma"] for y in so_ghi()}
    try:
        bat_dau(); y, loi = cho_ket_qua(luong, cu); time.sleep(2)
    finally:
        dung()
    return y, loi


def tai_len(goc):
    ten = os.path.basename(goc)
    with open(goc, "rb") as f:
        r = urllib.request.Request(f"{AGENT}/api/video?ten={ten}&fps={FPS}&muc_dich=doi-tuong", f, {"Content-Length": str(os.path.getsize(goc)), "Content-Type": "application/octet-stream"}, method="POST")
        urllib.request.urlopen(r, timeout=120).read()


def mot_lan(th, goc, video):
    """Dua edge2 ve trang thai cua truong hop th roi do mot lan. Tra ve (yeu cau, loi)."""
    camera = lambda fps: chay("cam1", lambda: phat(video, fps), ngung); truoc = None
    if th in "ABE":
        go_model()
    if th == "A":
        xoa_image()
    if th == "C":                                              # cho mot model khac chay truoc
        y, loi = camera(FPS_KHAC)
        if loi:
            return y, "chua dua duoc model khac len: " + loi
        truoc = y["model"]
    cho_ranh()
    if th == "E":
        y, loi = chay("tai-len", lambda: tai_len(goc), lambda: goi(AGENT + "/api/dung", b""))
    else:
        y, loi = camera(FPS)
    if loi:
        return y, loi
    if th == "D":
        return y, None if y["noi_chon"] == "edge" else "edge2 chua co san model nay nen phai hoi cloud"
    if y["noi_chon"] != "cloud" or y.get("dung_lai") or y["model"] == truoc:
        return y, "lan nay khong trien khai model moi"
    return y, None


COT = [("xin", "B1"), ("chon", "B2-3"), ("trien_khai", "B4-6"), ("nap_model", "Nap"), ("khung_dau", "B7"), ("goi_dau", "B8"), ("tong", "B1->B7"), ("tong_b8", "B1->B8")]


def in_bang(kq):
    print("\nDO TRE TRUNG BINH, giay. B la buoc trong so do.")
    print(f"{'Truong hop':<25}{'Lan':>4}" + "".join(f"{t:>8}" for _, t in COT[:6]) + "".join(f"{t:>9}" for _, t in COT[6:]) + f"{'min-max':>15}")
    tb = lambda x: sum(x) / len(x)
    for th in TH:
        ds = [y["do_tre"] for t, _, y in kq if t == th]
        if ds:
            b8 = [d["tong_b8"] for d in ds]
            print(f"{th + '. ' + TH[th]:<25}{len(ds):>4}" + "".join(f"{tb([d[k] or 0 for d in ds]):>{8 if i < 6 else 9}.2f}" for i, (k, _) in enumerate(COT)) + f"{f'{min(b8):.2f}-{max(b8):.2f}':>15}")
    print("B1: tu luc edge2 co luong toi luc hoi cloud. B2-3: cloud chon model. B4-6: Kubernetes tao pod, tai image. Nap: nap model.")
    print("B7: khung hinh nhan dang dau tien. B8: cloud nhan goi so dem dau tien. B1->B8 la do tre thay yeu cau.")
    ti = [y["tai_image"] for t, _, y in kq if t == "A" and y.get("tai_image")]
    if ti:
        print(f"Truong hop A: trong B4-6, rieng tai image (buoc 6) trung binh {tb(ti):.2f} giay.")
    cb = [y["chuan_bi"] for t, _, y in kq if t == "E" and y.get("chuan_bi")]
    if cb:
        print("Truong hop E: B1 gom " + ", ".join(f"{ten} {tb([c.get(k) or 0 for c in cb]):.2f}" for k, ten in (("doi_dang", "doi dang video"), ("do_cpu", "cho do CPU"))) + f" giay; chua tinh {tb([c.get('tai_len') or 0 for c in cb]):.2f} giay tai file len.")


def ghi_file(kq):
    f = f"{KQ}/do-tre-{time.strftime('%m%d-%H%M')}.csv"; phu = ("tai_len", "doi_dang", "do_cpu")
    with open(f, "w", newline="", encoding="utf-8-sig") as g:
        w = csv.writer(g); w.writerow(["truong_hop", "lan", "ma", "model", "cpu_trong", *(k + "_s" for k, _ in COT), "tai_image_s", *(k + "_s" for k in phu), "so_dem_goi_dau"])
        for th, lan, y in kq:
            c = y.get("chuan_bi") or {}
            w.writerow([f"{th}. {TH[th]}", lan, y["ma"], y["model"], y["cpu_trong"], *(y["do_tre"][k] for k, _ in COT), y.get("tai_image"), *(c.get(k) for k in phu), json.dumps(y.get("dem_goi_dau"), ensure_ascii=False)])
    return f


def main():
    so = sys.argv[1:]; n = int(so.pop(0)) if so and so[0].isdigit() else 5; chi = {x.upper() for x in so} or set(TH)
    if not 1 <= n <= 20 or chi - set(TH):
        sys.exit(__doc__)
    cac = [th for th in TH if th in chi]                       # A luon chay truoc: xoa image xong, lan do A cuoi tai lai image cho cac truong hop sau
    os.makedirs(KQ, exist_ok=True)
    try:
        a = agent(); moi = "camera" in a and goi(CLOUD + "/api/trang-thai").get("ban", 0) >= 4
    except OSError as e:
        sys.exit(f"LOI: chua goi duoc edge2 hoac cloud-control ({e}). Kiem tra: kubectl get nodes ; kubectl get pods -n ai-edge -o wide")
    if not moi:
        sys.exit("LOI: dang chay ban cu. Chay truoc: ./1-dong-goi.sh && ./2-cai-cloud.sh && ./3-cai-edge.sh edge2")
    for _ in range(8):                                         # luong vua tat thi agent con giu them 10 giay
        if not dang_ban(a):
            break
        time.sleep(2); a = agent()
    else:
        sys.exit(f"edge2 dang nhan dang mot video khac. Bam Dung o {AGENT} roi chay lai")
    goc, video = chuan_bi_video(); kq, hong = [], []
    print(f"Video: {goc}" + (" (khong thay ~/traffic.mp4 nen dung video mau, so dem se trong)" if goc.startswith("image/") else "") + f". Do {len(cac)} truong hop, moi truong hop {n} lan.", flush=True)
    try:
        if "A" not in cac:
            print("Chay nhap mot lan de edge2 co san image...", flush=True); cho_ranh(); chay("cam1", lambda: phat(video, FPS), ngung)
        for th in cac:
            print(f"\n{th}. {TH[th]}", flush=True); lan = thu_lai = 0
            while lan < n and thu_lai < 3:
                try:
                    y, loi = mot_lan(th, goc, video)
                except (OSError, RuntimeError, ValueError, KeyError) as e:
                    loi = str(e) or repr(e)
                if loi:
                    thu_lai += 1; print(f"  bo lan nay, do lai: {loi}", flush=True); continue
                lan += 1; kq.append((th, lan, y)); goi(CLOUD + "/api/ghi-chu", {"ma": y["ma"], "truong_hop": f"{th}. {TH[th]}", "lan": lan}); d = y["do_tre"]
                print(f"  lan {lan}/{n}: {y['model']}, buoc 1->7 {d['tong']:.2f} giay, buoc 1->8 {d['tong_b8']:.2f} giay", flush=True)
            if lan < n:
                hong.append(th)
        if "A" in cac:
            xong, nk = viec_edge("log")
            if not xong:
                print("\n(khong doc duoc log tai image tren edge2, bo qua:", nk[-200:], ")")
    except KeyboardInterrupt:
        print("\nDa ngung giua chung.")
    finally:
        ngung()
    if kq:
        moi = {y["ma"]: y for y in so_ghi()}; kq = [(th, lan, moi.get(y["ma"], y)) for th, lan, y in kq]
        in_bang(kq); print("\nDa ghi:", ghi_file(kq)); print(f"Tai so lieu tren Windows: mo {CLOUD} roi bam Tai CSV")
    if hong:
        print("CHUA DO DU truong hop", ", ".join(hong), "- xem ly do o cac dong 'bo lan nay' phia tren")


if __name__ == "__main__":
    main()
