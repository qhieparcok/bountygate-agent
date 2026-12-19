"""BountyGate Agent -- Fetch.ai uAgents wrapper (Agent Chat Protocol).

Paste a bug bounty program URL in chat; the agent fetches the official page,
runs the BountyGate gate-check (see bountygate.py), and replies in the same
conversation with a GO / GO BERSYARAT / NO-GO verdict, per-gate reasons, and
a pre-testing checklist.

Run modes:
  python3 agent.py                 # uAgents mode (needs: pip install uagents)
  python3 agent.py --cli <url>     # local CLI, no uAgents needed
  python3 agent.py --cli examples/sample-program.html

Environment (uAgents mode):
  BOUNTYGATE_AGENT_SEED   persistent seed phrase for a stable Agentverse
                          address. Set it in your environment; never commit it.
  BOUNTYGATE_AGENT_PORT   local port (default 8000).

Author: jikala. License: MIT.
"""

import os
import sys

from bountygate import analyze_url, extract_urls, format_report
from bountygate import main as cli_main

HELP_TEXT = (
    "Halo, saya BountyGate. Tempel URL halaman program bug bounty, "
    "saya cek fee submit, safe harbor, scope, reward, dan kanal report, "
    "lalu saya beri vonis GO / GO BERSYARAT / NO-GO beserta alasannya. "
    "Contoh: https://example.com/security/bug-bounty "
    "(http/https saja, satu URL per pesan)"
)


def handle_chat_text(text: str) -> str:
    """Pure chat logic, shared by the ACP handler and local testing."""
    urls = extract_urls(text or "")
    if not urls:
        return HELP_TEXT
    try:
        reply = format_report(analyze_url(urls[0]))
    except Exception:  # never leave a chat request unanswered
        return ("🔴 BountyGate: NO-GO\n"
                "Halaman program tidak bisa dianalisis, jadi fee, safe "
                "harbor, dan scope belum terverifikasi. Jangan testing "
                "berdasarkan tebakan; coba lagi atau kirim URL resmi "
                "halaman programnya.")
    if len(urls) > 1:
        reply += (f"\n\nCatatan: {len(urls) - 1} URL lain diabaikan; "
                  "kirim satu URL per pesan agar dicek satu per satu.")
    return reply


# ---------------------------------------------------------------------------
# uAgents / Agent Chat Protocol wiring.
#
# TODO(verify): uagents is not installed in the build environment, so this
# wiring follows the standard Fetch.ai ACP chat pattern from the official
# docs but has NOT been executed against a live uagents version yet. Before
# Agentverse registration, verify against the installed version:
#   1. import paths (uagents_core.contrib.protocols.chat),
#   2. ChatMessage / ChatAcknowledgement / TextContent field names,
#   3. mailbox=True + publish_manifest=True for ASI:One discoverability,
#   4. that the agent answers in ASI:One end to end.
# The CLI fallback below works without uagents and exercises the same logic.
# ---------------------------------------------------------------------------

try:
    from datetime import datetime, timezone
    from uuid import uuid4

    from uagents import Agent, Context, Protocol
    from uagents_core.contrib.protocols.chat import (
        ChatAcknowledgement,
        ChatMessage,
        TextContent,
        chat_protocol_spec,
    )

    _seed = os.environ.get("BOUNTYGATE_AGENT_SEED")
    _agent_kwargs = {
        "name": "bountygate",
        "port": int(os.environ.get("BOUNTYGATE_AGENT_PORT", "8000")),
        "mailbox": True,
    }
    if _seed:
        _agent_kwargs["seed"] = _seed
    agent = Agent(**_agent_kwargs)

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
        import asyncio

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

    _UAGENTS_AVAILABLE = True
except ImportError:
    agent = None
    _UAGENTS_AVAILABLE = False


def main(argv: list[str] | None = None) -> int:
    args = list(argv if argv is not None else sys.argv[1:])
    if "--cli" in args or not _UAGENTS_AVAILABLE:
        if not _UAGENTS_AVAILABLE and "--cli" not in args:
            print("uagents belum terpasang; jalan mode CLI. "
                  "Untuk mode agent: pip install uagents", file=sys.stderr)
        return cli_main(args)
    if not os.environ.get("BOUNTYGATE_AGENT_SEED"):
        print("Peringatan: BOUNTYGATE_AGENT_SEED belum diset; alamat agent "
              "tidak stabil antar-restart. Set seed sendiri sebelum daftar "
              "ke Agentverse (jangan commit seed-nya).", file=sys.stderr)
    agent.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
