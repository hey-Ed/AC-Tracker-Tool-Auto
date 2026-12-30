# Google Sheets connector (beta)

Lets AC Bug Tracker check the boxes of **your own Google Sheet** when you catch a bug, so you can keep the checklist you already use (any layout, any language, any nicknames).

It works with any sheet that uses real **checkboxes** (cells that are TRUE / FALSE).

## 1. Install the script in your sheet (once)

1. Open your sheet, then **Extensions → Apps Script**.
2. In the **Files** list on the left, click **+ → Script** to add a new file, and name it `ACBugTracker`.
   Select everything in this new file, delete it, paste the whole content of [`Code.gs`](Code.gs), then click **Save**.
   > **Don't delete or edit the other files** if your sheet already has some (`Code.gs`, `Macros.gs`…): they run your sheet's own features.
   > The AC Bug Tracker file is made to live next to them: all its names start with `acbt`, and its menu doesn't replace yours.
3. **Add the menu:** at the top of the editor, in the function list next to **Run**, pick **`acbtInstall`**, then click **Run**.
   Google asks for authorisation: click **Review permissions**, choose your account, then **Advanced → Go to … (unsafe)** and **Allow** (it's your own script).
   This adds the **AC Bug Tracker** menu to your sheet. You only do it once.
4. Click **Deploy → New deployment**.
   - Click the gear next to *Select type* and choose **Web app**.
   - *Execute as*: **Me**. *Who has access*: **Anyone**.
   - Click **Deploy** (if Google asks for authorisation again, accept the same way).
5. Copy the **Web app URL** (it ends with `/exec`).

> Keep this address private: anyone who has it could check boxes in your sheet (and nothing else).

## 2. Link each bug to its checkbox (once)

1. Reload your sheet: a new **AC Bug Tracker** menu appears next to **Help** (it can take a few seconds). Open **AC Bug Tracker → Setup**.
2. Pick the tab you use for City Folk bugs in the list at the top of the panel, and click **Auto-detect on this tab**.
   The script reads the name written next to each checkbox (English, Japanese, common short names and nicknames, even with a number or a note around it like `01 Moth` or `Flea ;_;`). Boxes it can't recognise are listed with the text it read: click a cell to jump to it.

   | Colour | Meaning | What to do |
   |---|---|---|
   | Green — OK | Official name found | Nothing |
   | Orange — to check | Short name or nickname | Click **Show** to see the box, then **Confirm** (or **Confirm all orange**) |
   | Red — ambiguous | The text could be several bugs | Fix it by hand (below) |
   | Grey — not linked | Nothing recognised (custom names, icons only…) | Fix it by hand (below) |

3. **To link a bug by hand:** select its checkbox in the sheet (Ctrl+click to select several, e.g. if your sheet has two lists), then click **Link selected box(es)** next to the bug.
4. **Shortcut:** if your list is in the game's order, select all 64 checkboxes and click **Column by column** or **Row by row**. Lines whose name doesn't match the expected bug are shown in red.
5. When every bug is green, click **Validate setup**. Until then, nothing is ever checked.

## 3. Connect AC Bug Tracker

1. In AC Bug Tracker, open **Settings**.
2. Paste the Web app URL in **Google Sheet**, click **Test**: it should say *Connected to "…", tab "…" (64/64 bugs linked)*.
3. Click **OK**.

From now on, every catch checks the box in your sheet (about 1–2 seconds later), in addition to the tracker.

## Good to know

- **No AC Bug Tracker menu?** Make sure you ran **`acbtInstall`** once (step 1.3), then reload the sheet. Running it again is harmless.

- The script only **checks** boxes, never unchecks them. Reset your sheet as usual between runs.
- A bug linked to two boxes (two lists in the same tab) checks both.
- **AC Bug Tracker → Connection status** shows the last catches received, which helps if a box doesn't get checked.
- If you update the `ACBugTracker` file later, use **Deploy → Manage deployments → Edit → New version**, so the same URL keeps working.
