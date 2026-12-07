# usdtmarketin

Telegram escrow transaction manager bot (python-telegram-bot 22.8 + Telethon userbot).

## Flow

1. Seller/buyer post the deal form in the group:
   ```
   Seller - @seller_username
   Buyer - @buyer_username
   Amount in $ - 100
   Rate - 110
   Time to Complete deal - ...
   [MUST] Crypto Chain - ...

   Mention terms [ if any, don't cry later] : ...
   ```
   Labels are case-insensitive; Seller, Buyer and Amount are required; Rate, Time, Chain and Terms are optional.
2. An admin (`ADMIN_IDS`) replies to the form with `/add <received amount>`.
   The bot replies to the form with the deal card (`DL-MRKTIN<number>`, fixed `DEAL_FEE`).
   Non-admins get no response.
   If the seller and/or buyer is not a member of the group, the bot replies
   "🚫 Deal not created" listing only the missing party with "Contact Seller"/"Contact Buyer" buttons.
3. The seller replies to the Escrow Deal message with `/release`. The bot posts a Release Request
   (deal ID, release amount, seller/buyer/escrow) with a "View Deal Form" link to that deal message.
   Vice versa, the buyer can send `/refund` for a Refund Request. Both are notifications only.
4. An admin replies to the Escrow Deal message with `/close [amount]` (amount defaults to the received amount).
   The bot posts the closed/vouch message and marks the deal `completed`; later `/close` or `/release`
   on it get "❌ No ongoing deals found for you…".

## Stats

`/stats` (anyone): own stats; reply to a user or `/stats @username` for theirs. Counts completed (closed)
deals where the user was seller or buyer. Ranking is by total worth; users with no deals are ranked last
(group member count). Average time is `/add` → first `/release` (or `/close` if no release).

`/clonestats @username | user id | reply` (escrowers): the bot asks for a filled stats message, reads
Total Escrows / Ranking / Total Worth / Average Time / Max Escrow Amount / Completion Rate from its lines
(a pasted /stats message works) and saves them as that user's base stats. Later completed deals add on top
(ranking stays the cloned value).

Groups: `ESCROW_GROUP_IDS` (default `-1006065639596,-1005877794997`) run the deal flows (`/add`, `/release`,
`/refund`, `/close` only work there); `CHAT_GROUP_ID` (default `-1005927244339`) is the chat group, whose member
count is used for new users' ranking. `/stats` works only in the chat group (ranking is among the chat group's members); `/verify` and `/clonestats` work in all of
these and in DMs; every other group is ignored.

Join log: when someone joins `CHAT_GROUP_ID`, the bot posts "~ @user (id) has been added by @adder (id) in the
**UsdtMarketin** Group ‼️" to `JOIN_LOG_CHANNEL_ID` (default `-1004422716732`); when they leave, that post is struck
through. The bot must be admin in the chat group (to receive member updates) and admin in the channel (to post/edit).

Secondary chat group: `SECONDARY_CHAT_GROUP_ID` (default `-1005994771368`) is watched by the userbot (not the bot):
on each join/add the bot posts the same notice to `JOIN_LOG_CHANNEL_ID` with the group's current title
auto-detected, and strikes it through on leave/kick. The userbot account must be a member of that group
(admin is best, so hidden join messages still arrive); the bot doesn't need to be in it.

## Escrower addresses

- `/setupaddy` (escrowers, bot DM only): pick token (USDT) → network (BSC/BEP20, Polygon, ETH/ERC20, TRX/TRC20)
  → send the address. Format is validated (EVM `0x` + 40 hex, Tron base58check). One address per network per
  escrower; an address locked by one escrower can't be locked by another.
- `/deleteaddy` (escrowers, bot DM): deletes the locked address (buttons to choose if several networks).
- `/verify <address>` (anyone): VERIFIED ADDRESS card (type, owner, escrower ID) or NOT VERIFIED.

Seller/buyer user IDs come from a local cache of every user the bot sees in its groups,
then from the userbot (`get_entity`). Turn the bot's group privacy off (BotFather → /setprivacy)
or make it admin so it sees all messages. The premium emoji need the bot owner to have Premium.

## Setup

```bash
git clone -b <branch> https://github.com/amitt07-pip/usdtmarketin /root/usdtmarketin
cd /root/usdtmarketin
pip install -r requirements.txt
cp .env.example .env && nano .env
python3 login_userbot.py        # one-time userbot login: scan QR (Settings -> Devices -> Link Desktop Device); --phone for OTP
cp usdtmarketin.service /etc/systemd/system/
systemctl daemon-reload && systemctl enable --now usdtmarketin
journalctl -u usdtmarketin -f
```
