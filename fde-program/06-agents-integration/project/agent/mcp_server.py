"""The same tools, offered to other programs through MCP (Model Context Protocol). Any program that speaks MCP can use them:
a desktop assistant, a code editor, another company's agent. We write no extra code for each of them.

MCP offers three kinds of things:  tools (the model calls them),  resources (texts to read),  prompts (ready-made requests for the user).
"""
from __future__ import annotations

import inspect

import jwt
from mcp.server import MCPServer
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.provider import AccessToken
from mcp.server.auth.settings import AuthSettings
from mcp_types import ToolAnnotations

from . import refund_rules as rules
from .auth import Person, read_token
from .service import Agent
from .tools import Desk, tools


def door(agent: Agent, who, name: str):
    """A function with the same arguments as the tool. MCP reads its signature and tells the other program how to call it."""
    def run(**args):
        return agent.desk(who(), thread_id="mcp").call(name, args)
    original = getattr(Desk, name)
    arguments = [p for p in inspect.signature(original, eval_str=True).parameters.values() if p.name != "self"]
    run.__name__, run.__signature__ = name, inspect.Signature(arguments, return_annotation=dict)
    run.__annotations__ = {p.name: p.annotation for p in arguments} | {"return": dict}
    return run


def build(agent: Agent, who, **options) -> MCPServer:
    server = MCPServer("meridian-support", version="1.0.0", log_level="WARNING", **options,
                       instructions="Orders, parcels, customers and refund requests of Meridian Retail. A refund always waits for a person.")
    for t in tools().values():
        hints = ToolAnnotations(read_only_hint=not t.changes_something, destructive_hint=False, open_world_hint=False)
        server.add_tool(door(agent, who, t.name), name=t.name, description=t.description, annotations=hints)

    @server.resource("meridian://refund-rules", description="The refund rules in short", mime_type="text/plain")
    def refund_rules() -> str:
        return (f"Late by {rules.LATE_DAYS} days or more: {rules.LATE_SHARE}% of the order, at most {rules.money(rules.LATE_MOST)}, ask within {rules.LATE_ASK_WITHIN} days.\n"
                f"Damaged or wrong item: full price, report within 48 hours, photo from {rules.money(rules.NO_PHOTO_BELOW)}.\n"
                f"Approval: support up to {rules.money(rules.SUPPORT_MOST)}, manager up to {rules.money(rules.MANAGER_MOST)}, above that also finance.")

    @server.prompt(description="Check a late parcel and prepare the refund")
    def late_parcel(order_id: str) -> str:
        return f"Order {order_id} came late. Check the dates with the courier, tell me what the rules say, and ask for a refund if it is allowed."
    return server


class Tokens:
    """For the network version: the same login token as everywhere else at Meridian."""

    def __init__(self, secret: str) -> None:
        self.secret = secret

    async def verify_token(self, token: str) -> AccessToken | None:
        try:
            person = read_token(token, self.secret)
        except (jwt.InvalidTokenError, KeyError):
            return None
        return AccessToken(token=token, client_id=person.name, scopes=[person.role], subject=person.name)


def over_the_network(agent: Agent, url: str) -> MCPServer:
    def who() -> Person:
        return read_token(get_access_token().token, agent.settings.jwt_secret)
    return build(agent, who, token_verifier=Tokens(agent.settings.jwt_secret),
                 # Our tokens are good for every Meridian service, so there is no "resource" in them to check.
                 auth=AuthSettings(issuer_url=agent.settings.backend_url, resource_server_url=url, validate_token_resource=False))
