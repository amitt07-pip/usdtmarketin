"""One-time userbot login: python login_userbot.py  (QR by default, --phone for OTP login)"""
import asyncio
import getpass
import sys

import qrcode
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError

from config import API_HASH, API_ID, USERBOT_SESSION

if not (API_ID and API_HASH):
    raise SystemExit("Set API_ID and API_HASH in .env first (https://my.telegram.org)")


def show_qr(url: str) -> None:
    qr = qrcode.QRCode(border=1)
    qr.add_data(url)
    qr.print_ascii(invert=True)
    print("Telegram app -> Settings -> Devices -> Link Desktop Device -> scan this QR")


async def qr_login(client: TelegramClient) -> None:
    qr = await client.qr_login()
    while True:
        show_qr(qr.url)
        try:
            await qr.wait()
            return
        except asyncio.TimeoutError:
            print("QR expired, new one:")
            await qr.recreate()
        except SessionPasswordNeededError:
            await client.sign_in(password=getpass.getpass("2FA password: "))
            return


async def main() -> None:
    client = TelegramClient(USERBOT_SESSION, API_ID, API_HASH)
    await client.connect()
    if not await client.is_user_authorized():
        if "--phone" in sys.argv:
            await client.start()
        else:
            await qr_login(client)
    me = await client.get_me()
    print(f"Logged in as {me.first_name} (@{me.username}) id={me.id}")
    await client.disconnect()


asyncio.run(main())
