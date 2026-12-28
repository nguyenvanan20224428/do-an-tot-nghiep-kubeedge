#!/usr/bin/env python3
"""cloud: ghi cac model trong models/danh-sach.json vao Model registry.
Them model moi: dung them-model.py."""
import json, os, sys, urllib.error, urllib.request
os.chdir(os.path.dirname(os.path.abspath(__file__)))
KHO, REG, V = os.environ.get("KHO", "192.168.74.10:5000"), os.environ.get("REGISTRY", "http://192.168.74.10:30820"), open("PHIEN_BAN").read().strip()
KIEU = "application/vnd.oci.image.index.v1+json,application/vnd.oci.image.manifest.v1+json,application/vnd.docker.distribution.manifest.v2+json,application/vnd.docker.distribution.manifest.list.v2+json"


def manifest(ten, ref):
    with urllib.request.urlopen(urllib.request.Request(f"http://{KHO}/v2/{ten}/manifests/{ref}", headers={"Accept": KIEU}), timeout=10) as r:
        m = json.load(r)
    return manifest(ten, [x for x in m["manifests"] if x.get("platform", {}).get("os") == "linux"][0]["digest"]) if "manifests" in m else m


for m in json.load(open("models/danh-sach.json")):
    i, f, _, _ = (m.pop(k) for k in ("id", "file", "url", "sha256"))
    try:
        lop = [x["size"] for x in manifest(f, V)["layers"]]
    except (urllib.error.URLError, KeyError, IndexError) as e:
        sys.exit(f"LOI: khong thay image {KHO}/{f}:{V} trong Model repo ({e}). Chay ./1-dong-goi.sh truoc")
    d = {**m, "phien_ban": V, "image": f"{KHO}/{f}:{V}", "dung_luong_mb": round(os.path.getsize(f"image/models/{f}.onnx") / 1e6, 1), "image_mb": round(sum(lop) / 1e6, 1), "ten_cau_hinh": i + ".yaml", "cau_hinh": open(f"models/{i}.yaml").read()}
    urllib.request.urlopen(urllib.request.Request(f"{REG}/api/models/{i}", json.dumps(d).encode(), {"Content-Type": "application/json"}, method="PUT"), timeout=10).read()
    print(f"  da ghi {i:14s} image {d['image_mb']:.0f} MB, rieng lop model {lop[-1] / 1e6:.0f} MB")
