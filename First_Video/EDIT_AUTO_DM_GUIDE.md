# Comment "EDIT" auto DM: complete build guide

This is everything for the promise in the reel: when someone comments **EDIT**, they
automatically get a DM with the full steps to connect Claude to Instagram Edits.

Two parts:
- **Part A** is the message they receive. Copy it as is.
- **Part B** is how to set the automation up so it sends on its own.

It is written generic for anyone. No personal account, no token, no folders, nothing from
your own machine. Safe to share.

---

## Part A: The DM message (what the commenter gets)

Instagram and ManyChat cap one automated message at about 1000 characters, so the guide
is split into two messages that send back to back. Paste each block exactly as written.
The quotes are what the viewer types to Claude, so they stay.

### Message 1 of 2: Connect

```
Yeh lo, Claude + Edits setup 👇 (1/2)

Chahiye: Apple silicon Mac (M1 ya naya) aur ek Claude plan jisme Claude Code ho.

1. edits.instagram.com/desktop se Edits for Mac download karo, Instagram se login karo.
2. Edits mein Settings > Automation kholo. "Enable Automation Server" ON karo.
3. Neeche "Connect an AI client" mein, Claude Code ke saamne Copy dabao.
4. Terminal app kholo, paste karo, Enter dabao.
   (Dhyan se: yeh Terminal mein jaata hai, Claude ki chat mein NAHI.)
5. Claude ko poora band karo (Cmd+Q), phir dobara kholo.
6. Claude se poochho: "What tools does Edits have?"
   Tools ki list aa gayi = connected ✅
```

### Message 2 of 2: Edit and fixes

```
Ab asli kaam (2/2)

Apne clips ek folder mein rakho. Phir Claude se ek line bolo:

"In Edits, make a 9:16 vertical video from the clips in this folder, under 60 seconds, with subtitles at the bottom and an upbeat track from the library."

Sab apne aap Edits ki timeline pe aa jayega. Thoda haath se tweak karo, aur post 🎬

ATAK GAYE? Teen fix:
1. Edits ke tools nahi dikh rahe? Claude poora band karke dobara kholo.
2. Command galti se Claude chat mein chali gayi? Usko Terminal mein chalao.
3. Edits home screen pe khula hai? Pehle ek project kholo, phir tools aate hain.

⚠️ Apna Access Token kabhi kisi ko mat dikhana, na screen record karna. Galti se dikh jaye toh Settings > Automation mein Regenerate dabao.
```

> English version, if your audience prefers it, is at the bottom of this file.

---

## Part B: Set up the comment to DM automation

The reliable tool for "comment a word, get a DM" is **ManyChat** (official Meta partner,
free plan is enough to start). Instagram's own keyword tools are lighter and change often,
so ManyChat is the main path. A native alternative is noted at the end.

### Before you start
- Your Instagram must be a **Business or Creator** account
  (Settings > Account type and tools > Switch to professional account).
- Post the reel first, so you can attach the automation to that exact reel.

### Steps in ManyChat
1. Make a free account at **manychat.com** and connect your Instagram
   (follow the in app connection flow; it may ask for a linked Facebook page).
2. Open **Automations**, click **+ New Automation**, choose the
   **"Auto-DM links from comments"** template (names vary a little by version).
3. **Trigger:** set it to run on **a specific post or reel**, and pick this reel.
   Attaching to one reel is cleaner than "any post".
4. **Keywords:** enter `EDIT` (add a few spellings so no one misses out):
   `EDIT, Edit, edit, EDITS, guide`.
   Turn on "contains" so a comment like "edit please" still triggers.
   Do not use generic words like "nice" or "please" on their own.
5. **Public reply (optional but good for reach):** have ManyChat reply under the comment.
   Write 4 to 5 different lines so it does not look like a bot (see Part C).
6. **The DM:** add an **Instagram Message** step. Paste **Message 1**, then add a second
   text step and paste **Message 2**. ManyChat will not let you publish without a message.
7. **Opt in line (recommended):** many setups first send a tiny "Want the steps? Tap yes"
   button, then the guide. This keeps you inside Meta's rules. Optional but safer.
8. **Test:** comment `EDIT` from a **second account** (a comment triggers once per person
   per post, so your own repeat comments can look broken when they are fine).
9. Switch the automation **Live**.

### Rules to plan around (Meta limits)
- Meta allows **one private reply per comment**, and it must go out within the window Meta
  allows for automated messages (commonly described as up to 7 days of the comment, with
  the main free send inside 24 hours). Keep the guide to the first 1 to 2 messages so it
  always lands.
- Comment triggers fire **once per person per post**. Repeat tests from the same account
  will not re send.

---

## Part C: Public comment replies (write several)

ManyChat posts one of these under the comment so it does not look repetitive. No emoji only
replies. Examples:

- "Sent! DM check karo 👀"
- "Bhej diya, inbox dekho 📩"
- "Done. Steps aapke DM mein hain."
- "Check your DM, poora guide bhej diya 🙌"
- "Aa gaya aapke DM mein, dekho."

---

## Part D: Go live checklist

- [ ] Instagram is a Business or Creator account.
- [ ] Reel is posted.
- [ ] ManyChat connected to the account.
- [ ] Automation attached to this reel only.
- [ ] Keyword `EDIT` set, "contains" on, a few spellings added.
- [ ] Message 1 and Message 2 pasted, in order.
- [ ] 4 to 5 public reply lines added.
- [ ] Tested from a second account, both DMs arrived in order.
- [ ] Automation switched Live.
- [ ] You ran the steps in Message 1 yourself once, so you know the menu names still match
      the current Edits version.

---

## Native Instagram alternative (no third party tool)

Instagram has some built in keyword and "automated responses" tools inside the professional
dashboard. They are lighter than ManyChat and the exact menus move around, so treat this as
a fallback: look under **Settings and privacy > Business tools and controls** (or
**Creator tools**) for "Automated responses" or "Keywords", set `EDIT` as the keyword, and
set the saved reply to the guide text. Confirm what your app version actually offers before
you rely on it. If it is not there or is limited in your region, use ManyChat.

---

## English version of the DM (optional)

### Message 1 of 2: Connect
```
Here is the Claude + Edits setup 👇 (1/2)

You need: a Mac with Apple silicon (M1 or newer) and a Claude plan that includes Claude Code.

1. Download Edits for Mac from edits.instagram.com/desktop and log in with Instagram.
2. In Edits open Settings > Automation. Turn ON "Enable Automation Server".
3. Under "Connect an AI client", press Copy next to Claude Code.
4. Open the Terminal app, paste, press Enter.
   (Important: this goes in the Terminal, NOT in the Claude chat.)
5. Quit Claude fully (Cmd+Q), then reopen it.
6. Ask Claude: "What tools does Edits have?"
   A list of tools means you are connected ✅
```

### Message 2 of 2: Edit and fixes
```
Now the fun part (2/2)

Put your clips in one folder. Then tell Claude one line:

"In Edits, make a 9:16 vertical video from the clips in this folder, under 60 seconds, with subtitles at the bottom and an upbeat track from the library."

It builds on the Edits timeline automatically. Tweak by hand, then post 🎬

STUCK? Three fixes:
1. Claude cannot see the Edits tools? Quit Claude fully and reopen.
2. Command went into the Claude chat by mistake? Run it in the Terminal instead.
3. Edits is on its home screen? Open a project first, then the tools appear.

⚠️ Never show or screen record your Access Token. If it ever leaks, press Regenerate in Settings > Automation.
```
