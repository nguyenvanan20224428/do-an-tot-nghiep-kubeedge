#!/usr/bin/env python3
"""edge2:  python3 do-edge2.py truoc      -> do CPU/RAM edge2 trong 60 giay truoc khi trien khai
           python3 do-edge2.py tai-image  -> lay thoi gian tai image tu log containerd
Ket qua duoc gui len trang so do tren cloud."""
import datetime as dt, json, re, subprocess, sys, time, urllib.request
CLOUD = "http://192.168.74.10:30800/api/bao"


def gui(d):
    r = urllib.request.Request(CLOUD, json.dumps(d).encode(), {"Content-Type": "application/json"})
    urllib.request.urlopen(r, timeout=5).read()


def nut():
    v = list(map(int, open("/proc/stat").readline().split()[1:9]))
    m = {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo") if ":" in l}
    return sum(v), v[3] + v[4], (m["MemTotal"] - m["MemAvailable"]) / 1024


def phan_tich(dong):
    m = re.search(r'time="([^"]+)".*Pulled image .*?yolo11-edge:(v\d+).*?size \\?"(\d+)\\?" in ([\dhmsµun.]+)', dong)
    if not m:
        return None
    dv = {"h": 3600, "m": 60, "s": 1, "ms": 1e-3, "us": 1e-6, "µs": 1e-6, "ns": 1e-9}
    giay = sum(float(a) * dv[b] for a, b in re.findall(r"([\d.]+)(ms|us|µs|ns|h|m|s)", m[4]))
    luc = dt.datetime.fromisoformat(re.sub(r"\.\d+", "", m[1]).replace("Z", "+00:00")).timestamp()
    return {"type": "tai_image", "id": f"tai-{m[2]}-{luc}", "phien_ban": m[2], "xong": luc, "giay": round(giay, 1), "byte": int(m[3])}


if __name__ == "__main__":
    if sys.argv[1:] == ["truoc"]:
        print("Dang do 60 giay, dung chay gi khac tren edge2...")
        a, i, _ = nut(); t, r = time.time(), []
        while time.time() - t < 60:
            time.sleep(1); r.append(nut()[2])
        a2, i2, _ = nut()
        d = {"type": "nen", "cpu_nut": round(100 * (1 - (i2 - i) / (a2 - a)), 1), "ram_nut": round(sum(r) / len(r)), "ram_nut_max": round(max(r))}
        gui(d); print(f"Truoc khi trien khai: CPU {d['cpu_nut']}%, RAM {d['ram_nut']} MB (cao nhat {d['ram_nut_max']} MB). Da gui len cloud.")
    elif sys.argv[1:] == ["tai-image"]:
        o = subprocess.run(["sudo", "journalctl", "-u", "containerd", "--since", "-1 day", "-o", "cat", "--no-pager"], capture_output=True, text=True).stdout
        ds = [l for l in o.splitlines() if "yolo11-edge" in l and "ulled image" in l]
        kq = [x for x in map(phan_tich, ds) if x]
        for x in kq:
            gui(x); print(f"{x['phien_ban']}: tai image {x['giay']} giay, {x['byte']/1e6:.0f} MB. Da gui len cloud.")
        if not kq:
            print("Khong thay dong 'Pulled image' trong log containerd." if not ds else "Khong doc duoc dinh dang cac dong nay:\n" + "\n".join(ds[-3:]))
    else:
        sys.exit("dung: python3 do-edge2.py truoc | tai-image")
