#!/usr/bin/env python3
"""Tìm tọa độ cho hồ sơ đã có địa chỉ, dùng dữ liệu mở Overture Maps (gồm OpenStreetMap).

    pip install pyarrow shapely pyyaml
    python3 tools/tim_toa_do.py            # chỉ thống kê
    python3 tools/tim_toa_do.py --ghi      # ghi coordinates, coordinates_source vào hồ sơ

Chỉ làm với TP.HCM, Hà Nội, Đà Nẵng và chỉ với hồ sơ chưa có tọa độ. Ba mức chính xác:
- số nhà: có địa điểm mang đúng số nhà, đúng đường, trong đúng phường hoặc quận
- đoạn đường: suy từ các số nhà lân cận cùng đường, hoặc đoạn đường ngắn trong phường
- tên đường: điểm giữa đoạn đường nằm trong phường
Không đủ chứng cứ thì bỏ qua, không đoán theo tâm phường.
"""
import collections, glob, math, os, re, statistics as st, sys, unicodedata
from pathlib import Path
import pyarrow.compute as pc, pyarrow.dataset as ds, pyarrow.fs as fs, pyarrow.parquet as pq
import yaml
from shapely import geometry as G, ops, wkb

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.environ.get("OVERTURE_CACHE", "/tmp/overture")
RELEASE = "2026-12-16.0"
SOURCE = "Overture Maps, OpenStreetMap 12/2026"
BOX = {"dn": (107.9, 15.4, 108.7, 16.25), "hcm": (106.3, 10.3, 107.6, 11.55), "hn": (105.6, 20.8, 106.05, 21.25)}
REGION = {"ho-chi-minh": "hcm", "da-nang": "dn", "ha-noi": "hn"}
COLS = {"place": ("places", ["geometry", "names", "addresses", "confidence"]),
        "division_area": ("divisions", ["geometry", "names", "subtype", "country"]),
        "segment": ("transportation", ["geometry", "names", "subtype"])}


def download():
    """Tải phần dữ liệu của ba thành phố từ kho công khai, chỉ tải khi chưa có."""
    os.makedirs(CACHE, exist_ok=True)
    s3 = fs.S3FileSystem(anonymous=True, region="us-west-2", proxy_options=os.environ.get("HTTPS_PROXY"))
    for b, (x0, y0, x1, y1) in BOX.items():
        for t, (theme, cols) in COLS.items():
            out = f"{CACHE}/{b}_{t}.parquet"
            if os.path.exists(out):
                continue
            d = ds.dataset(f"overturemaps-us-west-2/release/{RELEASE}/theme={theme}/type={t}/", filesystem=s3, format="parquet")
            f = ((pc.field("bbox", "xmin") < x1) & (pc.field("bbox", "xmax") > x0) & (pc.field("bbox", "ymin") < y1) & (pc.field("bbox", "ymax") > y0))
            pq.write_table(d.to_table(filter=f, columns=cols), out)


def na(s):
    s=unicodedata.normalize('NFD',(s or '').replace('Đ','D').replace('đ','d')).encode('ascii','ignore').decode().lower()
    return re.sub(r'\s+',' ',s).strip()
WORDS=[(r'cach mang thang (8|tam)|cmt ?8|cmt8','cach mang thang tam'),(r'\b(3|ba)[ ]?(/|-|thang)[ ]?(2|hai)\b','ba thang hai'),(r'\b29(?:/|-| thang |th )(?:0?3|march)\b','hai chin thang ba'),(r'\b30[ ]?(/|-|thang)[ ]?0?4\b','ba muoi thang tu'),(r'\b0?2[ ]?(/|-|thang)[ ]?0?9\b','hai thang chin'),(r'\b0?3[ ]?(/|-|thang)[ ]?0?2\b','ba thang hai'),(r'\bql ?(\d+)',r'quoc lo \1'),(r'\btl ?(\d+)',r'tinh lo \1')]
def words(s):
    for a,b in WORDS: s=re.sub(a,b,s)
    return s
def street(s):
    s=words(na(s)); s=re.sub(r'\(.*?\)','',s)
    s=re.sub(r'^(duong|d\.|pho|dg\.?|street|str\.?|st\.)\s*','',s); s=re.sub(r'\b(street|str|st|road|rd)\.?$','',s)
    s=re.sub(r'^(so|no\.?) (\d)',r'\2',s); s=re.sub(r'\b0+(\d)',r'\1',s)
    return re.sub(r'[^a-z0-9 ]+',' ',s).strip()
NUM=re.compile(r'^(?:so nha|so|no\.?|sn|lo)?\s*([0-9]+[a-z]?(?:\s?bis)?(?:\s?[-/+]\s?[0-9]+[a-z]?|\s?[-/][a-z](?=[\s,]))*)(?=[\s,.]|$)[\s,.]*(.*)$')
SKIP=re.compile(r'^(tang|lau|phong|p\.|toa|toa nha|can ho|can|tret|chung cu|khu pho|kp|khu |ap |to |block|building|floor|l\d|unit|room|\d+(st|nd|rd|th) floor)')
ADM=re.compile(r'^(phuong|p\.|p ?\d|quan|q\.|q ?\d|huyen|xa|tp|thanh pho|thi xa|tx|thi tran|viet nam|vietnam|ward|district|dist)|(district|ward|dist\.? ?\d*|city)$|^(ho chi minh|hcm|da nang|ha noi|thu duc)')
def parse(a):
    toks=[t.strip() for t in na(a).replace(';',',').split(',') if t.strip()]
    for i,t in enumerate(toks):
        if SKIP.match(t):
            m=re.search(r'\b(?:so )(\d+[a-z]?(?:[/-]\d+[a-z]?)*) (duong .+|[a-z].+)$',t)
            if not m: continue
            return m[1],street(m[2])
        if ADM.search(t): 
            if i: break
            continue
        m=NUM.match(words(t)) if not re.match(r'^(ba thang hai|ba muoi)',words(t)) else None
        if m:
            n=re.sub(r'\s','',m[1]); r=m[2].strip()
            if not r and i+1<len(toks) and not ADM.search(toks[i+1]): r=toks[i+1]
            r=re.sub(r'^(hem|ngo|kiet|ngach)\s*[\d/a-z-]*\d[\d/a-z-]*\s*,?\s*','',r)
            if not r and i+1<len(toks) and not ADM.search(toks[i+1]): r=toks[i+1]
            r=re.split(r'\b(?:phuong \d|quan \d|q\.? ?\d|p\.? ?\d|phuong (?=ben|tan|phu|an |hoa|binh|sai|gia))',r)[0]
            s=street(r)
            n=re.sub(r'(?<!\d)0+(?=\d)','',n)
            if len(s)>=2 or s.isdigit(): return n,s
    return None,None
def km(a,b):
    return math.hypot((a[0]-b[0])*math.cos(math.radians(a[1])),a[1]-b[1])*111.2

class Area:
    pass

def load(b):
    A=Area(); A.idx=collections.defaultdict(list)
    for x in pq.read_table(f'{CACHE}/{b}_place.parquet').to_pylist():
        if (x['confidence'] or 0)<.3: continue
        for ad in x['addresses'] or []:
            n,s=parse(ad['freeform'] or '')
            if not n: continue
            g=wkb.loads(x['geometry']); A.idx[s].append((n,(g.x,g.y),dist(ad['locality'])))
    A.ward={}
    for x in pq.read_table(f'{CACHE}/{b}_division_area.parquet').to_pylist():
        if x['subtype']=='locality' and x['country']=='VN':
            k=na(x['names']['primary'])
            if re.match('(phuong|xa|dac khu) ',k): A.ward.setdefault(re.sub('^(phuong|xa|dac khu) ','',k),[]).append(wkb.loads(x['geometry']).buffer(.002))
    A.st=collections.defaultdict(list)
    for x in pq.read_table(f'{CACHE}/{b}_segment.parquet').to_pylist():
        if x['subtype']=='road' and x['names'] and x['names'].get('primary'): A.st[street(x['names']['primary'])].append(wkb.loads(x['geometry']))
    return A
def dist(l):
    l=na(l); l=re.sub(r'^(quan|q\.?|huyen|thanh pho|tp\.?|thi xa|district|dist\.?)\s*','',l); return re.sub(r' (district|city)$','',l).strip()
def scope(a,A):
    t=na(a); w=None;d=None
    m=re.findall(r'(?:phuong|p\.|xa)\s*([a-z0-9 ]+?)(?=[,.\-(]|$| quan| tp| thanh pho)',t)
    for x in m:
        x=re.sub(r'^0+','',x.strip())
        if x in A.ward: w=A.ward[x]; break
    m=re.search(r'(?:quan|q\.?|huyen|district)\s*(\d+|[a-z ]+?)(?=[,.\-]|$| tp| thanh pho| ho chi)',t)
    if m: d=dist(m[1])
    elif 'thu duc' in t: d='thu duc'
    elif 'vung tau' in t and re.search(r'(thanh pho|tp\.?) vung tau',t): d='vung tau'
    elif 'thu dau mot' in t: d='thu dau mot'
    return w,d
def main(n): 
    m=re.match(r'\d+',n); return int(m[0])
def tight(ps,r):
    c=(st.median(p[0] for p in ps),st.median(p[1] for p in ps)); near=[p for p in ps if km(p,c)<=r]
    return c,len(near)/len(ps),near
def geocode(a,A,excl=None):
    q,why=geocode0(a,A,excl)
    if q:
        # điểm phải nằm sát con đường cùng tên, nếu đường đó có trong dữ liệu
        line=A.st.get(parse(a)[1],[])
        if line:
            P=G.Point(q); dm=min(l.distance(P) for l in line)*111000; lim=350 if '/' in parse(a)[0] else 120
            if dm>lim: return None,'diem xa con duong cung ten'
    return q,why
def geocode0(a,A,excl=None):
    n,s=parse(a)
    if not n: return None,'khong tach duoc so nha, duong'
    w,d=scope(a,A)
    c=[p for p in A.idx.get(s,[]) if p is not excl]
    line=A.st.get(s,[])
    inw=lambda p:any(g.contains(G.Point(p)) for g in w)
    if w:
        cw=[p for p in c if inw(p[1])]; 
        if d and d!='':
            cd=[p for p in c if p[2]==d]
            if cd and not cw: cw=cd
        c=cw
    elif d: c=[p for p in c if p[2]==d]
    free=not(w or d)
    def onroad(p,m=.06):
        return any(l.distance(G.Point(p))*111<m for l in line)
    ex=[p[1] for p in c if p[0]==n]
    if ex:
        q,f,near=tight(ex,.12)
        if len(near)>=2 and f>=.6: 
            return (st.mean(p[0] for p in near),st.mean(p[1] for p in near)),'số nhà'
        if len(ex)==1 and not free and onroad(ex[0]):
            # số nhà lân cận phải cùng khu vực
            nb=[p[1] for p in c if p[0]!=n and abs(main(p[0])-main(n))<=30]
            if nb and km(tight(nb,.4)[0],ex[0])<.4: return ex[0],'số nhà'
    m=main(n)
    if free:
        ds=collections.Counter(p[2] for p in c if p[2])
        if not ds or ds.most_common(1)[0][1]/sum(ds.values())<.85: return None,'khong co phuong, quan'
        c=[p for p in c if p[2]==ds.most_common(1)[0][0]]; ex=[p[1] for p in c if p[0]==n]
        if len(ex)>=2 and tight(ex,.15)[1]>=.8:
            q=tight(ex,.15)[0]; nb=[p[1] for p in c if p[0]!=n and abs(main(p[0])-m)<=30]
            if len(ex)>=4 or (len(nb)>=2 and tight(nb,.4)[1]>=.75 and km(tight(nb,.4)[0],q)<.4): return q,'số nhà'
        nb=[p[1] for p in c if abs(main(p[0])-m)<=12 and main(p[0])%2==m%2]
        if len(nb)>=4 and tight(nb,.2)[1]>=.8: return tight(nb,.2)[0],'đoạn đường'
        return None,'khong co phuong, quan'
    if '/' in n:
        al=[p[1] for p in c if main(p[0])==m]
    else: al=[]
    nb=al if len(al)>=2 else [p[1] for p in c if abs(main(p[0])-m)<=12 and main(p[0])%2==m%2]
    if len(nb)>=3:
        q,f,near=tight(nb,.2)
        if f>=.6 and len(near)>=3: return (st.mean(p[0] for p in near),st.mean(p[1] for p in near)),'đoạn đường'
    if w and line:
        g=ops.unary_union(line).intersection(ops.unary_union(w))
        if not g.is_empty:
            x0,y0,x1,y1=g.bounds
            L=km((x0,y0),(x1,y1))
            if L<=1.5:
                p=ops.nearest_points(g,g.centroid)[0]; return (p.x,p.y),'đoạn đường' if L<=.4 else 'tên đường'
    return None,'khong du du lieu khop'


def pick_city(a):
    """Địa chỉ được ưu tiên hơn trường region, vì có hồ sơ ghi trụ sở ở thành phố khác."""
    t = na(a["address"])
    if re.search("da nang|hoi an|tam ky", t): return "dn"
    if re.search("ha noi|hanoi", t): return "hn"
    if re.search("ho chi minh|hcm|thu duc", t): return "hcm"
    return REGION.get(a["region"])


def write(path, q, how):
    """Chèn ngay sau trường address, giữ nguyên phần còn lại của tệp."""
    lines = Path(path).read_text(encoding="utf-8").splitlines(keepends=True)
    i = next(k for k, l in enumerate(lines) if l.startswith("address:")) + 1
    while i < len(lines) and lines[i][:1] in (" ", "\n"):
        i += 1
    lines[i:i] = [f"coordinates:\n- {q[0]:.5f}\n- {q[1]:.5f}\n", f"coordinates_source: {SOURCE}, {how}\n"]
    text = "".join(lines)
    c = yaml.safe_load(text)["coordinates"]
    assert abs(c[0] - q[0]) < 1e-4 and abs(c[1] - q[1]) < 1e-4, path
    Path(path).write_text(text, encoding="utf-8")


def run(skip=()):
    download()
    areas = {b: load(b) for b in BOX}
    n = collections.Counter()
    for p in sorted(glob.glob(os.path.join(ROOT, "data", "*", "actors", "*.yaml"))):
        a = yaml.safe_load(Path(p).read_text(encoding="utf-8"))
        if not a.get("address") or a.get("coordinates") or a["id"] in skip:
            continue
        b = pick_city(a)
        q, how = geocode(a["address"], areas[b]) if b else (None, "ngoai 3 thanh pho")
        n[how] += 1
        if q and "--ghi" in sys.argv:
            write(p, q, how)
    for k, v in n.most_common():
        print(v, k)


if __name__ == "__main__":
    run()
