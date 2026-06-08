from assistant.command_gen import CommandProposal, QuestionProposal, ErrorProposal


class DashboardHub:
    """Translates browser messages into Agent calls and back into UI frames.

    Pure orchestration: returns lists of dicts to broadcast; holds no transport.
    """

    def __init__(self, agent) -> None:
        self._agent = agent
        self._pending: dict | None = None

    async def handle_chat(self, nl: str) -> list[dict]:
        proposal = await self._agent.propose(nl)
        if isinstance(proposal, CommandProposal):
            # last-proposal-wins: a new command proposal replaces any un-confirmed pending one.
            self._pending = proposal.command
            return [{"type": "proposal", "command": proposal.command}]
        if isinstance(proposal, QuestionProposal):
            return [{"type": "narration", "text": proposal.question}]
        if isinstance(proposal, ErrorProposal):
            return [{"type": "narration", "text": f"Could not act: {proposal.reason}"}]
        return [{"type": "narration", "text": "Unrecognized request."}]

    async def handle_confirm(self) -> list[dict]:
        if self._pending is None:
            return [{"type": "narration", "text": "Nothing to confirm."}]
        cmd, self._pending = self._pending, None
        result = await self._agent.execute(cmd)
        frames = [{"type": "result", **result},
                  {"type": "narration", "text": _narrate(result)}]
        if result.get("status") == "executed":
            # takeover hands the vehicle to the assistant (OFFBOARD); handback returns it.
            if cmd.get("verb") == "takeover":
                frames.append({"type": "control_state", "who": "assistant"})
            elif cmd.get("verb") == "handback":
                frames.append({"type": "control_state", "who": "manual"})
        return frames

    async def handle_cancel(self) -> list[dict]:
        self._pending = None
        return [{"type": "narration", "text": "Command cancelled."}]

    async def handle_abort(self) -> list[dict]:
        result = await self._agent.abort()
        return [{"type": "result", **result},
                {"type": "control_state", "who": "manual"},
                {"type": "narration", "text": "ABORT — control returned to pilot."}]


def _narrate(result: dict) -> str:
    status = result.get("status")
    if status == "executed":
        return f"Executed {result.get('verb', 'command')}."
    if status == "rejected":
        return f"Rejected: {result.get('reason', 'unsafe')}."
    if status == "error":
        return f"Error: {result.get('reason', 'unknown')}."
    return str(result)
