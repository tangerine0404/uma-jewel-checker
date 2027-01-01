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
    found = re.findall(r'href="([^"]*/contents/posts/\d+[^"]*)"', source)
    return list(dict.fromkeys([urljoin(CHANNEL, x) for x in found] + [SEED_POST]))[:40]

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
    sy = int(d["sy"]) if d["sy"] else now.astimezone(KST).year
    ey = int(d["ey"]) if d["ey"] else sy + (1 if int(d["em"]) < int(d["sm"]) else 0)
    start = datetime(sy, int(d["sm"]), int(d["sd"]), int(d["sh"]), int(d["smin"]), tzinfo=KST)
    end = datetime(ey, int(d["em"]), int(d["ed"]), int(d["eh"]), int(d["emin"]), tzinfo=KST)
    return start.isoformat(), end.isoformat()

def read_old():
    try:
        return json.loads(OUT.read_text(encoding="utf-8"))
    except Exception:
        return {}

def main():
    now = datetime.now(timezone.utc)
    old = read_old()

    # 예정 또는 진행 중인 이벤트는 다시 확인하지 않습니다.
    old_end = old.get("end_kst")
    if old_end:
        try:
            if now < datetime.fromisoformat(old_end):
                print("Known campaign upcoming/active; notice check skipped.")
                return
        except ValueError:
            pass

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
            period = parse_period(body[body.find("보상 2배"):][:900], now)
            if period:
                found.append((period, url))
        if not found:
            raise RuntimeError("공개 공지에서 캠페인명과 기간을 찾지 못했습니다.")

        (start, end), source_url = found[0]
        data = {
            "status": "ok",
            "check_status": "success",
            "title": "「육성」 보상 2배 캠페인",
            "start_kst": start,
            "end_kst": end,
            "source_url": source_url,
            "last_checked_utc": now.isoformat(),
            "next_check_days": 3,
            "note": "한섭 공식 공지에서 확인한 일정. 예정/진행 중에는 재확인하지 않습니다."
        }
        if "new_year_event" in old:
            data["new_year_event"] = old["new_year_event"]
        OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("Campaign updated:", data)
    except Exception as error:
        # 확인 실패 시 마지막으로 확인한 일정은 그대로 둡니다.
        data = dict(old)
        data.setdefault("title", "「육성」 보상 2배 캠페인")
        data["check_status"] = "failed"
        data["last_checked_utc"] = now.isoformat()
        data["next_check_days"] = 3
        data["note"] = "공지 확인 실패. 마지막 저장 기간을 유지합니다. 오류: " + str(error)[:200]
        OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("Check failed; previous dates preserved:", error, file=sys.stderr)

if __name__ == "__main__":
    main()
