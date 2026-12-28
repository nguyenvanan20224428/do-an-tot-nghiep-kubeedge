#!/usr/bin/env python3
"""cloud-control: edge co video thi hoi o day.
1. tra Model registry  2. chon model phu hop (ham chon)  3. tao Deployment (link image + ten edge) qua API cua Kubernetes. Scheduler, CloudCore, EdgeCore lo phan con lai.
4. pod loi hoac qua HAN giay chua san sang thi bo model do, chon model ke tiep (ham giam_sat).
Kem cau tra loi la khoang khung/giay ma model nay con la lua chon tot nhat (ham khoang). Video sau nam trong khoang do thi edge tu dung pod co san, khong hoi nua, chi bao lai de ghi so (ham tu_dung).
Do tre tinh tu buoc 1 (edge co luong video) toi buoc 8 (cloud nhan goi so dem dau tien cua pod), chia tung chang (ham do_tre).
Du lieu goc: /data/yeu-cau.jsonl"""
import csv, io, json, os, re, ssl, threading, time, urllib.error, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from socketserver import TCPServer

E = os.environ.get
HERE, DATA, PORT = os.path.dirname(os.path.abspath(__file__)), E("DATA", "/data"), int(E("PORT", "8080"))
REGISTRY, NS, HAN = E("REGISTRY", "http://192.168.74.10:30820"), E("NS", "ai-edge"), float(E("HAN", "180"))
API, SA = E("K8S", f"https://{E('KUBERNETES_SERVICE_HOST')}:{E('KUBERNETES_SERVICE_PORT')}"), E("SA_DIR", "/var/run/secrets/kubernetes.io/serviceaccount")
L, KHOA, YC, SO, DAU = threading.RLock(), {}, {}, [0], {}      # DAU: khung hinh dau tien gan nhat cua moi edge
TB = ("fps", "suy_luan_ms", "tre_ms", "cpu_container")         # cac so do lay trung binh trong luc co luong


def log(*a):
    print(time.strftime("%H:%M:%S", time.gmtime(time.time() + 7 * 3600)), *a, flush=True)


# ---------------- CHON MODEL: doi tieu chi thi chi sua ham nay ----------------
def chon(models, edge, muc_dich, fps_can, cpu, ram, bo=()):
    """Buoc 1 dung muc dich, buoc 2 vua CPU va RAM con trong, buoc 3 kip toc do, buoc 4 lay model chinh xac nhat. bo: cac model vua thu ma pod loi."""
    bang = []
    for m in models:
        do = m["do_tren_edge"]; d = next((x for x in (do.get(edge), *do.values()) if x and x["fps"]), None)      # so do tren dung edge nay, chua co thi muon cua edge khac
        h = {"id": m["id"], "muc_dich": m["muc_dich"], "fps": d["fps"] if d else m["fps_uoc"] or 0, "ram": d["ram_mb"] if d else m["ram_uoc"] or 0, "cpu": m["cpu_can"],
             "do_chinh_xac": m["do_chinh_xac"], "mAP_uoc": m.get("mAP_uoc"), "dung_luong": m["dung_luong_mb"], "uoc_tinh": not d}
        h["loai_o_buoc"] = 1 if m["muc_dich"] != muc_dich else 5 if m["id"] in bo else 2 if m["cpu_can"] > cpu or h["ram"] > ram else 3 if h["fps"] < fps_can else 0
        bang.append(h)
    con = [h for h in bang if not h["loai_o_buoc"]]
    tot = max(con, key=lambda h: (h["do_chinh_xac"] or 0, -(h["dung_luong"] or 0)), default=None)
    if tot:
        tot["chon"] = True
    return tot and tot["id"], bang


def khoang(bang, ten):
    """Model nay la lua chon tot nhat khi video can tren `tu` va khong qua `den` khung/giay: qua `den` thi no khong kip, tu `tu` tro xuong thi da co model chinh xac hon chay kip."""
    m = next(h for h in bang if h["id"] == ten); hang = lambda h: (h["do_chinh_xac"] or 0, -(h["dung_luong"] or 0))
    return {"tu": max((h["fps"] for h in bang if h["muc_dich"] == m["muc_dich"] and hang(h) > hang(m)), default=0), "den": m["fps"]}


# ---------------- Kubernetes ----------------
def k8s(method, path, body=None, ctype="application/json"):
    h = {"Content-Type": ctype}
    if os.path.exists(SA + "/token"):
        with open(SA + "/token") as f:
            h["Authorization"] = "Bearer " + f.read()
    c = ssl.create_default_context(cafile=SA + "/ca.crt") if API.startswith("https") else None
    with urllib.request.urlopen(urllib.request.Request(API + path, body, h, method=method), timeout=15, context=c) as r:
        return json.load(r)


def dep(edge):
    return f"/apis/apps/v1/namespaces/{NS}/deployments/nhan-dang-{edge}"


LOI_POD = {"ErrImagePull": "không tải được image", "ImagePullBackOff": "không tải được image", "InvalidImageName": "link image sai", "CrashLoopBackOff": "chương trình trong pod bị lỗi",
           "CreateContainerError": "không tạo được container", "CreateContainerConfigError": "cấu hình container sai", "RunContainerError": "không chạy được container"}


def tinh_trang(edge):
    """Pod chua san sang thi hoi Kubernetes. Tra ve (cau cho nguoi doc, "model" neu loi do chinh model nay | "nut" neu edge chua nhan pod | "")."""
    try:
        ps = k8s("GET", f"/api/v1/namespaces/{NS}/pods?labelSelector=" + urllib.parse.quote(f"app=nhan-dang,edge={edge}"))["items"]
        ps = sorted((p for p in ps if not p["metadata"].get("deletionTimestamp")), key=lambda p: p["metadata"]["creationTimestamp"])
        if not ps:
            return "chờ Kubernetes tạo pod", "nut"
        s = ps[-1]["status"]; c = next(iter(s.get("containerStatuses", [])), {}); w = c.get("state", {}).get("waiting", {}).get("reason", "")
        if w in LOI_POD:
            return LOI_POD[w], "model"
        if w:
            return "đang tải image và tạo container", ""
        if s.get("phase") == "Pending":
            x = next((x for x in s.get("conditions", []) if x["type"] == "PodScheduled" and x["status"] == "False"), None)
            return (f"Kubernetes chưa xếp được pod: {x.get('message', '')[:160]}" if x else "chờ edge nhận pod"), "nut"
        return "đang nạp model", ""
    except Exception as e:
        return f"không hỏi được Kubernetes: {e!r}"[:160], "nut"


# ---------------- so ghi yeu cau ----------------
def ghi(ma, **d):
    with L:
        YC.setdefault(ma, {"ma": ma}).update(d)
        with open(DATA + "/yeu-cau.jsonl", "a") as f:
            f.write(json.dumps({"ma": ma, "luc_ghi": time.time(), **d}, ensure_ascii=False) + "\n")


def dong(y, trang_thai):
    """Ket thuc mot yeu cau: ghi luon so do cuoi cung."""
    ghi(y["ma"], trang_thai=trang_thai, luc_go=time.time(), **{k: y[k] for k in ("cuoi", "tong") if y.get(k)})


def dang_chay(edge):
    with L:
        r = [y for y in YC.values() if y["edge"] == edge and y["trang_thai"] in ("trien_khai", "dang_chay")]
    return r[-1] if r else None


def doc_models():
    with urllib.request.urlopen(REGISTRY + "/api/models", timeout=5) as r:
        return json.load(r)


def doc(d):
    edge, luong, md, fps = str(d["edge"]), str(d["luong"]), str(d["muc_dich"]), float(d["fps_can"])
    if not re.fullmatch(r"[a-z0-9-]{1,40}", edge) or not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", luong) or not re.fullmatch(r"[a-z0-9-]{1,40}", md) or not 0 < fps <= 240:
        raise ValueError("yeu cau sai dinh dang")
    with L:
        return edge, luong, md, fps, KHOA.setdefault(edge, threading.RLock())


def ma_moi(edge, luc):
    with L:
        SO[0] += 1; return f"{edge}-{time.strftime('%m%d%H%M%S', time.gmtime(luc + 7 * 3600))}-{SO[0]}"


def tra_loi(y):
    return {k: y.get(k) for k in ("ma", "model", "image", "muc_dich", "tu", "den")}


def yeu_cau(d):
    luc = time.time(); edge, luong, md, fps, khoa = doc(d)
    with khoa:                                                 # moi edge mot luong trong ban nay
        cu = dang_chay(edge)
        if cu and cu["luong"] == luong and cu.get("phien") == d.get("phien"):
            return tra_loi(cu)                                 # agent hoi lai vi mang cham
        with L:
            truoc = next((y for y in reversed(YC.values()) if y["edge"] == edge and y["luong"] == luong and y.get("phien") == d.get("phien")), None)
        bo = d.get("bo") or (truoc or {}).get("bo") or []
        cpu, ram = float(d["cpu_trong"]), float(d["ram_trong_mb"]); c = (cu or {}).get("cuoi") or {}
        cpu, ram = round(min(cpu + c.get("cpu_container", 0) / 100, float(d.get("cpu_tong") or 1e9)), 2), round(ram + c.get("ram_container", 0))      # pod cu se bi thay nen tinh la cho trong
        models = doc_models()
        ten, bang = chon(models, edge, md, fps, cpu, ram, bo)
        if truoc and (d.get("bo") or truoc["trang_thai"] not in ("khong_co", "loi")):
            truoc = None                                       # cung mot luong hoi lai thi ghi tiep vao yeu cau cu; doi sang model ke tiep thi ghi thanh dong moi
        ma = truoc["ma"] if truoc else ma_moi(edge, luc)
        goc = dict(luc=luc, edge=edge, luong=luong, phien=d.get("phien"), muc_dich=md, fps_can=fps, cpu_trong=cpu, ram_trong=ram, cho_edge=round(float(d.get("cho_ms", 0)) / 1000, 3), chuan_bi=d.get("chuan_bi"), bang=bang, bo=bo)
        if not ten:
            ly = vi_sao_khong(bang, md, fps, cpu, ram)
            if bo:
                go(edge)                                       # dang tren edge la pod loi. Khong thi cu de pod cu, video sau con dung
            if not truoc or truoc.get("ly_do") != ly:
                ghi(ma, **goc, model=None, image=None, noi_chon="cloud", trang_thai="khong_co", ly_do=ly); log(f"{ma}: {edge} can {fps:g} khung/giay, {md} -> khong co model phu hop")
            YC[ma]["luc_hoi"] = luc
            return {"ma": ma, "model": None, "ly_do": ly, "hoi_lai": 5 if any(h["loai_o_buoc"] == 2 for h in bang) else 30}
        m = next(x for x in models if x["id"] == ten); t_chon = time.time()
        yaml = m["cau_hinh"]
        for k, v in {"IMAGE": m["image"], "EDGE": edge, "LUONG": f"rtsp://127.0.0.1:8554/{luong}"}.items():
            yaml = yaml.replace("{{" + k + "}}", v)
        if cu:
            dong(cu, "xong" if cu["image"] == m["image"] and cu["model"] == ten else "da_thay")
        ghi(ma, **goc, **khoang(bang, ten), model=ten, image=m["image"], noi_chon="cloud", trang_thai="trien_khai", ly_do=None, t_chon=t_chon, t_lenh=None, t_bat_dau=None, t_san_sang=None)
        try:
            r = k8s("PATCH", dep(edge) + "?fieldManager=cloud-control&force=true", yaml.encode(), "application/apply-patch+yaml")
        except Exception as e:
            loi = e.read()[:300].decode(errors="replace") if isinstance(e, urllib.error.HTTPError) else repr(e)
            ghi(ma, trang_thai="loi", ly_do=loi); log("LOI trien khai:", loi); raise RuntimeError(loi)
        t = time.time(); st = r.get("status", {})
        lai = bool(st.get("readyReplicas")) and st.get("observedGeneration") == r["metadata"]["generation"]      # noi dung khong doi thi Kubernetes giu nguyen pod dang chay
        ghi(ma, t_lenh=t, dung_lai=lai, **({"t_bat_dau": t, "t_san_sang": t} if lai else {})); log(f"{ma}: {edge} can {fps:g} khung/giay -> {ten}" + (", dung lai pod dang chay" if lai else ""))
        return tra_loi(YC[ma])


def tu_dung(d):
    """Edge co san model hop voi video moi nen da tu dung, khong hoi truoc; gio bao lai de cloud ghi so. Khong trien khai gi.
    Tra ve khoang con dung cua model do theo registry luc nay: registry vua co model tot hon thi lan sau edge biet ma hoi."""
    edge, luong, md, fps, khoa = doc(d); luc = time.time() - float(d.get("da", 0))
    with khoa:
        models = doc_models(); m = next((x for x in models if x["id"] == d["model"]), None)
        if not m:
            return {"model": d["model"], "muc_dich": md, "tu": 0, "den": 0}      # model da bi xoa khoi registry
        bang = chon(models, edge, md, fps, 1e9, 1e9)[1]; k = khoang(bang, m["id"]); cu = dang_chay(edge)      # pod dang chay san nen khong xet CPU, RAM
        for h in bang:
            h["chon"] = h["id"] == m["id"]
        with L:
            y = next((y for y in reversed(YC.values()) if y["edge"] == edge and y["luong"] == luong and y.get("phien") == d.get("phien") and y["model"] == m["id"]), None)
        if not y:
            if cu and d.get("con"):
                dong(cu, "xong" if cu["model"] == m["id"] else "da_thay")
            ma = ma_moi(edge, luc)
            ghi(ma, luc=luc, edge=edge, luong=luong, phien=d.get("phien"), muc_dich=md, fps_can=fps, cpu_trong=None, ram_trong=None, cho_edge=round(float(d.get("cho_ms", 0)) / 1000, 3), chuan_bi=d.get("chuan_bi"), bang=bang, bo=[], **k, model=m["id"], image=m["image"], noi_chon=d.get("noi_chon"),
                dung_lai=True, ly_do=None, t_lenh=luc, t_bat_dau=luc, t_san_sang=luc, trang_thai="dang_chay" if d.get("con") else "xong")
            log(f"{ma}: {edge} can {fps:g} khung/giay -> tu dung {m['id']} co san"); y = YC[ma]; k0 = DAU.get(edge)
            if k0 and k0["model"] == m["id"] and k0["t_khung_dau"] > luc - y["cho_edge"]:
                ghi(ma, t_khung_dau=k0["t_khung_dau"], dau_tien=k0["dau_tien"])      # khung dau tien cua video nay ve truoc ca tin bao cua agent
        return {**tra_loi(y), **k}


def giam_sat():
    """Pod loi vi chinh model do (khong tai duoc image, chuong trinh hong) hoac qua HAN giay chua san sang: bo model do, chon model ke tiep."""
    while True:
        time.sleep(3)
        with L:
            ds = [y for y in YC.values() if y["trang_thai"] == "trien_khai" and y.get("t_lenh") and not y.get("t_san_sang")]
        for y in ds:
            qua = time.time() - y["t_lenh"]
            if qua < 15:
                continue
            ly, vi = tinh_trang(y["edge"])
            if vi != "model" and qua < HAN:
                continue
            with KHOA.setdefault(y["edge"], threading.RLock()):
                if y["trang_thai"] != "trien_khai" or y.get("t_san_sang"):
                    continue
                ghi(y["ma"], trang_thai="loi", ly_do=f"Sau {qua:.0f} giây pod chưa chạy được: {ly}"); log(f"{y['ma']}: {y['model']} chua chay duoc sau {qua:.0f} giay: {ly}")
                try:
                    if vi == "nut":
                        go(y["edge"])                          # edge chua nhan pod: doi model khac cung vay, agent se hoi lai sau
                    else:
                        yeu_cau({**{k: y[k] for k in ("edge", "luong", "phien", "muc_dich", "fps_can")}, "cpu_trong": y["cpu_trong"], "ram_trong_mb": y["ram_trong"],
                                 "cho_ms": round((y["cho_edge"] + time.time() - y["luc"]) * 1000), "chuan_bi": y.get("chuan_bi"), "bo": [*y.get("bo", []), y["model"]]})
                except Exception as e:
                    log("chua doi duoc model:", e)


def vi_sao_khong(bang, md, fps, cpu, ram):
    """Cau tra loi khi khong chon duoc: vuong o buoc nao thi noi buoc do."""
    so = lambda x: f"{x:g}".replace(".", ",")
    b = [h for h in bang if h["loai_o_buoc"] in (2, 3)]; hong = [h["id"] for h in bang if h["loai_o_buoc"] == 5]; k = [h for h in b if h["loai_o_buoc"] == 3]
    if k:
        n = max(k, key=lambda h: h["fps"]); ly = f"Không model nào đạt {so(fps)} khung/giây, nhanh nhất là {n['id']} với {so(n['fps'])}"
    elif b:
        ly = f"Edge không đủ chỗ: còn trống {so(cpu)} nhân CPU và {so(ram)} MB RAM"
    else:
        ly = f"Registry chưa có model nào cho mục đích {md}"
    if hong:
        return f"Đã thử {', '.join(hong)} nhưng pod không chạy được" + (". Trong các model còn lại: " + ly[0].lower() + ly[1:] if b else "")
    return ly


def go(edge):
    try:
        k8s("DELETE", dep(edge))
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise


def het_luong(d):
    edge, luong = str(d["edge"]), str(d["luong"])
    with L:
        khoa = KHOA.setdefault(edge, threading.RLock())
    with khoa:
        y = dang_chay(edge)
        if luong != "*" and (not y or y["luong"] != luong):
            return {"go": False}
        go(edge)
        if y:
            dong(y, "da_go"); log("het video, da go model khoi", edge)
        return {"go": bool(y)}


def bao(d):
    """Pod bao ve. Moc gio tinh theo dong ho cloud: luc nhan tru di so giay pod da chay, nen khong can dong bo gio voi edge."""
    luc, loai = time.time(), d["loai"]
    with L:
        y = dang_chay(str(d["edge"]))
        if not y or y["model"] != d["model"]:
            return {"ok": False}                               # pod cua model cu dang tat
        ma, moc = y["ma"], luc - (d["t_gui"] - d["t"])
        if loai == "moi_giay":
            if d["fps"] and not y.get("t_goi_dau") and 0 < luc - (y.get("t_khung_dau") or 0) < 60:
                ghi(ma, t_goi_dau=luc, dem_goi_dau=d.get("doi_tuong"))               # buoc 8: goi so dem dau tien da toi cloud
            y["cuoi"] = {k: d.get(k) for k in ("fps", "doi_tuong", "suy_luan_ms", "tre_ms", "cpu_container", "ram_container", "cpu_nut", "ram_nut")}; y["luc_cuoi"] = luc
            if d["fps"] and d.get("cpu_container") is not None:          # luong dang ngat thi khong tinh giay nay vao trung binh
                t = y.setdefault("tong", {"n": 0, **{k: 0 for k in TB}, "ram_max": 0}); t["n"] += 1; t["ram_max"] = max(t["ram_max"], d["ram_container"])
                for k in TB:
                    t[k] = round(t[k] + d[k], 2)
                if y["trang_thai"] == "dang_chay" and t["n"] % 10 == 0:
                    ghi(ma, cuoi=y["cuoi"], tong=t)
        elif loai == "bat_dau" and not y.get("t_bat_dau"):
            ghi(ma, t_bat_dau=moc - d["t"])
        elif loai == "san_sang" and not y.get("t_san_sang"):
            ghi(ma, t_san_sang=moc)
            if y.get("t_lenh"):
                threading.Thread(target=ghi_registry, args=(y["model"], y["edge"], round(moc - y["t_lenh"], 1)), daemon=True).start()
        elif loai == "khung_dau":
            DAU[y["edge"]] = {"model": y["model"], "t_khung_dau": moc, "dau_tien": d.get("doi_tuong")}
            if not y.get("t_khung_dau"):
                ghi(ma, t_khung_dau=moc, dau_tien=d.get("doi_tuong"), trang_thai="dang_chay")
    return {"ok": True}


def ghi_chu(d):
    """5-do-do-tre.py ghi yeu cau nay la truong hop nao, lan do thu may."""
    with L:
        if d["ma"] not in YC:
            raise ValueError("khong co yeu cau nay")
        ghi(d["ma"], truong_hop=str(d["truong_hop"])[:40], lan=int(d["lan"]))
    return {"ok": True}


def tai_image(d):
    """Log containerd cua edge: lan tai image nao mat may giay. Ghep vao lan trien khai dung image do, cung thoi diem (dong ho hai may lech nhau duoi 5 giay)."""
    n = 0
    with L:
        for x in d["ds"]:
            y = next((y for y in YC.values() if y["edge"] == d["edge"] and y.get("image") == x["image"] and not y.get("dung_lai") and y.get("t_lenh") and y.get("t_bat_dau") and y["t_lenh"] - 5 < x["luc"] < y["t_bat_dau"] + 5), None)
            if y and y.get("tai_image") != x["giay"]:
                ghi(y["ma"], tai_image=x["giay"]); n += 1
    return {"da_ghep": n}


def ghi_registry(model, edge, giay):
    """Lan trien khai gan nhat cua model nay tren edge nay mat may giay, tu luc tao Deployment toi luc pod san sang."""
    try:
        urllib.request.urlopen(urllib.request.Request(f"{REGISTRY}/api/models/{model}/do", json.dumps({"edge": edge, "trien_khai_s": giay}).encode(), {"Content-Type": "application/json"}), timeout=5).read()
    except Exception as e:
        log("chua ghi duoc thoi gian trien khai vao registry:", e)


def do_tre(y):
    """Cac chang, don vi giay. xin = buoc 1, tu luc edge co luong toi luc hoi cloud (hoac toi luc quyet dinh dung model co san).
    tong = buoc 1 toi khung hinh nhan dang dau tien (buoc 7). tong_b8 = buoc 1 toi luc cloud nhan goi so dem dau tien (buoc 8).
    Dong nao khong co tong_b8 la lan chay bang ban v3: xin luon bang 0, tong tinh tu buoc 2."""
    g = lambda a, b: round(y[b] - y[a], 2) if y.get(a) and y.get(b) else None
    tong = round(y["cho_edge"] + y["t_khung_dau"] - y["luc"], 2) if y.get("t_khung_dau") else None
    return {"xin": y.get("cho_edge"), "chon": g("luc", "t_lenh"), "trien_khai": g("t_lenh", "t_bat_dau"), "nap_model": g("t_bat_dau", "t_san_sang"), "san_sang": g("t_lenh", "t_san_sang"), "khung_dau": g("t_san_sang", "t_khung_dau"), "tong": tong,
            "goi_dau": g("t_khung_dau", "t_goi_dau"), "tong_b8": round(y["cho_edge"] + y["t_goi_dau"] - y["luc"], 2) if y.get("t_goi_dau") else None}


def tom_tat(y):
    t = y.get("tong") or {}; n = t.get("n")
    if y["trang_thai"] == "khong_co" and time.time() - y.get("luc_hoi", 0) > 90:
        y = {**y, "trang_thai": "thoi"}                        # edge khong hoi lai nua: video do da dung
    return {**y, "do_tre": do_tre(y), "tb": {**{k: round(t[k] / n, 1) for k in TB}, "ram_max": t["ram_max"], "giay": n} if n else {}}


def ra_csv():
    f = io.StringIO(); w = csv.writer(f)
    w.writerow(["ma", "gio", "edge", "luong", "muc_dich", "fps_can", "cpu_trong", "ram_trong_mb", "model", "trang_thai", "xin_s", "chon_s", "trien_khai_s", "nap_model_s", "khung_dau_s", "tong_s", "so_giay_do", "fps_tb", "suy_luan_tb_ms", "tre_tb_ms", "cpu_container_tb", "ram_container_max_mb", "dung_lai_pod", "noi_chon",
                "goi_dau_s", "buoc1_den_buoc8_s", "tai_image_s", "tai_len_s", "doi_dang_s", "do_cpu_s", "truong_hop", "lan"])
    with L:
        for y in map(tom_tat, YC.values()):
            t, b, cb = y["do_tre"], y["tb"], y.get("chuan_bi") or {}
            w.writerow([y["ma"], time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(y["luc"] + 7 * 3600)), y["edge"], y["luong"], y["muc_dich"], y["fps_can"], y["cpu_trong"], y["ram_trong"], y["model"], y["trang_thai"],
                        t["xin"], t["chon"], t["trien_khai"], t["nap_model"], t["khung_dau"], t["tong"], b.get("giay"), b.get("fps"), b.get("suy_luan_ms"), b.get("tre_ms"), b.get("cpu_container"), b.get("ram_max"), int(bool(y.get("dung_lai"))), y.get("noi_chon"),
                        t["goi_dau"], t["tong_b8"], y.get("tai_image"), cb.get("tai_len"), cb.get("doi_dang"), cb.get("do_cpu"), y.get("truong_hop"), y.get("lan")])
    return ("\ufeff" + f.getvalue()).encode()


class May(ThreadingHTTPServer):
    def server_bind(self):                                     # http.server von hoi DNS ten may o buoc nay, mat mang thi treo hon 10 giay
        TCPServer.server_bind(self); self.server_name, self.server_port = "", self.server_address[1]


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def tra(self, code, d, kieu="application/json; charset=utf-8", **h):
        b = d if isinstance(d, bytes) else json.dumps(d, ensure_ascii=False).encode()
        self.send_response(code); self.send_header("Content-Type", kieu); self.send_header("Content-Length", str(len(b))); self.send_header("Cache-Control", "no-store")
        for k, v in h.items():
            self.send_header(k.replace("_", "-"), v)
        self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/":
            with open(HERE + "/trang.html", "rb") as f:
                return self.tra(200, f.read(), "text/html; charset=utf-8")
        if p == "/healthz":
            return self.tra(200, {"ok": True})
        if p == "/api/trang-thai":
            with L:
                ds = [tom_tat(y) for y in sorted(YC.values(), key=lambda y: -y["luc"])[:40]]
            for y in ds:
                if y["trang_thai"] == "trien_khai":
                    y["cho_gi"] = "pod đã sẵn sàng, chờ video" if y.get("t_san_sang") else tinh_trang(y["edge"])[0]
            return self.tra(200, {"ban": 4, "gio": time.time(), "yeu_cau": ds})
        if p == "/api/yeu-cau":                                # trang tai video tren edge hoi yeu cau cua chinh no
            q = dict(urllib.parse.parse_qsl(self.path.partition("?")[2]))
            with L:
                y = next((tom_tat(y) for y in reversed(YC.values()) if y["edge"] == q.get("edge") and y["luong"] == q.get("luong") and str(y.get("phien")) == q.get("phien")), None)
            if y and y["trang_thai"] == "trien_khai":
                y["cho_gi"] = "pod đã sẵn sàng, chờ video" if y.get("t_san_sang") else tinh_trang(y["edge"])[0]
            return self.tra(200, y)
        if p == "/api/kiem-tra":                               # 2-cai-cloud.sh goi de biet cai dat co thong khong
            try:
                return self.tra(200, {"so_model": len(doc_models()), "so_trien_khai": len(k8s("GET", f"/apis/apps/v1/namespaces/{NS}/deployments")["items"])})
            except Exception as e:
                return self.tra(503, {"loi": repr(e)[:400]})
        if p == "/yeu-cau.csv":
            return self.tra(200, ra_csv(), "text/csv; charset=utf-8", Content_Disposition="attachment; filename=yeu-cau.csv")
        self.tra(404, {"loi": "khong co duong dan nay"})

    def do_POST(self):
        viec = {"/api/yeu-cau": yeu_cau, "/api/tu-dung": tu_dung, "/api/het-luong": het_luong, "/api/bao": bao, "/api/ghi-chu": ghi_chu, "/api/tai-image": tai_image}.get(self.path); than = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if not viec:
            return self.tra(404, {"loi": "khong co duong dan nay"})
        try:
            self.tra(200, viec(json.loads(than)))
        except (ValueError, KeyError, TypeError) as e:
            self.tra(400, {"loi": repr(e)})
        except Exception as e:
            self.tra(503, {"loi": str(e)[:400]})


def doc_lai():
    try:
        with open(DATA + "/yeu-cau.jsonl") as f:
            for l in f:
                try:
                    d = json.loads(l); d.pop("luc_ghi", None); YC.setdefault(d["ma"], {}).update(d)
                except (ValueError, KeyError):                 # dong cuoi bi cut vi tat may dot ngot
                    continue
    except FileNotFoundError:
        return
    for ma in [k for k, y in YC.items() if not {"luc", "edge", "luong", "bang", "trang_thai"} <= set(y)]:
        YC.pop(ma)                                             # file bi xoa giua chung nen yeu cau nay thieu phan dau
    SO[0] = max([int(k.rsplit("-", 1)[1]) for k in YC], default=0); log("doc lai", len(YC), "yeu cau cu")


if __name__ == "__main__":
    os.makedirs(DATA, exist_ok=True); doc_lai(); threading.Thread(target=giam_sat, daemon=True).start(); log("cloud-control: cong", PORT, "registry", REGISTRY); May(("0.0.0.0", PORT), H).serve_forever()
