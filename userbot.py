import logging
from types import SimpleNamespace
from typing import Awaitable, Callable, Optional

from config import API_HASH, API_ID, USERBOT_SESSION

log = logging.getLogger(__name__)
_client = None


async def start() -> None:
    global _client
    if not (API_ID and API_HASH):
        log.info("Userbot disabled (API_ID/API_HASH not set)")
        return
    from telethon import TelegramClient

    client = TelegramClient(USERBOT_SESSION, API_ID, API_HASH)
    await client.connect()
    if not await client.is_user_authorized():
        log.warning("Userbot session not logged in; run: python login_userbot.py")
        await client.disconnect()
        return
    me = await client.get_me()
    log.info("Userbot connected as %s (%s)", me.username or me.first_name, me.id)
    _client = client


async def stop() -> None:
    if _client:
        await _client.disconnect()


async def resolve_username(username: str) -> Optional[int]:
    if not _client:
        return None
    try:
        from telethon.tl.types import User

        entity = await _client.get_entity(username.lstrip("@"))
        return entity.id if isinstance(entity, User) else None
    except Exception as exc:
        log.info("Userbot could not resolve @%s: %s", username, exc)
        return None


def _person(u) -> SimpleNamespace:
    name = " ".join(x for x in (getattr(u, "first_name", None), getattr(u, "last_name", None)) if x)
    return SimpleNamespace(id=u.id, username=getattr(u, "username", None), full_name=name, is_bot=bool(getattr(u, "bot", False)))


MemberCallback = Callable[[int, str, SimpleNamespace, SimpleNamespace, bool], Awaitable[None]]


async def watch_members(chat_id: int, callback: MemberCallback) -> bool:
    """callback(chat_id, chat_title, user, actor, joined) on every join/leave in chat_id."""
    if not _client:
        return False
    from telethon import events

    async def handler(event) -> None:
        if event.chat_id != chat_id:
            return
        joined = event.user_joined or event.user_added
        if not (joined or event.user_left or event.user_kicked):
            return
        try:
            chat = await event.get_chat()
            users = await event.get_users()
            if not users and event.user_ids:
                users = [await _client.get_entity(uid) for uid in event.user_ids]
            adder = None
            if event.user_added:
                try:
                    adder = await event.get_added_by()
                except Exception:
                    adder = None
            title = getattr(chat, "title", None) or str(chat_id)
            for u in users:
                user = _person(u)
                actor = _person(adder) if adder else user
                await callback(chat_id, title, user, actor, joined)
        except Exception as exc:
            log.warning("Userbot member event in %s failed: %s", chat_id, exc)

    _client.add_event_handler(handler, events.ChatAction())
    try:
        chat = await _client.get_entity(chat_id)
        log.info("Userbot watching members of %s (%s)", getattr(chat, "title", chat_id), chat_id)
    except Exception as exc:
        log.warning("Userbot can't see group %s (is it a member?): %s", chat_id, exc)
    return True
