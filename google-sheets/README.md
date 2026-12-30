# Google Sheets connector (beta)

Lets AC Bug Tracker check the boxes of **your own Google Sheet** when you catch a bug, so you can keep the checklist you already use (any layout, any language, any nicknames).

It works with any sheet that uses real **checkboxes** (cells that are TRUE / FALSE).

> [!NOTE]
> The screenshots below come from the **French** version of Google Sheets. The French label is given in *(italics)* after each English one, so you can follow along in either language.

## 1. Install the script in your sheet (once)

1. Open your sheet, then **Extensions → Apps Script** *(Extensions → Apps Script)*.

   <img src="docs/01-extensions-apps-script.png" alt="Extensions menu, Apps Script" width="336">

2. In the **Files** list *(Fichiers)* on the left, click **+ → Script** to add a new file, and name it `ACBugTracker`.
   Select everything in this new file, delete it, paste the whole content of [`Code.gs`](Code.gs), then click **Save** *(Enregistrer)*.

   <img src="docs/02-new-script-file.png" alt="Files list, + button, Script" width="307">

   > **Don't delete or edit the other files** if your sheet already has some (like the two files above): they run your sheet's own features.
   > The AC Bug Tracker file is made to live next to them: all its names start with `acbt`, and its menu doesn't replace yours.

3. **Add the menu:** at the top of the editor, in the function list next to **Run** *(Exécuter)*, pick **`acbtInstall`**, then click **Run**.

   <img src="docs/03-run-acbtinstall.png" alt="acbtInstall selected next to the Run button" width="414">

   Google asks for authorisation: click **Review permissions** *(Examiner les autorisations)*, choose your account, then **Advanced → Go to … (unsafe)** *(Paramètres avancés → Accéder à … (non sécurisé))* and **Allow** *(Autoriser)*. It's your own script: Google shows this warning for any script it hasn't reviewed.
   This adds the **AC Bug Tracker** menu to your sheet. You only do it once.

4. Click **Deploy → New deployment** *(Déployer → Nouveau déploiement)*.

   <img src="docs/04-deploy-menu.png" alt="Deploy menu, New deployment" width="228">

5. Click the gear next to **Select type** *(Sélectionnez le type)* and choose **Web app** *(Application Web)*.

   <img src="docs/05-select-web-app.png" alt="Select type, Web app" width="415">

6. Set **Execute as** *(Exécuter en tant que)* to **Me** *(Moi)*, and **Who has access** *(Qui a accès)* to **Anyone** *(Tout le monde)*, then click **Deploy** *(Déployer)*. If Google asks for authorisation again, accept the same way as in step 3.

   <img src="docs/06-deploy-settings.png" alt="New deployment settings: Execute as Me, Who has access Anyone" width="600">

7. Copy the **Web app URL** *(URL de l'application Web)*: it starts with `https://script.google.com/macros/s/` and ends with `/exec`.

   <img src="docs/07-web-app-url.png" alt="Web app URL and Copy button" width="600">

> [!WARNING]
> Keep this address private: anyone who has it could check boxes in your sheet (and nothing else).

## 2. Link each bug to its checkbox (once)

1. Reload your sheet: a new **AC Bug Tracker** menu appears next to **Help** *(Aide)* (it can take a few seconds). Open **AC Bug Tracker → Setup**.

   <img src="docs/08-sheet-menu.png" alt="AC Bug Tracker menu in the sheet" width="354">

2. Pick the tab you use for City Folk bugs in the list at the top of the panel, and click **Auto-detect on this tab**.

   <img src="docs/09-setup-panel.png" alt="Setup panel: tab list and Auto-detect button" width="284">

   The script reads the name written next to each checkbox: English, Japanese, common short names and nicknames, even with a number or a note around it like `01 Moth` or `Flea ;_;`. Boxes it can't recognise are listed with the text it read: click a cell to jump to it.

   | Colour | Meaning | What to do |
   |---|---|---|
   | Green — OK | Official name found | Nothing |
   | Orange — to check | Short name or nickname | Click **Show** to see the box, then **Confirm** (or **Confirm all orange**) |
   | Red — ambiguous | The text could be several bugs | Fix it by hand (below) |
   | Grey — not linked | Nothing recognised (custom names, icons only…) | Fix it by hand (below) |

   <img src="docs/10-review-list.png" alt="List of bugs to check, with Show, Link selected box(es), Confirm and Clear buttons" width="296">

3. **To link a bug by hand:** select its checkbox in the sheet (Ctrl+click to select several, e.g. if your sheet has two lists), then click **Link selected box(es)** next to the bug.
4. **Shortcut:** if your list is in the game's order, select all 64 checkboxes and click **Column by column** or **Row by row**. Lines whose name doesn't match the expected bug are shown in red.
5. When every bug is green (*64 OK*), click **Validate setup**. Until then, nothing is ever checked.

   <img src="docs/11-validate-setup.png" alt="64 OK, Validate setup button" width="291">

## 3. Connect AC Bug Tracker

1. In AC Bug Tracker, open **Settings**.
2. Paste the Web app URL in **Google Sheet**, click **Test**: it should say *Connected to "…", tab "…" (64/64 bugs linked)*.

   <img src="docs/12-app-settings.png" alt="Google Sheet section of the Settings window, connection test OK" width="513">

3. Click **OK**.

From now on, every catch checks the box in your sheet (about 1–2 seconds later). Clicking a bug by hand in the tracker checks it in your sheet too: handy to test your setup without playing.

> [!TIP]
> If you only want your sheet, use the **OBS version** without adding the tracker to OBS: the tool runs in the background and checks your sheet. Capture your sheet on stream like you did before.

## Good to know

- **No AC Bug Tracker menu?** Make sure you ran **`acbtInstall`** once (step 1.3), then reload the sheet. Running it again is harmless.
- The script only **checks** boxes, never unchecks them. Reset your sheet as usual between runs.
- A bug linked to two boxes (two lists in the same tab) checks both.
- **AC Bug Tracker → Connection status** shows the last catches received, which helps if a box doesn't get checked.
- If you update the `ACBugTracker` file later, use **Deploy → Manage deployments → Edit → New version** *(Déployer → Gérer les déploiements → Modifier → Nouvelle version)*, so the same URL keeps working.
