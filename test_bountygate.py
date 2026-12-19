"""Tests for BountyGate core. Run: python3 -m unittest -v"""

import unittest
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
    fetch_url,
    format_report,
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
        self.assertIn("BountyGate: GO", text)
        self.assertIn("Gate-check:", text)
        self.assertIn("Checklist sebelum testing:", text)
        self.assertIn("belum terverifikasi", text)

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

            def read(self, n):
                captured["read_n"] = n
                return b"x" * n

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        def fake_urlopen(request, timeout):
            captured["ua"] = request.get_header("User-agent")
            captured["timeout"] = timeout
            return FakeResponse()

        with mock.patch.object(bountygate.urllib.request, "urlopen",
                               fake_urlopen):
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


if __name__ == "__main__":
    unittest.main()
