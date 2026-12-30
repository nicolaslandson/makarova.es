#!/usr/bin/env python3
"""Fetch Telegram posts, group albums, pick educational notes, build the blog."""

from __future__ import annotations

import argparse
import html
import json
import re
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "telegram"
EMBED_DIR = DATA_DIR / "embeds"
MEDIA_DIR = ROOT / "blog" / "media"
POSTS_PATH = DATA_DIR / "posts.json"
PUBLICATIONS_PATH = DATA_DIR / "publications.json"
EDUCATIONAL_PATH = DATA_DIR / "educational.json"
CHANNEL = "spainprof"
CHANNEL_URL = f"https://t.me/{CHANNEL}"
WHATSAPP_URL = "https://wa.me/34610036712"
WHATSAPP_LABEL = "+34 610 03 67 12"
TELEGRAM_LESSONS = "https://t.me/Elena_profe_de_ele"
SITE_KEYWORDS = "уроки испанского, испанский язык, фонетика, лексика, грамматика, DELE, SIELE, Елена Макарова"
SITE_HEADER = f"""
    <header class="site-header">
        <div class="container site-header__inner">
            <a class="site-header__brand" href="/">Elena Makarova<span>Español con ELE</span></a>
            <nav class="site-header__socials" aria-label="Соцсети">
                <a class="social-btn social-btn--icon" href="https://youtu.be/4IEGA4B4Re8?si=znDUS_OGi8hipvxw" target="_blank" rel="noopener noreferrer" aria-label="YouTube">
                    <svg class="social-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M21.6 7.2a3 3 0 0 0-2.1-2.1C17.7 4.6 12 4.6 12 4.6s-5.7 0-7.5.5A3 3 0 0 0 2.4 7.2 31 31 0 0 0 2 12a31 31 0 0 0 .4 4.8 3 3 0 0 0 2.1 2.1c1.8.5 7.5.5 7.5.5s5.7 0 7.5-.5a3 3 0 0 0 2.1-2.1A31 31 0 0 0 22 12a31 31 0 0 0-.4-4.8ZM10 15.5v-7l6 3.5-6 3.5Z"/></svg>
                </a>
                <a class="social-btn social-btn--icon" href="{WHATSAPP_URL}" target="_blank" rel="noopener noreferrer" aria-label="WhatsApp {WHATSAPP_LABEL}">
                    <svg class="social-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M12.04 2C6.58 2 2.15 6.4 2.15 11.83c0 1.74.46 3.44 1.33 4.94L2 22l5.39-1.41a10 10 0 0 0 4.65 1.18h.01c5.46 0 9.89-4.4 9.89-9.83C21.94 6.4 17.5 2 12.04 2Zm5.76 13.99c-.24.68-1.4 1.25-1.94 1.33-.5.07-1.13.1-1.82-.11-.42-.13-.96-.31-1.65-.61-2.9-1.26-4.79-4.2-4.93-4.39-.14-.19-1.15-1.53-1.15-2.92 0-1.39.73-2.07.99-2.35.26-.28.57-.35.76-.35h.55c.17 0 .41-.07.64.49.24.58.81 2 .88 2.14.07.14.12.31.02.5-.1.19-.14.31-.28.48-.14.17-.3.37-.42.5-.14.14-.28.29-.12.56.16.28.71 1.17 1.53 1.9 1.05.93 1.94 1.22 2.21 1.36.28.14.44.12.6-.07.17-.19.7-.81.89-1.09.19-.28.37-.23.64-.14.26.1 1.67.79 1.96.93.28.14.47.21.54.33.07.12.07.68-.17 1.36Z"/></svg>
                </a>
                <a class="social-btn social-btn--icon" href="{CHANNEL_URL}" target="_blank" rel="noopener noreferrer" aria-label="Telegram-группа">
                    <svg class="social-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M21.9 4.7c.2-.8-.6-1.5-1.4-1.2L2.8 10.4c-.8.3-.8 1.4 0 1.7l4.6 1.7 1.8 5.7c.2.7 1.1.9 1.6.4l2.6-2.6 4.9 3.6c.6.4 1.4.1 1.6-.7l3.1-15.5ZM8.3 13.1l9.7-6.1-7.7 7.5-.3 3.4-1.5-4.7-3.5-1.3 3.3-1.3Z"/></svg>
                </a>
                <a class="social-btn social-btn--icon" href="https://www.instagram.com/elena_makarova_esp/" target="_blank" rel="noopener noreferrer" aria-label="Instagram">
                    <svg class="social-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M7.5 2h9A5.5 5.5 0 0 1 22 7.5v9A5.5 5.5 0 0 1 16.5 22h-9A5.5 5.5 0 0 1 2 16.5v-9A5.5 5.5 0 0 1 7.5 2Zm9 2h-9A3.5 3.5 0 0 0 4 7.5v9A3.5 3.5 0 0 0 7.5 20h9a3.5 3.5 0 0 0 3.5-3.5v-9A3.5 3.5 0 0 0 16.5 4ZM12 7a5 5 0 1 1 0 10 5 5 0 0 1 0-10Zm0 2a3 3 0 1 0 0 6 3 3 0 0 0 0-6Zm6.2-2.1a1.2 1.2 0 1 1 0 2.4 1.2 1.2 0 0 1 0-2.4Z"/></svg>
                </a>
                <a class="social-btn social-btn--icon" href="https://www.linkedin.com/in/elena-makarova-a8163b20/" target="_blank" rel="noopener noreferrer" aria-label="LinkedIn">
                    <svg class="social-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M6.5 6.3a2.3 2.3 0 1 1 0-4.6 2.3 2.3 0 0 1 0 4.6ZM4.3 22h4.3V8.2H4.3V22ZM13 8.2H8.9V22h4.3v-7.2c0-1.9.4-3.7 2.8-3.7s2.4 2.2 2.4 3.9V22H23v-8c0-3.9-.8-6.9-5.3-6.9-2.2 0-3.6 1.2-4.2 2.3h-.1V8.2Z"/></svg>
                </a>
            </nav>
            <button class="site-header__toggle" type="button" aria-expanded="false" aria-controls="site-nav">Меню</button>
            <nav class="site-header__nav" id="site-nav" aria-label="Основное меню">
                <a href="/">Главная</a>
                <a href="/blog.html">Блог</a>
                <a href="/about/">Обо мне</a>
                <a href="/contact/">Контакты</a>
                <a href="/dele-siele.html">DELE и SIELE</a>
                <a class="site-header__cta" href="{TELEGRAM_LESSONS}" target="_blank" rel="noopener noreferrer">Записаться</a>
            </nav>
        </div>
    </header>"""
FONT_LINKS = """
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Cormorant:wght@300;400;500;600;700&family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">"""
CHANNEL_CTA = f"""
                <p class="blog-channel">
                    <a class="blog-channel__btn" href="{CHANNEL_URL}" target="_blank" rel="noopener noreferrer">Канал в Telegram @{CHANNEL}</a>
                </p>"""
CONTACT_CTA = f"""
                <p class="contact-actions">
                    <a class="btn-primary" href="{TELEGRAM_LESSONS}" target="_blank" rel="noopener noreferrer">Написать в Telegram</a>
                    <a class="btn-whatsapp" href="{WHATSAPP_URL}" target="_blank" rel="noopener noreferrer">WhatsApp {WHATSAPP_LABEL}</a>
                </p>"""
START_ID = 1
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; makarova.es blog importer)"}
MONTHS_RU = {
    1: "января",
    2: "февраля",
    3: "марта",
    4: "апреля",
    5: "мая",
    6: "июня",
    7: "июля",
    8: "августа",
    9: "сентября",
    10: "октября",
    11: "ноября",
    12: "декабря",
}

STRONG_PATTERNS = [
    r"объясн",
    r"перевод",
    r"как правильно",
    r"как перев",
    r"по-испански",
    r"означает",
    r"употребл",
    r"глагол",
    r"суффикс",
    r"граммат",
    r"лексик",
    r"спряжен",
    r"pret[eé]rit",
    r"subjuntiv",
    r"se dice",
    r"cómo se llama",
    r"как называ",
    r"выражен",
    r"поговор",
    r"в испанском",
    r"на испанском",
    r"конструкц",
]
SKIP_PATTERNS = [
    r"записывайтесь",
    r"набор в группу",
    r"стоимость занятия",
]
# After reviewing posts from 2026: keep teaching notes the heuristic under-scores,
# and drop diary posts that only mention a translation in passing.
INCLUDE_IDS = {
    3, 4, 5, 6, 7, 9, 10, 11, 13, 14, 16, 18, 26, 28, 36, 40, 45, 49, 50, 51, 52, 53,
    55, 59, 64, 68, 69, 73, 78, 83, 93, 101, 107, 112, 116, 134, 137, 138, 147, 159,
    160, 177, 178, 188, 198, 200, 210, 211, 225, 242, 243, 245, 246, 253, 265, 266,
    268, 271, 272, 277, 279, 282, 288, 314, 317, 331, 335, 337, 339, 352,
    359, 370, 375, 377, 381, 384, 392, 396, 402, 412, 422, 423, 429, 440, 486, 487,
    488, 520, 534, 547, 551, 554, 562, 568, 581, 628, 642, 648,
}
EXCLUDE_IDS = {12, 47, 62, 263, 397, 465, 524}


class TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self._href: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs_d = dict(attrs)
        if tag == "br":
            self.parts.append("\n")
        elif tag == "a":
            self._href = attrs_d.get("href")
        elif tag in {"p", "div"}:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self._href:
            href = self._href
            if href.startswith("//"):
                href = "https:" + href
            visible = "".join(self.parts[-4:])
            if href not in visible:
                self.parts.append(f" ({href})")
            self._href = None
        elif tag in {"p", "div"}:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        self.parts.append(data)

    def text(self) -> str:
        raw = html.unescape("".join(self.parts))
        raw = raw.replace("\xa0", " ")
        raw = re.sub(r"[ \t]+\n", "\n", raw)
        raw = re.sub(r"\n{3,}", "\n\n", raw)
        return raw.strip()


def fetch_url(url: str) -> bytes:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=40) as resp:
        return resp.read()


def fetch_embed(post_id: int, use_cache: bool = True) -> str | None:
    EMBED_DIR.mkdir(parents=True, exist_ok=True)
    cache_path = EMBED_DIR / f"{post_id}.html"
    if use_cache and cache_path.exists():
        return cache_path.read_text(encoding="utf-8")
    url = f"https://t.me/{CHANNEL}/{post_id}?embed=1&mode=tme"
    try:
        html_text = fetch_url(url).decode("utf-8", "replace")
    except urllib.error.HTTPError:
        return None
    if "tgme_widget_message_error" in html_text or f'data-post="{CHANNEL}/{post_id}"' not in html_text:
        return None
    cache_path.write_text(html_text, encoding="utf-8")
    time.sleep(0.12)
    return html_text


def extract_text(embed_html: str) -> str:
    match = re.search(
        r'class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>',
        embed_html,
        re.S,
    )
    if not match:
        return ""
    parser = TextExtractor()
    parser.feed(match.group(1))
    return parser.text()


def extract_photos(embed_html: str) -> list[dict]:
    photos = []
    seen = set()
    for match in re.finditer(
        r'<a class="tgme_widget_message_photo_wrap[^"]*"([^>]*)>',
        embed_html,
    ):
        attrs = match.group(1)
        url_m = re.search(r"background-image:url\('([^']+)'\)", attrs)
        if not url_m:
            continue
        url = url_m.group(1)
        pid_m = re.search(rf"https://t.me/{CHANNEL}/(\d+)", attrs)
        pid = int(pid_m.group(1)) if pid_m else None
        key = pid if pid is not None else url
        if key in seen:
            continue
        seen.add(key)
        photos.append({"post_id": pid, "url": url})
    return photos


def extract_album_ids(embed_html: str, post_id: int) -> list[int]:
    ids = []
    for tag in re.findall(
        r"<(?:a|div)[^>]*class=\"[^\"]*tgme_widget_message_(?:photo_wrap|video_player)[^\"]*\"[^>]*>",
        embed_html,
    ):
        href = re.search(rf"https://t.me/{CHANNEL}/(\d+)\?single", tag)
        if href:
            ids.append(int(href.group(1)))
    if not ids:
        return [post_id]
    return sorted(set(ids))


VIDEO_PLAYER_RE = re.compile(
    r'<a class="[^"]*tgme_widget_message_video_player[^"]*"[^>]*href="([^"]+)"[^>]*>(.*?)</a>',
    re.S,
)


def extract_videos(embed_html: str) -> list[dict]:
    videos = []
    seen = set()
    for href, inner in VIDEO_PLAYER_RE.findall(embed_html):
        src = re.search(r'<video[^>]+src="([^"]+)"', inner)
        thumb = re.search(r"background-image:url\('([^']+)'\)", inner)
        key = href.split("?")[0]
        if key in seen:
            continue
        seen.add(key)
        videos.append(
            {
                "href": href,
                "url": html.unescape(src.group(1)) if src else None,
                "thumb": thumb.group(1) if thumb else None,
                "too_big": (not src) and ("not_supported" in inner or "Media is too big" in inner),
            }
        )
    return videos


def merge_videos(members: list[dict]) -> list[dict]:
    videos = []
    seen = set()
    for member in members:
        for video in member.get("videos") or []:
            key = (video.get("href") or "").split("?")[0]
            if not key or key in seen:
                continue
            seen.add(key)
            videos.append(video)
    return videos


def parse_embed(post_id: int, embed_html: str) -> dict:
    dt = re.search(r'datetime="([^"]+)"', embed_html)
    poll_q = re.search(r'class="tgme_widget_message_poll_question">(.*?)</div>', embed_html, re.S)
    video_thumb = re.search(
        r'tgme_widget_message_(?:video_thumb|roundvideo_thumb)[^>]*background-image:url\(\'([^\']+)\'\)',
        embed_html,
    )
    link_preview = re.search(r'class="tgme_widget_message_link_preview"[^>]*href="([^"]+)"', embed_html)
    preview_image = re.search(
        r'link_preview_right_image[^>]*background-image:url\(\'([^\']+)\'\)',
        embed_html,
    )
    photos = extract_photos(embed_html)
    album_ids = extract_album_ids(embed_html, post_id)
    return {
        "id": post_id,
        "url": f"https://t.me/{CHANNEL}/{post_id}",
        "datetime": dt.group(1) if dt else None,
        "text": extract_text(embed_html),
        "photos": photos,
        "album_ids": album_ids,
        "is_poll": "tgme_widget_message_poll" in embed_html,
        "poll_question": html.unescape(re.sub("<[^>]+>", "", poll_q.group(1))).strip() if poll_q else None,
        "is_video": "tgme_widget_message_video" in embed_html or "roundvideo" in embed_html,
        "video_thumb": video_thumb.group(1) if video_thumb else None,
        "videos": extract_videos(embed_html),
        "preview_url": link_preview.group(1) if link_preview else None,
        "preview_image": preview_image.group(1) if preview_image else None,
        "missing": False,
    }


def find_latest_id(start_id: int) -> int:
    latest = start_id
    miss = 0
    probe = start_id
    while miss < 4:
        html_text = fetch_embed(probe, use_cache=False)
        if html_text:
            latest = probe
            miss = 0
        else:
            miss += 1
        probe += 1
        if probe > start_id + 400:
            break
    return latest


def cmd_fetch(start_id: int, end_id: int | None) -> dict:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    latest = end_id or find_latest_id(max(start_id, 640))
    posts = []
    for post_id in range(start_id, latest + 1):
        embed_html = fetch_embed(post_id)
        if not embed_html:
            posts.append({"id": post_id, "missing": True})
            continue
        posts.append(parse_embed(post_id, embed_html))
        if post_id % 25 == 0 or post_id == latest:
            print(f"parsed {post_id}/{latest}")
    payload = {
        "channel": CHANNEL,
        "start_id": start_id,
        "end_id": latest,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "posts": posts,
    }
    POSTS_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    publications = group_publications(posts)
    PUBLICATIONS_PATH.write_text(json.dumps(publications, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"saved {len(posts)} posts, {len(publications)} publications, latest={latest}")
    return payload


def group_publications(posts: list[dict]) -> list[dict]:
    by_id = {p["id"]: p for p in posts if not p.get("missing")}
    used: set[int] = set()
    publications = []
    for post in posts:
        post_id = post["id"]
        if post.get("missing") or post_id in used:
            continue
        album_ids = [i for i in post.get("album_ids") or [post_id] if i in by_id and i not in used]
        if post_id not in album_ids:
            album_ids.append(post_id)
        # Consecutive IDs with the same timestamp belong to one publication.
        stamp = post.get("datetime")
        expanded = {i for i in album_ids if i not in used}
        changed = True
        while changed:
            changed = False
            for other_id, other in by_id.items():
                if other_id in expanded or other_id in used:
                    continue
                if stamp and other.get("datetime") == stamp and min(expanded) - 1 <= other_id <= max(expanded) + 1:
                    expanded.add(other_id)
                    changed = True
        album_ids = sorted(expanded)
        used.update(album_ids)
        members = [by_id[i] for i in album_ids if i in by_id]
        text = next((m["text"] for m in members if m.get("text")), "")
        photos = []
        seen_keys = set()
        photo_source = next((m for m in members if m.get("photos")), members[0])
        for photo in photo_source.get("photos") or []:
            key = photo.get("post_id") or photo["url"]
            if key in seen_keys:
                continue
            seen_keys.add(key)
            photos.append(photo)
        first = members[0]
        publications.append(
            {
                "id": first["id"],
                "ids": album_ids,
                "url": first["url"],
                "datetime": first.get("datetime"),
                "text": text,
                "photos": photos,
                "is_poll": any(m.get("is_poll") for m in members),
                "poll_question": next((m.get("poll_question") for m in members if m.get("poll_question")), None),
                "is_video": any(m.get("is_video") for m in members),
                "video_thumb": next((m.get("video_thumb") for m in members if m.get("video_thumb")), None),
                "videos": merge_videos(members),
                "preview_url": next((m.get("preview_url") for m in members if m.get("preview_url")), None),
                "preview_image": next((m.get("preview_image") for m in members if m.get("preview_image")), None),
            }
        )
    return publications


def educational_score(pub: dict) -> tuple[int, list[str]]:
    reasons: list[str] = []
    text = (pub.get("text") or "").strip()
    lower = text.lower()
    score = 0
    if pub.get("is_poll"):
        return -10, ["опрос"]
    if len(text) < 80:
        return -5, ["мало текста"]
    if any(re.search(pat, lower) for pat in SKIP_PATTERNS):
        return -8, ["служебный пост"]
    hits = [pat for pat in STRONG_PATTERNS if re.search(pat, lower)]
    if hits:
        score += min(4, len(hits) + 1)
        reasons.append("обучающие маркеры")
    if re.search(
        r"(?:^|\n)\s*(?:[¡¿])?(?:Los |Las |El |La |Un |Una )?[A-Za-zÁÉÍÓÚÜÑáéíóúüñ][\wáéíóúüñ' ]{1,40}\s*[-–—:]\s*[А-Яа-яЁё]",
        text,
    ):
        score += 3
        reasons.append("испанское слово с пояснением")
    if re.search(r"(традиц|отмечается|принято|культурн)", lower) and re.search(
        r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]{4,}", text
    ):
        score += 2
        reasons.append("культурное пояснение")
    if pub.get("id") == 630:
        score += 5
        reasons.append("эталон обучающей публикации")
    if score < 3:
        reasons.append("мало обучающих признаков")
    return score, reasons


def cmd_classify() -> list[dict]:
    publications = json.loads(PUBLICATIONS_PATH.read_text(encoding="utf-8"))
    educational_posts = []
    report = []
    for pub in publications:
        score, reasons = educational_score(pub)
        is_educational = pub["id"] in INCLUDE_IDS or (score >= 4 and pub["id"] not in EXCLUDE_IDS)
        if pub["id"] in INCLUDE_IDS:
            reasons = reasons + ["отобрано при разборе обучающих публикаций"]
        if pub["id"] in EXCLUDE_IDS:
            reasons = reasons + ["дневниковый пост, не учебная заметка"]
        item = {
            **pub,
            "score": score,
            "reasons": reasons,
            "educational": is_educational,
        }
        report.append(
            {
                "id": pub["id"],
                "ids": pub["ids"],
                "score": score,
                "educational": item["educational"],
                "reasons": reasons,
                "preview": (pub.get("text") or pub.get("poll_question") or "")[:140],
            }
        )
        if item["educational"]:
            educational_posts.append(item)
    EDUCATIONAL_PATH.write_text(json.dumps(educational_posts, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA_DIR / "classify_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"educational publications: {len(educational_posts)} / {len(publications)}")
    return educational_posts


def slugify(text: str, post_id: int) -> str:
    mapping = {
        "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "e", "ж": "zh",
        "з": "z", "и": "i", "й": "j", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o",
        "п": "p", "р": "r", "с": "s", "т": "t", "у": "u", "ф": "f", "х": "h", "ц": "c",
        "ч": "ch", "ш": "sh", "щ": "sch", "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu",
        "я": "ya",
        "á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u", "ü": "u", "ñ": "n",
        "Á": "a", "É": "e", "Í": "i", "Ó": "o", "Ú": "u", "Ü": "u", "Ñ": "n",
    }
    raw = text.lower()
    raw = "".join(mapping.get(ch, ch) for ch in raw)
    raw = re.sub(r"[^a-z0-9]+", "-", raw).strip("-")
    raw = raw[:48].strip("-") or "zametka"
    return f"{post_id}-{raw}"


EMOJI_RE = re.compile(
    "["
    "\U0001F100-\U0001F1FF"
    "\U0001F300-\U0001FAFF"
    "\U00002300-\U000023FF"
    "\U00002700-\U000027BF"
    "\U00002600-\U000026FF"
    "\U0000FE0F"
    "\U0000200D"
    "\U000020E3"
    "]+"
)


def strip_emoji(text: str) -> str:
    return re.sub(r"\s+", " ", EMOJI_RE.sub(" ", text)).strip()


def make_title(text: str, post_id: int) -> str:
    lines = [re.sub(r"\s+", " ", line).strip(" -•\t") for line in text.splitlines()]
    lines = [line for line in lines if line]
    if not lines:
        return f"Заметка {post_id}"
    title = lines[0]
    title = re.sub(r"^[^\wА-Яа-яЁёA-Za-z¿¡]+", "", title).strip()
    if title.endswith(":") and len(lines) > 1:
        title = re.sub(r"^[^\wА-Яа-яЁёA-Za-z¿¡]+", "", lines[1]).strip()
    if len(title) > 90:
        cut = title[:87].rsplit(" ", 1)[0]
        title = (cut or title[:87]).rstrip(".,;:") + "…"
    return title or f"Заметка {post_id}"


def display_title(text: str, post_id: int) -> str:
    title = strip_emoji(make_title(text, post_id))
    title = re.sub(r"^(hola|привет)[!¡,.\s]*", "", title, flags=re.I).strip()
    title = re.sub(r"^[^\wА-Яа-яЁёA-Za-z¿¡]+", "", title).strip()
    return title or make_title(text, post_id)


def make_description(text: str, title: str) -> str:
    lines = [strip_emoji(re.sub(r"\s+", " ", line)).strip() for line in text.splitlines()]
    lines = [line for line in lines if line]
    if lines:
        first = re.sub(r"^(hola|привет)[!¡,.\s]*", "", lines[0], flags=re.I).strip()
        if first.lower().startswith(title[:32].lower()) or title.lower().startswith(first[:32].lower()):
            lines = lines[1:] or lines
    plain = " ".join(lines) or title
    plain = re.sub(r"\s+", " ", plain).strip()
    if len(plain) > 158:
        plain = plain[:155].rsplit(" ", 1)[0].rstrip(".,;:") + "…"
    return plain


def format_date_ru(iso_dt: str) -> str:
    dt = datetime.fromisoformat(iso_dt.replace("Z", "+00:00"))
    return f"{dt.day} {MONTHS_RU[dt.month]} {dt.year}"


def iso_date(iso_dt: str) -> str:
    return iso_dt[:10]


def download_image(url: str, dest: Path) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return True
    try:
        data = fetch_url(url)
        image = Image.open(BytesIO(data)).convert("RGB")
        image.thumbnail((1400, 1400))
        image.save(dest, "WEBP", quality=82, method=6)
        time.sleep(0.05)
        return True
    except Exception as exc:
        print("image failed", url, exc)
        return False


def download_video(url: str, dest: Path) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return True
    try:
        data = fetch_url(url)
        if len(data) > 95 * 1024 * 1024:
            print("video too large", dest.name, len(data))
            return False
        dest.write_bytes(data)
        time.sleep(0.08)
        return True
    except Exception as exc:
        print("video failed", dest.name, exc)
        return False


YOUTUBE_ID_RE = re.compile(
    r"(?:https?://)?(?:www\.)?(?:youtube\.com/(?:watch\?v=|embed/|shorts/)|youtu\.be/)([A-Za-z0-9_-]{11})"
)
URL_RE = re.compile(r"https?://[^\s<>\"']+")
LIST_ITEM_RE = re.compile(
    r"^(?:[-•*]\s+|\d+[.)]\s+|[0-9]\uFE0F?\u20E3\s*)"
)
ORDERED_ITEM_RE = re.compile(r"^(?:\d+[.)]\s+|[0-9]\uFE0F?\u20E3\s*)")


class TelegramMarkupParser(HTMLParser):
    """Turn Telegram widget markup into clean article HTML fragments."""

    TAG_MAP = {
        "b": "strong",
        "strong": "strong",
        "i": "em",
        "em": "em",
        "u": "u",
        "s": "s",
        "code": "code",
        "pre": "pre",
        "blockquote": "blockquote",
    }

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.stack: list[str] = []
        self.skip_emoji = 0
        self.link_href: str | None = None
        self.link_parts: list[str] = []

    def _emit(self, value: str) -> None:
        if self.link_href is not None:
            self.link_parts.append(value)
        else:
            self.parts.append(value)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs_d = dict(attrs)
        classes = attrs_d.get("class") or ""
        if tag == "tg-emoji":
            return
        if tag == "i" and "emoji" in classes:
            self.skip_emoji += 1
            return
        if self.skip_emoji:
            return
        if tag == "br":
            self._emit("<br>")
            return
        if tag == "a":
            href = html.unescape(attrs_d.get("href") or "")
            href = html.unescape(href)
            if href.startswith("//"):
                href = "https:" + href
            self.link_href = href
            self.link_parts = []
            return
        mapped = self.TAG_MAP.get(tag)
        if mapped:
            self._emit(f"<{mapped}>")
            self.stack.append(mapped)
        elif tag in {"p", "div"}:
            self._emit("<br>")

    def handle_endtag(self, tag: str) -> None:
        if tag == "tg-emoji":
            return
        if tag == "i" and self.skip_emoji:
            self.skip_emoji -= 1
            return
        if self.skip_emoji:
            return
        if tag == "a" and self.link_href is not None:
            href = self.link_href
            label = "".join(self.link_parts).strip() or href
            visible = html.unescape(re.sub(r"<[^>]+>", "", label)).strip()
            if visible == href or visible.startswith("http"):
                label = html.escape(link_label(href))
            self.link_href = None
            self.link_parts = []
            safe_href = html.escape(href, quote=True)
            self.parts.append(
                f'<a href="{safe_href}" target="_blank" rel="noopener noreferrer">{label}</a>'
            )
            return
        mapped = self.TAG_MAP.get(tag)
        if mapped and self.stack and self.stack[-1] == mapped:
            self.stack.pop()
            self._emit(f"</{mapped}>")
        elif tag in {"p", "div"}:
            self._emit("<br>")

    def handle_data(self, data: str) -> None:
        self._emit(html.escape(data))

    def html(self) -> str:
        while self.stack:
            self.parts.append(f"</{self.stack.pop()}>")
        raw = "".join(self.parts)
        raw = raw.replace("\xa0", " ")
        raw = re.sub(r"<(strong|em|u|s|code)>\s*</\1>", "", raw)
        raw = re.sub(r"(?:<br>\s*){3,}", "<br><br>", raw)
        return raw.strip()


INLINE_TAGS = ("strong", "em", "u", "s", "code")
INLINE_TOKEN_RE = re.compile(r"</?(?:strong|em|u|s|code)>")


def balance_inline_lines(markup: str) -> list[str]:
    open_tags: list[str] = []
    lines: list[str] = []
    for raw_line in re.split(r"<br>", markup):
        prefix = "".join(f"<{tag}>" for tag in open_tags)
        line = prefix + raw_line
        for token in INLINE_TOKEN_RE.findall(raw_line):
            name = token.strip("</>")
            if token.startswith("</"):
                if open_tags and open_tags[-1] == name:
                    open_tags.pop()
                elif name in open_tags:
                    open_tags.remove(name)
            else:
                open_tags.append(name)
        if open_tags:
            line += "".join(f"</{tag}>" for tag in reversed(open_tags))
        lines.append(line)
    return lines


def extract_message_html(embed_html: str) -> str:
    matches = re.findall(
        r'class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>',
        embed_html,
        re.S,
    )
    if not matches:
        return ""
    return max(matches, key=len)


YOUTUBE_AVAILABILITY: dict[str, bool] = {}


def youtube_available(video_id: str) -> bool:
    if video_id in YOUTUBE_AVAILABILITY:
        return YOUTUBE_AVAILABILITY[video_id]
    url = f"https://www.youtube.com/oembed?url=https://youtu.be/{video_id}&format=json"
    try:
        fetch_url(url)
        available = True
    except Exception:
        available = False
    YOUTUBE_AVAILABILITY[video_id] = available
    return available


def youtube_embed(video_id: str, title: str) -> str:
    watch_url = f"https://youtu.be/{video_id}"
    if not youtube_available(video_id):
        return (
            f'<p><a href="{watch_url}" target="_blank" rel="noopener noreferrer">'
            f"Смотреть на YouTube</a></p>"
        )
    safe_title = html.escape(title or "Видео YouTube")
    return (
        f'<figure class="blog-video">'
        f'<iframe src="https://www.youtube.com/embed/{video_id}" title="{safe_title}" '
        f'loading="lazy" referrerpolicy="strict-origin-when-cross-origin" '
        f'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" '
        f"allowfullscreen></iframe></figure>"
    )


def link_label(url: str) -> str:
    host = re.sub(r"^https?://(www\.)?", "", url).split("/")[0]
    if "youtu" in host:
        return "Смотреть на YouTube"
    if "spotify.com" in host:
        return "Слушать на Spotify"
    if host.endswith("ok.ru"):
        return "Смотреть видео"
    if host.endswith("t.me"):
        return "Открыть в Telegram"
    if "instagram.com" in host:
        return "Смотреть в Instagram"
    return host


def autolink_text(fragment: str) -> str:
    pieces = re.split(r"(<a\b[^>]*>.*?</a>)", fragment, flags=re.S)
    out = []
    for piece in pieces:
        if piece.startswith("<a"):
            out.append(piece)
            continue

        def replace_url(match: re.Match[str]) -> str:
            url = match.group(0).rstrip(").,;]")
            trailing = match.group(0)[len(url) :]
            href = html.escape(url, quote=True)
            return (
                f'<a href="{href}" target="_blank" rel="noopener noreferrer">{html.escape(link_label(url))}</a>'
                f"{trailing}"
            )

        out.append(URL_RE.sub(replace_url, piece))
    return "".join(out)


def strip_tags(fragment: str) -> str:
    text = re.sub(r"<br\s*/?>", "\n", fragment)
    text = re.sub(r"<[^>]+>", "", text)
    return html.unescape(text).strip()


def youtube_ids_in(fragment: str) -> list[str]:
    ids = YOUTUBE_ID_RE.findall(html.unescape(fragment))
    hrefs = re.findall(r'href="([^"]+)"', fragment)
    for href in hrefs:
        ids.extend(YOUTUBE_ID_RE.findall(html.unescape(href)))
    return list(dict.fromkeys(ids))


def is_media_only(fragment: str) -> bool:
    plain = strip_tags(fragment)
    leftover = YOUTUBE_ID_RE.sub("", plain)
    leftover = URL_RE.sub("", leftover)
    leftover = re.sub(r"Смотреть на YouTube", "", leftover)
    return bool(youtube_ids_in(fragment)) and not leftover.strip(" \n-–—:()[]")


def render_lines(lines: list[str], title: str) -> str:
    html_blocks: list[str] = []
    list_items: list[str] = []
    list_ordered = False

    def flush_list() -> None:
        nonlocal list_items, list_ordered
        if not list_items:
            return
        tag = "ol" if list_ordered else "ul"
        html_blocks.append(f"<{tag}>\n" + "\n".join(list_items) + f"\n</{tag}>")
        list_items = []
        list_ordered = False

    for line in lines:
        line = line.strip()
        if not strip_tags(line):
            continue
        if is_media_only(line):
            flush_list()
            html_blocks.extend(youtube_embed(video_id, title) for video_id in youtube_ids_in(line))
            continue
        visible = strip_tags(line)
        if LIST_ITEM_RE.match(visible):
            ordered = bool(ORDERED_ITEM_RE.match(visible))
            if list_items and ordered != list_ordered:
                flush_list()
            list_ordered = ordered
            item_html = LIST_ITEM_RE.sub("", line, count=1).strip()
            if item_html == line:
                item_html = html.escape(LIST_ITEM_RE.sub("", visible, count=1).strip())
            list_items.append(f"<li>{autolink_text(item_html)}</li>")
            continue
        flush_list()
        youtube_ids = youtube_ids_in(line)
        cleaned = re.sub(
            r'<a href="[^"]*(?:youtu\.be|youtube\.com)[^"]*"[^>]*>.*?</a>',
            "",
            line,
            flags=re.S,
        )
        cleaned = YOUTUBE_ID_RE.sub("", cleaned)
        cleaned = re.sub(r"(?:<br>\s*)+$", "", cleaned).strip()
        if strip_tags(cleaned):
            html_blocks.append(f"<p>{autolink_text(cleaned)}</p>")
        html_blocks.extend(youtube_embed(video_id, title) for video_id in youtube_ids)
    flush_list()
    return "\n".join(html_blocks)


def telegram_html_to_article(raw_html: str, title: str = "") -> str:
    if not raw_html:
        return ""
    parser = TelegramMarkupParser()
    parser.feed(raw_html)
    markup = parser.html()
    chunks = re.split(r"(<blockquote>.*?</blockquote>)", markup, flags=re.S)
    html_blocks: list[str] = []
    title_norm = re.sub(r"\s+", " ", title).strip().lower()
    first_text = True
    for chunk in chunks:
        chunk = chunk.strip()
        if not chunk:
            continue
        if chunk.startswith("<blockquote>"):
            inner = re.sub(r"^<blockquote>|</blockquote>$", "", chunk).strip()
            inner = re.sub(r"(?:<br>\s*)+", "<br>", inner).strip()
            if strip_tags(inner):
                html_blocks.append(f"<blockquote>{autolink_text(inner)}</blockquote>")
            first_text = False
            continue
        lines = [line.strip() for line in balance_inline_lines(chunk) if strip_tags(line)]
        if first_text and lines and title_norm:
            first_plain = re.sub(r"\s+", " ", strip_tags(lines[0])).strip()
            first_cmp = re.sub(r"^[^\wА-Яа-яЁёA-Za-z¿¡]+", "", first_plain).strip().lower()
            if first_cmp == title_norm or title_norm.startswith(first_cmp[:48]) or first_cmp.startswith(title_norm[:48]):
                lines = lines[1:]
            first_text = False
        rendered = render_lines(lines, title)
        if rendered:
            html_blocks.append(rendered)
    return "\n".join(html_blocks)


def text_to_html(text: str, title: str = "") -> str:
    escaped = html.escape(text).replace("\n", "<br>")
    return telegram_html_to_article(escaped, title)


def article_body_html(article: dict, title: str) -> str:
    embed_html = fetch_embed(article["id"])
    raw_html = extract_message_html(embed_html or "")
    if raw_html:
        return telegram_html_to_article(raw_html, title)
    return text_to_html(article.get("text") or "", title)


def collect_article_videos(article: dict) -> list[dict]:
    videos = []
    seen = set()
    for post_id in article.get("ids") or [article["id"]]:
        embed_html = fetch_embed(post_id) or ""
        for video in extract_videos(embed_html):
            key = (video.get("href") or "").split("?")[0]
            if not key or key in seen:
                continue
            seen.add(key)
            videos.append(video)
    return videos


def render_article_videos(article: dict, videos: list[dict]) -> str:
    blocks = []
    for index, video in enumerate(videos, start=1):
        poster = ""
        thumb_name = f"{article['id']}-video-{index}.webp"
        thumb_path = MEDIA_DIR / thumb_name
        if video.get("thumb") and download_image(video["thumb"], thumb_path):
            poster = f' poster="/blog/media/{thumb_name}"'
        dest = MEDIA_DIR / f"{article['id']}-video-{index}.mp4"
        downloaded = False
        if video.get("url"):
            downloaded = download_video(video["url"], dest)
            if not downloaded:
                fresh = fetch_embed(article["id"], use_cache=False) or ""
                for fresh_video in extract_videos(fresh):
                    if (fresh_video.get("href") or "").split("?")[0] == (video.get("href") or "").split("?")[0] and fresh_video.get("url"):
                        downloaded = download_video(fresh_video["url"], dest)
                        break
        if downloaded:
            blocks.append(
                f'<figure class="blog-video blog-video--file">'
                f'<video controls playsinline preload="metadata"{poster} src="/blog/media/{dest.name}">'
                f"Ваш браузер не показывает это видео."
                f"</video></figure>"
            )
            continue
        href = html.escape(video.get("href") or article["url"], quote=True)
        img = (
            f'<img src="/blog/media/{thumb_name}" alt="Видео из публикации" width="1200" height="800" loading="lazy">'
            if poster
            else ""
        )
        blocks.append(
            f'<figure class="blog-video blog-video--link">'
            f'<a href="{href}" target="_blank" rel="noopener noreferrer">{img}'
            f"<span>Смотреть видео в Telegram</span></a></figure>"
        )
    return "\n".join(blocks)


def article_keywords(title: str) -> str:
    return f"{title}, испанский язык, фонетика, лексика, уроки испанского"


def breadcrumb_html(items: list[tuple[str, str | None]]) -> str:
    parts = []
    for index, (label, href) in enumerate(items):
        if href and index < len(items) - 1:
            parts.append(f'<li><a href="{href}">{html.escape(label)}</a></li>')
        else:
            parts.append(f'<li aria-current="page">{html.escape(label)}</li>')
    return (
        '<nav class="breadcrumbs" aria-label="Навигация"><ol>'
        + "".join(parts)
        + "</ol></nav>"
    )


def breadcrumb_ld(items: list[tuple[str, str]]) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": index,
                "name": name,
                "item": url,
            }
            for index, (name, url) in enumerate(items, start=1)
        ],
    }


RELATED_STOP = {
    "hola",
    "a",
    "que",
    "no",
    "sabes",
    "este",
    "esta",
    "como",
    "para",
    "сегодня",
    "испанского",
    "испанский",
}


def related_tokens(text: str) -> set[str]:
    words = re.findall(r"[A-Za-zА-Яа-яЁё]{4,}", (text or "").lower())
    return {word for word in words if word not in RELATED_STOP}


def related_articles(current: dict, built: list[dict], limit: int = 3) -> list[dict]:
    current_tokens = related_tokens(f"{current.get('title', '')} {current.get('text', '')}")
    scored = []
    for other in built:
        if other["id"] == current["id"]:
            continue
        score = len(current_tokens & related_tokens(f"{other.get('title', '')} {other.get('text', '')}"))
        scored.append((score, other.get("datetime") or "", other))
    scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
    picked = [item[2] for item in scored if item[0] > 0][:limit]
    if len(picked) < limit:
        for other in built:
            if other["id"] != current["id"] and other not in picked:
                picked.append(other)
            if len(picked) == limit:
                break
    return picked


def related_html(articles: list[dict]) -> str:
    if not articles:
        return ""
    items = []
    for article in articles:
        thumb = article["images"][0] if article.get("images") else f"blog/media/{article['id']}-video-1.webp"
        if not (ROOT / thumb).exists():
            thumb = "og.jpg"
        items.append(
            f'<a class="blog-related__item" href="/blog/{article["slug"]}.html">'
            f'<img src="/{thumb}" alt="{html.escape(article["title"])}" width="96" height="72" loading="lazy">'
            f'<strong>{html.escape(article["title"])}</strong></a>'
        )
    return (
        '<section class="blog-related"><h2>Читайте также</h2>'
        f'<div class="blog-related__list">{"".join(items)}</div></section>'
    )


AUTHOR_CARD = """
                    <aside class="blog-author">
                        <img src="/images/avatar.webp" alt="Елена Макарова, преподаватель испанского языка" width="64" height="64">
                        <div>
                            <p class="blog-author__name">Елена Макарова</p>
                            <p>Магистр Университета Севильи, аккредитованный экзаменатор DELE и SIELE.</p>
                        </div>
                    </aside>"""


def page_shell(
    title: str,
    description: str,
    canonical: str,
    body: str,
    extra_head: str = "",
    og_image: str = "https://makarova.es/og.jpg",
    og_type: str = "article",
    keywords: str = SITE_KEYWORDS,
) -> str:
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <script src="/js/analytics.js?v=kx5"></script>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(title)}</title>
    <meta name="description" content="{html.escape(description)}">
    <meta name="keywords" content="{html.escape(keywords)}">
    <meta name="robots" content="index,follow,max-image-preview:large">
    <meta name="referrer" content="strict-origin-when-cross-origin">
    <meta name="google-adsense-account" content="ca-pub-5100942967593669">
    <link rel="canonical" href="{canonical}">
    <meta property="og:type" content="{og_type}">
    <meta property="og:locale" content="ru_RU">
    <meta property="og:title" content="{html.escape(title)}">
    <meta property="og:description" content="{html.escape(description)}">
    <meta property="og:url" content="{canonical}">
    <meta property="og:image" content="{html.escape(og_image)}">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{html.escape(title)}">
    <meta name="twitter:description" content="{html.escape(description)}">
    <meta name="twitter:image" content="{html.escape(og_image)}">
    <link rel="stylesheet" href="/css/styles.css?v=btns">
    <link rel="icon" href="/favicon.svg" type="image/svg+xml">
    <link rel="icon" href="/favicon.ico" sizes="any">
    <link rel="apple-touch-icon" href="/apple-touch-icon.png">
    {FONT_LINKS}
    {extra_head}
</head>
<body>
    <noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-KX5QQXWF" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
    {SITE_HEADER}
    <main>
        {body}
    </main>
    <footer>
        <div class="container">
            <p>&copy; 2026 Elena Makarova - Español con ELE</p>
            <p class="footer-links">
                <a href="/">Главная</a>
                <a href="/blog.html">Блог</a>
                <a href="/about/">Обо мне</a>
                <a href="/contact/">Контакты</a>
                <a href="{TELEGRAM_LESSONS}" target="_blank" rel="noopener noreferrer">Telegram для записи</a>
                <a href="{WHATSAPP_URL}" target="_blank" rel="noopener noreferrer">WhatsApp {WHATSAPP_LABEL}</a>
                <a href="{CHANNEL_URL}" target="_blank" rel="noopener noreferrer">Telegram @{CHANNEL}</a>
                <a href="/dele-siele.html">DELE и SIELE</a>
                <a href="/razgovornyj-ispanskij.html">Разговорный испанский</a>
                <a href="/privacy/">Конфиденциальность</a>
                <a href="/cookies/">Cookie</a>
                <a href="/legal/">Правовая информация</a>
                <a class="js-cookie-settings" href="/cookies/">Настройки cookie</a>
            </p>
        </div>
    </footer>
    <a class="blog-channel-float" href="{CHANNEL_URL}" target="_blank" rel="noopener noreferrer">
        <span class="blog-channel-float__title">Канал в Telegram</span>
        <span>@{CHANNEL}</span>
    </a>
    <script src="/js/site-header.js" defer></script>
    <script src="/js/blog-channel.js" defer></script>
    <script src="/js/cookie-settings.js?v=analytics" defer></script>
</body>
</html>
"""


def cmd_build() -> None:
    articles = json.loads(EDUCATIONAL_PATH.read_text(encoding="utf-8"))
    articles.sort(key=lambda item: item.get("datetime") or "", reverse=True)
    blog_dir = ROOT / "blog"
    blog_dir.mkdir(parents=True, exist_ok=True)
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    keep_html: set[str] = set()

    old_slugs = {}
    articles_path = DATA_DIR / "articles.json"
    if articles_path.exists():
        for item in json.loads(articles_path.read_text(encoding="utf-8")):
            if item.get("id") and item.get("slug"):
                old_slugs[item["id"]] = item["slug"]

    built = []
    for article in articles:
        raw_title = make_title(article.get("text") or "", article["id"])
        title = display_title(article.get("text") or "", article["id"])
        slug = old_slugs.get(article["id"]) or slugify(raw_title, article["id"])
        images = []
        sources = list(article.get("photos") or [])
        if not sources and article.get("preview_image"):
            sources = [{"post_id": article["id"], "url": article["preview_image"]}]
        videos = collect_article_videos(article)
        for video_i, video in enumerate(videos, start=1):
            if video.get("thumb"):
                download_image(video["thumb"], MEDIA_DIR / f"{article['id']}-video-{video_i}.webp")
        if not sources and not videos and article.get("video_thumb"):
            sources = [{"post_id": article["id"], "url": article["video_thumb"]}]
        for index, photo in enumerate(sources, start=1):
            filename = f"{article['id']}-{index}.webp"
            dest = MEDIA_DIR / filename
            if download_image(photo["url"], dest):
                images.append(f"blog/media/{filename}")
        built.append(
            {
                **article,
                "title": title,
                "raw_title": raw_title,
                "slug": slug,
                "images": images,
                "videos": videos,
            }
        )

    cards = []
    for article in built:
        date_ru = format_date_ru(article["datetime"]) if article.get("datetime") else ""
        excerpt = make_description(article.get("text") or "", article["title"])
        thumb = article["images"][0] if article["images"] else "og.jpg"
        video_thumb = MEDIA_DIR / f"{article['id']}-video-1.webp"
        if thumb == "og.jpg" and video_thumb.exists():
            thumb = f"blog/media/{article['id']}-video-1.webp"
        cards.append(
            f"""
            <article class="blog-card">
                <a class="blog-card__media" href="/blog/{article['slug']}.html">
                    <img src="/{thumb}" alt="{html.escape(article['title'])}" width="640" height="400" loading="lazy">
                </a>
                <div class="blog-card__body">
                    <time datetime="{iso_date(article['datetime'])}">{date_ru}</time>
                    <h2><a href="/blog/{article['slug']}.html">{html.escape(article['title'])}</a></h2>
                    <p>{html.escape(excerpt)}</p>
                    <a class="blog-card__more" href="/blog/{article['slug']}.html">Читать статью</a>
                </div>
            </article>
            """
        )

    listing_body = f"""
        <script>document.documentElement.classList.add("blog-js");</script>
        <section class="page-hero">
            <div class="container">
                {breadcrumb_html([("Главная", "/"), ("Блог", None)])}
                <h1>Блог</h1>
                <p>Обучающие заметки Елены Макаровой об испанском языке: лексика, грамматика, фонетика и культура Испании.</p>
                {CHANNEL_CTA}
                {CONTACT_CTA}
            </div>
        </section>
        <section class="page-content">
            <div class="container">
                <div class="blog-toolbar" hidden>
                    <p class="blog-status" aria-live="polite"></p>
                    <div class="blog-per-page" role="group" aria-label="Сколько статей показывать на странице">
                        <span>На странице</span>
                        <button class="blog-per-btn is-active" type="button" data-per-page="5" aria-pressed="true">5</button>
                        <button class="blog-per-btn" type="button" data-per-page="10" aria-pressed="false">10</button>
                        <button class="blog-per-btn" type="button" data-per-page="20" aria-pressed="false">20</button>
                        <button class="blog-per-btn" type="button" data-per-page="all" aria-pressed="false">Все</button>
                    </div>
                </div>
                <div class="blog-list">
                    {''.join(cards) if cards else '<p>Пока нет статей.</p>'}
                </div>
                <nav class="blog-pagination" aria-label="Страницы блога" hidden></nav>
                {CHANNEL_CTA}
                {CONTACT_CTA}
            </div>
        </section>
        <script src="/js/blog.js" defer></script>
    """
    listing_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Blog",
                "name": "Блог Елены Макаровой",
                "url": "https://makarova.es/blog.html",
                "inLanguage": "ru",
                "author": {"@type": "Person", "name": "Елена Макарова", "url": "https://makarova.es/"},
                "blogPost": [
                    {
                        "@type": "BlogPosting",
                        "headline": article["title"],
                        "url": f"https://makarova.es/blog/{article['slug']}.html",
                        "datePublished": article.get("datetime"),
                    }
                    for article in built
                ],
            },
            breadcrumb_ld(
                [
                    ("Главная", "https://makarova.es/"),
                    ("Блог", "https://makarova.es/blog.html"),
                ]
            ),
        ],
    }
    (ROOT / "blog.html").write_text(
        page_shell(
            "Блог | уроки и заметки по испанскому | Елена Макарова",
            "Обучающие статьи Елены Макаровой об испанском языке: лексика, грамматика, фонетика и культура Испании.",
            "https://makarova.es/blog.html",
            listing_body,
            extra_head=f'<script type="application/ld+json">{json.dumps(listing_ld, ensure_ascii=False)}</script>',
            og_type="website",
            keywords=SITE_KEYWORDS,
        ),
        encoding="utf-8",
    )

    for index, article in enumerate(built):
        date_ru = format_date_ru(article["datetime"]) if article.get("datetime") else ""
        description = make_description(article.get("text") or "", article["title"])
        gallery = []
        for img_i, src in enumerate(article["images"], start=1):
            gallery.append(
                f'<img src="/{src}" alt="{html.escape(article["title"])} — фото {img_i}" width="1200" height="800" loading="{"eager" if img_i == 1 else "lazy"}">'
            )
        video_html = render_article_videos(article, article.get("videos") or [])
        og_image = "https://makarova.es/og.jpg"
        if article["images"]:
            og_image = f"https://makarova.es/{article['images'][0]}"
        elif (MEDIA_DIR / f"{article['id']}-video-1.webp").exists():
            og_image = f"https://makarova.es/blog/media/{article['id']}-video-1.webp"
        prev_link = ""
        next_link = ""
        if index + 1 < len(built):
            older = built[index + 1]
            prev_link = f'<a href="/blog/{older["slug"]}.html">← {html.escape(older["title"])}</a>'
        if index > 0:
            newer = built[index - 1]
            next_link = f'<a href="/blog/{newer["slug"]}.html">{html.escape(newer["title"])} →</a>'
        article_url = f"https://makarova.es/blog/{article['slug']}.html"
        json_ld = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "BlogPosting",
                    "headline": article["title"],
                    "datePublished": article.get("datetime"),
                    "dateModified": article.get("datetime"),
                    "inLanguage": "ru",
                    "keywords": article_keywords(article["title"]),
                    "author": {
                        "@type": "Person",
                        "name": "Елена Макарова",
                        "url": "https://makarova.es/",
                    },
                    "image": (
                        [f"https://makarova.es/{src}" for src in article["images"][:3]]
                        or ([og_image] if og_image.endswith(".webp") else [])
                    ),
                    "mainEntityOfPage": article_url,
                    "isBasedOn": article["url"],
                },
                breadcrumb_ld(
                    [
                        ("Главная", "https://makarova.es/"),
                        ("Блог", "https://makarova.es/blog.html"),
                        (article["title"], article_url),
                    ]
                ),
            ],
        }
        gallery_html = (
            f'<div class="blog-gallery">{"".join(gallery)}</div>' if gallery else ""
        )
        body = f"""
        <article class="blog-article">
            <section class="page-hero">
                <div class="container">
                    {breadcrumb_html([("Главная", "/"), ("Блог", "/blog.html"), (article["title"], None)])}
                    <p class="blog-article__meta"><time datetime="{iso_date(article['datetime'])}">{date_ru}</time></p>
                    <h1>{html.escape(article['title'])}</h1>
                    {AUTHOR_CARD}
                    {CHANNEL_CTA}
                </div>
            </section>
            <section class="page-content">
                <div class="container">
                    {gallery_html}
                    {video_html}
                    <div class="blog-article__text">
                        {article_body_html(article, article.get('raw_title') or article['title'])}
                    </div>
                    <p class="blog-article__source">Источник: <a href="{article['url']}" target="_blank" rel="noopener noreferrer">публикация в Telegram от {date_ru}</a></p>
                    {related_html(related_articles(article, built))}
                    {CHANNEL_CTA}
                    {CONTACT_CTA}
                    <nav class="blog-article__nav" aria-label="Соседние статьи">
                        {prev_link}
                        {next_link}
                    </nav>
                </div>
            </section>
        </article>
        """
        extra = f'<script type="application/ld+json">{json.dumps(json_ld, ensure_ascii=False)}</script>'
        keep_html.add(f"{article['slug']}.html")
        (blog_dir / f"{article['slug']}.html").write_text(
            page_shell(
                f"{article['title']} | Блог Елены Макаровой",
                description,
                article_url,
                body,
                extra,
                og_image=og_image,
                keywords=article_keywords(article["title"]),
            ),
            encoding="utf-8",
        )

    sitemap_urls = [
        ("https://makarova.es/", "2026-12-29", "weekly", "1.0"),
        ("https://makarova.es/blog.html", datetime.now(timezone.utc).date().isoformat(), "weekly", "0.9"),
        ("https://makarova.es/dele-siele.html", "2026-12-29", "monthly", "0.8"),
        ("https://makarova.es/razgovornyj-ispanskij.html", "2026-12-29", "monthly", "0.8"),
        ("https://makarova.es/about/", "2026-12-29", "yearly", "0.4"),
        ("https://makarova.es/contact/", "2026-12-29", "yearly", "0.4"),
        ("https://makarova.es/privacy/", "2026-12-29", "yearly", "0.3"),
        ("https://makarova.es/cookies/", "2026-12-29", "yearly", "0.3"),
        ("https://makarova.es/legal/", "2026-12-29", "yearly", "0.3"),
    ]
    for article in built:
        sitemap_urls.append(
            (
                f"https://makarova.es/blog/{article['slug']}.html",
                iso_date(article["datetime"]) if article.get("datetime") else "2026-12-29",
                "monthly",
                "0.7",
            )
        )
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lastmod, freq, priority in sitemap_urls:
        sitemap.append("  <url>")
        sitemap.append(f"    <loc>{loc}</loc>")
        sitemap.append(f"    <lastmod>{lastmod}</lastmod>")
        sitemap.append(f"    <changefreq>{freq}</changefreq>")
        sitemap.append(f"    <priority>{priority}</priority>")
        sitemap.append("  </url>")
    sitemap.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(sitemap) + "\n", encoding="utf-8")
    (DATA_DIR / "articles.json").write_text(json.dumps(built, ensure_ascii=False, indent=2), encoding="utf-8")
    for stale in blog_dir.glob("*.html"):
        if stale.name not in keep_html:
            stale.unlink()
    print(f"built {len(built)} articles")


def main() -> None:
    parser = argparse.ArgumentParser(description="Import educational Telegram posts into the blog")
    parser.add_argument("command", choices=["fetch", "classify", "build", "all"])
    parser.add_argument("--start", type=int, default=START_ID)
    parser.add_argument("--end", type=int, default=None)
    args = parser.parse_args()
    if args.command in {"fetch", "all"}:
        cmd_fetch(args.start, args.end)
    if args.command in {"classify", "all"}:
        cmd_classify()
    if args.command in {"build", "all"}:
        cmd_build()


if __name__ == "__main__":
    main()
