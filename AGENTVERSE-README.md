# BountyGate — bug bounty program gate-check

## Summary

BountyGate checks a bug bounty program page before you waste hours testing
the wrong program. Paste the program URL in chat and BountyGate fetches the
official page, extracts the signals that decide whether a program is safe
and worthwhile to hunt — submission fee, safe harbor, scope, reward, and
submission channel — and replies with a clear **GO / GO BERSYARAT
(conditional) / NO-GO** verdict, the evidence quoted from the page, and a
pre-testing checklist. Anything it cannot find on the page is reported as
unverified, never invented.

Built by jikala for the Merry Shipmas hackathon (Fetch.ai / ASI:One
challenge). The gate rules come from real hunting practice: a submission
fee above $0 is a hard stop, explicit safe harbor is required before
testing, and reputation is never risked on an unverified program.

## Features

- **Submission-fee gate** — detects free submission, paid fees, deposits,
  and required credits; a fee above $0 is an automatic NO-GO.
- **Safe-harbor gate** — distinguishes explicit safe harbor ("we will not
  pursue legal action") from vague good-faith language or no protection.
- **Scope extraction** — lists in-scope hosts and wildcard assets named on
  the page.
- **Reward extraction** — nominal amounts and ranges per severity, or
  flags discretionary / unpublished rewards.
- **Submission channel** — finds the security email and/or report portal.
- **Quoted evidence** — every gate verdict cites the exact sentence from
  the program page it is based on.
- **Pre-testing checklist** — own test accounts only, stay in scope, no
  DoS or social engineering, logged-in vs guest retest, duplicate check,
  evidence to prepare, final fee check on the actual submit screen.
- **Polite, bounded fetching** — 10-second timeout, 512 KB page cap,
  http(s) only, private/loopback targets refused.

## Usage

Send BountyGate a message containing a bug bounty program URL:

> Check this program: https://example.com/security/bug-bounty

BountyGate replies in the same conversation with the verdict, per-gate
results with quoted evidence, the reward table it found, and the
pre-testing checklist. Send a message without a URL and it replies with
usage help. One URL per message works best; the first URL in the message
is checked.

Verdict rules:

- **NO-GO** — paid fee/deposit/credits, safe harbor absent or explicitly
  denied, or the page cannot be fetched (nothing is verified).
- **GO BERSYARAT (conditional)** — no hard failure, but something is
  unverified: unknown fee, partial safe harbor, unclear scope,
  discretionary reward, or no submission channel found. Verify first.
- **GO** — free to submit, explicit safe harbor, scope named, concrete
  reward, and a submission channel, all evidenced on the page.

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
  rules page will come back conditional/unverified — BountyGate says so
  instead of guessing.
- It reads one page per message; linked sub-pages (full rules, scope
  tables) are not crawled. Paste the most complete rules URL you have.
- Signal extraction is rule-based text matching, so unusual wording can be
  missed or misread; the quoted evidence lets you judge for yourself.
- A GO verdict is not legal advice and does not replace reading the
  program rules. Always re-verify the fee on the actual submit screen and
  test only within the published scope with your own test accounts.
- Pages larger than 512 KB are truncated; very slow pages time out after
  10 seconds and return NO-GO (unverified).

## Metadata

- **Name:** BountyGate
- **Handle:** @bountygate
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
- **Protocol:** Agent Chat Protocol (ACP), discoverable and usable via
  ASI:One and Agentverse.
