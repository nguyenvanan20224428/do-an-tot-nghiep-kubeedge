#!/usr/bin/env python3
"""Chay tren cloud: nhan so lieu tu lich trien khai va tu YOLO tren edge, tinh do tre, hien bang so do.
Du lieu: /data/su-kien.jsonl (moi dong mot su kien) va /data/mau.jsonl (tai nguyen)."""
import csv, datetime as dt, io, json, os, ssl, threading, time, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DATA, PORT = os.environ.get("DATA", "/data"), int(os.environ.get("PORT", "8080"))
HERE = os.path.dirname(os.path.abspath(__file__))
L, SK, IDS, MAU, SONG = threading.RLock(), [], set(), {}, {}


def k8s(p):
    sa = "/var/run/secrets/kubernetes.io/serviceaccount/"
    with open(sa + "token") as f:
        tok = f.read()
    rq = urllib.request.Request(f"https://{os.environ['KUBERNETES_SERVICE_HOST']}:{os.environ['KUBERNETES_SERVICE_PORT']}{p}", headers={"Authorization": "Bearer " + tok})
    with urllib.request.urlopen(rq, timeout=5, context=ssl.create_default_context(cafile=sa + "ca.crt")) as r:
        return json.load(r)


def ts(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp() if s else None


def theo_pod(pod):
    """YOLO bao san sang -> doi Kubernetes cung thay pod Ready, roi ghi cac moc thoi gian cua pod."""
    kq = None
    for _ in range(60):
        try:
            p = k8s("/api/v1/namespaces/default/pods/" + urllib.parse.quote(pod))
            c = {x["type"]: ts(x.get("lastTransitionTime")) for x in p["status"].get("conditions", []) if x["status"] == "True"}
            kq = {"type": "pod", "id": "pod-" + pod, "pod": pod, "tao": ts(p["metadata"]["creationTimestamp"]), "gan_nut": c.get("PodScheduled"), "ready": c.get("Ready")}
            if kq["ready"]:
                break
        except Exception as e:
            print("doc pod:", repr(e), flush=True)
        time.sleep(2)
    if kq:
        with L:
            them(kq)


def mau_vao(d):
    k = "nen" if d["type"] == "nen" else (d["pod"], d["trang_thai"])
    if d["type"] == "nen":
        MAU.pop(k, None)
    a = MAU.setdefault(k, {"n": 0, "luc": 0, "tong": {}, "max": {}})
    a["n"] += 1; a["luc"] = d["luc_nhan"]
    for c in ("cpu_container", "ram_container", "cpu_nut", "ram_nut"):
        if d.get(c) is not None:
            a["tong"][c] = a["tong"].get(c, 0) + d[c]; a["max"][c] = max(a["max"].get(c, 0), d.get(c + "_max", d[c]))


def nho(d):
    if d["type"] in ("mau", "nen"):
        mau_vao(d)
    else:
        SK.append(d); IDS.add(d["id"])


def them(d):
    d.setdefault("luc_nhan", time.time())
    if d["type"] not in ("mau", "nen") and d.get("id") in IDS:
        return False
    with open(os.path.join(DATA, "mau.jsonl" if d["type"] in ("mau", "nen") else "su-kien.jsonl"), "a") as f:
        f.write(json.dumps(d, ensure_ascii=False) + "\n")
    nho(d); return True


def trien_khai():
    lich = [d for d in SK if d["type"] == "lich"]
    pods = {d["pod"]: d for d in SK if d["type"] == "pod"}
    tai = [d for d in SK if d["type"] == "tai_image"]
    out, thay = [], set()
    for d in SK:
        if d["type"] != "san_sang" or d["pod"] in thay:
            continue
        thay.add(d["pod"]); o = d.get("lech_gio") or 0
        p = pods.get(d["pod"], {}); bd, ss = d["t_bat_dau"] + o, d["t_san_sang"] + o
        tao = p.get("tao")
        x = next((l for l in reversed(lich) if tao and l["hanh_dong"] != "khong_doi" and l["luc_ra_lenh"] - 2 <= tao <= l["luc_ra_lenh"] + 180), None)
        s = lambda a, b: round(max(0, b - a), 1) if a and b else None
        # Kubernetes chi ghi gio tao pod den giay: khong de moc nay som hon luc ra lenh, de cac chang cong lai bang Tong
        moc = max(tao, x["luc_ra_lenh"]) if x and tao else tao
        r = {"pod": d["pod"], "node": d["node"], "phien_ban": d["phien_ban"], "theo_lich": bool(x), "gio_hen": x and x.get("gio_hen"), "hanh_dong": x and x["hanh_dong"],
             "luc_san_sang": ss, "lich_den_ra_lenh": x and s(x.get("gio_hen"), x["luc_ra_lenh"]), "ra_lenh_den_tao_pod": x and s(x["luc_ra_lenh"], tao),
             "tai_image_va_tao_container": s(moc, bd), "nap_thu_vien": s(d["t_bat_dau"], d["t_thu_vien"]), "nap_mo_hinh": s(d["t_thu_vien"], d["t_mo_hinh"]),
             "chay_thu": s(d["t_mo_hinh"], d["t_san_sang"]), "tong": x and s(x.get("gio_hen"), ss), "k8s_thay_ready": p.get("ready"), "lech_gio": d.get("lech_gio")}
        m = [t for t in tai if tao and t.get("xong") and tao - 5 <= t["xong"] + o <= ss + 5 and t.get("phien_ban") == d["phien_ban"]]
        r["rieng_tai_image"] = m[-1]["giay"] if m else None
        out.append(r)
    return out


def tai_nguyen():
    pod = max((k[0] for k in MAU if k != "nen"), key=lambda p: max(v["luc"] for k, v in MAU.items() if k != "nen" and k[0] == p), default=None)
    out = []
    for ten, k in (("truoc_trien_khai", "nen"), ("cho_video", (pod, "cho_video")), ("nhan_dien", (pod, "nhan_dien"))):
        a = MAU.get(k)
        out.append({"trang_thai": ten, "so_mau": a and a["n"], "tb": a and {c: round(v / a["n"], 1) for c, v in a["tong"].items()}, "max": a and a["max"]})
    return out


def video():
    return [d for d in SK if d["type"] == "tong_ket"]


CT = ["phien_ban", "hanh_dong", "lich_den_ra_lenh", "ra_lenh_den_tao_pod", "tai_image_va_tao_container", "rieng_tai_image", "nap_thu_vien", "nap_mo_hinh", "chay_thu", "tong"]


def bang(ten):
    s = io.StringIO(); w = csv.writer(s); g = lambda t: t and time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(t + 7 * 3600))
    if ten == "trien-khai":
        w.writerow(["pod", "gio_hen", "luc_san_sang"] + CT[:2] + [c + "_s" for c in CT[2:]])
        for r in trien_khai():
            w.writerow([r["pod"], g(r["gio_hen"]), g(r["luc_san_sang"])] + [r[c] for c in CT])
    elif ten == "tai-nguyen":
        c4 = ["cpu_container", "ram_container", "cpu_nut", "ram_nut"]
        w.writerow(["trang_thai", "so_mau"] + [c + "_tb" for c in c4] + [c + "_max" for c in c4])
        for r in tai_nguyen():
            w.writerow([r["trang_thai"], r["so_mau"]] + [(r[k] or {}).get(c) for k in ("tb", "max") for c in c4])
    else:
        ph = ["video", "ten", "phien_ban", "mo_hinh", "rong", "cao", "so_khung", "video_giay", "xu_ly_giay", "fps", "thoi_gian_thuc"]
        tkc = ["suy_luan_ms", "cpu_container", "ram_container", "cpu_nut", "ram_nut", "rtt_ms"]; ps = ["so_goi", "lan_loi", "byte_len_cloud", "byte_video", "byte_ra"]
        w.writerow(ph + [f"{c}_{k}" for c in tkc for k in ("tb", "p95", "max")] + ps)
        for r in video():
            w.writerow([r.get(c) for c in ph] + [r[c][k] for c in tkc for k in ("tb", "p95", "max")] + [r.get(c) for c in ps])
    return ("\ufeff" + s.getvalue()).encode()


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    disable_nagle_algorithm = True

    def tra(self, code, body, ctype="application/json", ten=None):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body))); self.send_header("Cache-Control", "no-store")
        if ten:
            self.send_header("Content-Disposition", f'attachment; filename="{ten}"')
        self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/api/gio":
            return self.tra(200, {"gio": time.time()})
        if p == "/":
            with open(f"{HERE}/bang.html", "rb") as f:
                return self.tra(200, f.read(), "text/html; charset=utf-8")
        with L:
            if p == "/api/tong-hop":
                return self.tra(200, {"gio": time.time(), "trien_khai": trien_khai(), "tai_nguyen": tai_nguyen(), "video": video(), "song": SONG,
                                      "lich": [d for d in SK if d["type"] == "lich"][-5:]})
            if p in ("/trien-khai.csv", "/tai-nguyen.csv", "/nhan-dien.csv"):
                return self.tra(200, bang(p[1:-4]), "text/csv; charset=utf-8", p[1:])
        self.tra(404, {"loi": "khong thay"})

    def do_POST(self):
        b = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if self.path != "/api/bao":
            return self.tra(404, {"loi": "khong thay"})
        try:
            d = json.loads(b); assert isinstance(d["type"], str)
            d["luc_nhan"] = time.time()
            with L:
                moi = them(d)
                if d.get("pod") and d["type"] not in ("lich", "nen", "tai_image"):
                    SONG.update(luc=d["luc_nhan"], pod=d["pod"], node=d.get("node"), phien_ban=d.get("phien_ban"))
                    if d["type"] == "ket_qua":
                        SONG["ket_qua"] = d
                    elif d["type"] in ("tong_ket", "loi", "san_sang"):
                        SONG.pop("ket_qua", None)
        except (ValueError, KeyError, AssertionError, TypeError):
            return self.tra(400, {"loi": "goi tin sai"})
        self.tra(200, {"ok": True})
        if moi and d["type"] == "san_sang":
            threading.Thread(target=theo_pod, args=(d["pod"],), daemon=True).start()
        if d["type"] in ("lich", "san_sang", "tong_ket", "loi"):
            print(time.strftime("%H:%M:%S", time.gmtime(time.time() + 7 * 3600)), d["type"], d.get("pod"), d.get("hanh_dong") or d.get("ten") or "", flush=True)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    os.makedirs(DATA, exist_ok=True)
    for f in ("su-kien.jsonl", "mau.jsonl"):
        if os.path.exists(os.path.join(DATA, f)):
            for dong in open(os.path.join(DATA, f)):
                try:
                    nho(json.loads(dong))
                except (ValueError, KeyError):
                    pass
    ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()
