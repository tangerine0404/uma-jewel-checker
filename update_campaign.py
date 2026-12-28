import json
import re
import sys
from datetime import datetime, timezone, timedelta
from urllib.request import Request, urlopen
from urllib.parse import urljoin
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "campaign.json"
CHANNEL = "https://pf.kakao.com/_DzxjIb/posts"
SEED_POST = "https://pf.kakao.com/_DzxjIb/contents/posts/115369956"
KST = timezone(timedelta(hours=9))
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; UmaJewelChecker/1.0)"}

def fetch(url):
    req = Request(url, headers=HEADERS)
    with urlopen(req, timeout=25) as response:
        return response.read().decode("utf-8", "replace")

def plain(source):
    source = re.sub(r"(?is)<(script|style).*?>.*?</\1>", " ", source)
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", source))).strip()

def post_urls(source):
    # Kakao channel post links are public; no account/session is used.
    found = re.findall(r'href="([^"]*/contents/posts/\d+[^"]*)"', source)
    links = [urljoin(CHANNEL, item) for item in found]
    return list(dict.fromkeys(links + [SEED_POST]))[:40]

def parse_period(text, now):
    pattern = re.compile(
        r"(?:(?P<sy>20\d{2})년\s*)?(?P<sm>\d{1,2})월\s*(?P<sd>\d{1,2})일"
        r"[^0-9]{0,15}(?P<sh>\d{1,2}):(?P<smin>\d{2})\s*~\s*"
        r"(?:(?P<ey>20\d{2})년\s*)?(?P<em>\d{1,2})월\s*(?P<ed>\d{1,2})일"
        r"[^0-9]{0,15}(?P<eh>\d{1,2}):(?P<emin>\d{2})"
    )
    match = pattern.search(text)
    if not match:
        return None
    d = match.groupdict()
    start_year = int(d["sy"]) if d["sy"] else now.astimezone(KST).year
    end_year = int(d["ey"]) if d["ey"] else start_year + (1 if int(d["em"]) < int(d["sm"]) else 0)
    start = datetime(start_year, int(d["sm"]), int(d["sd"]), int(d["sh"]), int(d["smin"]), tzinfo=KST)
    end = datetime(end_year, int(d["em"]), int(d["ed"]), int(d["eh"]), int(d["emin"]), tzinfo=KST)
    return start.isoformat(), end.isoformat()

def main():
    now = datetime.now(timezone.utc)
    try:
        listing = fetch(CHANNEL)
        found = []
        for url in post_urls(listing):
            try:
                body = plain(fetch(url))
            except Exception:
                continue
            if "육성" not in body or "보상 2배" not in body:
                continue
            pos = body.find("보상 2배")
            period = parse_period(body[pos:pos + 900], now)
            if period:
                found.append((period, url))
        if not found:
            raise RuntimeError("공개 공지에서 캠페인명과 기간을 찾지 못했습니다.")
        (start, end), source_url = found[0]
        data = {
            "status": "ok",
            "title": "「육성」 보상 2배 캠페인",
            "start_kst": start,
            "end_kst": end,
            "source_url": source_url,
            "last_checked_utc": now.isoformat(),
            "note": "공개된 공식 카카오톡 채널 공지에서 자동 추출"
        }
        OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("Campaign updated:", data)
    except Exception as error:
        old = {}
        if OUT.exists():
            try:
                old = json.loads(OUT.read_text(encoding="utf-8"))
            except Exception:
                pass
        data = {
            "status": "unknown",
            "title": old.get("title", "「육성」 보상 2배 캠페인"),
            "start_kst": old.get("start_kst"),
            "end_kst": old.get("end_kst"),
            "source_url": old.get("source_url", CHANNEL),
            "last_checked_utc": now.isoformat(),
            "note": "자동 확인 실패. 자동 적용하지 않습니다. 오류: " + str(error)[:240]
        }
        OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("Notice check failed:", error, file=sys.stderr)

if __name__ == "__main__":
    main()
