"""Kiểm tra website ghi trong hồ sơ có đúng là trang của chính đơn vị hay không.

Cách dùng:
    python tools/kiem_tra_website.py [tệp-ra.json]     (mặc định .cache/website.json)

Với mỗi hồ sơ có website: tải trang chủ, ghi mã trả về, địa chỉ cuối, tiêu đề, đoạn chữ đầu
và các dấu hiệu cần người xem lại:
    mac_dinh        trang mặc định của máy chủ, WordPress mới cài, trang mẫu chưa sửa
    do_ten_mien     trang đỗ hoặc rao bán tên miền
    tam_ngung       hosting tạm ngừng, bảo trì, đang xây dựng
    doi_ten_mien    chuyển sang tên miền khác
    trung_noi_dung  giống hệt tiêu đề của hồ sơ khác
    khong_thay_ten  không thấy tên đơn vị trên trang
    trong           trang hầu như không có chữ (có thể do trang chạy bằng JavaScript)
    loi             không tải được
Công cụ chỉ đánh dấu, không tự sửa hồ sơ. Lỗi tải và trang trống chưa đủ để kết luận.
"""
import concurrent.futures, glob, html, json, os, re, ssl, sys, unicodedata, urllib.error, urllib.parse, urllib.request
from collections import defaultdict
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, ".cache", "website.json")
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; VietnamInnovationMap-LinkCheck/0.1; +https://innovation.invietnam.vn)",
           "Accept-Language": "vi,en;q=0.8"}
# So trên chữ đã bỏ dấu, viết thường
SIGNS = {
    "mac_dinh": ["welcome to nginx", "apache2 ubuntu default", "apache2 debian default", "iis windows server", "test page for the",
                 "it works!", "just another wordpress site", "mot trang web moi su dung wordpress", "hello world!", "chao tat ca moi nguoi",
                 "lorem ipsum", "index of /", "default web site page", "default page", "web server's default page", "plesk", "trang mac dinh",
                 "sample page", "website mau", "giao dien mau", "your site title", "my wordpress", "my store", "future home of",
                 "something amazing will be constructed", "successfully installed the litespeed", "designed by zozothemes",
                 "deployment could not be found", "deployment_not_found", "site not found | framer"],
    "do_ten_mien": ["domain is for sale", "may be for sale", "parked free", "forsale.", "domain for sale", "buy this domain", "this domain is parked", "parked domain", "domain parking",
                    "sedoparking", "hugedomains", "dan.com", "afternic", "related searches", "ten mien nay da duoc dang ky",
                    "ten mien dang duoc rao ban", "ban ten mien", "domain has expired", "ten mien da het han", "ten mien het han"],
    "tam_ngung": ["account suspended", "account has been suspended", "tam ngung", "coming soon", "under construction", "dang xay dung",
                  "dang duoc xay dung", "dang bao tri", "maintenance mode", "sap ra mat"],
}
GENERIC = set("cong ty co phan tnhh mtv ctcp jsc ltd group truong dai hoc cao dang trung tam vien quy the and for cua viet nam vietnam "
              "startup du an nghe khoi nghiep sang tao doi moi san pham dich vu phat trien dau tu ventures capital fund thuong mai mot thanh "
              "vien san xuat giai phap ung dung ha noi nang chi minh thanh pho tinh so khoa hoc".split())


def fold(s):
    s = (s or "").replace("đ", "d").replace("Đ", "D")
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).lower()
    return re.sub(r"\s+", " ", s)


def host(u):
    return re.sub(r"^www\.", "", (urllib.parse.urlparse(u).hostname or "").lower())


class Redirect(urllib.request.HTTPRedirectHandler):
    # Python trước 3.11 không tự theo mã 308
    def http_error_308(self, req, fp, code, msg, headers):
        return self.http_error_301(req, fp, 301, msg, headers)


urllib.request.install_opener(urllib.request.build_opener(Redirect))


def fetch(url):
    req = urllib.request.Request(url, headers=HEADERS)
    note = ""
    try:
        r = urllib.request.urlopen(req, timeout=25)
    except urllib.error.HTTPError:
        raise
    except urllib.error.URLError as e:
        # Chỉ đọc trang công khai: chứng chỉ lỗi vẫn đọc nội dung nhưng ghi lại
        if not isinstance(e.reason, ssl.SSLError):
            raise
        note = "chứng chỉ SSL lỗi"
        r = urllib.request.urlopen(req, timeout=25, context=ssl._create_unverified_context())
    with r:
        raw = r.read(1_500_000)
        return r.status, r.geturl(), raw.decode(r.headers.get_content_charset() or "utf-8", "replace"), note


def check(a):
    names = list(a["name"].values()) + (a.get("alt_names") or [])
    rec = {"id": a["id"], "name": a["name"]["vi"], "website": a["website"], "flags": []}
    try:
        rec["status"], rec["final"], page, note = fetch(a["website"])
        if note:
            rec["note"] = note
    except Exception as e:
        code = getattr(e, "code", None)
        if code == 404:
            # Trang 404 của nhà cung cấp hosting cho biết bản triển khai không còn
            seen = fold(e.read(20_000).decode("utf-8", "replace"))
            rec["signs"] = [w for w in SIGNS["mac_dinh"] if w in seen]
        rec.update(status=code, error=str(getattr(e, "reason", None) or e)[:120], flags=["loi"] + (["mac_dinh"] if rec.get("signs") else []))
        return rec
    m = re.search(r"<title[^>]*>(.*?)</title>", page, re.S | re.I)
    rec["title"] = re.sub(r"\s+", " ", html.unescape(m.group(1))).strip()[:140] if m else ""
    metas = " ".join(re.findall(r"<meta[^>]+content=[\"']([^\"']{3,300})", page, re.I))
    body = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style|noscript)\b.*?</\1>", " ", page, flags=re.S | re.I)))
    body = re.sub(r"\s+", " ", body).strip()
    rec["text"] = body[:220]
    seen = fold(f"{rec['final']} {rec['title']} {html.unescape(metas)} {body}")
    for flag, words in SIGNS.items():
        hit = [w for w in words if w in seen]
        if hit:
            rec["flags"].append(flag)
            rec.setdefault("signs", []).extend(hit)
    if host(rec["final"]) != host(a["website"]):
        rec["flags"].append("doi_ten_mien")
    words = {w for n in names for w in re.findall(r"[a-z0-9]+", fold(n)) if len(w) > 2 and w not in GENERIC}
    # Tên trên trang hay viết liền ("BlueZone"), nên so cả dạng bỏ khoảng trắng
    joined = re.sub(r"[^a-z0-9]", "", seen)
    if words and not any(w in joined for w in words):
        rec["flags"].append("khong_thay_ten")
    if len(body) < 150:
        rec["flags"].append("trong")
    return rec


if __name__ == "__main__":
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    actors = [yaml.load(open(p, encoding="utf-8"), loader) for p in sorted(glob.glob(os.path.join(ROOT, "data", "*", "actors", "*.yaml")))]
    actors = [a for a in actors if a.get("website")]
    with concurrent.futures.ThreadPoolExecutor(16) as pool:
        rows = list(pool.map(check, actors))
    titles = defaultdict(list)
    for r in rows:
        if r.get("title"):
            titles[r["title"]].append(r)
    for same in titles.values():
        if len(same) > 1:
            for r in same:
                r["flags"].append("trung_noi_dung")
    os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
    json.dump(rows, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    bad = [r for r in rows if r["flags"]]
    print(f"{len(rows)} hồ sơ có website, {len(bad)} cần xem lại. Chi tiết: {OUT}")
    for r in bad:
        print(f"{r['id']} | {r['website']} | {','.join(r['flags'])} | {r.get('title') or r.get('error', '')}")
