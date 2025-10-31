# phishnet/extractor.py
import re
from email import policy
from email.parser import BytesParser
from email.message import EmailMessage
from difflib import SequenceMatcher
from bs4 import BeautifulSoup

SUSPICIOUS_SUBJECT_PATTERNS = [
    r'urgent', r'action required', r'password', r'account', r'verify', r'suspended',
    r'confirm', r'invoice', r'payment', r'overdue', r'winner', r'prize', r'gift', r'reset',
    r'update', r'notification'
]

# substrings for domains/hosts to ignore when counting links (trackers, CDNs, common image hosts)
URL_IGNORE_SUBSTRS = {
    "cdn", "akamai", "google-analytics", "doubleclick", "googlesyndication",
    "facebook", "fbcdn", "gravatar", "paypalobjects", "mzstatic", "akamaized",
    "gstatic", "akamaihd"
}

URL_RE = re.compile(r'https?://[^\s)>\"]+', re.I)


def load_eml(path: str):
    """
    Try a normal BytesParser first. If that fails, attempt a tolerant text-based parse.
    Always returns an email.message.Message (or EmailMessage) object — never None.
    """
    try:
        with open(path, 'rb') as f:
            msg = BytesParser(policy=policy.default).parse(f)
        if msg is not None:
            return msg
    except Exception:
        pass

    # Fallback: try to build a minimal EmailMessage from the exported text
    try:
        raw = open(path, 'r', encoding='utf-8', errors='replace').read()
        if "\r\n\r\n" in raw:
            header_part, body_part = raw.split("\r\n\r\n", 1)
        elif "\n\n" in raw:
            header_part, body_part = raw.split("\n\n", 1)
        else:
            header_part, body_part = raw, ""

        m = EmailMessage()
        for line in header_part.splitlines():
            if not line.strip() or ":" not in line:
                continue
            k, v = line.split(":", 1)
            m[k.strip()] = v.strip()

        if "MIME-Version" not in m:
            m["MIME-Version"] = "1.0"
        if "Content-Type" not in m:
            m["Content-Type"] = "text/plain; charset=utf-8"

        # put body into the message
        m.set_content(body_part or "")
        return m
    except Exception:
        # last-resort minimal message
        m = EmailMessage()
        m["MIME-Version"] = "1.0"
        m["Content-Type"] = "text/plain; charset=utf-8"
        m.set_content("")
        return m


def normalize_addr(addr: str):
    if not addr:
        return None
    m = re.search(r'([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})', addr)
    if m:
        return m.group(1).lower()
    return addr.strip().lower()


def get_domain_from_addr(addr: str):
    a = normalize_addr(addr)
    if not a or '@' not in a:
        return None
    dom = a.split('@')[-1].strip().lower().strip('>),.')
    return dom


def similar(a: str, b: str):
    if not a or not b:
        return 0.0
    return SequenceMatcher(None, a, b).ratio()


def extract_spf_result(received_spf_header: str):
    if not received_spf_header:
        return None
    v = received_spf_header.lower()
    for t in ['pass', 'fail', 'neutral', 'softfail', 'permerror']:
        if t in v:
            return t
    return None


def extract_auth_results(auth_header: str):
    if not auth_header:
        return {}
    v = auth_header.lower()
    out = {}
    if 'dkim=' in v:
        m = re.search(r'dkim=(pass|fail|none|neutral)', v)
        if m:
            out['dkim'] = m.group(1)
    if 'dmarc=' in v:
        m = re.search(r'dmarc=(pass|fail|none|bestguess|quarantine)', v)
        if m:
            out['dmarc'] = m.group(1)
    return out


def _extract_urls_from_text(text):
    if not text:
        return []
    found = URL_RE.findall(text)
    cleaned = []
    for u in found:
        u = u.rstrip('.,)')
        if u.lower().startswith(('data:', 'cid:')):
            continue
        cleaned.append(u)
    return cleaned


def _extract_urls_from_html(html):
    if not html:
        return []
    try:
        soup = BeautifulSoup(html, "html.parser")
    except Exception:
        return _extract_urls_from_text(html)
    urls = set()
    for a in soup.find_all('a', href=True):
        urls.add(a['href'])
    for img in soup.find_all('img', src=True):
        urls.add(img['src'])
    return [u for u in urls if isinstance(u, str)]


def _filter_meaningful_urls(urls, from_domain=None):
    seen = set()
    out = []
    for u in urls:
        try:
            domain = re.sub(r'^https?://', '', u.split('/')[0]).lower()
        except Exception:
            domain = ""
        if not u.lower().startswith('http'):
            continue
        if any(substr in domain for substr in URL_IGNORE_SUBSTRS):
            continue
        # ignore same-domain links (likely internal)
        if from_domain and from_domain in domain:
            continue
        if domain in seen:
            continue
        seen.add(domain)
        out.append(u)
    return out


def extract_features(msg):
    # Basic headers
    from_addr = msg.get('From', '') or ''
    reply_to = msg.get('Reply-To', '') or ''
    subject = msg.get('Subject', '') or ''
    received = msg.get_all('Received', []) or []
    dkim = msg.get('DKIM-Signature', '') or ''
    spf = msg.get('Received-SPF', '') or ''
    auth = msg.get('Authentication-Results', '') or ''

    # Bodies
    body_text = ""
    body_html = ""
    try:
        if msg.is_multipart():
            for part in msg.walk():
                ctype = part.get_content_type()
                try:
                    payload = part.get_content()
                except Exception:
                    payload = ""
                if ctype == "text/plain":
                    body_text += str(payload or "")
                elif ctype == "text/html":
                    body_html += str(payload or "")
        else:
            ct = msg.get_content_type()
            if ct == "text/html":
                body_html = msg.get_content() or ""
            else:
                body_text = msg.get_content() or ""
    except Exception:
        # be permissive
        try:
            body_text = str(msg.get_payload() or "")
        except Exception:
            body_text = ""

    urls = _extract_urls_from_text(body_text) + _extract_urls_from_html(body_html or body_text)
    from_email = normalize_addr(from_addr)
    from_domain = get_domain_from_addr(from_email)
    reply_email = normalize_addr(reply_to)
    reply_domain = get_domain_from_addr(reply_email)

    meaningful = _filter_meaningful_urls(urls, from_domain=from_domain)
    url_count_for_scoring = min(len(meaningful), 5)

    auth_results = extract_auth_results(auth)
    spf_result = extract_spf_result(spf)

    feats = {
        "from": from_email,
        "from_domain": from_domain,
        "reply_to": reply_email,
        "reply_to_domain": reply_domain,
        "subject": subject,
        "subject_len": len(subject or ""),
        "has_dkim_header": bool(dkim),
        "has_spf_header": bool(spf),
        "spf_result": spf_result,
        "auth_dkim": auth_results.get('dkim'),
        "auth_dmarc": auth_results.get('dmarc'),
        "received_count": len(received),
        "url_count": len(meaningful),
        "url_count_for_scoring": url_count_for_scoring,
        "suspicious_subject": any(re.search(pat, subject, flags=re.I) for pat in SUSPICIOUS_SUBJECT_PATTERNS),
        "body_len": len((body_text or "") + (body_html or "")),
        "domain_similarity": similar(from_domain or "", reply_domain or ""),
    }
    return feats

