#!/usr/bin/env python3
"""Viec ngan chay tren edge trong mot Job (k8s/don-image.yaml), do 5-do-do-tre.py tren cloud tao ra. O dia cua may edge gan chi doc vao /host.
  xoa   xoa image cac model tren edge, de do truong hop edge chua co image. Lop nen van con vi agent dang dung. Giong xoa-image.sh
  log   doc log containerd, bao cloud-control moi lan tai image mat may giay"""
import datetime, json, os, re, subprocess, sys, urllib.request

E = os.environ.get
CLOUD, EDGE, KHO, MAY = E("CLOUD", "http://192.168.74.10:30810"), E("EDGE", "?"), E("KHO", "192.168.74.10:5000"), E("MAY", "/host")


def may(*lenh):
    """Chay mot lenh cua chinh may edge."""
    r = subprocess.run(["chroot", MAY, *lenh], capture_output=True, text=True, errors="replace", timeout=90)
    if r.returncode:
        sys.exit(f"LOI {' '.join(lenh)}: {r.stderr.strip()[-300:]}")
    return r.stdout


def image():
    """[(ten, ma)] cac image dang co tren edge. Cot 1 la ten, cot 3 la ma."""
    return [(c[0], c[2]) for c in map(str.split, may("ctr", "-n", "k8s.io", "images", "ls").splitlines()[1:]) if len(c) > 2]


def cua_model(ds):
    return {ma for ten, ma in ds if ten.startswith(KHO + "/") and not re.match(r"(agent-luong|yolo11-edge|nen)[:@]", ten[len(KHO) + 1:])}


def xoa():
    ds = image(); ma = cua_model(ds)
    for ten, m in ds:
        if m in ma:
            may("ctr", "-n", "k8s.io", "images", "rm", "--sync", ten); print("da xoa", ten, flush=True)
    if cua_model(image()):
        sys.exit("LOI: van con image model")
    print("edge khong con image model nao")


def giay(s):
    """1m2.5s, 16.1s, 850.12ms -> so giay"""
    return round(sum(float(n) * {"h": 3600, "m": 60, "s": 1, "ms": 0.001, "µs": 1e-6}[d] for n, d in re.findall(r"([\d.]+)(ms|µs|h|m|s)", s)), 2)


def log():
    ds = []
    for l in may("journalctl", "-u", "containerd", "--since", "-120min", "-o", "cat", "--no-pager").splitlines():
        m = re.search(r'time="([^"]+)".*Pulled image \\"(' + re.escape(KHO) + r'[^"\\]+)\\".* in ([\d.]+[a-zµ][\w.µ]*)', l)
        if m:
            ds.append({"luc": datetime.datetime.fromisoformat(m[1]).timestamp(), "image": m[2], "giay": giay(m[3])}); print(m[1], m[2], m[3])
    r = urllib.request.Request(CLOUD + "/api/tai-image", json.dumps({"edge": EDGE, "ds": ds}).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=10) as f:
        print(len(ds), "lan tai image", f.read().decode())


if __name__ == "__main__":
    {"xoa": xoa, "log": log}[sys.argv[1]]()
