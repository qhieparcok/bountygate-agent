"""BountyGate Agent -- single-file Agentverse hosted agent (Fetch.ai ACP).

Paste this whole file into the Agentverse hosted agent Build tab and click
Start. Paste a bug bounty program URL in chat (ASI:One / Agentverse); the
agent fetches the official page, extracts fee / safe-harbor / scope / reward
/ submission-channel signals, and replies in the same conversation with a
GO / GO BERSYARAT / NO-GO verdict, quoted evidence, and a pre-testing
checklist. Anything not found on the page is reported as unverified.

Standard library + uagents only. No seed, no API key, no Bureau: Agentverse
hosted agents get their identity from the platform (agent = Agent()).

Author: jikala. License: MIT. Built for Merry Shipmas (Fetch.ai / ASI:One).
"""

from __future__ import annotations

import ipaddress
import re
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

USER_AGENT = "BountyGateAgent/1.0"
FETCH_TIMEOUT_SECONDS = 10
MAX_PAGE_BYTES = 512_000

VERDICT_GO = "GO"
VERDICT_CONDITIONAL = "GO BERSYARAT"
VERDICT_NO_GO = "NO-GO"


class FetchError(Exception):
    """Raised when a program page cannot be fetched or is not fetchable."""


# --------------------------------------------------------------------------
# Fetching
# --------------------------------------------------------------------------

def _reject_private_host(hostname: str) -> None:
    """Refuse literal private/loopback targets (basic SSRF hygiene)."""
    host = hostname.strip().lower().rstrip(".")
    if host in {"localhost"} or host.endswith(".local"):
        raise FetchError(f"refusing to fetch local host: {hostname}")
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        return  # a DNS name, not an IP literal
    if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
        raise FetchError(f"refusing to fetch non-public address: {hostname}")


def validate_url(url: str) -> str:
    url = url.strip()
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise FetchError(f"not a valid http(s) URL: {url!r}")
    _reject_private_host(parsed.hostname or "")
    return url


def fetch_url(url: str, timeout: float = FETCH_TIMEOUT_SECONDS,
              max_bytes: int = MAX_PAGE_BYTES) -> tuple[str, bool]:
    """Fetch *url*; return (html_text, truncated). Raises FetchError."""
    url = validate_url(url)
    request = urllib.request.Request(url, headers={
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,text/plain;q=0.8",
    })
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read(max_bytes + 1)
            charset = response.headers.get_content_charset() or "utf-8"
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise FetchError(f"fetch failed for {url}: {exc}") from exc
    truncated = len(raw) > max_bytes
    return raw[:max_bytes].decode(charset, errors="replace"), truncated


# --------------------------------------------------------------------------
# HTML -> text
# --------------------------------------------------------------------------

class _TextExtractor(HTMLParser):
    _SKIP = {"script", "style", "noscript", "svg", "head"}
    _BLOCK = {"p", "div", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6",
              "section", "article", "br", "table", "ul", "ol"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.links: list[str] = []
        self.title = ""
        self._skip_depth = 0
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        if tag in self._SKIP:
            self._skip_depth += 1
        if tag == "title":
            self._in_title = True
        if tag == "a":
            for key, value in attrs:
                if key == "href" and value:
                    self.links.append(value.strip())
        if tag in self._BLOCK:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in self._SKIP and self._skip_depth:
            self._skip_depth -= 1
        if tag == "title":
            self._in_title = False
        if tag in self._BLOCK:
            self.parts.append("\n")

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if not self._skip_depth:
            self.parts.append(data)


def html_to_text(html: str) -> tuple[str, list[str], str]:
    """Return (visible_text, links, title). Plain text passes through."""
    if "<" not in html:
        return html, [], ""
    parser = _TextExtractor()
    try:
        parser.feed(html)
    except Exception:  # malformed HTML: fall back to tag stripping
        text = re.sub(r"<[^>]+>", " ", html)
        return re.sub(r"[ \t]+", " ", text), [], ""
    lines = [re.sub(r"\s+", " ", line).strip()
             for line in "".join(parser.parts).splitlines()]
    text = "\n".join(line for line in lines if line)
    return text, parser.links, parser.title.strip()


# --------------------------------------------------------------------------
# Signal extraction
# --------------------------------------------------------------------------

_AMOUNT = r"\$?\s?\d[\d,]*(?:\.\d+)?"

_PAID_FEE_PATTERNS = [
    r"(?:submission|entry|participation|reporting)\s+fee[^.\n]{0,60}?(" + _AMOUNT + r")",
    r"(" + _AMOUNT + r")\s+(?:submission|entry)\s+fee",
    r"fee\s+(?:of|is|:)\s*(" + _AMOUNT + r")\s*(?:to\s+submit|per\s+(?:submission|report))",
    r"pay\s+(?:a\s+)?fee\s+to\s+submit",
    r"paid\s+submissions?\b",
    r"requires?\s+(?:a\s+)?(?:refundable\s+)?deposit\b",
    r"deposit\s+of\s+(" + _AMOUNT + r")",
    r"(\d+)\s+credits?\s+(?:to|per|for\s+each)\s+(?:submit|submission|report)",
    r"(?:submission|report)\s+costs?\s+(\d+)\s+credits?",
    r"costs?\s+(\d+)\s+credits?\s+to\s+submit",
]

_FREE_FEE_PATTERNS = [
    r"no\s+(?:submission\s+|entry\s+)?fee\b",
    r"free\s+to\s+(?:submit|participate|report|join)\b",
    r"(?:submission|entry)\s+fee\s*(?:is|:)?\s*\$?0(?:\.00)?\b",
    r"\bfee\s*:\s*\$?0(?:\.00)?\b",
    r"free\s+entry\b",
    r"submissions?\s+are\s+free\b",
    r"no\s+cost\s+to\s+(?:submit|participate)\b",
]

_NO_SAFE_HARBOR_PATTERNS = [
    r"no\s+safe\s+harbou?r\b",
    r"safe\s+harbou?r\s+(?:is\s+)?not\s+(?:provided|offered|guaranteed)",
    r"does\s+not\s+provide\s+(?:a\s+)?safe\s+harbou?r",
]

_SAFE_HARBOR_PATTERNS = [
    r"safe\s+harbou?r\b",
    r"will\s+not\s+(?:pursue|initiate|take)\s+legal\s+action[^.\n]{0,100}good\s+faith",
    r"no\s+legal\s+action\s+against[^.\n]{0,80}good\s+faith",
    r"will\s+not\s+bring\s+(?:a\s+)?(?:lawsuit|legal\s+claim)[^.\n]{0,100}good\s+faith",
]

_PARTIAL_SAFE_HARBOR_PATTERNS = [
    r"good\s+faith\b",
    r"authori[sz]ed\s+(?:security\s+)?testing\b",
    r"permission\s+to\s+(?:test|conduct\s+security\s+research)",
    r"will\s+not\s+pursue\s+legal\b",
]

_DISCRETIONARY_PATTERNS = [
    r"\bdiscretionary\b",
    r"at\s+(?:our|the\s+company'?s|its)\s+(?:sole\s+)?discretion",
    r"reward\s+amounts?\s+(?:are\s+)?(?:determined|decided)\s+case[-\s]by[-\s]case",
]

_DOMAIN_RE = re.compile(
    r"(?:\*\.)?(?:[a-z0-9-]+\.)+(?:com|io|org|net|app|dev|co|xyz|ai|gg|me|"
    r"finance|exchange|info|site|online|cloud|tech)\b", re.IGNORECASE)
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_MONEY_RE = re.compile(r"\$\s?\d[\d,]*(?:\.\d+)?"
                       r"(?:\s*(?:-|–|—|to)\s*\$?\s?\d[\d,]*(?:\.\d+)?)?")
_SEVERITY_RE = re.compile(r"\b(critical|high|medium|low|informational)\b",
                          re.IGNORECASE)
_SCOPE_LINE_RE = re.compile(
    r"\b(in[-\s]?scope|out[-\s]?of[-\s]?scope|scope|targets?|assets?)\b",
    re.IGNORECASE)
_PROHIBITION_RE = re.compile(
    r"\b(do\s+not|must\s+not|prohibited|not\s+allowed|forbidden|refrain\s+from)\b",
    re.IGNORECASE)
_PROHIBITION_TOPIC_RE = re.compile(
    r"\b(test|attack|dos|denial|social\s+engineering|data|account|scan|"
    r"brute|spam|phishing|exfiltrate|modify|delete)\b", re.IGNORECASE)
_PORTAL_TEXT_RE = re.compile(
    r"submit\s+(?:a\s+)?(?:report|vulnerability|finding)|submission\s+form|"
    r"report\s+portal|submit\s+via", re.IGNORECASE)

_DOMAIN_DENYLIST = {
    "w3.org", "schema.org", "fonts.googleapis.com", "fonts.gstatic.com",
    "www.google.com", "google.com", "example.com", "example.org",
}


def _evidence(text: str, match: re.Match) -> str:
    """Short line containing the match, for quoting back to the user."""
    start = text.rfind("\n", 0, match.start()) + 1
    end = text.find("\n", match.end())
    line = text[start:end if end != -1 else len(text)].strip()
    return line[:180]


def _first_match(patterns: list[str], lowered: str,
                 original: str) -> str | None:
    for pattern in patterns:
        lines = [_evidence(original, m) for m in re.finditer(pattern, lowered)]
        if lines:
            return max(lines, key=len)
    return None


def _is_zero_amount(match: re.Match) -> bool:
    for group in match.groups():
        if group:
            digits = re.sub(r"[^\d.]", "", group)
            try:
                return float(digits) == 0
            except ValueError:
                return False
    return False


@dataclass
class Gate:
    name: str
    status: str  # "pass" | "warn" | "fail"
    detail: str
    evidence: str = ""


@dataclass
class Report:
    source_url: str
    title: str = ""
    verdict: str = VERDICT_NO_GO
    fee_status: str = "unknown"        # free | paid | conflicting | unknown
    safe_harbor_status: str = "absent"  # explicit | partial | absent | none
    scope_assets: list[str] = field(default_factory=list)
    scope_lines: list[str] = field(default_factory=list)
    rewards: list[str] = field(default_factory=list)
    reward_status: str = "unknown"     # concrete | discretionary | unknown
    submit_emails: list[str] = field(default_factory=list)
    submit_portal: str = ""
    prohibitions: list[str] = field(default_factory=list)
    gates: list[Gate] = field(default_factory=list)
    checklist: list[str] = field(default_factory=list)
    truncated: bool = False
    fetch_error: str = ""


def extract_url(text: str) -> str | None:
    """First http(s) URL in a chat message, trailing punctuation stripped."""
    match = re.search(r"https?://[^\s<>()\[\]\"']+", text)
    if not match:
        return None
    return match.group(0).rstrip(".,;:!?)")


def analyze_html(html: str, source_url: str, truncated: bool = False) -> Report:
    text, links, title = html_to_text(html)
    lowered = text.lower()
    report = Report(source_url=source_url, title=title, truncated=truncated)

    # --- fee -------------------------------------------------------------
    paid_evidence = None
    for pattern in _PAID_FEE_PATTERNS:
        for match in re.finditer(pattern, lowered):
            if not _is_zero_amount(match):
                paid_evidence = _evidence(text, match)
                break
        if paid_evidence:
            break
    free_evidence = _first_match(_FREE_FEE_PATTERNS, lowered, text)
    if paid_evidence and free_evidence:
        report.fee_status = "conflicting"
    elif paid_evidence:
        report.fee_status = "paid"
    elif free_evidence:
        report.fee_status = "free"
    else:
        report.fee_status = "unknown"

    # --- safe harbor -------------------------------------------------------
    none_evidence = _first_match(_NO_SAFE_HARBOR_PATTERNS, lowered, text)
    explicit_evidence = _first_match(_SAFE_HARBOR_PATTERNS, lowered, text)
    partial_evidence = _first_match(_PARTIAL_SAFE_HARBOR_PATTERNS, lowered, text)
    if none_evidence:
        report.safe_harbor_status = "none"
        safe_evidence = none_evidence
    elif explicit_evidence:
        report.safe_harbor_status = "explicit"
        safe_evidence = explicit_evidence
    elif partial_evidence:
        report.safe_harbor_status = "partial"
        safe_evidence = partial_evidence
    else:
        report.safe_harbor_status = "absent"
        safe_evidence = ""

    # --- scope -------------------------------------------------------------
    scope_assets: list[str] = []
    for line in text.splitlines():
        if _SCOPE_LINE_RE.search(line):
            if len(report.scope_lines) < 5 and len(line) > 12:
                report.scope_lines.append(line[:180])
            if re.search(r"out[-\s]?of[-\s]?scope", line, re.IGNORECASE):
                continue
            for domain in _DOMAIN_RE.findall(line):
                domain = domain.lower()
                if domain not in _DOMAIN_DENYLIST and domain not in scope_assets:
                    scope_assets.append(domain)
    # Wildcard assets anywhere on the page are almost always scope.
    for domain in _DOMAIN_RE.findall(text):
        domain = domain.lower()
        if domain.startswith("*.") and domain not in scope_assets:
            scope_assets.append(domain)
    if not scope_assets:
        source_host = (urlparse(source_url).hostname or "").lower()
        for domain in _DOMAIN_RE.findall(text):
            domain = domain.lower()
            if (domain not in _DOMAIN_DENYLIST and domain != source_host
                    and domain not in scope_assets):
                scope_assets.append(domain)
            if len(scope_assets) >= 10:
                break
    report.scope_assets = scope_assets[:10]

    # --- reward ------------------------------------------------------------
    discretionary_evidence = _first_match(_DISCRETIONARY_PATTERNS, lowered, text)
    reward_lines: list[str] = []
    for line in text.splitlines():
        if _MONEY_RE.search(line) and (
                _SEVERITY_RE.search(line)
                or re.search(r"\b(reward|bounty|payout|up\s+to|max(?:imum)?)\b",
                             line, re.IGNORECASE)):
            cleaned = line.strip()[:160]
            if cleaned not in reward_lines:
                reward_lines.append(cleaned)
        if len(reward_lines) >= 6:
            break
    report.rewards = reward_lines
    if reward_lines:
        report.reward_status = "concrete"
    elif discretionary_evidence:
        report.reward_status = "discretionary"
    else:
        report.reward_status = "unknown"

    # --- submission channel --------------------------------------------------
    emails = sorted(set(_EMAIL_RE.findall(text)),
                    key=lambda e: (0 if re.search(r"security|bug|disclosure|bounty",
                                                  e, re.IGNORECASE) else 1, e))
    report.submit_emails = emails[:3]
    for href in links:
        if re.search(r"(submit|report|disclosure|bounty)", href, re.IGNORECASE) \
                and not href.lower().startswith(("mailto:", "#", "javascript:")):
            report.submit_portal = href
            break
    if not report.submit_portal and _PORTAL_TEXT_RE.search(text):
        report.submit_portal = "(portal/form mentioned on page, link not captured)"

    # --- prohibitions --------------------------------------------------------
    for line in text.splitlines():
        if _PROHIBITION_RE.search(line) and _PROHIBITION_TOPIC_RE.search(line):
            cleaned = line.strip()[:180]
            if cleaned not in report.prohibitions:
                report.prohibitions.append(cleaned)
        if len(report.prohibitions) >= 5:
            break

    # --- gates + verdict -----------------------------------------------------
    gates: list[Gate] = []

    if report.fee_status == "paid":
        gates.append(Gate("Fee submit", "fail",
                          "Program berbayar (fee/deposit/credits). Hard stop: "
                          "jangan submit.", paid_evidence or ""))
    elif report.fee_status == "free":
        gates.append(Gate("Fee submit", "pass",
                          "Gratis menurut halaman program. Tetap verifikasi "
                          "di layar submit sebelum kirim.", free_evidence or ""))
    elif report.fee_status == "conflicting":
        gates.append(Gate("Fee submit", "warn",
                          "Sinyal fee bertentangan di halaman. Verifikasi "
                          "nominal persis di layar submit; bila > $0, berhenti.",
                          paid_evidence or free_evidence or ""))
    else:
        gates.append(Gate("Fee submit", "warn",
                          "Fee tidak ditemukan di halaman — belum terverifikasi. "
                          "Cek layar submit; bila ada fee > $0, berhenti."))

    if report.safe_harbor_status == "explicit":
        gates.append(Gate("Safe harbor", "pass",
                          "Safe harbor eksplisit ditemukan.", safe_evidence))
    elif report.safe_harbor_status == "partial":
        gates.append(Gate("Safe harbor", "warn",
                          "Hanya bahasa good-faith/authorized-testing, bukan "
                          "safe harbor eksplisit. Konfirmasi sebelum testing "
                          "agresif.", safe_evidence))
    elif report.safe_harbor_status == "none":
        gates.append(Gate("Safe harbor", "fail",
                          "Halaman menyatakan tidak ada safe harbor. "
                          "Jangan testing.", safe_evidence))
    else:
        gates.append(Gate("Safe harbor", "fail",
                          "Safe harbor tidak ditemukan di halaman — perlindungan "
                          "hukum belum terverifikasi. Jangan testing sebelum "
                          "ada konfirmasi tertulis dari program."))

    if report.scope_assets or report.scope_lines:
        gates.append(Gate("Scope", "pass",
                          "Aset/scope disebut di halaman: "
                          + (", ".join(report.scope_assets[:6])
                             or report.scope_lines[0][:100])))
    else:
        gates.append(Gate("Scope", "warn",
                          "Scope tidak terdeteksi dari halaman — belum "
                          "terverifikasi. Minta daftar aset resmi sebelum testing."))

    if report.reward_status == "concrete":
        detail = "Reward nominal ditemukan."
        if discretionary_evidence:
            detail += " Catatan: halaman juga menyebut discretionary."
        gates.append(Gate("Reward", "pass", detail, report.rewards[0]))
    elif report.reward_status == "discretionary":
        gates.append(Gate("Reward", "warn",
                          "Reward discretionary (ditentukan sepihak program) — "
                          "nominal tidak bisa diandalkan.", discretionary_evidence or ""))
    else:
        gates.append(Gate("Reward", "warn",
                          "Nominal reward tidak ditemukan — belum terverifikasi."))

    if report.submit_emails or report.submit_portal:
        channel = ", ".join(report.submit_emails) or report.submit_portal
        gates.append(Gate("Kanal submit", "pass",
                          f"Kanal report ditemukan: {channel}"))
    else:
        gates.append(Gate("Kanal submit", "warn",
                          "Kanal submit (email/portal) tidak ditemukan di "
                          "halaman — belum terverifikasi."))

    if truncated:
        gates.append(Gate("Kelengkapan halaman", "warn",
                          f"Halaman dipotong pada {MAX_PAGE_BYTES} byte; "
                          "sebagian sinyal mungkin terlewat."))

    report.gates = gates
    if any(g.status == "fail" for g in gates):
        report.verdict = VERDICT_NO_GO
    elif any(g.status == "warn" for g in gates):
        report.verdict = VERDICT_CONDITIONAL
    else:
        report.verdict = VERDICT_GO

    report.checklist = _build_checklist(report)
    return report


def _build_checklist(report: Report) -> list[str]:
    items = [
        "Pakai akun tes milik sendiri; jangan sentuh data/akun pengguna lain.",
        "Testing hanya di aset in-scope"
        + (f" ({', '.join(report.scope_assets[:6])})" if report.scope_assets
           else " yang terkonfirmasi tertulis")
        + "; di luar itu berhenti.",
        "Tanpa DoS, brute-force masif, social engineering, atau spam.",
        "Retest temuan dengan kontrol logged-in dan guest sebelum klasifikasi.",
        "Cek duplikat/known-issue sebelum menulis report (jaga reputasi).",
        "Siapkan bukti: langkah repro bernomor, request/response, screenshot, "
        "dampak nyata — bukan sekadar dugaan.",
        "Verifikasi fee persis di layar submit; bila > $0, batalkan submit.",
        "Berhenti begitu bukti cukup; jangan eskalasi akses lebih jauh.",
    ]
    if report.verdict == VERDICT_NO_GO:
        items.insert(0, "NO-GO: jangan mulai testing sebelum gate yang gagal "
                        "berubah/terkonfirmasi tertulis.")
    return items


def analyze_url(url: str) -> Report:
    """Fetch + analyze. Fetch failure is a NO-GO (nothing is verified)."""
    try:
        html, truncated = fetch_url(url)
    except FetchError as exc:
        report = Report(source_url=url, verdict=VERDICT_NO_GO,
                        fetch_error=str(exc))
        report.gates = [Gate("Fetch halaman", "fail",
                             "Halaman program tidak bisa diambil, jadi fee, "
                             "safe harbor, dan scope belum terverifikasi. "
                             "Jangan testing berdasarkan tebakan.", str(exc))]
        report.checklist = _build_checklist(report)
        return report
    return analyze_html(html, source_url=url, truncated=truncated)


# --------------------------------------------------------------------------
# Chat formatting
# --------------------------------------------------------------------------

_STATUS_ICON = {"pass": "✅", "warn": "⚠️", "fail": "⛔"}
_VERDICT_ICON = {VERDICT_GO: "🟢", VERDICT_CONDITIONAL: "🟡", VERDICT_NO_GO: "🔴"}


def format_report(report: Report) -> str:
    lines = [f"{_VERDICT_ICON[report.verdict]} BountyGate: {report.verdict}"]
    if report.title:
        lines.append(f"Program: {report.title}")
    lines.append(f"URL: {report.source_url}")
    lines.append("")
    lines.append("Gate-check:")
    for gate in report.gates:
        lines.append(f"{_STATUS_ICON[gate.status]} {gate.name}: {gate.detail}")
        if gate.evidence:
            lines.append(f'   Bukti: "{gate.evidence}"')
    if report.rewards:
        lines.append("")
        lines.append("Reward disebut:")
        lines.extend(f"- {reward}" for reward in report.rewards)
    if report.prohibitions:
        lines.append("")
        lines.append("Larangan penting di halaman:")
        lines.extend(f"- {item}" for item in report.prohibitions)
    lines.append("")
    lines.append("Checklist sebelum testing:")
    lines.extend(f"{i}. {item}" for i, item in enumerate(report.checklist, 1))
    lines.append("")
    lines.append("Catatan: vonis hanya dari sinyal di halaman yang diambil. "
                 "Yang tidak ditemukan = belum terverifikasi, bukan berarti aman.")
    return "\n".join(lines)


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    args = [a for a in (argv if argv is not None else sys.argv[1:])
            if a != "--cli"]
    if not args or args[0] in {"-h", "--help"}:
        print("Usage: python3 bountygate.py <program-url | local-html-file>")
        print("Example: python3 bountygate.py examples/sample-program.html")
        return 0 if args else 2
    target = args[0]
    path = Path(target)
    if path.is_file():
        report = analyze_html(path.read_text(encoding="utf-8", errors="replace"),
                              source_url=str(path))
    else:
        url = extract_url(target) or target
        report = analyze_url(url)
    print(format_report(report))
    return 0

# ---------------------------------------------------------------------------
# Agent Chat Protocol wrapper (Agentverse hosted / ASI:One)
# ---------------------------------------------------------------------------

HELP_TEXT = (
    "Halo, saya BountyGate. Tempel URL halaman program bug bounty, "
    "saya cek fee submit, safe harbor, scope, reward, dan kanal report, "
    "lalu saya beri vonis GO / GO BERSYARAT / NO-GO beserta alasannya. "
    "Contoh: https://example.com/security/bug-bounty"
)


def handle_chat_text(text: str) -> str:
    """Pure chat logic: URL in, verdict report out (HELP_TEXT if no URL)."""
    url = extract_url(text or "")
    if not url:
        return HELP_TEXT
    return format_report(analyze_url(url))


try:
    import asyncio
    from datetime import datetime, timezone
    from uuid import uuid4

    from uagents import Agent, Context, Protocol
    from uagents_core.contrib.protocols.chat import (
        ChatAcknowledgement,
        ChatMessage,
        TextContent,
        chat_protocol_spec,
    )

    agent = Agent()
    chat_protocol = Protocol(spec=chat_protocol_spec)

    @chat_protocol.on_message(ChatMessage)
    async def handle_message(ctx: Context, sender: str, msg: ChatMessage):
        await ctx.send(
            sender,
            ChatAcknowledgement(
                timestamp=datetime.now(timezone.utc),
                acknowledged_msg_id=msg.msg_id,
            ),
        )
        text = "".join(
            item.text for item in msg.content if isinstance(item, TextContent)
        )
        ctx.logger.info(f"BountyGate request from {sender}")
        # analyze_url does blocking network I/O; keep the event loop free.
        reply = await asyncio.to_thread(handle_chat_text, text)
        await ctx.send(
            sender,
            ChatMessage(
                timestamp=datetime.now(timezone.utc),
                msg_id=uuid4(),
                content=[TextContent(type="text", text=reply)],
            ),
        )

    @chat_protocol.on_message(ChatAcknowledgement)
    async def handle_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
        ctx.logger.info(f"Acknowledgement from {sender}: {msg.acknowledged_msg_id}")

    agent.include(chat_protocol, publish_manifest=True)

except ImportError:
    # Local run without uagents: core CLI still works
    # (python3 agentverse_agent.py <program-url | local-html-file>).
    agent = None


if __name__ == "__main__":
    if agent is not None and len(sys.argv) == 1:
        agent.run()
    else:
        raise SystemExit(main())
