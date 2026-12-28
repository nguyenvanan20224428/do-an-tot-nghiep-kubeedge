#!/usr/bin/env python3
"""cloud: them mot model moi vao Model repo va Model registry, he thong van chay.
  ./them-model.py  <id>  <muc_dich>  <co_anh>  <mAP>  <link file .onnx>
Vi du:
  ./them-model.py yolo26n-640 doi-tuong 640 40.1 https://github.com/ultralytics/assets/releases/download/v8.4.0/yolo26n.onnx
Xong thi do toc do, vi cloud-control chi chon model da biet toc do:  ./4-do-toc-do.sh edge2 <id>"""
import hashlib, json, os, re, subprocess, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) != 6:
    sys.exit(__doc__)
i, md, z, do, url = sys.argv[1:]
f = re.sub(r"\.onnx$", "", url.split("/")[-1].split("?")[0]); ten = f"image/models/{f}.onnx"
if not re.fullmatch(r"[a-z0-9][a-z0-9.-]{0,60}", i) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,60}", f) or not url.endswith(".onnx"):
    sys.exit("id va ten file chi dung chu thuong, so, dau gach ngang; link phai ket thuc bang .onnx")
os.makedirs("image/models", exist_ok=True)
if not os.path.exists(ten):
    if subprocess.run(["wget", "-q", "--show-progress", "-O", ten + ".tai", url]).returncode:
        sys.exit("LOI: khong tai duoc " + url)
    os.replace(ten + ".tai", ten)
with open(ten, "rb") as g:
    ma = hashlib.sha256(g.read()).hexdigest()
with open("models/danh-sach.json") as g:
    ds = [m for m in json.load(g) if m["id"] != i]
ds.append({"id": i, "ten": f, "muc_dich": md, "file": f, "dau_vao": int(z), "do_chinh_xac": float(do), "cpu_can": 1.5, "url": url, "sha256": ma})
with open("models/yolo11n-640.yaml") as g:                     # file cau hinh trien khai: lay tu yolo11n-640, doi ten va co anh
    y = g.read().replace("yolo11n-640", i).replace('{name: DAU_VAO, value: "640"}', f'{{name: DAU_VAO, value: "{int(z)}"}}')
with open(f"models/{i}.yaml", "w") as g:
    g.write(y)
with open("models/danh-sach.json", "w") as g:
    g.write("[\n" + ",\n".join("  " + json.dumps(m, ensure_ascii=False) for m in ds) + "\n]\n")
for lenh in (["./1-dong-goi.sh"], ["python3", "dang-ky.py"]):
    if subprocess.run(lenh).returncode:
        sys.exit("LOI o buoc " + " ".join(lenh))
print(f"\nXONG. Con lai: ./4-do-toc-do.sh edge2 {i}")
