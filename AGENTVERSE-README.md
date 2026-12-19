# BountyGate — bug bounty program gate-check

## Summary

BountyGate checks a bug bounty program page before you waste hours testing
the wrong program. Paste the program URL in chat and BountyGate fetches
that page, extracts the signals that decide whether a program is safe and
worthwhile to hunt — submission fee, safe harbor, scope, reward, and
submission channel — and replies with a clear **GO / GO BERSYARAT
(conditional) / NO-GO** verdict, evidence quoted from the page where a
signal was found, and a pre-testing checklist. Anything it cannot find on
the page is reported as unverified, never invented. Replies are currently
in Indonesian; the verdict labels and quoted evidence are readable as-is.

Built by jikala for the Merry Shipmas hackathon (Fetch.ai / ASI:One
challenge). The gate rules come from real hunting practice: a submission
fee above $0 is a hard stop, explicit safe harbor is required before
testing, and reputation is never risked on an unverified program.

Example prompt: `Check this program: https://example.com/security/bug-bounty`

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

## Features

- **Submission-fee gate** — detects free-submission wording, paid fees,
  deposits, and required credits; a paid fee/deposit/credits signal with
  no conflicting free signal is an automatic NO-GO. Conflicting fee
  signals on the same page return conditional, with a warning to verify
  the exact amount on the submit screen.
- **Safe-harbor gate** — distinguishes explicit safe-harbor wording (for
  example a "safe harbor" statement, or a promise not to pursue legal
  action against good-faith research) from vague good-faith language,
  an explicit denial, or no protection mentioned at all.
- **Scope extraction** — lists hostnames and wildcard assets named on
  scope/target/asset lines, plus wildcard assets named anywhere on the
  page. If none are found that way, it falls back to other hostnames
  mentioned on the page, so treat the list as candidates to confirm
  against the official scope, not as the official scope itself.
- **Reward extraction** — quotes page lines that contain a dollar amount
  or range together with a severity or reward keyword, or flags
  discretionary / unpublished rewards. Amounts in other currencies are
  not extracted.
- **Submission channel** — finds email addresses on the page (security /
  disclosure / bounty addresses first) and/or a report/submit portal
  link.
- **Important prohibitions** — quotes page lines that prohibit testing
  behaviour such as DoS, social engineering, or data access, when found.
- **Quoted evidence** — gates based on a found signal quote the page line
  the signal was matched on (truncated to 180 characters). Gates with no
  signal found say so instead of quoting anything.
- **Pre-testing checklist** — own test accounts only, stay in scope, no
  DoS, mass brute-force, social engineering or spam, logged-in vs guest
  retest, duplicate check, evidence to prepare, final fee check on the
  actual submit screen, stop once evidence is sufficient.
- **Bounded fetching** — 10-second timeout, 512,000-byte page cap,
  http(s) only, and literal private/loopback/link-local/reserved IP
  addresses plus localhost are refused.

## Usage

Send BountyGate a message containing a bug bounty program URL:

> Check this program: https://example.com/security/bug-bounty

BountyGate replies in the same conversation (in Indonesian) with the
verdict, per-gate results with quoted evidence where found, the reward
lines and prohibitions it found, and the pre-testing checklist. Send a
message without a URL and it replies with usage help. One URL per message
works best; the first URL in the message is checked.

Verdict rules:

- **NO-GO** — paid fee/deposit/credits, safe harbor absent or explicitly
  denied, or the page cannot be fetched (nothing is verified).
- **GO BERSYARAT (conditional)** — no hard failure, but something is
  unverified or conflicting: unknown or conflicting fee, partial safe
  harbor, unclear scope, discretionary or unknown reward, no submission
  channel found, or the page was truncated at the size cap. Verify first.
- **GO** — free to submit, explicit safe harbor, scope named, concrete
  dollar reward, and a submission channel, all evidenced on the fetched
  page, with no truncation.

## Use cases

- "Is this bug bounty program free to submit to, or does it charge a fee?"
- "Does this program offer safe harbor for security researchers?"
- "Check this bug bounty program before I start testing."
- "What are the rewards and scope of this vulnerability disclosure program?"
- Triaging a list of newly launched programs to find fee-free,
  safe-harbor-protected targets worth hunting.
- A second pair of eyes before submitting, so a paid-fee or no-safe-harbor
  program never burns researcher reputation.

Example prompts:

- `https://hackerone.com/example` — gate-check a platform program page.
- `Is https://example.org/responsible-disclosure safe to hunt?`
- `Gate-check this self-hosted bounty: https://example.net/bounty`

## Limitations

- The verdict is only as good as the page fetched. Programs that hide fee,
  safe harbor, or scope behind login, JavaScript rendering, or a separate
  rules page will come back conditional, unverified, or NO-GO (when safe
  harbor is not on the fetched page) — BountyGate says so instead of
  guessing.
- It reads one page per message; linked sub-pages (full rules, scope
  tables) are not crawled. Paste the most complete rules URL you have.
- Signal extraction is rule-based text matching, so unusual wording can be
  missed or misread; the quoted evidence lets you judge for yourself.
- Replies are in Indonesian, while quoted evidence keeps the program
  page's original language.
- A GO verdict is not legal advice and does not replace reading the
  program rules. Always re-verify the fee on the actual submit screen and
  test only within the published scope with your own test accounts.
- Pages larger than 512,000 bytes are truncated (which caps the verdict
  at conditional); very slow pages time out after 10 seconds and return
  NO-GO (unverified).

## Metadata

- **Name:** BountyGate
- **Handle:** @bountygate
- **Agent address:** agent1q2rahkkpdep406gehy9g4pa3semgadfz7uxh5k7rehe79m5azktd6wfuwn5
- **Description:** Paste a bug bounty program URL, get a GO / conditional /
  NO-GO gate-check on submission fee, safe harbor, scope, reward, and
  report channel — with quoted evidence, before you test.
- **Keywords:** check bug bounty program fee, safe harbor checker, bug
  bounty gate check, is this program safe to hunt, vulnerability disclosure
  program, security researcher tools, program scope and rewards
- **Avatar:** a green shield with a white checkmark over a gate/fence motif
  on a dark background, flat vector style, readable at small sizes.
- **Author:** jikala
- **Version:** 1.0.0
- **License:** MIT
- **Source:** https://github.com/qhieparcok/bountygate-agent
- **Protocol:** Agent Chat Protocol (ACP) v0.3.0, discoverable and usable
  via ASI:One and Agentverse.
