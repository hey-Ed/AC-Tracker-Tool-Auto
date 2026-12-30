# AC Bug Tracker

<p align="center"><img src="docs/header.jpg" alt="AC Bug Tracker during a City Folk Golden Net run" width="900"></p>

**Automatic bug tracker for Animal Crossing: City Folk speedruns (Golden Net).**
Catch a bug, and it gets checked on your tracker by itself. No more clicking during runs.

> [!IMPORTANT]
> **For now, automatic detection only works for Animal Crossing: City Folk — Japanese version — Bugs (Golden Net).**
> The tracker included with the tool is therefore limited to *City Folk — Bugs*. Fish (Golden Rod) and the other games of the series will be added one by one, as their automatic detection gets supported.

---

## Contents

- [How it works](#how-it-works)
- [Two versions](#two-versions)
- [Download](#download)
- [Before you start: OBS Virtual Camera](#before-you-start-obs-virtual-camera)
- [Tutorial: Classic version](#tutorial-classic-version)
- [Tutorial: OBS version](#tutorial-obs-version)
- [Optional: check your own Google Sheet](#optional-check-your-own-google-sheet)
- [Troubleshooting](#troubleshooting)
- [Run from source](#run-from-source)
- [Roadmap](#roadmap)
- [Credits](#credits)

---

## How it works

Every time you catch a bug, the game shows a yellow bubble with a message that is unique to that bug (「ヤママユガを 捕まえた！ 美しいのか コワイのか？」…).

AC Bug Tracker watches your game through the **OBS Virtual Camera** and:

1. finds the bubble thanks to its golden yellow border,
2. takes a "fingerprint" of the text (only the dark text pixels: the background, lighting and your capture settings don't matter),
3. compares it to the fingerprints of all 64 bug messages (image matching, no OCR: fast and reliable),
4. checks the right box on the tracker, and, if you want, [in your own Google Sheet](#optional-check-your-own-google-sheet) too.

<p align="center"><img src="docs/demo.gif" alt="A bug is caught and checked automatically on the tracker" width="800"></p>

Messages that are not catches (axe broke, bee sting, full pockets, cockroaches, golden net…) are recognised too, and ignored.

It has been tested on full runs with **no missed bug and no false positive**, and on VODs from several runners with different capture cards and layouts.

The tool only *reads* the OBS Virtual Camera. It never touches your game, OBS or your capture card.

---

## Two versions

| | **Classic** | **OBS** |
|---|---|---|
| What you see | A window with the tracker | Nothing: an icon next to the Windows clock |
| Tracker on stream | Window capture in OBS, then crop | OBS Browser source (no window to keep open) |
| Best for | Trying the tool, or if you want the tracker on your screen | Streaming with a clean setup |

Both use the same recognition and the same tracker. Use **one at a time** (a second one closes itself).

> [!TIP]
> **For your first run, use the Classic version.** The tracker is right in front of you, so you can see each bug get checked, and simply click an icon by hand if a detection ever goes wrong. Once you trust the tool, switch to the OBS version for a cleaner setup.

---

## Download

Go to the [**Releases**](../../releases) page and download the version you want:

- `AC-Bug-Tracker-vX.X.X.zip` → **Classic** version
- `AC-Bug-Tracker-OBS-vX.X.X.zip` → **OBS** version

Unzip it anywhere (for example in `Documents`). Keep the whole folder together.

> **Windows SmartScreen / antivirus warning:** the app is not signed, so Windows may show "Windows protected your PC". Click **More info → Run anyway**. You can also add the folder to your antivirus exclusions.

---

## Before you start: OBS Virtual Camera

Both versions read your game from the **OBS Virtual Camera**.

1. In OBS, make sure the scene that shows your game is active.
2. In the **Controls** panel (bottom right), click **Start Virtual Camera**.

<p align="center"><img src="docs/start-virtual-camera.png" alt="Start Virtual Camera button in OBS" width="360"></p>

Tips:
- The Virtual Camera sends what OBS shows (your whole layout). That's fine: the tool finds the bubble wherever it is.
- If you prefer, you can make the Virtual Camera output only your game: click the gear next to **Start Virtual Camera** and choose a **Source** or a dedicated **Scene**.
- The Virtual Camera must be started **every time** you use the tool. To start it automatically, add `--startvirtualcam` at the end of the **Target** field of your OBS shortcut.

---

## Tutorial: Classic version

### 1. First launch

1. Start the OBS Virtual Camera (see above).
2. Open the `AC Bug Tracker` folder and double-click **`AC Bug Tracker.exe`**.
3. The tracker window opens, with the **Settings** window on top:
   - select **OBS Virtual Camera** in the list (selected by default),
   - check that the preview shows your game,
   - catch a bug: its yellow capture bubble should get a **green frame** (villager bubbles are white and aren't detected — that's normal),
   - click **OK**.

   <p align="center"><img src="docs/settings.png" alt="Settings window: the bubble is framed in green" width="420"></p>

   *(Screenshot from the OBS version: the Classic version only shows the Camera part.)*

4. The tracker opens on **City Folk — Bugs**. The badge at the bottom left says **Autocheck: connected**.

   <p align="center"><img src="docs/classic-window.png" alt="Classic version: the tracker window" width="560"></p>

That's it: play, and bugs get checked automatically.

### 2. Everyday use

1. Start the OBS Virtual Camera.
2. Launch `AC Bug Tracker.exe`: it remembers your camera and starts right away.
3. Use the tracker as usual: **Reset** between runs, click a box to fix it by hand if ever needed.

To change the camera: **gear button** at the top right of the window.

The gear button and the status badge disappear when your mouse is not over the window, so they won't show on stream.

### 3. Show it on stream (optional)

1. In OBS, add a **Window Capture** source and select the **AC Bug Tracker** window.
2. Crop it (hold **Alt** while dragging the edges) to keep what you want, usually the counter and the grid.

---

## Tutorial: OBS version

### 1. First launch

1. Start the OBS Virtual Camera (see above).
2. Open the `AC Bug Tracker OBS` folder and double-click **`AC Bug Tracker OBS.exe`**.
3. The **Settings** window opens:
   - select **OBS Virtual Camera** in the list,
   - check the preview and the **green frame** around a bubble,
   - (optional) tick **Start AC Bug Tracker with Windows**,
   - note the **tracker file path** shown at the bottom,
   - click **OK**.

   <p align="center"><img src="docs/settings.png" alt="Settings window of the OBS version" width="420"></p>
4. The window closes. The tool now runs in the background: look for its icon next to the Windows clock (it may be hidden behind the **^** arrow).

### 2. Add the tracker to OBS

1. In OBS, add a **Browser** source (name it e.g. *Bug Tracker*).
2. Point it to the tracker file, **`tracker\index.html`** inside the `AC Bug Tracker OBS` folder (the exact path is shown in Settings). Either:
   - tick **Local file** and click **Browse** to select it, or
   - leave **Local file** unticked and paste the full path in the **URL** field.
3. Use these **recommended settings** for a clean display:

   | Setting | Value |
   |---|---|
   | Width | **1080** |
   | Height | **1920** |
   | Control audio via OBS | unticked |
   | Use custom frame rate | unticked |
   | **Custom CSS** | **empty** (delete everything in it) |
   | Shutdown source when not visible | unticked |
   | Refresh browser when scene becomes active | unticked |

   > About **Custom CSS**: by default, OBS fills it with `body { background-color: rgba(0, 0, 0, 0); ... }`, which makes the tracker background **transparent**. Emptying it gives the tracker its normal dark background. If you'd rather have the icons float directly over your layout, keep it.

4. Click **OK**.
5. Right-click the source → **Filters** → under **Effect Filters**, click **+** → **Crop/Pad**, and use these values to keep only the counter and the grid:

   | Crop/Pad | Value |
   |---|---|
   | Relative | ticked |
   | Left | **198** |
   | Top | **183** |
   | Right | **197** |
   | Bottom | **958** |

6. Resize and place the source in your scene as you like.

Result:

<p align="center"><img src="docs/obs-tracker-result.png" alt="Tracker in OBS with the recommended settings" width="290"></p>

The tracker opens directly on **City Folk — Bugs** and checks boxes by itself.

### 3. Everyday use

1. Start OBS and the **Virtual Camera**.
2. Make sure the tool is running (icon next to the clock). With **Start with Windows** enabled, it always is.
3. Before a run, reset the tracker: right-click the icon → **Reset tracker**.

**Tray icon menu** (right-click the icon):

<p align="center"><img src="docs/tray-menu.png" alt="Tray icon menu" width="260"></p>

| Item | What it does |
|---|---|
| Settings | Camera, Google Sheet, start with Windows, tracker path |
| Reset tracker | Clears the tracker in OBS (no confirmation) |
| Open tracker in browser | Opens the tracker in your browser too (it gets checked as well) |
| Start with Windows | Launches the tool automatically when Windows starts |
| Quit | Stops the tool |

Hover the icon to see the status: *running (12/64)*, *no image (is the OBS Virtual Camera started?)*…

To click a box by hand in OBS: right-click the Browser source → **Interact**.

---

## Optional: check your own Google Sheet

> [!NOTE]
> **Full step-by-step guide, with screenshots: [google-sheets/README.md](google-sheets/README.md).**

Already using your own checklist in Google Sheets? AC Bug Tracker can check its boxes for you, so you can keep the tool you're used to.

> [!TIP]
> **With this option, the OBS version is strongly recommended.** Your sheet already plays the tracker's role, so showing the tracker included with the app would just duplicate it. Use the **OBS version** and simply skip [Add the tracker to OBS](#2-add-the-tracker-to-obs): the tool runs in the background (icon next to the clock) and checks your sheet. Capture your sheet on stream exactly like you did before.

- **Any layout, any language:** English, Japanese, short names and nicknames ("Red guy", "Long Loc.", "Flea ;_;"…), names in any order, icons next to the names, several lists on one tab.
- **Safe:** nothing is checked until you have reviewed and validated the link between each bug and its checkbox. The tool only ever **checks** boxes, never unchecks them.
- **Your sheet stays yours:** a small script is added to your sheet, next to any script it already has, without changing them.

Setup takes about 5 minutes, once:

1. **Add the script to your sheet:** **Extensions → Apps Script → + → Script**, paste [`google-sheets/Code.gs`](google-sheets/Code.gs), save. Don't touch the other files if there are some. Then run **`acbtInstall`** once to add the menu.
2. **Deploy it as a Web app** (*Execute as: Me*, *Who has access: Anyone*) and copy its address (it ends with `/exec`).
3. **Link the bugs:** reload your sheet, open the new **AC Bug Tracker → Setup** menu, pick your City Folk bug tab, click **Auto-detect**, check what's orange, then **Validate setup**.
4. **Connect the tool:** in AC Bug Tracker's **Settings**, paste the address in **Google Sheet**, click **Test**, then **OK**.

Once connected, every catch checks the box in your sheet about 1–2 seconds later. Reset your sheet as usual between runs.

> [!WARNING]
> Keep the Web app address private: anyone who has it could check boxes in your sheet (and nothing else).

---

## Troubleshooting

**The preview shows no image**
The OBS Virtual Camera is not started, or another camera is selected in Settings.

**The preview shows my game, but bubbles get no green frame**
Your bubble border may have unusual colours (very strong colour correction, wrong colour range). Open an issue with a screenshot of the full frame with a bubble.

**A bug was not checked / a box was checked by mistake**
Fix it by hand, then look in the `debug` folder next to the app: there is one image per bubble analysed, with its score. Open an issue with that image and the `app.log` file.

**Google Sheet: the Test button says the setup is not validated**
Open your sheet → **AC Bug Tracker → Setup**, fix what's not green, then click **Validate setup**.

**Google Sheet: the Test button says "No answer from the script"**
The script is not deployed as a Web app with access **Anyone**, or the address is not the one ending with `/exec`. If you changed the script, publish a new version: **Deploy → Manage deployments → Edit → New version**.

**Google Sheet: a catch was not checked in my sheet**
In your sheet, **AC Bug Tracker → Connection status** shows the last catches received. If the bug is there but the box isn't checked, its link is wrong: fix it in **Setup** and validate again.

**Classic version: the tracker lost my progress**
Progress is saved in the `webdata` folder next to the app. Don't delete it between sessions.

**OBS version: the tracker background is transparent**
That's OBS's default for Browser sources: empty the **Custom CSS** field in the source properties (see [Add the tracker to OBS](#2-add-the-tracker-to-obs)).

**OBS version: the tracker in OBS doesn't react**
Check that the tool is running (icon next to the clock), then right-click the Browser source → **Refresh**.

**The app doesn't start or closes immediately**
If the tool is already running (window or icon), a second launch closes itself: this is normal. Otherwise, open an issue with `app.log` and `crash.log` (next to the app).

**Files created next to the app**

| File / folder | Content |
|---|---|
| `settings.json` | Your camera choice and Google Sheet address |
| `debug\` | One image per analysed bubble, with the result |
| `webdata\` | Tracker progress (Classic version) |
| `app.log`, `crash.log` | Logs |

---

## Run from source

For developers, or if you prefer not to use the `.exe`:

1. Install **Python 3.10+** from https://www.python.org/downloads/ (tick **Add python.exe to PATH**).
2. Download this repository (green **Code** button → **Download ZIP**) and unzip it.
3. Double-click:
   - **`Start AC Bug Tracker.bat`** for the Classic version,
   - **`Start AC Bug Tracker OBS.bat`** for the OBS version.

   The first launch installs the dependencies (about a minute).

To build the `.exe` files yourself: double-click **`build.bat`** (apps end up in `dist\`). When a release is published on GitHub, both versions are built and attached to it automatically (GitHub Actions).

---

## Roadmap

- [x] City Folk — Japanese — Bugs (the only one detected automatically for now)
- [x] Classic version and OBS version
- [x] Check your own Google Sheet
- [ ] City Folk — Fish (Golden Rod)
- [ ] Other games of the series (Wild World, New Leaf, Dōbutsu no Mori+…)
- [ ] Other languages

---

## Credits

- Created by **heyEd__** — [Twitch](https://twitch.tv/heyEd__) · [X](https://x.com/heyed__) · [aidegare.fr](https://aidegare.fr)
- Tracker: [Animal Crossing Trackers](https://github.com/hey-Ed/Animal-Crossing-Trackers)
- Thanks to the City Folk Golden Net runners whose VODs helped test the tool on other setups.
