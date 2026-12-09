# Telegram and Discord portfolio bots

These are starter bots for portfolio enquiries and owner-moderated reviews. They do not create bot accounts or provide credentials. Until you create the accounts and set their tokens, no bot is online. No review is shown publicly until the owner approves it.

Current price examples: landing page from 3,500 UAH, 5-page business site from 5,500 UAH, store from 12,000 UAH, Telegram bot from 2,000 UAH, advanced Telegram bot from 5,000 UAH, Discord bot from 1,800 UAH, scripts/parsers from 1,500 UAH, Figma landing design from 3,000 UAH and animations from 1,000 UAH. The displayed scope is deliberately limited; integrations, payments, AI, hosting and ongoing support need a separate quote. The prices live in `index.html`/`script.js` and `bot/config.py`.

## Can this run on a Mac?

Yes. Python 3 runs both bots locally:

```sh
cd ~/Desktop/portfolio
cp bot/.env.example bot/.env
```

Edit `bot/.env` and add the token. If you are starting with Telegram only, you do not need to install packages; run:

```sh
python3 bot/run.py
```

On Mac, you can open the settings file with TextEdit using `open -e bot/.env`. Replace only the text after `TELEGRAM_BOT_TOKEN=`; do not share the finished file or upload it to GitHub.

If you are adding Discord too, install its library first:

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r bot/requirements.txt
python3 bot/run.py
```

Keep the terminal open while the bot runs. If the Mac sleeps, loses internet, or is switched off, the bot stops responding. For uninterrupted 24/7 operation, move it to an always-on server later.

## Create the bot accounts

### Telegram

1. In Telegram, open [@BotFather](https://t.me/BotFather), send `/newbot`, follow its prompts and copy the bot token. The token is like a password.
2. Open `bot/.env` in TextEdit with `open -e bot/.env`. Add the token after `TELEGRAM_BOT_TOKEN=`. Leave `ADMIN_TELEGRAM_ID=` blank for this first run. Never put secrets in `index.html`, `script.js`, or a GitHub commit.
3. In Terminal, run `cd ~/Desktop/portfolio` and then `python3 bot/run.py`.
4. Open your new bot in Telegram by its `@username`, press **Start**, and send `/myid`. The bot replies with your numeric Telegram ID.
5. Stop the bot in Terminal with **Control+C**. Put that number after `ADMIN_TELEGRAM_ID=` in `bot/.env`, save it, and start again with `python3 bot/run.py`.
6. To send portfolio visitors straight into the review bot, change the Telegram link in the reviews section of `index.html` to `https://t.me/<your_bot_username>`.

If macOS says that `python3` is not found, install Python 3 from [python.org/downloads/macos](https://www.python.org/downloads/macos/) and reopen Terminal.

### Discord

1. In the [Discord Developer Portal](https://discord.com/developers/applications), create an application, add a bot, and copy its token.
2. Invite it to your server with the `bot` and `applications.commands` scopes. Grant only the permissions it needs to send messages in the review channel.
3. Enable Developer Mode in Discord to copy your numeric user ID; set it as `ADMIN_DISCORD_ID`.
4. Optionally set `DISCORD_REVIEW_CHANNEL_ID` to a private channel visible only to you. Set `DISCORD_GUILD_ID` while testing so slash commands sync quickly to that server.
5. Add the token to `DISCORD_BOT_TOKEN`. Never commit the token.

If both tokens are configured, `python3 bot/run.py` starts both bots. For Discord, create the root `.venv` and install the dependency using the commands above before running. Discord slash commands can take a while to appear globally; setting the test server ID makes them available there sooner.

## What users and the owner can do

- `/start` opens the portfolio and bot menu; `/services`, `/prices`, `/portfolio`, `/contact` share the relevant information.
- `/request` (Discord) or **Discuss a project** (Telegram) sends a project enquiry to the configured owner.
- `/review` (Discord) or **Leave a review** (Telegram) collects a display name, star rating and comment.
- The first time a person messages the Telegram bot, the owner gets their display name, username, numeric Telegram ID, language and optional `/start` campaign tag. Repeat messages do not send repeat first-contact alerts. Telegram does not reveal a person's phone number unless they choose to share it.
- New reviews go into the local SQLite queue and alert the owner with their source, author details, rating and full text. The owner can approve them for publication or reject them using the buttons; Discord sends owner-only moderation buttons too.
- Approval regenerates the top-level `reviews.json` used by the static portfolio. Rejected and pending reviews never appear on the site.
- The Telegram owner can open `/admin` (or `/panel`) for the admin panel, or use `/stats`, `/reviews`, `/leads` and `/visitors` for direct views. New enquiries have an **Mark handled** button, and the panel shows recent bot visitors, pending reviews, new enquiries and the configured prices.
- Contact and review data are stored on this Mac in `bot/data/bot.sqlite3`. Public reviews contain only their chosen display name, rating, text and date. Do not request or store passwords, payment details or sensitive personal information.

## Publish approved reviews to the live website

By default, approval updates `reviews.json` locally and tells the owner that a Git push is still needed. This is intentionally safe for setup and testing.

To let an owner approval also push the reviewed file automatically:

1. Confirm this folder is a Git clone with the correct remote, and that `git push` works from Terminal without asking the bot to store credentials.
2. Configure Git's `user.name` and `user.email` on this Mac if they are not already set.
3. Set `AUTO_PUBLISH=1` in `bot/.env`, restart the bot, and test with a non-sensitive sample review.
4. Configure GitHub Pages (or another static hosting workflow) to deploy this repository after a push.

The approval button is the publication decision. The bot commits only `reviews.json`; the website changes only after the push and host deployment succeed. If Git push fails, the bot reports the failure and leaves the approved review in the local file so it can be published manually. Do not set `AUTO_PUBLISH=1` until the repository remote, account and deployment are verified.

## How to use the Telegram bot day-to-day

1. Keep the bot process running in Terminal. If you quit Terminal, restart your Mac, close the laptop lid, lose internet, or let the Mac sleep, the bot can go offline. On a MacBook, keep it plugged in with the lid open; for 24/7 service use a server later.
2. A visitor opens the bot and presses **Start**. The first message from each Telegram account sends you one visitor alert; the bot records their public profile details locally. They can view services/prices, send a project request, or submit a review. The bot stores enquiries and reviews locally and sends them to your Telegram account.
3. Use `/admin` to review stats, pending reviews, new enquiries, recent visitors and prices. On each review notification choose **Yes, approve for publication** or **No, do not publish**. Approval updates `reviews.json`; rejection never puts it on the website. Mark an enquiry handled when you have followed up. A project request is private and is not published.
4. In the first setup, `AUTO_PUBLISH=0`: approved reviews change the local website data only. To publish manually, open Terminal in `~/Desktop/portfolio` and run `git add reviews.json && git commit -m "Publish approved review" && git push`. The host must also redeploy the site. Do not turn on `AUTO_PUBLISH=1` until Git push and the website's deployment are known to work.
5. Review the request notification and reply to the guest from Telegram yourself. The starter bot does not take payments, promise project delivery, or automatically answer complex questions.

## Website project requests

The portfolio order configurator opens the Telegram bot with the selected project, add-ons, starting estimate and short contact value. When the visitor opens that bot link:

1. The bot creates a new lead even if this is not the visitor's first `/start`.
2. The owner receives a Telegram notification with the project details and buttons to mark the request handled or reply to the customer.
3. Press **Написать клиенту**, send the clarification in Telegram, and the bot forwards it directly to the visitor's private chat.
4. Reopening the same link does not create duplicate leads. The bot stores a unique one-time key for each Telegram user and project payload.

The price list is duplicated in `index.html`, `script.js`, and `bot/config.py`; change the matching entries in all three files if you revise it.

## Free hosting options

**Website:** GitHub Pages is the simplest free option for this static portfolio. Keep the repository public or use GitHub Pages on a supported account plan, enable Pages for the repository's `main` branch, and publish from the repository root. Connect the pages URL to a custom domain for a professional address. GitHub Pages does not execute Python or provide a persistent bot process.

**Telegram bot:** use an always-on Linux server. The practical no-cost options are:

1. **Oracle Cloud Always Free** — suitable for a small Python bot because it can host a lightweight Ubuntu VM continuously. Availability of an ARM instance can vary; follow Oracle's current account and free-tier limits.
2. **Mac at home** — free and easy for testing, but the bot stops when the Mac sleeps, is offline or is turned off.
3. **Render or another free application tier** — useful for testing, but free instances may sleep or restart and may not provide reliable 24/7 Telegram delivery. Bot hosting should be rechecked against the provider's current free-tier terms.

GitHub Actions is not recommended as the primary Telegram polling host: scheduled jobs do not keep a process listening continuously, and the SQLite lead database will not persist reliably between isolated runners.
