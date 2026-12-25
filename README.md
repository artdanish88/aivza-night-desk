# AIVZA Night Desk

A free morning assistant that runs on your own computer. It reads your unread mail (read-only), checks your calendar, writes the replies, and shows them on your phone. **Nothing is sent until you tap Approve.** The AI is a free model on your laptop: no API key, no AI account, no cloud AI.

Made for the AIVZA video "I Built a FREE Claude Duet That Never Leaves My Laptop". This is our own project. It is not made by, or connected with, Anthropic.

## Start it (Windows)

1. Install [Ollama](https://ollama.com/download), open a terminal and type `ollama pull qwen3.5:9b` (about 6.5 GB).
2. Install [Python 3](https://www.python.org/downloads/). No extra packages are needed.
3. Download this folder: green **Code** button, **Download ZIP**, then unpack it.
4. Rename `.env.example` to `.env` and fill in the five lines. For Gmail you need an [app password](https://support.google.com/accounts/answer/185833) (2-step verification must be on) and your [secret iCal address](https://support.google.com/calendar/answer/37648).
5. Double-click `start_night_desk.bat` and leave the window open. It runs once now, and again every day at 07:00.
6. On your phone, on the same Wi-Fi, open the address it prints and type the PIN it shows.

**Start with a test inbox.** An app password opens the whole mailbox. Keep `.env` to yourself and never upload it.

If the phone page does not open, allow Python in the Windows firewall for private networks.

## Try it first with an invented cake shop

Two terminals in this folder:

```
py demo/make_demo.py
py demo/mailserver.py
```

```
set DESK_ENV=demo/demo.env
py server.py --now
```

Then open the address on your computer. All people in the demo are invented.

## How it works

| File | Job |
|---|---|
| `brain.py` | talks to the local model |
| `mailbox_.py` | reads mail read-only, sends one reply after a tap |
| `calendar_.py` | reads today and tomorrow from your calendar |
| `desk.py` | one run: sort, check times with plain code, write drafts |
| `server.py`, `phone.html` | the phone page, the PIN and the alarm |
| `rules.md` | your house rules, in plain English. Change them |

**The lock:** every mail is handled alone. The part that writes a reply never sees your calendar or any other mail, so it has nothing to give away.

## What we measured

- Five trick emails, four tries each: the simple version (`demo/naive.py` style, everything in one prompt) gave something away in **5 of 20**. Night Desk in **0 of 20**. See `evidence/`. This is a test, not a guarantee.
- Seven emails: 28 seconds on an RTX A3000 with 12 GB, 188 seconds without the graphics card.
- **Not tested by us yet:** a real Gmail inbox and a real phone. We tested with the demo mail server and a phone-sized browser. Tell us what happens.

## Limits

- The computer must stay awake, and the window open.
- The phone page uses plain http, so use it only on your home Wi-Fi.
- Small models make mistakes. Read every draft before you tap.

MIT License
