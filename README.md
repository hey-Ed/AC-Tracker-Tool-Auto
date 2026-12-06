# AC Tracker Tool Auto

**Automatic bug tracker for Animal Crossing speedruns.** Catch a bug, and it gets checked on your tracker by itself, right inside your OBS layout. No more clicking during runs.

> **Status: work in progress (private).** Currently supports **Animal Crossing: City Folk — Japanese version — Bugs** (Golden Net). Fish (Golden Rod), other games and other languages are planned. See [Roadmap](#roadmap).

---

## Table of contents

- [How it works](#how-it-works)
- [Requirements](#requirements)
- [Installation](#installation)
- [First launch](#first-launch)
- [Adding the tracker to OBS](#adding-the-tracker-to-obs)
- [Everyday use](#everyday-use)
- [Packs](#packs)
  - [Installing a pack](#installing-a-pack)
  - [What is inside a pack](#what-is-inside-a-pack)
  - [Creating your own pack](#creating-your-own-pack)
  - [Sharing a pack](#sharing-a-pack)
- [Troubleshooting](#troubleshooting)
- [Roadmap](#roadmap)
- [Credits](#credits)

---

## How it works

Every time you catch a bug, Animal Crossing shows a yellow bubble with a message that is unique to that bug (「ヤママユガを 捕まえた！ 美しいのか コワイのか？」…).

AC Tracker Tool Auto watches your game through the **OBS Virtual Camera** and:

1. **Finds the bubble** thanks to its golden yellow border.
2. **Takes a "fingerprint" of the text**: only the dark text pixels are kept, so the background, the lighting and your capture settings don't matter.
3. **Compares it to the fingerprints of a pack** (one or more per message). There is no OCR involved: it is pure image matching, which is fast and very reliable.
4. **Checks the right box** on the tracker displayed in your OBS layout.

Messages that are not catches (axe broke, bee sting, full pockets, cockroaches, golden net…) are recognised too, and ignored.

**Results so far** (City Folk, Japanese, bugs):

- 2 full runs used for cross-validation: **64/64 in both directions, 0 false positives**.
- 1 almost-complete live run in real conditions: **62/62, 0 false positives**.
- 12 screenshots from **4 other runners' VODs** (different capture cards, layouts, colours, compression): **12/12**.

The tool runs in the background with a small icon next to the Windows clock. It only *reads* the OBS Virtual Camera: it never touches your game, OBS or your capture card.

---

## Requirements

- **Windows 10 or 11**
- **OBS Studio** (with its built-in **Virtual Camera**)
- **Python 3.10 or newer** — https://www.python.org/downloads/
  During installation, tick **"Add python.exe to PATH"**.
- The game captured in OBS (any capture card / setup should work)

---

## Installation

1. Download this repository (green **Code** button → **Download ZIP**) and unzip it wherever you like.
2. Choose how you want to run it:
   - **Quick way:** double-click **`Start AC Bug Tracker.bat`**. The first launch installs what is needed (takes a minute).
   - **As a real app (recommended):** double-click **`Build app.bat`** once. When it's done, the app is in
     `dist\AC Bug Tracker\AC Bug Tracker.exe`. Keep the whole `AC Bug Tracker` folder together; you can move it anywhere.

---

## First launch

1. In OBS, click **Start Virtual Camera**.
2. Launch AC Bug Tracker. The **Settings** window opens:
   - pick **OBS Virtual Camera** in the list (it is selected by default),
   - check the preview: you should see your game,
   - catch a bug (or talk to a villager) and check that the bubble gets a **green frame**,
   - click **Valider** (OK).
3. The window closes and the tool keeps running in the background (icon next to the Windows clock).

To change the camera later: right-click the icon → **Paramètres** (Settings).

---

## Adding the tracker to OBS

1. In OBS, add a **Browser** source.
2. Tick **Local file** and select the tracker file. Its exact path is shown in the Settings window:
   - quick way: `tracker\index.html` in this folder,
   - built app: `dist\AC Bug Tracker\_internal\tracker\index.html`.
3. Set the size you want (e.g. 800 × 1000), then **crop** it to keep only what you want on stream (usually the counter and the grid).

The tracker opens directly on **City Folk — Bugs** and checks boxes by itself. It also still works with the mouse (through OBS: right-click the source → **Interact**).

The tracker is the same one as the [Animal Crossing Trackers](https://github.com/hey-Ed/Animal-Crossing-Trackers) project, so sounds, counter, Multiplayer (co-op / race) and Google Sheet sync work exactly the same way.

---

## Everyday use

1. Start OBS and its **Virtual Camera**.
2. Make sure AC Bug Tracker is running (icon next to the clock). Tip: enable **Lancer avec Windows** (Start with Windows) so you never have to think about it.
3. Play. Boxes get checked by themselves.

**Tray icon menu** (right-click):

| Item | What it does |
|---|---|
| Paramètres | Settings: camera, start with Windows, tracker path |
| Remettre le tracker à zéro | Resets the tracker in OBS (no confirmation popup) |
| Ouvrir le tracker dans le navigateur | Opens the tracker in your browser (works too) |
| Lancer avec Windows | Starts the tool automatically with Windows |
| Quitter | Quits |

Hover the icon to see the status: *actif (12/64)* (running), *caméra sans image* (Virtual Camera not started)…

> **Note:** the interface is currently in French. An English version is planned.

**Files created next to the app:**

| File / folder | Content |
|---|---|
| `settings.json` | Your camera choice |
| `debug\` | One image per analysed bubble, with its result. Useful to report a problem or to create packs |
| `app.log`, `crash.log` | Logs, to send if something goes wrong |

---

## Packs

A **pack** is the set of fingerprints the tool compares bubbles against, for **one game, one language and one category** (bugs or fish). Packs are plain folders: adding support for a new game or language is just a matter of adding a folder.

Included:

| Pack | Game | Language | Category | Content |
|---|---|---|---|---|
| `city-folk_ja_bugs` | City Folk (`cf`) | Japanese | Bugs | 64/64 bugs + messages to ignore, 2 runs |

### Installing a pack

1. Copy the pack folder into the **`packs`** folder:
   - quick way: `packs\` in this folder,
   - built app: create a `packs` folder **next to** `AC Bug Tracker.exe` and put it there.
2. Restart AC Bug Tracker (tray icon → Quitter, then launch it again).

All packs found are loaded. The log (`app.log`) lists them at startup.

### What is inside a pack

```
packs/
└── city-folk_ja_bugs/
    ├── pack.json          ← description of the pack
    ├── names_ja.json      ← (optional) Japanese name → tracker name, for reference
    └── references/
        ├── Moth__run1_ep029_01.png
        ├── Moth__run2_ep078_01.png
        ├── _axe_broke__run1_ep022_01.png
        └── ...
```

**`pack.json`**

```json
{
  "name": "Animal Crossing: City Folk - Japanese - Bugs",
  "game": "cf",
  "category": "bugs",
  "language": "ja",
  "version": "1.0",
  "author": "heyEd__",
  "description": "..."
}
```

- `game` and `category` must match the tracker's values (`cf`, `ww`, `nl`… / `bugs`, `fish`).
- Each image in `references/` is the fingerprint of one message. Its name is `<label>__<anything>.png`:
  - `<label>` is **exactly the name used by the tracker** (`Common butterfly`, `Golden stag`…), or
  - starts with **`_`** for a message to **ignore** (`_axe_broke`, `_full_pockets`…). Ignore labels make the tool more robust: when a bubble looks more like one of them than like a bug, it is ignored right away.
- Several fingerprints per message are welcome (two different runs, a bubble caught while closing…): the tool uses the best match.

### Creating your own pack

You need images of each catch message. The easiest source is your own runs:

1. **Collect images.** Do a run with AC Bug Tracker running. Every analysed bubble is saved in `debug\<date>\`, named with the tool's best guess. (For an old recording, `tools\Extract catches.bat` extracts every bubble from a video file — slow, but it works.)
2. **Sort them.** Create a folder with one sub-folder per message, named exactly like the tracker (or `_something` for messages to ignore), and put the matching images inside:
   ```
   my_sorted_images/
   ├── Common butterfly/
   ├── Yellow butterfly/
   ├── ...
   ├── _axe_broke/
   └── _full_pockets/
   ```
   For bugs whose message uses two bubbles, both bubbles can go in the same folder.
3. **Build the pack:**
   ```
   python tools/make_pack.py my_sorted_images city-folk_en_bugs --game cf --category bugs --language en --author YourName
   ```
   The pack is created in `packs\city-folk_en_bugs\` (run it again to add more images).
4. Restart AC Bug Tracker and test it on a run.

### Sharing a pack

Packs are what make this project useful for everyone, so contributions are very welcome:

1. Zip your pack folder (`packs\<your_pack>`).
2. Send it (Discord, or open an issue / pull request on this repository) with:
   - the game, region/language and category,
   - how many runs it was built from,
   - any issue you noticed.

It will be added to the repository and to the next release.

---

## Troubleshooting

**Settings: no image in the preview**
→ The OBS Virtual Camera is not started, or another camera is selected.

**The bubble is not framed in green in the preview**
→ Your bubble border may have unusual colours (very strong colour correction, wrong colour range). Please send a screenshot of the full game frame with a bubble.

**A bug was not checked**
→ Look in `debug\<date>\`: you'll find the image of that bubble and its score. Send it along with `app.log`. Adding it to the pack usually fixes it for good.

**A box was checked by mistake**
→ Uncheck it (OBS: right-click the source → Interact), then send the image from `debug\` and `app.log`.

**The app does not start / closes immediately**
→ Send `app.log` and `crash.log`. If the tool is already running (tray icon), a second launch closes itself: this is normal.

**Windows/antivirus warning on the built app**
→ The `.exe` is built on your own PC and is not signed. You can add the `dist\AC Bug Tracker` folder to your antivirus exclusions.

---

## Roadmap

- [x] City Folk — Japanese — Bugs
- [x] Runs in the background, tracker as an OBS Browser source
- [ ] English interface
- [ ] Built-in "learning mode": label unknown bubbles directly in the app to create a pack without any script
- [ ] City Folk — Fish (Golden Rod)
- [ ] Other games of the series (Wild World, New Leaf, Dōbutsu no Mori+…) — they all use the same kind of catch bubble
- [ ] Other languages (packs made by the community)

---

## Credits

- Created by **heyEd__** — [Twitch](https://twitch.tv/heyEd__) · [X](https://x.com/heyed__) · [aidegare.fr](https://aidegare.fr)
- Tracker: [Animal Crossing Trackers](https://github.com/hey-Ed/Animal-Crossing-Trackers)
- Thanks to the City Folk Golden Net runners whose VODs were used to test the tool on other setups.
