# BountyGate Agent

**Paste a bug bounty program URL, get a GO / conditional / NO-GO verdict
before you waste hours testing the wrong program.**

Bug bounty hunters lose time on programs that quietly charge a submission
fee, offer no safe harbor, hide their scope, or pay purely at their own
discretion. BountyGate fetches the official program page, extracts the
signals that matter, and gives a per-gate verdict with quoted evidence —
inside one chat conversation. Anything it cannot find on the page is
reported as *unverified*, never invented.

Built by **jikala** for the Merry Shipmas hackathon (Fetch.ai / ASI:One
challenge). The gate rules come from real hunting practice: a submission
fee above $0 is a hard stop, explicit safe harbor is required before
testing, and reputation is never risked on an unverified program.

## What it checks

| Gate | Signals extracted |
|---|---|
| Submission fee | free / paid fee / deposit / credits required / conflicting / not found |
| Safe harbor | explicit safe harbor / good-faith language only / absent / explicitly none |
| Scope | in-scope hosts and wildcard assets named on the page |
| Reward | nominal amounts and ranges per severity, or discretionary |
| Submission channel | security email and/or report portal |

Verdict rules:

- **🔴 NO-GO** — paid fee/deposit/credits, or safe harbor absent/explicitly
  denied, or the page cannot be fetched at all (nothing is verified).
- **🟡 GO BERSYARAT (conditional)** — no hard failure, but something is
  unverified: unknown fee, partial safe harbor, unclear scope, discretionary
  or unknown reward, or no submission channel found. Verify first.
- **🟢 GO** — free to submit, explicit safe harbor, scope named, concrete
  reward, and a submission channel, all with evidence quoted from the page.

Every verdict ships with a pre-testing checklist: own test accounts only,
stay in scope, no DoS/social engineering, logged-in vs guest retest,
duplicate check, evidence to prepare, and a final fee check on the actual
submit screen.

Fetching is polite and bounded: `User-Agent: BountyGateAgent/1.0`, 10-second
timeout, 512 KB size cap, http(s) only, private/loopback targets refused
(including disguised IP forms and redirect hops), credential-bearing URLs
refused, and non-text/binary responses not analyzed. Bare domains pasted in
chat (`example.com/bounty`) are accepted and upgraded to https.

## Run it

The core is pure Python 3 standard library — no dependencies.

```bash
# Analyze a live program page
python3 bountygate.py https://example.com/security/bug-bounty

# Or the bundled fictional sample (no network needed)
python3 agent.py --cli examples/sample-program.html

# Tests (23 tests; the one live-URL test skips itself when offline)
python3 -m unittest -v
```

### As a Fetch.ai agent (Agent Chat Protocol / ASI:One)

```bash
pip install uagents
export BOUNTYGATE_AGENT_SEED="your own seed phrase"   # never commit this
python3 agent.py
```

`agent.py` wraps the same core in a uAgents Agent Chat Protocol handler:
send it a message containing a program URL and it replies in-chat with the
verdict. Without `uagents` installed (or with `--cli`), it falls back to
the local CLI above, which exercises identical logic.

> Status note: the ACP wiring follows the standard Fetch.ai chat-protocol
> pattern, but still needs verification against the installed `uagents`
> version and a live Agentverse/ASI:One round-trip before registration —
> see the `TODO(verify)` block in `agent.py`.

## Worked example

Prompt: `Check this program: https://www.microsoft.com/en-us/msrc/bounty`

Reply (7 lines, verified live 19 Dec 2026):

```text
🟡 GO BERSYARAT — Microsoft Bounty Programs | MSRCYour Privacy Choices Opt-Ou…
⚠️ Fee: tidak ditemukan, belum terverifikasi
⚠️ Safe harbor: hanya good-faith, konfirmasi dulu "IMPORTANT: The Microsoft Bounty Program is subject to these terms and…"
✅ Scope: Security Partnerships: Clear Scope. Big Awards.
✅ Reward: Earn up to $250,000 USD in bug bounty awards · Up to $100,000 USD · Up to $250,000 USD
✅ Kanal: https://msrc.microsoft.com/report/vulnerability/new
Checklist: konfirmasi gate ⚠️ dulu · akun tes sendiri · hanya in-scope
```

GO BERSYARAT means conditional: no hard failure, but the fee and safe
harbor wording on that page still need confirmation before testing.

## Example output

`python3 agent.py --cli examples/sample-program.html`

```text
🟢 GO — ExampleBank Bug Bounty Program
✅ Fee: $0, gratis
✅ Safe harbor: eksplisit
✅ Scope: *.examplebank.com, app.examplebank.com
✅ Reward: Critical: up to $5,000 · High: $1,000 - $2,500 · Medium: $250 - $1,000 · Low: $50 - $250
✅ Kanal: security@examplebank.com
Checklist: akun tes sendiri · hanya in-scope · cek duplikat sebelum report
```

(Verdict text is in Bahasa Indonesia, the author's working language;
"Bukti" = evidence quoted from the page.)

## Project layout

```text
bountygate.py                  core: fetch, extract, verdict, formatting, CLI
agent.py                       uAgents ACP wrapper + CLI fallback
agentverse_agent.py            single-file Agentverse hosted agent (paste
                               into the Build tab; no future-annotations)
test_bountygate.py             23 unit tests (GO / paid-fee NO-GO /
                               no-safe-harbor NO-GO / conditional / fetch)
examples/sample-program.html   fictional GO program page for offline demo
requirements.txt               uagents (agent mode only; core needs nothing)
```

## Limitations

- Heuristic extraction from page text: JavaScript-rendered policy pages may
  return little text, in which case BountyGate says "unverified" rather
  than guessing — check the rendered page yourself.
- A GO verdict is a gate-check, not legal advice and not a guarantee of
  payment. Always re-verify the fee on the actual submit screen and read
  the full program rules before testing.
- Only test programs you are authorized to test, within their stated scope.

## License

MIT — see [LICENSE](LICENSE). Copyright (c) 2026 jikala.
