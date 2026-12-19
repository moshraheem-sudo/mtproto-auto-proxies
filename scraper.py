#!/usr/bin/env python3
"""
Automated MTProto Proxy Scraper
Scrapes live Telegram MTProto proxies from the official web preview endpoint:
https://t.me/s/ProxyMTProto (with explicit '/s/' for complete web rendering)

Supported extraction mechanisms:
1. Structured message text extraction (Server: / Port: / Secret:)
2. Inline 'Connect' buttons (<a href="tg://proxy?..." or "https://t.me/proxy?...">)
3. Direct protocol links (tg://proxy and https://t.me/proxy)
4. Multi-page traversal with ?before= pagination
"""

import asyncio
import base64
import hashlib
import os
import re
import sys
import time
import urllib.parse
from datetime import datetime

try:
    import requests
    from bs4 import BeautifulSoup
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
except ImportError:
    requests = None
    BeautifulSoup = None
    Cipher = None
    algorithms = None
    modes = None

BASE_CHANNEL_URL = "https://t.me/s/ProxyMTProto"
OUTPUT_FILE = "proxies.txt"
VERIFIED_OUTPUT_FILE = "verified.txt"
STABLE_OUTPUT_FILE = "stable.txt"
BEST_OUTPUT_FILE = "best.txt"
SOURCE_FEEDS = (
    (
        "dubblebyte all",
        "https://raw.githubusercontent.com/dubblebyte/free-mtproto-proxies/main/all_proxies.txt",
    ),
    (
        "dubblebyte json",
        "https://raw.githubusercontent.com/dubblebyte/free-mtproto-proxies/main/proxies.json",
    ),
    (
        "zakky8 all",
        "https://zakky8.github.io/mtproto-proxy-pro/all_proxies.txt",
    ),
    (
        "zakky8 json",
        "https://zakky8.github.io/mtproto-proxy-pro/proxies.json",
    ),
    (
        "zakky8 censorship resistant",
        "https://zakky8.github.io/mtproto-proxy-pro/censorship_resistant.txt",
    ),
    (
        "iwizard7 working",
        "https://iwizard7.github.io/MTProxy_list/working.txt",
    ),
    (
        "iwizard7 stable",
        "https://iwizard7.github.io/MTProxy_list/stable.txt",
    ),
    (
        "iwizard7 best",
        "https://iwizard7.github.io/MTProxy_list/best.txt",
    ),
    (
        "iwizard7 all",
        "https://iwizard7.github.io/MTProxy_list/all.txt",
    ),
    (
        "tgmtproxy",
        "https://tgmtproxy.github.io/mtproxy/proxies.txt",
    ),
    (
        "shablin",
        "https://raw.githubusercontent.com/shablin/mtproto-proxy/main/data/valid_proxy.txt",
    ),
    (
        "ALIILAPRO",
        "https://raw.githubusercontent.com/ALIILAPRO/MTProtoProxy/main/mtproto.txt",
    ),
    (
        "SoliSpirit all",
        "https://raw.githubusercontent.com/SoliSpirit/mtproto/master/all_proxies.txt",
    ),
    (
        "whoahaow",
        "https://raw.githubusercontent.com/whoahaow/rjsxrd/main/source/config/tg_proxies.txt",
    ),
    (
        "kort0881",
        "https://raw.githubusercontent.com/kort0881/telegram-proxy-collector/main/verified/proxy_links_tme_clean.txt",
    ),
    (
        "Surfboardv2ray",
        "https://raw.githubusercontent.com/Surfboardv2ray/TGProto/main/proxies.txt",
    ),
    (
        "V2RAYCONFIGSPOOL",
        "https://raw.githubusercontent.com/V2RAYCONFIGSPOOL/TELEGRAM_PROXY_SUB/main/telegram_proxy_no5.txt",
    ),
    (
        "pengvench",
        "https://raw.githubusercontent.com/pengvench/MTProxyAutoSwitch/main/list/all_list.txt",
    ),
    (
        "tgproxy.l1979",
        "https://tgproxy.l1979.ru/proxies.txt",
    ),
    (
        "SoliSpirit verified",
        "https://raw.githubusercontent.com/SoliSpirit/mtproto/master/verified.txt",
    ),
)

# 1. Direct proxy link regex
PROXY_LINK_REGEX = re.compile(
    r'(?:tg://proxy\?[^\s"\'<>]+|https?://t\.me/proxy\?[^\s"\'<>]+)',
    re.IGNORECASE
)

# 2. Structured text pattern for Telegram channels:
# Server: ...
# Port: ...
# Secret: ...
STRUCTURED_TEXT_REGEX = re.compile(
    r'(?:Server|سرور):\s*([a-zA-Z0-9\.\-_]+)[\s\S]*?(?:Port|پورت):\s*(\d+)[\s\S]*?(?:Secret|سیکرت):\s*([a-zA-Z0-9_\-+=/\s]+?)(?=(?:\r?\n\s*(?:@|Connect|دانلود|Download|http|$))|<)',
    re.IGNORECASE
)

BEFORE_PAGE_REGEX = re.compile(r'/s/ProxyMTProto\?before=(\d+)')

def clean_host(host: str) -> str:
    """Cleans domain or IP host string, stripping trailing dots and brackets."""
    s = host.strip().rstrip('.')
    if s.startswith("http://") or s.startswith("https://"):
        s = urllib.parse.urlparse(s).netloc
    if ':' in s and not s.startswith('['):
        s = s.split(':')[0]
    return s.strip().rstrip('.').lower()

def parse_proxy_params(url: str):
    """Parses server, port, and secret to build a canonical deduplication key."""
    try:
        clean_url = url.replace('&amp;', '&').strip()
        parsed = urllib.parse.urlparse(clean_url)
        qs = urllib.parse.parse_qs(parsed.query)
        raw_server = qs.get('server', [''])[0].strip()
        server = clean_host(raw_server)
        port = qs.get('port', [''])[0].strip()
        secret = qs.get('secret', [''])[0].strip()
        port_number = int(port)
        if (
            server
            and secret
            and 1 <= port_number <= 65535
        ):
            return (server, str(port_number), secret)
    except Exception:
        pass
    return None

def fetch_page(url: str, headers: dict) -> str:
    """Fetches HTML with timeout and fallbacks."""
    if requests is not None:
        try:
            resp = requests.get(url, headers=headers, timeout=20)
            if resp.status_code == 200:
                return resp.text
        except Exception as e:
            print(f"requests notice for {url}: {e}")

    try:
        import urllib.request, ssl
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=20, context=ctx) as r:
            return r.read().decode('utf-8', errors='ignore')
    except Exception as e:
        print(f"urllib notice for {url}: {e}")

    return ""

def scrape_channel(channel_url=BASE_CHANNEL_URL, min_proxies=50, max_pages=8):
    """Scrapes proxies from the web channel, traversing up to max_pages using ?before= pagination
    to ensure at least min_proxies (default 50) fresh unique proxies are extracted."""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9',
    }

    proxies_found = []
    seen_keys = set()
    current_url = channel_url

    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Starting scrape from: {channel_url} (Target: minimum {min_proxies} proxies)")

    for page_num in range(1, max_pages + 1):
        print(f"Fetching page {page_num}: {current_url}")
        html = fetch_page(current_url, headers)
        if not html:
            print(f"No HTML returned for page {page_num}.")
            break

        page_count = 0

        # Method 1: Extract structured Server / Port / Secret from message text
        for match in STRUCTURED_TEXT_REGEX.finditer(html):
            raw_srv = match.group(1).strip()
            srv = clean_host(raw_srv)
            port = match.group(2).strip()
            sec = re.sub(r'[\s\r\n\t]+', '', match.group(3).strip())
            key = (srv, port, sec)
            if srv and port and sec and key not in seen_keys:
                seen_keys.add(key)
                constructed_url = f"tg://proxy?server={srv}&port={port}&secret={sec}"
                proxies_found.append(constructed_url)
                page_count += 1

        # Method 2: Parse via BeautifulSoup anchor tags & inline buttons
        if BeautifulSoup is not None:
            try:
                soup = BeautifulSoup(html, 'html.parser')
                for a in soup.find_all('a', href=True):
                    href = a['href'].strip()
                    if 'proxy?' in href and ('t.me/proxy' in href or 'tg://proxy' in href):
                        clean_url = href.replace('&amp;', '&')
                        key = parse_proxy_params(clean_url)
                        if key and key not in seen_keys:
                            seen_keys.add(key)
                            proxies_found.append(clean_url)
                            page_count += 1
            except Exception as e:
                print(f"BeautifulSoup parsing error on page {page_num}: {e}")

        # Method 3: Regex match for direct proxy URLs in HTML
        matches = PROXY_LINK_REGEX.findall(html)
        for m in matches:
            clean_url = m.strip().replace('&amp;', '&')
            key = parse_proxy_params(clean_url)
            if key and key not in seen_keys:
                seen_keys.add(key)
                proxies_found.append(clean_url)
                page_count += 1

        print(f"Page {page_num} yielded {page_count} new proxies. Total so far: {len(proxies_found)}")

        # Check if we reached our target minimum of fresh proxies
        if len(proxies_found) >= min_proxies:
            print(f"Target of {min_proxies} proxies reached ({len(proxies_found)} found).")
            break

        # Find pagination link for older messages: e.g. <a class="tme_messages_more" href="/s/ProxyMTProto?before=...">
        before_matches = BEFORE_PAGE_REGEX.findall(html)
        if before_matches:
            next_before = before_matches[0]
            current_url = f"{BASE_CHANNEL_URL}?before={next_before}"
        else:
            print("No further pagination links found.")
            break

    print(f"Scraping completed. Found {len(proxies_found)} unique fresh proxies across pages.")
    return proxies_found

def extract_proxy_links(text: str):
    """Extracts canonical proxy links from a raw text feed."""
    return [match.strip() for match in PROXY_LINK_REGEX.findall(text)]

def fetch_source_feeds():
    """Fetches proxy links from the configured external raw feeds."""
    headers = {
        'User-Agent': 'mtproto-auto-proxies/1.0',
        'Accept': 'text/plain,text/html;q=0.9,*/*;q=0.8',
    }
    feeds = {}

    for source_name, source_url in SOURCE_FEEDS:
        print(f"Fetching source feed '{source_name}' from: {source_url}")
        text = fetch_page(source_url, headers)
        if not text:
            print(f"Warning: source feed '{source_name}' returned no data.")
            continue

        links = extract_proxy_links(text)
        feeds[source_name] = links
        print(f"Source feed '{source_name}' yielded {len(links)} proxy links.")

    return feeds

def write_proxy_file(filename: str, proxies):
    """Writes a deduplicated, validated proxy list."""
    combined = []
    seen = set()

    for proxy in proxies:
        key = parse_proxy_params(proxy)
        if key and key not in seen:
            seen.add(key)
            combined.append(proxy)

    with open(filename, 'w', encoding='utf-8') as f:
        for proxy in combined:
            f.write(proxy + '\n')
    print(f"Successfully saved {len(combined)} deduplicated proxies to {filename}.")
    return True


def _secret_bytes(secret: str) -> bytes:
    value = secret.lower()
    if value.startswith(('ee', 'dd')):
        value = value[2:]
    try:
        decoded = bytes.fromhex(value)
    except ValueError:
        value += '=' * (-len(value) % 4)
        decoded = base64.b64decode(value)
    if len(decoded) < 16:
        raise ValueError("MTProxy secret is shorter than 16 bytes")
    return decoded[:16]


def build_mtproxy_header(secret: str, dc_id: int = 2) -> bytes:
    """Builds the 64-byte MTProxy obfuscated handshake header."""
    secret_bytes = _secret_bytes(secret)
    tag = b'\xdd\xdd\xdd\xdd' if secret.lower().startswith('dd') else b'\xef' * 4
    keywords = (b'PVrG', b'GET ', b'POST', b'\xee\xee\xee\xee')

    while True:
        nonce = bytearray(os.urandom(64))
        if (
            nonce[0] != 0xef
            and nonce[:4] not in keywords
            and nonce[4:8] != b'\0\0\0\0'
        ):
            break

    nonce[56:60] = tag
    nonce[60:62] = dc_id.to_bytes(2, 'little', signed=True)
    encrypt_key = hashlib.sha256(bytes(nonce[8:40]) + secret_bytes).digest()
    encrypt_iv = bytes(nonce[40:56])
    encryptor = Cipher(
        algorithms.AES(encrypt_key),
        modes.CTR(encrypt_iv),
    ).encryptor()
    nonce[56:64] = encryptor.update(bytes(nonce))[56:64]
    return bytes(nonce)


async def probe_proxy(
    proxy: tuple[str, int, str],
    timeout: float = 2.0,
) -> float | None:
    """Returns handshake latency, or None when the MTProxy endpoint is dead."""
    started = time.perf_counter()
    writer = None
    try:
        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(proxy[0], proxy[1]),
            timeout=timeout,
        )
        writer.write(build_mtproxy_header(proxy[2]))
        await writer.drain()
        try:
            response = await asyncio.wait_for(reader.read(64), timeout=0.5)
        except asyncio.TimeoutError:
            response = b'\0'
        if response == b'':
            return None
        return time.perf_counter() - started
    except (OSError, OverflowError, ValueError, asyncio.TimeoutError):
        return None
    finally:
        if writer is not None:
            writer.transport.abort()


async def filter_proxy_links(
    proxies,
    *,
    timeout: float = 2.0,
    attempts: int = 3,
    concurrency: int = 200,
) -> tuple[list[str], list[str], list[str]]:
    """Classifies links as active, unstable, or dead using repeated handshakes."""
    if attempts < 1:
        raise ValueError("attempts must be at least 1")

    unique = []
    seen = set()
    for proxy in proxies:
        key = parse_proxy_params(proxy)
        if key and key not in seen:
            seen.add(key)
            unique.append((proxy, (key[0], int(key[1]), key[2])))

    semaphore = asyncio.Semaphore(concurrency)

    async def check(link_and_proxy):
        link, proxy = link_and_proxy
        async with semaphore:
            latencies = await asyncio.gather(
                *(probe_proxy(proxy, timeout) for _ in range(attempts))
            )
        successes = sum(latency is not None for latency in latencies)
        if successes >= (attempts // 2) + 1:
            return link, 'active'
        if successes:
            return link, 'unstable'
        return link, 'dead'

    results = await asyncio.gather(*(check(item) for item in unique))
    active = [link for link, status in results if status == 'active']
    unstable = [link for link, status in results if status == 'unstable']
    dead = [link for link, status in results if status == 'dead']
    print(
        f"Proxy health: {len(active)} active, "
        f"{len(unstable)} unstable, {len(dead)} dead."
    )
    return active, unstable, dead

def main():
    new_proxies = scrape_channel()
    source_feeds = fetch_source_feeds()
    source_proxies = [
        proxy
        for links in source_feeds.values()
        for proxy in links
    ]

    # Load existing proxies to merge
    existing = []
    if os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, 'r', encoding='utf-8') as f:
            existing = [line.strip() for line in f if line.strip() and not line.startswith('#')]

    combined = []
    seen = set()

    # Fresh channel proxies first, then external source feeds
    for p in new_proxies + source_proxies:
        key = parse_proxy_params(p)
        if key and key not in seen:
            seen.add(key)
            combined.append(p)

    # Retain existing proxies that are unique
    for p in existing:
        key = parse_proxy_params(p)
        if key and key not in seen:
            seen.add(key)
            combined.append(p)

    active, unstable, _ = asyncio.run(filter_proxy_links(combined))
    live = active + unstable
    live_keys = {parse_proxy_params(proxy) for proxy in live}
    write_proxy_file(OUTPUT_FILE, live)

    # Keep source-specific feeds for consumers that require a verified or stable
    # bridge rather than a broad, mixed candidate list.
    for filename, source_name in (
        (VERIFIED_OUTPUT_FILE, "iwizard7 working"),
        (STABLE_OUTPUT_FILE, "iwizard7 stable"),
        (BEST_OUTPUT_FILE, "iwizard7 best"),
    ):
        source_links = source_feeds.get(source_name, [])
        filtered = [
            proxy
            for proxy in source_links
            if parse_proxy_params(proxy) in live_keys
        ]
        write_proxy_file(filename, filtered)

if __name__ == '__main__':
    main()
