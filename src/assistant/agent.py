from assistant.command_gen import propose


class Agent:
    """Coordinates: fetch telemetry context -> LLM proposes -> (caller confirms) -> execute."""

    def __init__(self, provider, client) -> None:
        self._provider = provider
        self._client = client

    async def propose(self, nl: str):
        """Return a CommandProposal / QuestionProposal / ErrorProposal for the request."""
        telemetry = await self._client.get_telemetry()
        return await propose(self._provider, nl, telemetry)

    async def execute(self, command: dict) -> dict:
        return await self._client.send_command(command)

    async def abort(self) -> dict:
        return await self._client.abort()
