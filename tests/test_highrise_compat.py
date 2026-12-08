"""Tests for the portable Highrise compatibility layer."""

from __future__ import annotations

import asyncio

import pytest

from sukarisebot import (
    AnchorPosition,
    BaseBot,
    Bot,
    BotAPI,
    Highrise,
    InvalidArgument,
    Item,
    NotSupported,
    Position,
    RoomPermissions,
    SessionMetadata,
    every,
)
from sukarisebot.testing import Harness


def run(coro: object) -> None:
    asyncio.run(coro)  # type: ignore[arg-type]


OUTFIT = [
    Item(type="clothing", amount=1, id="body-flesh-n_1"),
    Item(type="clothing", amount=1, id="eye-n_1"),
    Item(type="clothing", amount=1, id="eyebrow-n_1"),
    Item(type="clothing", amount=1, id="nose-n_1"),
    Item(type="clothing", amount=1, id="mouth-n_1"),
    Item(type="clothing", amount=1, id="dress-n_1"),
]


def test_highrise_names_map_to_sukarise_requests() -> None:
    async def scenario() -> None:
        assert BaseBot is Bot
        assert Highrise is BotAPI
        harness = Harness(Bot(), bot_id="bot-42")
        await harness.start()
        api = harness.bot.highrise
        assert api is harness.bot.api
        assert api.my_id == "bot-42"

        await api.chat("hello")
        await api.send_whisper("user-1", "hello")
        await api.send_emote("emote-wave", "user-1")
        await api.react("heart", "user-1")
        await api.send_channel("bot sync", tags={"ready"})
        await api.walk_to(Position(1.0, 0.0, 2.0))
        await api.walk_to(AnchorPosition("chair-1", 2))
        await api.teleport("user-1", Position(3.0, 0.0, 4.0))
        await api.get_room_users()
        await api.get_wallet()
        await api.get_room_privilege("user-1")
        await api.moderate_room("user-1", "kick")
        await api.moderate_room("user-2", "unmute")
        await api.unmute("user-1")
        await api.tip_user("user-1", "gold_bar_1")
        await api.get_user_outfit("user-1")
        await api.get_my_outfit()
        await api.get_inventory()
        await api.set_outfit(OUTFIT)
        await api.buy_item("hat-1")
        await api.get_conversations()
        await api.get_messages("conversation-1", "message-1")
        await api.send_message("conversation-1", "hello")
        await api.send_message_bulk(["user-1"], "hello")
        await api.leave_conversation("conversation-1")

        kinds = [request.kind for request in harness.requester.sent]
        assert kinds.count("ChatRequest") == 2
        assert kinds.count("EmoteRequest") == 1
        assert kinds.count("ReactionRequest") == 1
        assert kinds.count("ChannelRequest") == 1
        assert kinds.count("FloorHitRequest") == 1
        assert kinds.count("AnchorHitRequest") == 1
        assert kinds.count("TeleportRequest") == 1
        assert kinds.count("GetRoomUsersRequest") == 2  # initial roster plus the explicit alias
        assert "GetWalletRequest" in kinds
        assert kinds.count("GetRoomPrivilegeRequest") == 1
        assert kinds.count("ChangeRoomPrivilegeRequest") == 0
        assert kinds.count("ModerateRoomRequest") == 3  # kick, unmute->unban, and unmute alias
        assert kinds.count("TipUserRequest") == 1
        assert kinds.count("GetUserOutfitRequest") == 2
        assert "GetInventoryRequest" in kinds
        assert "SetOutfitRequest" in kinds
        assert "BuyItemRequest" in kinds
        assert "GetConversationsRequest" in kinds
        assert "GetMessagesRequest" in kinds
        assert "SendMessageRequest" in kinds
        assert "SendBulkMessageRequest" in kinds
        assert "LeaveConversationRequest" in kinds

        moderation = [request for request in harness.requester.sent if request.kind == "ModerateRoomRequest"]
        assert moderation[1].body["moderation_action"] == "unban"
        messages = [request for request in harness.requester.sent if request.kind == "GetMessagesRequest"]
        assert messages[0].body["last_message_id"] == "message-1"

    run(scenario())


def test_unsupported_botapi_operations_fail_before_sending() -> None:
    async def scenario() -> None:
        harness = Harness(Bot(), bot_id="bot-42")
        await harness.start()
        api = harness.bot.highrise
        before = len(harness.requester.sent)
        operations = [
            api.set_indicator("sparkle"),
            api.get_backpack("user-1"),
            api.change_backpack("user-1", {"item": 1}),
            api.move_user_to_room("user-1", "room-2"),
            api.get_voice_status(),
            api.add_user_to_voice("user-1"),
            api.remove_user_from_voice("user-1"),
            api.buy_voice_time(),
            api.buy_room_boost(amount=2),
            api.message_media_upload(object()),
            api.change_room_privilege("user-1", RoomPermissions(moderator=True)),
            api.set_privileges("user-1", moderator=True),
            api.send_message("conversation-1", "hello", "invite", room_id="room-2"),
            api.send_message("conversation-1", "hello", media_id="media-1"),
            api.send_message_bulk(["user-1"], "hello", "invite", room_id="room-2"),
        ]
        for operation in operations:
            with pytest.raises(NotSupported):
                await operation
        assert len(harness.requester.sent) == before

    run(scenario())


def test_highrise_webapi_surface_is_explicitly_unavailable() -> None:
    async def scenario() -> None:
        harness = Harness(Bot())
        webapi = harness.bot.webapi
        operations = [
            webapi.get_user("user-1"),
            webapi.get_users(username="alice"),
            webapi.get_room("room-1"),
            webapi.get_rooms(room_name="lobby"),
            webapi.get_post("post-1"),
            webapi.get_posts(author_id="user-1"),
            webapi.get_item("item-1"),
            webapi.get_items(item_name="hat"),
            webapi.get_grab("grab-1"),
            webapi.get_grabs(title="event"),
            webapi.send_request("/users/user-1", dict),
        ]
        for operation in operations:
            with pytest.raises(NotSupported, match="no confirmed SukaRise equivalent"):
                await operation

    run(scenario())


def test_voice_hook_is_not_subscribed_and_explicitly_rejects_manual_use() -> None:
    async def scenario() -> None:
        harness = Harness(Bot())
        await harness.start()
        assert "voice" not in harness.bot._subscriptions()
        with pytest.raises(NotSupported, match="does not provide voice events"):
            await harness.bot.on_voice_change([], 10)

    run(scenario())


def test_before_start_runs_once_before_the_connection_hook_and_call_in_runs() -> None:
    async def scenario() -> None:
        finished = asyncio.Event()
        order: list[str] = []

        class LifecycleBot(Bot):
            async def before_start(self) -> None:
                order.append("before_start")
                self.highrise.call_in(self.delayed, 60.0)

            async def on_start(self, session: SessionMetadata) -> None:
                order.append("on_start")

            @every(3600.0)
            async def heartbeat(self) -> None:
                return None

            async def delayed(self) -> None:
                order.append("call_in")
                finished.set()

        harness = Harness(LifecycleBot())
        await harness.start()
        assert order == ["before_start", "on_start"]
        harness.bot._start_schedules()
        assert any(task.get_name().startswith("sukarisebot-every-") for task in harness.bot._tasks)
        await harness.bot._stop_schedules()
        harness.bot.highrise.call_in(harness.bot.delayed, 0.01)
        await asyncio.wait_for(finished.wait(), timeout=1.0)
        assert order == ["before_start", "on_start", "call_in"]

        def synchronous_callback() -> None:
            order.append("call_in_sync")

        harness.bot.highrise.call_in(synchronous_callback, 0.0)
        await asyncio.sleep(0.01)
        assert order == ["before_start", "on_start", "call_in", "call_in_sync"]

    run(scenario())


def test_call_in_rejects_negative_or_non_finite_delay() -> None:
    async def scenario() -> None:
        harness = Harness(Bot())
        await harness.start()

        async def callback() -> None:
            return None

        with pytest.raises(InvalidArgument):
            harness.bot.highrise.call_in(callback, -1.0)
        with pytest.raises(InvalidArgument):
            harness.bot.highrise.call_in(callback, float("nan"))

    run(scenario())


def test_call_in_tasks_are_cancelled_when_bot_stops() -> None:
    async def scenario() -> None:
        harness = Harness(Bot())
        await harness.start()
        finished = asyncio.Event()

        async def callback() -> None:
            finished.set()

        harness.bot.highrise.call_in(callback, 60.0)
        await harness.bot._stop_schedules()
        await asyncio.sleep(0)
        assert not finished.is_set()

    run(scenario())
