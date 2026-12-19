"""Tests for BountyGate core. Run: python3 -m unittest -v"""

import pathlib
import sys
import unittest
import urllib.error
from unittest import mock

import bountygate
from bountygate import (
    VERDICT_CONDITIONAL,
    VERDICT_GO,
    VERDICT_NO_GO,
    FetchError,
    analyze_html,
    analyze_url,
    extract_url,
    extract_urls,
    fetch_url,
    format_report,
    validate_url,
)

GO_HTML = """
<html><head><title>ExampleBank Bug Bounty</title></head><body>
<h1>ExampleBank Bug Bounty Program</h1>
<p>It is free to submit a report; there is no submission fee.</p>
<h2>Safe Harbor</h2>
<p>We provide safe harbor for good-faith research and will not pursue
legal action against researchers acting in good faith.</p>
<h2>Scope</h2>
<p>In scope: *.examplebank.com and app.examplebank.com</p>
<h2>Rewards</h2>
<ul><li>Critical: up to $5,000</li><li>High: $1,000 - $2,500</li>
<li>Medium: $250 - $1,000</li><li>Low: $50 - $250</li></ul>
<p>Report to security@examplebank.com</p>
<p>Do not perform denial of service attacks.</p>
</body></html>
"""

PAID_FEE_HTML = """
<html><head><title>PayGate Bounty</title></head><body>
<h1>PayGate Bug Bounty</h1>
<p>A submission fee of $25 is required for every report. Alternatively,
each submission costs 10 credits to submit.</p>
<p>We provide safe harbor for good-faith research.</p>
<p>In scope: app.paygate.io</p>
<p>Critical: up to $10,000</p>
<p>Report to security@paygate.io</p>
</body></html>
"""

NO_SAFE_HARBOR_HTML = """
<html><head><title>RiskyApp Bounty</title></head><body>
<h1>RiskyApp Bug Bounty</h1>
<p>Submissions are free. No submission fee.</p>
<p>In scope: app.riskyapp.com</p>
<p>Critical: up to $2,000</p>
<p>Report to security@riskyapp.com</p>
<p>Testing is at your own risk.</p>
</body></html>
"""

CONDITIONAL_HTML = """
<html><head><title>MaybeCorp Disclosure</title></head><body>
<h1>MaybeCorp Security Disclosure</h1>
<p>We appreciate good faith security research.</p>
<p>Rewards are discretionary and decided case by case.</p>
<p>In scope: www.maybecorp.com</p>
</body></html>
"""


class VerdictTests(unittest.TestCase):
    def test_go_program(self):
        report = analyze_html(GO_HTML, "https://examplebank.com/bounty")
        self.assertEqual(report.verdict, VERDICT_GO)
        self.assertEqual(report.fee_status, "free")
        self.assertEqual(report.safe_harbor_status, "explicit")
        self.assertIn("*.examplebank.com", report.scope_assets)
        self.assertEqual(report.reward_status, "concrete")
        self.assertIn("security@examplebank.com", report.submit_emails)
        self.assertTrue(all(g.status == "pass" for g in report.gates))

    def test_no_go_paid_fee(self):
        report = analyze_html(PAID_FEE_HTML, "https://paygate.io/bounty")
        self.assertEqual(report.verdict, VERDICT_NO_GO)
        self.assertEqual(report.fee_status, "paid")
        fee_gate = next(g for g in report.gates if g.name == "Fee submit")
        self.assertEqual(fee_gate.status, "fail")

    def test_no_go_without_safe_harbor(self):
        report = analyze_html(NO_SAFE_HARBOR_HTML, "https://riskyapp.com/bounty")
        self.assertEqual(report.verdict, VERDICT_NO_GO)
        self.assertEqual(report.safe_harbor_status, "absent")
        self.assertEqual(report.fee_status, "free")
        safe_gate = next(g for g in report.gates if g.name == "Safe harbor")
        self.assertEqual(safe_gate.status, "fail")

    def test_explicit_no_safe_harbor_is_no_go(self):
        html = GO_HTML.replace(
            "We provide safe harbor for good-faith research and will not pursue\n"
            "legal action against researchers acting in good faith.",
            "This program offers no safe harbor.")
        report = analyze_html(html, "https://examplebank.com/bounty")
        self.assertEqual(report.safe_harbor_status, "none")
        self.assertEqual(report.verdict, VERDICT_NO_GO)

    def test_deposit_is_no_go(self):
        html = GO_HTML.replace("It is free to submit a report; there is "
                               "no submission fee.",
                               "Researchers must pay a refundable deposit "
                               "of $100 before submitting.")
        report = analyze_html(html, "https://examplebank.com/bounty")
        self.assertEqual(report.fee_status, "paid")
        self.assertEqual(report.verdict, VERDICT_NO_GO)

    def test_conditional_when_unverified(self):
        report = analyze_html(CONDITIONAL_HTML, "https://maybecorp.com/security")
        self.assertEqual(report.verdict, VERDICT_CONDITIONAL)
        self.assertEqual(report.fee_status, "unknown")
        self.assertEqual(report.safe_harbor_status, "partial")
        self.assertEqual(report.reward_status, "discretionary")

    def test_format_report_is_chat_ready(self):
        text = format_report(analyze_html(GO_HTML, "https://examplebank.com/bounty"))
        lines = text.splitlines()
        self.assertLessEqual(len(lines), 8)
        self.assertTrue(lines[0].startswith("🟢 GO — "))
        self.assertIn("Fee: $0", text)
        self.assertIn("Safe harbor: eksplisit", text)
        self.assertIn("*.examplebank.com", text)
        self.assertIn("Critical: up to $5,000", text)
        self.assertIn("security@examplebank.com", text)
        self.assertTrue(lines[-1].startswith("Checklist: "))

    def test_format_report_no_go_is_short_with_evidence(self):
        text = format_report(analyze_html(PAID_FEE_HTML, "https://paygate.io/bounty"))
        lines = text.splitlines()
        self.assertLessEqual(len(lines), 8)
        self.assertTrue(lines[0].startswith("🔴 NO-GO — "))
        self.assertIn("Fee: berbayar", text)
        self.assertIn("Jangan testing", lines[-1])

    def test_format_report_fetch_failure_is_three_lines(self):
        with mock.patch.object(bountygate, "fetch_url",
                               side_effect=FetchError("boom")):
            text = format_report(analyze_url("https://example.com/bounty"))
        lines = text.splitlines()
        self.assertEqual(len(lines), 3)
        self.assertTrue(lines[0].startswith("🔴 NO-GO — "))
        self.assertIn("boom", lines[1])

    def test_extract_url_from_chat(self):
        self.assertEqual(
            extract_url("cek ini dong https://example.com/bounty, aman?"),
            "https://example.com/bounty")
        self.assertIsNone(extract_url("halo, tidak ada link"))


class FetchTests(unittest.TestCase):
    def test_fetch_uses_polite_ua_timeout_and_size_cap(self):
        captured = {}

        class FakeResponse:
            headers = mock.Mock()
            headers.get_content_charset = lambda self=None: "utf-8"
            headers.get_content_type = lambda self=None: "text/html"

            def read(self, n):
                captured["read_n"] = n
                return b"x" * n

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        class FakeOpener:
            def open(self, request, timeout):
                captured["ua"] = request.get_header("User-agent")
                captured["timeout"] = timeout
                return FakeResponse()

        with mock.patch.object(bountygate.urllib.request, "build_opener",
                               lambda handler: FakeOpener()):
            html, truncated = fetch_url("https://example.com/bounty",
                                        max_bytes=1000)
        self.assertEqual(captured["ua"], "BountyGateAgent/1.0")
        self.assertEqual(captured["timeout"], 10)
        self.assertEqual(captured["read_n"], 1001)
        self.assertEqual(len(html), 1000)
        self.assertTrue(truncated)

    def test_fetch_rejects_private_and_bad_urls(self):
        for url in ("http://127.0.0.1/admin", "http://localhost/x",
                    "ftp://example.com/x", "not-a-url"):
            with self.assertRaises(FetchError, msg=url):
                fetch_url(url)

    def test_analyze_url_fetch_failure_is_no_go(self):
        with mock.patch.object(bountygate, "fetch_url",
                               side_effect=FetchError("boom")):
            report = analyze_url("https://example.com/bounty")
        self.assertEqual(report.verdict, VERDICT_NO_GO)
        self.assertIn("boom", report.fetch_error)

    def test_real_url(self):
        """Live fetch; skipped when offline."""
        try:
            html, _ = fetch_url("https://example.com/")
        except FetchError as exc:
            self.skipTest(f"offline or blocked: {exc}")
        self.assertIn("Example Domain", html)
        report = analyze_url("https://example.com/")
        # example.com is not a bounty program: nothing verified -> NO-GO.
        self.assertEqual(report.verdict, VERDICT_NO_GO)


def _fake_opener(body=b"<html>ok</html>", charset="utf-8",
                 ctype="text/html", error=None):
    class FakeResponse:
        headers = mock.Mock()
        headers.get_content_charset = lambda self=None: charset
        headers.get_content_type = lambda self=None: ctype

        def read(self, n=-1):
            return body[:n] if n >= 0 else body

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    class FakeOpener:
        def open(self, request, timeout):
            if error is not None:
                raise error
            return FakeResponse()

    return lambda handler: FakeOpener()


class EdgeCaseTests(unittest.TestCase):
    def test_extract_bare_uppercase_and_multi_urls(self):
        self.assertEqual(extract_url("cek examplebank.com/bounty dong"),
                         "https://examplebank.com/bounty")
        self.assertEqual(extract_url("cek www.examplebank.com/bounty"),
                         "https://www.examplebank.com/bounty")
        self.assertEqual(extract_url("cek HTTPS://EXAMPLEBANK.COM/bounty"),
                         "HTTPS://EXAMPLEBANK.COM/bounty")
        self.assertEqual(
            extract_urls("https://a.example.com/x lalu b.example.com/y "
                         "dan https://a.example.com/x"),
            ["https://a.example.com/x", "https://b.example.com/y"])
        # an email address is not a bare URL; ftp/file are not fetched
        self.assertIsNone(extract_url("email security@examplebank.com"))
        self.assertIsNone(extract_url("ftp://examplebank.com/x"))
        self.assertIsNone(extract_url("file:///etc/passwd"))
        self.assertIsNone(extract_url("halo, tidak ada link"))

    def test_validate_rejects_private_disguises_and_bad_urls(self):
        for url in ("http://127.1/admin", "http://2130706433/admin",
                    "http://0x7f000001/admin", "http://0177.0.0.1/admin",
                    "http://100.64.0.1/", "http://foo.localhost/",
                    "http://[::ffff:127.0.0.1]/",
                    "https://example.com:99999/", "https://example.com:abc/",
                    "https://[invalid", "https://exa mple.com/",
                    "example.com/bounty", "ftp://example.com/x",
                    "file:///etc/passwd"):
            with self.assertRaises(FetchError, msg=url):
                validate_url(url)
        self.assertEqual(validate_url("https://example.com/bounty"),
                         "https://example.com/bounty")

    def test_credentials_rejected_and_never_echoed(self):
        url = "https://user:secretpass@example.com/bounty"
        with self.assertRaises(FetchError):
            validate_url(url)
        report = analyze_url(url)
        self.assertEqual(report.verdict, VERDICT_NO_GO)
        self.assertNotIn("secretpass", format_report(report))
        self.assertNotIn("secretpass", report.fetch_error)

    def test_redirect_to_private_or_ftp_rejected(self):
        handler = bountygate._ValidatingRedirectHandler()
        request = bountygate.urllib.request.Request("https://example.com/")
        for target in ("http://127.0.0.1/admin", "http://2130706433/",
                       "ftp://example.com/x",
                       "https://user:pass@example.com/"):
            with self.assertRaises(FetchError, msg=target):
                handler.redirect_request(request, None, 302, "Found",
                                         {}, target)
        ok = handler.redirect_request(request, None, 302, "Found", {},
                                      "https://example.com/bounty")
        self.assertEqual(ok.full_url, "https://example.com/bounty")

    def test_fetch_bogus_charset_binary_and_timeout(self):
        with mock.patch.object(bountygate.urllib.request, "build_opener",
                               _fake_opener(charset="bogus-charset-xyz")):
            html, truncated = fetch_url("https://example.com/bounty")
        self.assertIn("ok", html)
        self.assertFalse(truncated)
        with mock.patch.object(
                bountygate.urllib.request, "build_opener",
                _fake_opener(body=b"%PDF-1.4 binary",
                             ctype="application/pdf")):
            with self.assertRaises(FetchError):
                fetch_url("https://example.com/policy.pdf")
        with mock.patch.object(
                bountygate.urllib.request, "build_opener",
                _fake_opener(error=urllib.error.URLError(
                    TimeoutError("timed out")))):
            with self.assertRaises(FetchError):
                fetch_url("https://example.com/bounty")

    def test_fetch_over_512kb_truncates_and_warns(self):
        with mock.patch.object(
                bountygate.urllib.request, "build_opener",
                _fake_opener(body=b"a" * (bountygate.MAX_PAGE_BYTES + 1))):
            html, truncated = fetch_url("https://example.com/bounty")
        self.assertEqual(len(html), bountygate.MAX_PAGE_BYTES)
        self.assertTrue(truncated)
        report = analyze_html(GO_HTML, "https://examplebank.com/bounty",
                              truncated=True)
        self.assertEqual(report.verdict, VERDICT_CONDITIONAL)

    def test_fee_ambiguous_and_negated(self):
        conflicting = analyze_html(
            "<p>No submission fee. A submission fee of $25 applies to "
            "duplicate reports.</p><p>We provide safe harbor.</p>",
            "https://examplebank.com/bounty")
        self.assertEqual(conflicting.fee_status, "conflicting")
        waived = analyze_html(
            "<p>The submission fee is waived; critical reward $5,000.</p>"
            "<p>We provide safe harbor.</p>",
            "https://examplebank.com/bounty")
        self.assertEqual(waived.fee_status, "free")
        negated = analyze_html(
            "<p>You do not pay a fee to submit a report.</p>"
            "<p>We provide safe harbor.</p>",
            "https://examplebank.com/bounty")
        self.assertEqual(negated.fee_status, "free")
        zero_credits = analyze_html(
            "<p>It costs 0 credits to submit.</p>"
            "<p>We provide safe harbor.</p>",
            "https://examplebank.com/bounty")
        self.assertEqual(zero_credits.fee_status, "free")

    def test_safe_harbor_ambiguous_and_negated(self):
        for text in ("Safe harbor does not apply to this program.",
                     "Testing is without safe harbor protection.",
                     "Safe harbor: none."):
            report = analyze_html(
                f"<p>Free to submit. {text}</p>",
                "https://examplebank.com/bounty")
            self.assertEqual(report.safe_harbor_status, "none", text)
            self.assertEqual(report.verdict, VERDICT_NO_GO, text)
        heading_only = analyze_html(
            "<h2>Safe Harbor</h2><p>Free to submit. See our lawyers.</p>",
            "https://examplebank.com/bounty")
        self.assertEqual(heading_only.safe_harbor_status, "partial")

    def test_out_of_scope_only_is_not_scope(self):
        report = analyze_html(
            "<p>Free to submit. We provide safe harbor.</p>"
            "<p>Out of scope: admin.examplebank.com</p>",
            "https://examplebank.com/bounty")
        self.assertNotIn("admin.examplebank.com", report.scope_assets)
        scope_gate = next(g for g in report.gates if g.name == "Scope")
        self.assertEqual(scope_gate.status, "warn")

    def test_mailto_channel_and_data_uri_not_portal(self):
        report = analyze_html(
            "<p>Free to submit. We provide safe harbor. "
            "In scope: app.examplebank.com. Critical up to $5,000</p>"
            '<a href="mailto:security@examplebank.com">Contact us</a>',
            "https://examplebank.com/bounty")
        self.assertIn("security@examplebank.com", report.submit_emails)
        data_uri = analyze_html(
            "<p>Free to submit. We provide safe harbor.</p>"
            '<a href="data:text/html,submit">x</a>',
            "https://examplebank.com/bounty")
        self.assertEqual(data_uri.submit_portal, "")

    def test_agentverse_exec_without_sys_modules(self):
        """Simulate the Agentverse runner: exec the single file in a fresh
        namespace that is not registered in sys.modules, with uagents
        unavailable. Must not raise (dataclass/future-annotations trap)."""
        source = (pathlib.Path(__file__).with_name("agentverse_agent.py")
                  .read_text(encoding="utf-8"))
        self.assertNotIn("from __future__ import annotations", source)
        namespace = {"__name__": "agentverse_sim"}
        saved = sys.modules.get("uagents", "missing")
        sys.modules["uagents"] = None  # force ImportError in the wrapper
        try:
            exec(compile(source, "agentverse_agent.py", "exec"), namespace)
        finally:
            if saved == "missing":
                sys.modules.pop("uagents", None)
            else:
                sys.modules["uagents"] = saved
        self.assertNotIn("agentverse_sim", sys.modules)
        self.assertIn("BountyGate", namespace["handle_chat_text"]("halo"))
        self.assertEqual(
            namespace["extract_url"]("cek examplebank.com/bounty"),
            "https://examplebank.com/bounty")
        multi = namespace["handle_chat_text"](
            "ftp://examplebank.com/x")
        self.assertIn("BountyGate", multi)  # help text, no fetch attempt


if __name__ == "__main__":
    unittest.main()
