import json
from dataclasses import dataclass
from pydantic import ValidationError
from flight_safety.models import parse_command

_VERB_HELP = """\
Allowed commands (emit ONE, with exact fields):
- arm_takeoff: {"verb":"arm_takeoff","alt":<m, 0-120>}
- goto: {"verb":"goto","lat":<deg>,"lon":<deg>,"alt":<m,0-120>}
- orbit: {"verb":"orbit","radius":<m,0-200>,"alt":<m,0-120>,"center":[<lat>,<lon>] or omit}
- loiter: {"verb":"loiter"}
- return_to_launch: {"verb":"return_to_launch"}
- land: {"verb":"land"}
- takeover: {"verb":"takeover"}
- handback: {"verb":"handback"}"""

_SYSTEM = f"""You are a UAV flight-command translator. Convert the operator's request into ONE \
structured action. Reply with ONLY a JSON object, no prose, no markdown.
Either: {{"action":"command","command":{{...}}}} using exactly one allowed command,
or:     {{"action":"ask","question":"..."}} if the request is ambiguous or missing required values.
{_VERB_HELP}
Never invent coordinates. If the user references a place you don't have coordinates for, ask."""


@dataclass
class CommandProposal:
    command: dict

@dataclass
class QuestionProposal:
    question: str

@dataclass
class ErrorProposal:
    reason: str


def _extract_json(text: str) -> dict:
    t = text.strip()
    if t.startswith("```"):
        t = t.split("```")[1]
        if t.startswith("json"):
            t = t[4:]
    return json.loads(t.strip())


async def propose(provider, nl: str, telemetry: dict, max_retries: int = 1):
    """Ask the LLM for a structured command/question; validate; retry once on invalid."""
    user = f"Operator request: {nl}\nCurrent telemetry: {json.dumps(telemetry)}"
    last_err = "no response"
    for attempt in range(max_retries + 1):
        raw = await provider.complete(_SYSTEM, user)
        try:
            obj = _extract_json(raw)
        except (ValueError, IndexError):
            last_err = "output was not valid JSON"
            user = f"Your previous reply was not valid JSON. {last_err}. Re-send ONLY the JSON object."
            continue
        if obj.get("action") == "ask":
            return QuestionProposal(question=str(obj.get("question", "Could you clarify?")))
        if obj.get("action") == "command":
            cmd = obj.get("command", {})
            try:
                parse_command(cmd)
            except ValidationError as e:
                last_err = f"command failed validation: {e.errors()[0]['msg']}"
                user = f"Your command was invalid ({last_err}). Re-send a corrected JSON object only."
                continue
            return CommandProposal(command=cmd)
        last_err = "missing or unknown 'action'"
        user = f"Your reply was malformed ({last_err}). Re-send ONLY {{'action':...}} JSON."
    return ErrorProposal(reason=f"Could not produce a valid command after retries: {last_err}")
