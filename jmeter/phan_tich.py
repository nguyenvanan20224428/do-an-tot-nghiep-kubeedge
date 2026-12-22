# Tinh thong luong, thoi gian phan hoi va ty le loi tu file .jtl cua JMeter.
# Chay: python3 phan_tich.py kb1-lan1.jtl kb1-lan2.jtl ...
import sys, csv, statistics as st
def pct(xs, p):
    xs = sorted(xs); k = (len(xs)-1)*p/100; f = int(k); c = min(f+1, len(xs)-1)
    return xs[f] + (xs[c]-xs[f])*(k-f)
for path in sys.argv[1:]:
    rows = list(csv.DictReader(open(path, encoding='utf-8')))
    t0 = min(int(r['timeStamp']) for r in rows)
    t_end = max(int(r['timeStamp'])+int(r['elapsed']) for r in rows)
    el = [int(r['elapsed']) for r in rows]
    ok = [r for r in rows if r['success']=='true']
    # giai doan on dinh: sau 30 giay tang dan
    steady = [int(r['elapsed']) for r in rows if int(r['timeStamp'])-t0 >= 30000]
    dur = (t_end-t0)/1000
    print(f"== {path}")
    print(f"  tong request={len(rows)}  loi={len(rows)-len(ok)} ({(len(rows)-len(ok))/len(rows)*100:.2f}%)  thoi gian={dur:.0f}s  thong luong={len(rows)/dur:.2f} req/s")
    print(f"  toan bo:   avg={st.mean(el):.0f}  p50={pct(el,50):.0f}  p90={pct(el,90):.0f}  p95={pct(el,95):.0f}  p99={pct(el,99):.0f}  max={max(el)} ms")
    print(f"  on dinh (sau 30s): n={len(steady)} thong luong={len(steady)/(dur-30):.2f} req/s avg={st.mean(steady):.0f} p50={pct(steady,50):.0f} p90={pct(steady,90):.0f} p95={pct(steady,95):.0f} ms")
