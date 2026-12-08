"""Highrise WebAPI method names without unverified SukaRise network access.

The official Highrise WebAPI is a separate HTTP service. SukaRise has no
confirmed equivalent, so this compatibility facade is deliberately fail-closed.
"""

from __future__ import annotations

from typing import Any, Literal, NoReturn

from .errors import NotSupported

SortOrder = Literal["desc", "asc"]
"""Dirección de orden usada por las firmas compatibles de listas WebAPI."""


def _unavailable(method: str) -> NoReturn:
    raise NotSupported(
        f"WebAPI.{method} is not available: the Highrise HTTP WebAPI has no confirmed SukaRise equivalent"
    )


class WebAPI:
    """Fail-closed placeholder for the official Highrise WebAPI surface.

    The method names and arguments make migration failures explicit. No method
    sends HTTP traffic or fabricates a response; each raises :class:`NotSupported`.
    """

    async def get_user(self, user_id: str) -> NoReturn:
        """Unavailable: the public Highrise user endpoint is not confirmed on SukaRise."""
        _unavailable("get_user")

    async def get_users(
        self,
        starts_after: str | None = None,
        ends_before: str | None = None,
        sort_order: SortOrder = "desc",
        limit: int = 20,
        username: str | None = None,
    ) -> NoReturn:
        """Unavailable: the public Highrise users endpoint is not confirmed on SukaRise."""
        _unavailable("get_users")

    async def get_room(self, room_id: str) -> NoReturn:
        """Unavailable: the public Highrise room endpoint is not confirmed on SukaRise."""
        _unavailable("get_room")

    async def get_rooms(
        self,
        starts_after: str | None = None,
        ends_before: str | None = None,
        sort_order: SortOrder = "desc",
        limit: int = 20,
        room_name: str | None = None,
        owner_id: str | None = None,
    ) -> NoReturn:
        """Unavailable: the public Highrise rooms endpoint is not confirmed on SukaRise."""
        _unavailable("get_rooms")

    async def get_post(self, post_id: str) -> NoReturn:
        """Unavailable: the public Highrise post endpoint is not confirmed on SukaRise."""
        _unavailable("get_post")

    async def get_posts(
        self,
        starts_after: str | None = None,
        ends_before: str | None = None,
        sort_order: SortOrder = "desc",
        limit: int = 20,
        author_id: str | None = None,
    ) -> NoReturn:
        """Unavailable: the public Highrise posts endpoint is not confirmed on SukaRise."""
        _unavailable("get_posts")

    async def get_item(self, item_id: str) -> NoReturn:
        """Unavailable: the public Highrise item endpoint is not confirmed on SukaRise."""
        _unavailable("get_item")

    async def get_items(
        self,
        starts_after: str | None = None,
        ends_before: str | None = None,
        sort_order: SortOrder = "desc",
        limit: int = 20,
        rarity: str | None = None,
        item_name: str | None = None,
        category: str | None = None,
    ) -> NoReturn:
        """Unavailable: the public Highrise items endpoint is not confirmed on SukaRise."""
        _unavailable("get_items")

    async def get_grab(self, grab_id: str) -> NoReturn:
        """Unavailable: the public Highrise grab endpoint is not confirmed on SukaRise."""
        _unavailable("get_grab")

    async def get_grabs(
        self,
        starts_after: str | None = None,
        ends_before: str | None = None,
        sort_order: SortOrder = "desc",
        limit: int = 20,
        title: str | None = None,
    ) -> NoReturn:
        """Unavailable: the public Highrise grabs endpoint is not confirmed on SukaRise."""
        _unavailable("get_grabs")

    async def send_request(self, endpoint: str, cl: type[Any]) -> NoReturn:
        """Unavailable: generic requests to the separate Highrise HTTP API are not confirmed."""
        _unavailable("send_request")
