#!/usr/bin/env python3
"""Nhập danh mục công bố của nhóm nghiên cứu I-STAR (Trường ĐH Bách khoa – ĐHĐN)
từ API công khai của I-STAR Research Dashboard vào hồ sơ research-i-star.

    python tools/import_istar.py                 # tải https://i-star.info/wp-json/istar/v1/public
    python tools/import_istar.py duong/dan.json  # hoặc dùng tệp JSON đã lưu từ API đó

Công cụ ghi lại `research.stats` và `research.publications` trong
data/da-nang/actors/research-i-star.yaml; các phần viết tay khác giữ nguyên.

Phạm vi "Đại học Đà Nẵng" dùng đúng quy tắc của dashboard (hàm đối chiếu affiliation
trong app.js, bộ lọc mặc định "Affiliation trong công bố: Đại học Đà Nẵng"): một công bố
thuộc phạm vi khi có affiliation là ĐHĐN hoặc Trường ĐH Bách khoa – ĐHĐN. Công bố còn lại
(thành viên viết khi ở đơn vị khác, phần lớn trước khi về nhóm) được giữ với
`own_affiliation: false`.
"""
import json
import re
import sys
import unicodedata
import urllib.request
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
ACTOR = ROOT / "data" / "da-nang" / "actors" / "research-i-star.yaml"
API = "https://i-star.info/wp-json/istar/v1/public"
DASHBOARD = "https://i-star.info/dashboard/"

TYPE_VI = {"Article": "Bài tạp chí", "Review": "Bài tổng quan", "Conference paper": "Bài hội nghị",
           "Book chapter": "Chương sách", "Erratum": "Erratum", "Note": "Note", "Retracted": "Bài đã rút"}


def _fold(s):
    s = unicodedata.normalize("NFD", s).replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()


_UD = re.compile(r"^(?:(?:the )?university of danang|danang university|universite de danang|(?:dai hoc|dh) danang)(?:\s*(?:\(ud\)|в))?$")
_DUT_SHORT = re.compile(r"^(?:(?:the )?university of (?:science and (?:technology|technolohy)|technology)|(?:truong )?dai hoc bach khoa)(?:\s*\(dut\))?$")
_DUT_FULL = re.compile(r"^(?:(?:the )?danang university of (?:science and technology|technology)|(?:the )?university of science and technology (?:of )?danang|(?:truong )?dai hoc bach khoa (?:thuoc dai hoc |dai hoc )?danang)(?:\s*\(dut\))?$")


def affiliation_scope(p):
    """Trả về (thuộc ĐHĐN, thuộc ĐH Bách khoa) theo quy tắc của dashboard I-STAR."""
    texts = [t for t in [p.get("affiliations"), p.get("authorsWithAffiliations"), *(p.get("institutions") or [])]
             if isinstance(t, str) and t.strip()]
    ud = dut = False
    for t in texts:
        for part in re.split(r"[;\n\r|]", t):
            s = re.sub(r"[‐‑‒–—−]", "-", _fold(part))
            s = re.sub(r"\bda[\s-]*nang\b", "danang", s)
            s = re.sub(r"\s+", " ", s).strip()
            segs = [x.strip() for x in re.split(r"\s*[,\-]\s*", s) if x.strip()]
            is_ud = any(_UD.match(x) for x in segs)
            is_dut = any(_DUT_FULL.match(x) for x in segs)
            near = any(_DUT_SHORT.match(x) and (
                (i > 0 and _UD.match(segs[i - 1])) or (i + 1 < len(segs) and _UD.match(segs[i + 1])))
                for i, x in enumerate(segs))
            dut = dut or is_dut or near
            ud = ud or is_ud or is_dut or near
    return ud, dut


def best_quartile(p):
    for q in p.get("journalQuartiles") or []:
        if q.get("category") == "SJR Best Quartile" and q.get("quartile"):
            return q["quartile"]
    return None


def wos_indexes(p):
    out = []
    for w in p.get("wosIndexes") or []:
        for i in w.get("indexes") or []:
            if i not in out:
                out.append(i)
    return out


def journal_ref(p):
    s = (p.get("sourceTitle") or "").strip()
    vol, iss = (p.get("volume") or "").strip(), (p.get("issue") or "").strip()
    ref = vol + (f"({iss})" if iss else "") if vol else (f"số {iss}" if iss else "")
    loc = (p.get("articleNumber") or "").strip()
    if not loc and p.get("pageStart"):
        loc = p["pageStart"] + (f"–{p['pageEnd']}" if p.get("pageEnd") and p["pageEnd"] != p["pageStart"] else "")
    tail = ", ".join(x for x in (ref, loc) if x)
    return f"{s} {tail}".strip() if tail else s


def h_index(cites):
    cites = sorted(cites, reverse=True)
    return sum(1 for i, c in enumerate(cites, 1) if c >= i)


def fmt(n):
    return f"{n:,}".replace(",", ".")


def load(src):
    if src.startswith("http"):
        req = urllib.request.Request(src, headers={"User-Agent": "vietnam-innovation-ecosystem importer"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    return json.load(open(src, encoding="utf-8"))


def main():
    data = load(sys.argv[1] if len(sys.argv) > 1 else API)
    pubs = data["publications"]
    rows, own = [], []
    for p in pubs:
        ud, _ = affiliation_scope(p)
        q, w = best_quartile(p), wos_indexes(p)
        doi = (p.get("doi") or "").strip()
        item = {"title": re.sub(r"\s+", " ", p["title"]).strip(), "authors": p.get("authors") or "",
                "journal": journal_ref(p), "year": int(p["year"]),
                "type": TYPE_VI.get(p.get("documentType"), p.get("documentType") or "")}
        if doi:
            item["doi"] = doi
        elif p.get("eid"):
            item["url"] = f"https://www.scopus.com/record/display.uri?eid={p['eid']}&origin=resultslist"
        rank = " · ".join(x for x in ([f"{q} (SJR 2025)"] if q else []) + w)
        if rank:
            item["rank"] = rank
        item["citations"] = int(p.get("citations") or 0)
        if p.get("isOpenAccess"):
            item["open_access"] = True
        if not ud:
            item["own_affiliation"] = False
        rows.append((item, p, ud, q, w))
        if ud:
            own.append((item, p, q, w))
    rows.sort(key=lambda r: (-r[0]["year"], -r[0]["citations"], r[0]["title"].lower()))

    # số liệu theo phạm vi mặc định của dashboard (affiliation ĐHĐN)
    cites = [x["citations"] for x, *_ in own]
    elig = [(x, q) for x, p, q, w in own if p.get("documentType") in ("Article", "Review") and q]
    q1 = sum(1 for _, q in elig if q == "Q1"); q2 = sum(1 for _, q in elig if q == "Q2")
    wos = [w for x, p, q, w in own if p.get("documentType") in ("Article", "Review") and w]
    idx = {k: sum(1 for w in wos if k in w) for k in ("SCIE", "SSCI", "ESCI", "AHCI")}
    members = {m for _, p, *_ in own for m in (p.get("memberIds") or [])}
    years = [x["year"] for x, *_ in own]
    recent = {y: years.count(y) for y in (2024, 2025, 2026)}
    stats = [
        {"label": "Công bố khoa học", "value": fmt(len(own)),
         "note": f"có affiliation ĐHĐN, {min(years)}–{max(years)}"},
        {"label": "Lượt trích dẫn", "value": fmt(sum(cites)), "note": "Scopus, của các công bố có affiliation ĐHĐN"},
        {"label": "h-index của tập công bố", "value": str(h_index(cites))},
        {"label": "Bài Q1 + Q2", "value": f"{100 * (q1 + q2) / len(elig):.1f}%".replace(".", ","),
         "note": f"{q1 + q2}/{len(elig)} bài tạp chí có phân hạng SJR 2025 (Q1: {q1}, Q2: {q2})"},
        {"label": "Bài thuộc danh mục WoS", "value": str(len(wos)),
         "note": f"SCIE {idx['SCIE']}, SSCI {idx['SSCI']}, ESCI {idx['ESCI']}, AHCI {idx['AHCI']} (danh mục WoS 2025)"},
        {"label": "Thành viên có công bố", "value": str(len(members))},
        {"label": "Cả kho dữ liệu dashboard", "value": f"{fmt(len(pubs))} bài",
         "note": f"{fmt(sum(int(p.get('citations') or 0) for p in pubs))} trích dẫn; tính cả {len(pubs) - len(own)} bài thành viên viết khi ở đơn vị khác"},
        {"label": "Công bố 2024 · 2025 · 2026", "value": f"{recent[2024]} · {recent[2025]} · {recent[2026]}"},
    ]

    actor = yaml.safe_load(open(ACTOR, encoding="utf-8"))
    R = actor.setdefault("research", {})
    R["as_of"] = date.today().isoformat()
    R["source"] = DASHBOARD
    R["stats"] = stats
    R["publications_url"] = DASHBOARD
    R["publications"] = [r[0] for r in rows]
    # giữ thứ tự khóa: research đứng trước region
    order = [k for k in actor if k != "research"]
    pos = order.index("region") if "region" in order else len(order)
    actor = {k: actor[k] for k in order[:pos]} | {"research": R} | {k: actor[k] for k in order[pos:]}
    with open(ACTOR, "w", encoding="utf-8") as f:
        yaml.safe_dump(actor, f, allow_unicode=True, sort_keys=False, width=1000)
    print(f"{len(pubs)} công bố ({len(own)} có affiliation ĐHĐN), {sum(cites)} trích dẫn, h-index {h_index(cites)}; "
          f"Q1+Q2 {q1 + q2}/{len(elig)}; WoS {len(wos)} {idx}; {len(members)} thành viên")


if __name__ == "__main__":
    main()
