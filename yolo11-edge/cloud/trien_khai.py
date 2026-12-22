#!/usr/bin/env python3
"""Lich (CronJob) tren cloud chay file nay dung gio hen:
hoi kho image phien ban moi nhat -> ap Deployment YOLO len Kubernetes -> ghi lai moc gio cho phan do.
Phien ban khong doi thi Kubernetes giu nguyen pod dang chay."""
import json, os, re, ssl, time, urllib.error, urllib.request

KHO, IMG = os.environ.get("KHO", "192.168.74.10:5000"), "yolo11-edge"
API = f"https://{os.environ['KUBERNETES_SERVICE_HOST']}:{os.environ['KUBERNETES_SERVICE_PORT']}"
SA = os.environ.get("SA_DIR", "/var/run/secrets/kubernetes.io/serviceaccount")
DEP = "/apis/apps/v1/namespaces/default/deployments/yolo-edge"
CTX = ssl.create_default_context(cafile=SA + "/ca.crt")


def api(method, path, body=None, ctype="application/json"):
    with open(SA + "/token") as f:
        rq = urllib.request.Request(API + path, body, {"Authorization": "Bearer " + f.read(), "Content-Type": ctype}, method=method)
    with urllib.request.urlopen(rq, timeout=20, context=CTX) as r:
        return json.load(r)


with urllib.request.urlopen(f"http://{KHO}/v2/{IMG}/tags/list", timeout=10) as r:
    tags = json.load(r).get("tags") or []
ds = sorted((t for t in tags if re.fullmatch(r"v\d+", t)), key=lambda t: int(t[1:]))
if not ds:
    raise SystemExit(f"Kho chua co phien ban nao cua {IMG}")
moi = f"{KHO}/{IMG}:{ds[-1]}"
try:
    d = api("GET", DEP); cu, rep = d["spec"]["template"]["spec"]["containers"][0]["image"], d["spec"].get("replicas", 1)
except urllib.error.HTTPError as e:
    if e.code != 404:
        raise
    cu, rep = None, 0
viec = "trien_khai_moi" if not cu or not rep else "khong_doi" if cu == moi else "cap_nhat"
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "yolo.yaml")) as f:
    yaml = f.read().replace("{{IMAGE}}", moi)
luc = time.time()
api("PATCH", DEP + "?fieldManager=lich-yolo&force=true", yaml.encode(), "application/apply-patch+yaml")
pod = os.environ.get("POD_NAME", "")
m = re.search(r"-(\d{8})-[a-z0-9]{5}$", pod)      # ten Job cua CronJob mang gio hen, tinh bang phut
print(f"{viec}: {cu} -> {moi}", flush=True)
bao = {"type": "lich", "id": "lich-" + pod + str(luc), "gio_hen": int(m[1]) * 60 if m else None, "luc_ra_lenh": luc, "hanh_dong": viec, "image_cu": cu, "image": moi}
for _ in range(10):
    try:
        urllib.request.urlopen(urllib.request.Request(os.environ.get("MAY_CHU", "http://yolo-cloud:8080") + "/api/bao", json.dumps(bao).encode(), {"Content-Type": "application/json"}), timeout=5).read()
        break
    except OSError as e:
        print("chua ghi duoc so do:", e, flush=True); time.sleep(3)
