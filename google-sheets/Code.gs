/**
 * AC Bug Tracker — Google Sheets connector
 * ========================================
 * Lets AC Bug Tracker check the boxes of YOUR OWN Google Sheet when you catch a bug.
 *
 * Install (once):
 *   1. In your sheet: Extensions > Apps Script. Add a new script file (+ > Script), name it
 *      "ACBugTracker", replace its content with this whole file, save. Don't touch the other files:
 *      everything here is prefixed "acbt" and doesn't replace anything of your own scripts.
 *   2. At the top of the editor, pick "acbtInstall" in the function list, click Run and authorise.
 *      This adds the "AC Bug Tracker" menu to your sheet.
 *   3. Deploy > New deployment > type "Web app" > Execute as: Me, Who has access: Anyone > Deploy.
 *      Copy the Web app URL into AC Bug Tracker's Settings.
 *   4. Reload your sheet, then use the "AC Bug Tracker" menu > Setup to link each bug to its checkbox.
 *
 * (If your sheet's other scripts already have their own doGet / doPost web app, this file can't
 * share it: put AC Bug Tracker in a copy of the sheet without that web app.)
 *
 * Safety: this script only ever CHECKS boxes (never unchecks), only the ones you validated
 * in Setup, and ignores anything else.
 */

const ACBT_VERSION = "1.5";
const ACBT_ICON_BASE = "https://raw.githubusercontent.com/hey-Ed/AC-Tracker-Tool-Auto/main/tracker/icons/cf/bugs/";
const ACBT_PROP_DRAFT = "acbt_draft";       // associations being set up
const ACBT_PROP_FINAL = "acbt_validated";   // associations used during runs
const ACBT_PROP_LOG = "acbt_log";           // last catches received

const ACBT_BUGS = [
  {"en": "Common butterfly", "ja": "モンシロチョウ", "icon": "Common_Butterfly_CF_Icon.png", "aliases": ["common", "common bfly", "common b.fly"]},
  {"en": "Yellow butterfly", "ja": "モンキチョウ", "icon": "Yellow_Butterfly_CF_Icon.png", "aliases": ["yellow", "yellow bfly"]},
  {"en": "Tiger butterfly", "ja": "アゲハチョウ", "icon": "Tiger_Butterfly_CF_Icon.png", "aliases": ["tiger", "tiger bfly"]},
  {"en": "Peacock", "ja": "カラスアゲハ", "icon": "Peacock_CF_Icon.png", "aliases": ["peacock bfly", "peacock butterfly"]},
  {"en": "Monarch", "ja": "オオカバマダラ", "icon": "Monarch_CF_Icon.png", "aliases": ["monarch bfly", "monarch butterfly"]},
  {"en": "Emperor", "ja": "モルフォチョウ", "icon": "Emperor_CF_Icon.png", "aliases": ["emperor bfly", "emperor butterfly"]},
  {"en": "Agrias butterfly", "ja": "ミイロタテハ", "icon": "Agrias_Butterfly_CF_Icon.png", "aliases": ["agrias", "agrias bfly"]},
  {"en": "Raja Brooke", "ja": "アカエリアゲハ", "icon": "Raja_Brooke_CF_Icon.png", "aliases": ["raja", "raja brooke birdwing"]},
  {"en": "Birdwing", "ja": "アレクサンドラアゲハ", "icon": "Birdwing_CF_Icon.png", "aliases": ["alexandra", "alexandra birdwing", "queen alexandra"]},
  {"en": "Moth", "ja": "ガ", "icon": "Moth_CF_Icon.png", "aliases": []},
  {"en": "Oak silk moth", "ja": "ヤママユガ", "icon": "Oak_Silk_Moth_CF_Icon.png", "aliases": ["oak silk", "oak"]},
  {"en": "Honeybee", "ja": "ミツバチ", "icon": "Honeybee_CF_Icon.png", "aliases": ["honey bee", "honey"]},
  {"en": "Bee", "ja": "ハチ", "icon": "Bee_CF_Icon.png", "aliases": ["wasp", "wasps"]},
  {"en": "Long locust", "ja": "ショウリョウバッタ", "icon": "Long_Locust_CF_Icon.png", "aliases": ["long", "long guy"]},
  {"en": "Migratory locust", "ja": "トノサマバッタ", "icon": "Migratory_Locust_CF_Icon.png", "aliases": ["migratory"]},
  {"en": "Mantis", "ja": "カマキリ", "icon": "Mantis_CF_Icon.png", "aliases": []},
  {"en": "Orchid mantis", "ja": "ハナカマキリ", "icon": "Orchid_Mantis_CF_Icon.png", "aliases": ["orchid"]},
  {"en": "Brown cicada", "ja": "アブラゼミ", "icon": "Brown_Cicada_CF_Icon.png", "aliases": ["brown"]},
  {"en": "Robust cicada", "ja": "ミンミンゼミ", "icon": "Robust_Cicada_CF_Icon.png", "aliases": ["robust"]},
  {"en": "Walker cicada", "ja": "ツクツクホウシ", "icon": "Walker_Cicada_CF_Icon.png", "aliases": ["walker"]},
  {"en": "Evening cicada", "ja": "ヒグラシ", "icon": "Evening_Cicada_CF_Icon.png", "aliases": ["evening"]},
  {"en": "Lantern fly", "ja": "ビワハゴロモ", "icon": "Lantern_Fly_CF_Icon.png", "aliases": ["lantern"]},
  {"en": "Red dragonfly", "ja": "アキアカネ", "icon": "Red_Dragonfly_CF_Icon.png", "aliases": ["red", "red guy", "red dfly"]},
  {"en": "Darner dragonfly", "ja": "ギンヤンマ", "icon": "Darner_Dragonfly_CF_Icon.png", "aliases": ["darner", "darn"]},
  {"en": "Banded dragonfly", "ja": "オニヤンマ", "icon": "Banded_Dragonfly_CF_Icon.png", "aliases": ["banded"]},
  {"en": "Giant Petaltail", "ja": "テイオウムカシヤンマ", "icon": "Giant_Petaltail_CF_Icon.png", "aliases": ["petaltail", "petal", "petailtail", "giant petal", "giant"]},
  {"en": "Ant", "ja": "アリ", "icon": "Ant_CF_Icon.png", "aliases": []},
  {"en": "Pondskater", "ja": "アメンボ", "icon": "Pondskater_CF_Icon.png", "aliases": ["pond skater", "skating", "skater", "amenbo", "pond", "pondskate"]},
  {"en": "Diving beetle", "ja": "ゲンゴロウ", "icon": "Diving_Beetle_CF_Icon.png", "aliases": ["diving"]},
  {"en": "Snail", "ja": "カタツムリ", "icon": "Snail_CF_Icon.png", "aliases": []},
  {"en": "Cricket", "ja": "コオロギ", "icon": "Cricket_CF_Icon.png", "aliases": []},
  {"en": "Bell cricket", "ja": "スズムシ", "icon": "Bell_Cricket_CF_Icon.png", "aliases": ["bell"]},
  {"en": "Grasshopper", "ja": "キリギリス", "icon": "Grasshopper_CF_Icon.png", "aliases": ["grass", "grass guy", "grasshop"]},
  {"en": "Mole cricket", "ja": "オケラ", "icon": "Mole_Cricket_CF_Icon.png", "aliases": ["mole"]},
  {"en": "Walking leaf", "ja": "コノハムシ", "icon": "Walking_Leaf_CF_Icon.png", "aliases": ["leaf", "walking"]},
  {"en": "Walkingstick", "ja": "ナナフシ", "icon": "Walkingstick_CF_Icon.png", "aliases": ["stick", "walking stick", "walking"]},
  {"en": "Bagworm", "ja": "ミノムシ", "icon": "Bagworm_CF_Icon.png", "aliases": ["bag"]},
  {"en": "Ladybug", "ja": "テントウムシ", "icon": "Ladybug_CF_Icon.png", "aliases": ["ladybird"]},
  {"en": "Violin beetle", "ja": "バイオリンムシ", "icon": "Violin_Beetle_CF_Icon.png", "aliases": ["violin"]},
  {"en": "Longhorn beetle", "ja": "カミキリムシ", "icon": "Longhorn_Beetle_CF_Icon.png", "aliases": ["longhorn", "long"]},
  {"en": "Dung beetle", "ja": "フンコロガシ", "icon": "Dung_Beetle_CF_Icon.png", "aliases": ["dung"]},
  {"en": "Firefly", "ja": "ホタル", "icon": "Firefly_CF_Icon.png", "aliases": []},
  {"en": "Fruit beetle", "ja": "コガネムシ", "icon": "Fruit_Beetle_CF_Icon.png", "aliases": ["fruit"]},
  {"en": "Scarab beetle", "ja": "プラチナコガネ", "icon": "Scarab_Beetle_CF_Icon.png", "aliases": ["scarab"]},
  {"en": "Jewel beetle", "ja": "タマムシ", "icon": "Jewel_Beetle_CF_Icon.png", "aliases": ["jewel"]},
  {"en": "Miyama Stag Beetle", "ja": "ミヤマクワガタ", "icon": "Miyama_Stag_CF_Icon.png", "aliases": ["miyama", "miyama stag"]},
  {"en": "Saw Stag Beetle", "ja": "ノコギリクワガタ", "icon": "Saw_Stag_CF_Icon.png", "aliases": ["saw", "saw stag"]},
  {"en": "Giant beetle", "ja": "オオクワガタ", "icon": "Giant_Beetle_CF_Icon.png", "aliases": ["giant", "giant stag"]},
  {"en": "Rainbow stag", "ja": "ニジイロクワガタ", "icon": "Rainbow_Stag_CF_Icon.png", "aliases": ["rainbow"]},
  {"en": "Cyclommatus", "ja": "ホソアカクワガタ", "icon": "Cyclommatus_CF_Icon.png", "aliases": ["cyclo"]},
  {"en": "Golden stag", "ja": "オウゴンオニクワガタ", "icon": "Golden_Stag_CF_Icon.png", "aliases": ["golden"]},
  {"en": "Dynastid beetle", "ja": "カブトムシ", "icon": "Dynastid_Beetle_CF_Icon.png", "aliases": ["dynastid"]},
  {"en": "Atlas beetle", "ja": "コーカサスオオカブト", "icon": "Atlas_Beetle_CF_Icon.png", "aliases": ["atlas", "atalas"]},
  {"en": "Elephant beetle", "ja": "ゾウカブト", "icon": "Elephant_Beetle_CF_Icon.png", "aliases": ["elephant"]},
  {"en": "Hercules beetle", "ja": "ヘラクレスオオカブト", "icon": "Hercules_Beetle_CF_Icon.png", "aliases": ["hercules"]},
  {"en": "Goliath beetle", "ja": "ゴライアスハナムグリ", "icon": "Goliath_Beetle_CF_Icon.png", "aliases": ["goliath"]},
  {"en": "Flea", "ja": "ノミ", "icon": "Flea_CF_Icon.png", "aliases": ["fle", ";_;"]},
  {"en": "Pill bug", "ja": "ダンゴムシ", "icon": "Pill_Bug_CF_Icon.png", "aliases": ["pill", "pillbug"]},
  {"en": "Mosquito", "ja": "カ", "icon": "Mosquito_CF_Icon.png", "aliases": []},
  {"en": "Fly", "ja": "ハエ", "icon": "Fly_CF_Icon.png", "aliases": []},
  {"en": "Centipede", "ja": "ムカデ", "icon": "Centipede_CF_Icon.png", "aliases": []},
  {"en": "Spider", "ja": "クモ", "icon": "Spider_CF_Icon.png", "aliases": []},
  {"en": "Tarantula", "ja": "タランチュラ", "icon": "Tarantula_CF_Icon.png", "aliases": []},
  {"en": "Scorpion", "ja": "サソリ", "icon": "Scorpion_CF_Icon.png", "aliases": ["scropion", "scorpio"]}
];

// ─── Matching (pure functions, no Google APIs) ───────────────────────────────
function acbt_normalize_(text) {
  const raw = String(text == null ? "" : text).trim();
  if (raw === ";_;") return raw;            // a classic nickname for the Flea
  return raw.normalize("NFKC").toLowerCase()
    .replace(/b\.?fly\b/g, "butterfly")
    .replace(/[\s\.\-_'’!?・。、,:;()]/g, "");
}

function acbt_buildIndex_() {
  // normalized text -> [{en, level}]   level: "sure" (official/tracker name) or "check" (short name / nickname)
  const index = {};
  const add = (text, en, level) => {
    const k = acbt_normalize_(text);
    if (!k) return;
    (index[k] = index[k] || []);
    if (!index[k].some(x => x.en === en)) index[k].push({ en, level });
  };
  ACBT_BUGS.forEach(b => {
    add(b.en, b.en, "sure");
    add(b.ja, b.en, "sure");
    b.aliases.forEach(a => add(a, b.en, "check"));
  });
  return index;
}

function acbt_levenshtein_(a, b) {
  if (Math.abs(a.length - b.length) > 1) return 2;
  const d = Array.from({ length: a.length + 1 }, (_, i) => [i]);
  for (let j = 1; j <= b.length; j++) d[0][j] = j;
  for (let i = 1; i <= a.length; i++)
    for (let j = 1; j <= b.length; j++)
      d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
  return d[a.length][b.length];
}

/** What a piece of text next to a checkbox could be: [{en, level}] ("ambiguous" when several). */
function acbt_matchText_(text, index) {
  const k = acbt_normalize_(text);
  if (!k) return [];
  let found = index[k];
  if (!found && k.length >= 5) {
    // one typo allowed on longer names ("Scropion", "Atalas"...), never "sure"
    found = [];
    Object.keys(index).forEach(key => {
      if (key.length >= 5 && acbt_levenshtein_(k, key) <= 1)
        index[key].forEach(x => { if (!found.some(f => f.en === x.en)) found.push({ en: x.en, level: "check" }); });
    });
  }
  if (found && found.length) return found;
  // "Giant2", "01 Moth", "Moth (night)", "Flea ;_;"... : look for a known name inside the text
  const bare = k.replace(/^\d+|\d+$/g, "");
  if (bare && bare !== k && index[bare]) return index[bare].map(x => ({ en: x.en, level: "check" }));
  // latin text: whole words only ("Moth (night)" -> Moth, but not "papillon" -> Pill bug)
  const words = String(text).normalize("NFKC").toLowerCase().split(/[^\p{L}\p{N};]+/u).filter(Boolean).map(w => w.replace(/^\d+|\d+$/g, "")).filter(Boolean);
  let best = 0, hits = [];
  const take = (key) => {
    if (key.length < best) return;
    if (key.length > best) { best = key.length; hits = []; }
    index[key].forEach(x => { if (!hits.some(h => h.en === x.en)) hits.push({ en: x.en, level: "check" }); });
  };
  for (let i = 0; i < words.length; i++)
    for (let j = i + 1; j <= Math.min(words.length, i + 3); j++) {
      const key = words.slice(i, j).join("");
      if (key.length >= 3 && index[key]) take(key);
    }
  // Japanese text: a known name of 3+ characters inside it ("01 モンシロチョウ")
  if (!hits.length) Object.keys(index).forEach(key => {
    if (!/^[a-z0-9;]+$/.test(key) && key.length >= 3 && k.indexOf(key) >= 0) take(key);
  });
  return hits;
}

/** Text written next to the checkbox at (r, c): same row, a few cells to the right, else to the left. */
function acbt_labelFor_(values, checks, r, c) {
  const row = values[r] || [];
  // only real text counts: in-cell images (CellImage), numbers, dates and empty cells are skipped
  const isText = v => typeof v === "string" && v.trim() !== "" && !/^[\d\s.#]+$/.test(v);
  for (let dc = 1; dc <= 3; dc++) {
    if (checks[r] && checks[r][c + dc]) break;          // next checkbox reached
    if (isText(row[c + dc])) return String(row[c + dc]);
  }
  for (let dc = 1; dc <= 2; dc++) {
    if (c - dc < 0 || (checks[r] && checks[r][c - dc])) break;
    if (isText(row[c - dc])) return String(row[c - dc]);
  }
  return "";
}

/**
 * Auto-detection on one grid.
 * values: 2D array of cell values; checks: 2D array of booleans (true = checkbox cell).
 * Returns { byBug: {en: [{r, c, text, level}]}, unknown: [{r, c, text}] }
 */
function acbt_detect_(values, checks) {
  const index = acbt_buildIndex_();
  const byBug = {}, unknown = [];
  // 1st pass: what each checkbox could be
  const cand = {};
  for (let r = 0; r < checks.length; r++)
    for (let c = 0; c < (checks[r] || []).length; c++)
      if (checks[r][c]) { const text = acbt_labelFor_(values, checks, r, c); cand[r + "," + c] = { text, found: acbt_matchText_(text, index) }; }
  // 2nd pass: a name that fits several bugs ("Giant", "Walking") is settled by its neighbours,
  // when the box above/below (or left/right) is the bug just before/after it in the game
  const order = {}; ACBT_BUGS.forEach((b, i) => order[b.en] = i);
  const sure1 = (r, c) => { const x = cand[r + "," + c]; return x && x.found.length === 1 ? order[x.found[0].en] : null; };
  const near = (r, c) => {
    const out = [sure1(r - 1, c), sure1(r + 1, c)];
    for (let dc = 1; dc <= 4; dc++) { const l = sure1(r, c - dc); if (l !== null) { out.push(l); break; } }
    for (let dc = 1; dc <= 4; dc++) { const n = sure1(r, c + dc); if (n !== null) { out.push(n); break; } }
    return out.filter(v => v !== null);
  };
  Object.keys(cand).forEach(key => {
    const x = cand[key]; if (x.found.length < 2) return;
    const [r, c] = key.split(",").map(Number), nb = near(r, c);
    const scored = x.found.map(f => ({ f, s: nb.filter(i => Math.abs(i - order[f.en]) === 1).length }));
    const best = Math.max.apply(null, scored.map(y => y.s));
    const top = scored.filter(y => y.s === best);
    if (best > 0 && top.length === 1) x.found = [{ en: top[0].f.en, level: "check" }];
  });
  for (let r = 0; r < checks.length; r++) {
    for (let c = 0; c < (checks[r] || []).length; c++) {
      if (!checks[r][c]) continue;
      const text = cand[r + "," + c].text;
      const found = cand[r + "," + c].found;
      if (found.length === 1) {
        (byBug[found[0].en] = byBug[found[0].en] || []).push({ r, c, text, level: found[0].level });
      } else if (found.length > 1) {
        found.forEach(f => (byBug[f.en] = byBug[f.en] || []).push({ r, c, text, level: "ambiguous" }));
      } else {
        unknown.push({ r, c, text });
      }
    }
  }
  return { byBug, unknown };
}

/** Status of one bug in the setup list. */
function acbt_statusOf_(cells) {
  if (!cells || !cells.length) return "missing";
  if (cells.some(x => x.level === "ambiguous")) return "ambiguous";
  if (cells.every(x => x.level === "sure" || x.level === "manual")) return "sure";
  return "check";
}

/** Checkbox cells of a selection, in the chosen reading order. */
function acbt_orderCells_(cells, byColumns) {
  return cells.slice().sort((a, b) => byColumns ? (a.c - b.c || a.r - b.r) : (a.r - b.r || a.c - b.c));
}

// ─── Menu ────────────────────────────────────────────────────────────────────
function acbt_menu_() {
  SpreadsheetApp.getUi().createMenu("AC Bug Tracker")
    .addItem("Setup (link bugs to checkboxes)", "acbt_showSetup")
    .addItem("Connection status", "acbt_showStatus")
    .addToUi();
}

function acbt_showSetup() {
  const html = HtmlService.createHtmlOutput(ACBT_SIDEBAR_HTML).setTitle("AC Bug Tracker");
  SpreadsheetApp.getUi().showSidebar(html);
}

function acbt_showStatus() {
  const s = acbt_getState();
  const last = s.log.length ? s.log[s.log.length - 1] : null;
  SpreadsheetApp.getUi().alert("AC Bug Tracker",
    (s.validated ? "Setup validated: " + s.validatedCount + "/64 bugs linked." : "Setup not validated yet: AC Bug Tracker will not check anything.") +
    "\n\nLast catch received: " + (last ? last.when + " - " + last.name + " (" + last.result + ")" : "none yet") +
    "\n\nConnection address: Deploy > Manage deployments > Web app URL.",
    SpreadsheetApp.getUi().ButtonSet.OK);
}

// ─── Storage ─────────────────────────────────────────────────────────────────
function acbt_props_() { return PropertiesService.getDocumentProperties(); }
function acbt_load_(key, fallback) { try { return JSON.parse(acbt_props_().getProperty(key)) || fallback; } catch (e) { return fallback; } }
function acbt_save_(key, value) { acbt_props_().setProperty(key, JSON.stringify(value)); }

// draft = { sheet: "Tab name", bugs: { en: [{a1, text, level}] } }
function acbt_getState() {
  const draft = acbt_load_(ACBT_PROP_DRAFT, { sheet: "", bugs: {} });
  const final = acbt_load_(ACBT_PROP_FINAL, null);
  const bugs = ACBT_BUGS.map(b => {
    const cells = draft.bugs[b.en] || [];
    return { en: b.en, ja: b.ja, icon: ACBT_ICON_BASE + b.icon, cells: cells, status: acbt_statusOf_(cells) };
  });
  return {
    sheet: draft.sheet,
    activeSheet: SpreadsheetApp.getActiveSheet().getName(),
    bugs: bugs,
    unknownCount: draft.unknownCount || 0,
    unknownList: draft.unknownList || [],
    orderMismatches: draft.orderMismatches || 0,
    validated: !!final,
    validatedCount: final ? Object.keys(final.bugs).length : 0,
    log: acbt_load_(ACBT_PROP_LOG, []),
  };
}

// ─── Setup actions (called from the sidebar) ─────────────────────────────────
function acbt_checkboxGrid_(sheet) {
  const range = sheet.getDataRange();
  const values = range.getValues();
  const rules = range.getDataValidations();
  const checks = rules.map(row => row.map(rule =>
    !!rule && rule.getCriteriaType() === SpreadsheetApp.DataValidationCriteria.CHECKBOX));
  return { values, checks };
}

function acbt_a1_(sheet, r, c) { return sheet.getRange(r + 1, c + 1).getA1Notation(); }

function acbt_sheetByName_(name) {
  const sheet = name ? SpreadsheetApp.getActive().getSheetByName(name) : SpreadsheetApp.getActiveSheet();
  if (!sheet) throw new Error("Tab \"" + name + "\" not found.");
  return sheet;
}

/** Tabs of this file, with how many checkboxes each one has. */
function acbt_activeTabName() { return SpreadsheetApp.getActiveSheet().getName(); }

function acbt_listTabs() {
  return SpreadsheetApp.getActive().getSheets().map(sh => {
    let n = 0;
    try { acbt_checkboxGrid_(sh).checks.forEach(row => row.forEach(b => { if (b) n++; })); } catch (e) {}
    return { name: sh.getName(), checkboxes: n };
  });
}

function acbt_autoDetect(tabName) {
  const sheet = acbt_sheetByName_(tabName);
  const { values, checks } = acbt_checkboxGrid_(sheet);
  const res = acbt_detect_(values, checks);
  const bugs = {};
  Object.keys(res.byBug).forEach(en => {
    bugs[en] = res.byBug[en].map(x => ({ a1: acbt_a1_(sheet, x.r, x.c), text: x.text, level: x.level }));
  });
  const unknownList = res.unknown.slice(0, 15).map(x => ({ a1: acbt_a1_(sheet, x.r, x.c), text: String(x.text).slice(0, 40) }));
  acbt_save_(ACBT_PROP_DRAFT, { sheet: sheet.getName(), bugs: bugs, unknownCount: res.unknown.length, unknownList: unknownList });
  return acbt_getState();
}

function acbt_selectedCheckboxes_() {
  const sheet = SpreadsheetApp.getActiveSheet();
  const list = sheet.getActiveRangeList();
  const cells = [];
  if (!list) return { sheet, cells };
  list.getRanges().forEach(range => {
    const rules = range.getDataValidations();
    const r0 = range.getRow() - 1, c0 = range.getColumn() - 1;
    rules.forEach((row, i) => row.forEach((rule, j) => {
      if (rule && rule.getCriteriaType() === SpreadsheetApp.DataValidationCriteria.CHECKBOX)
        cells.push({ r: r0 + i, c: c0 + j });
    }));
  });
  return { sheet, cells };
}

function acbt_checkSameTab_(sheet) {
  const draft = acbt_load_(ACBT_PROP_DRAFT, { sheet: "" });
  if (draft.sheet && draft.sheet !== sheet.getName() && Object.keys(draft.bugs || {}).length)
    throw new Error("Your selection is on tab \"" + sheet.getName() + "\", but the setup is on tab \"" + draft.sheet + "\". Go back to that tab, or click Start over.");
}

function acbt_startDraftOn_(sheet) {
  const draft = acbt_load_(ACBT_PROP_DRAFT, { sheet: "", bugs: {} });
  if (draft.sheet !== sheet.getName()) return { sheet: sheet.getName(), bugs: {}, unknownCount: 0 };
  return draft;
}

/** Link the selected checkbox(es) to one bug (Ctrl+click to select several). */
function acbt_assignSelection(en) {
  const { sheet, cells } = acbt_selectedCheckboxes_();
  if (!cells.length) throw new Error("Select the checkbox cell(s) of this bug first.");
  acbt_checkSameTab_(sheet);
  const draft = acbt_startDraftOn_(sheet);
  const taken = new Set(cells.map(x => acbt_a1_(sheet, x.r, x.c)));
  // a checkbox belongs to one bug only
  Object.keys(draft.bugs).forEach(k => { draft.bugs[k] = draft.bugs[k].filter(x => !taken.has(x.a1)); });
  draft.bugs[en] = cells.map(x => ({ a1: acbt_a1_(sheet, x.r, x.c), text: "", level: "manual" }));
  acbt_save_(ACBT_PROP_DRAFT, draft);
  return acbt_getState();
}

/** Link the 64 selected checkboxes to the 64 bugs, in the game's order.
 *  The text next to each box is checked against the expected bug: if it clearly names
 *  ANOTHER bug, that line is flagged so the runner notices that the order differs. */
function acbt_assignInGameOrder(byColumns) {
  const { sheet, cells } = acbt_selectedCheckboxes_();
  if (cells.length !== ACBT_BUGS.length)
    throw new Error("Select exactly the 64 checkboxes (found " + cells.length + ").");
  const { values, checks } = acbt_checkboxGrid_(sheet);
  const index = acbt_buildIndex_();
  const ordered = acbt_orderCells_(cells, byColumns);
  const draft = { sheet: sheet.getName(), bugs: {}, unknownCount: 0 };
  let mismatches = 0;
  ACBT_BUGS.forEach((b, i) => {
    const { r, c } = ordered[i];
    const text = acbt_labelFor_(values, checks, r, c);
    const found = acbt_matchText_(text, index);
    let level = "check";
    if (found.some(f => f.en === b.en)) level = found.length === 1 && found[0].level === "sure" ? "sure" : "check";
    else if (found.length) { level = "ambiguous"; mismatches++; }
    draft.bugs[b.en] = [{ a1: acbt_a1_(sheet, r, c), text: text, level: level }];
  });
  draft.orderMismatches = mismatches;
  acbt_save_(ACBT_PROP_DRAFT, draft);
  return acbt_getState();
}

function acbt_confirmBug(en) {
  const draft = acbt_load_(ACBT_PROP_DRAFT, { sheet: "", bugs: {} });
  (draft.bugs[en] || []).forEach(x => { if (x.level !== "ambiguous") x.level = "manual"; });
  acbt_save_(ACBT_PROP_DRAFT, draft);
  return acbt_getState();
}

function acbt_confirmAll() {
  const draft = acbt_load_(ACBT_PROP_DRAFT, { sheet: "", bugs: {} });
  Object.keys(draft.bugs).forEach(en => draft.bugs[en].forEach(x => { if (x.level === "check") x.level = "manual"; }));
  acbt_save_(ACBT_PROP_DRAFT, draft);
  return acbt_getState();
}

function acbt_clearBug(en) {
  const draft = acbt_load_(ACBT_PROP_DRAFT, { sheet: "", bugs: {} });
  delete draft.bugs[en];
  acbt_save_(ACBT_PROP_DRAFT, draft);
  return acbt_getState();
}

function acbt_selectBug(en) {
  const draft = acbt_load_(ACBT_PROP_DRAFT, { sheet: "", bugs: {} });
  const cells = draft.bugs[en] || [];
  if (!cells.length) return;
  const sheet = SpreadsheetApp.getActive().getSheetByName(draft.sheet);
  sheet.activate();
  sheet.getRangeList(cells.map(x => x.a1)).activate();
}

function acbt_selectCell(a1) {
  const draft = acbt_load_(ACBT_PROP_DRAFT, { sheet: "" });
  const sheet = acbt_sheetByName_(draft.sheet);
  sheet.activate();
  sheet.getRange(a1).activate();
}

function acbt_resetSetup() {
  acbt_props_().deleteProperty(ACBT_PROP_DRAFT);
  acbt_props_().deleteProperty(ACBT_PROP_FINAL);
  return acbt_getState();
}

/** Final check, then the associations become active for runs. */
function acbt_validateSetup() {
  const s = acbt_getState();
  const problems = s.bugs.filter(b => b.status !== "sure").map(b => b.en + " (" + b.status + ")");
  if (problems.length) throw new Error("Still to fix: " + problems.join(", "));
  const seen = {};
  for (const b of s.bugs) for (const x of b.cells) {
    if (seen[x.a1]) throw new Error(x.a1 + " is linked to both " + seen[x.a1] + " and " + b.en + ".");
    seen[x.a1] = b.en;
  }
  const bugs = {};
  s.bugs.forEach(b => { bugs[b.en] = b.cells.map(x => x.a1); });
  acbt_save_(ACBT_PROP_FINAL, { sheet: s.sheet, bugs: bugs, when: new Date().toISOString() });
  return acbt_getState();
}

// ─── Web app: called by AC Bug Tracker ───────────────────────────────────────
function acbt_params_(e) {
  let p = (e && e.parameter) || {};
  try { if (e && e.postData && e.postData.contents) p = Object.assign({}, p, JSON.parse(e.postData.contents)); } catch (err) {}
  return p;
}

// ─── Entry points ────────────────────────────────────────────────────────────
// Google only recognises these special functions when they are written out plainly.
// The web app (doGet / doPost) answers AC Bug Tracker's requests.
function doGet(e) { return acbt_handle_(acbt_params_(e)); }
function doPost(e) { return acbt_handle_(acbt_params_(e)); }

// The "AC Bug Tracker" menu comes from an "on open" trigger created by acbtInstall (run it once
// from the editor). Unlike a function named onOpen, this trigger adds our menu without ever
// replacing a menu your sheet's other scripts already create.
function acbtInstall() {
  const ss = SpreadsheetApp.getActive();
  ScriptApp.getProjectTriggers()
    .filter(t => t.getHandlerFunction() === "acbt_onOpen")
    .forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger("acbt_onOpen").forSpreadsheet(ss).onOpen().create();
  try { acbt_menu_(); } catch (err) { /* menu shows up next time the sheet is opened */ }
  console.log("AC Bug Tracker installed. Reload your sheet: the \"AC Bug Tracker\" menu appears next to Help.");
}

function acbt_onOpen(e) { acbt_menu_(); }

function acbt_json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

function acbt_handle_(p) {
  const final = acbt_load_(ACBT_PROP_FINAL, null);
  if (p.ping) {
    return acbt_json_({ ok: true, version: ACBT_VERSION, spreadsheet: SpreadsheetApp.getActive().getName(),
                   validated: !!final, sheet: final ? final.sheet : "", linked: final ? Object.keys(final.bugs).length : 0 });
  }
  const name = String(p.name || "");
  if (!final) return acbt_json_({ ok: false, reason: "setup_not_validated" });
  const cells = final.bugs[name];
  if (!cells) return acbt_json_({ ok: false, reason: "unknown_bug", name: name });

  const lock = LockService.getDocumentLock();
  lock.waitLock(10000);
  let result;
  try {
    const sheet = SpreadsheetApp.getActive().getSheetByName(final.sheet);
    if (!sheet) return acbt_json_({ ok: false, reason: "sheet_not_found", sheet: final.sheet });
    const checked = [];
    cells.forEach(a1 => {
      const range = sheet.getRange(a1);
      if (range.getValue() !== true) { range.setValue(true); checked.push(a1); }
    });
    result = { ok: true, name: name, checked: checked };
  } finally {
    lock.releaseLock();
  }
  const log = acbt_load_(ACBT_PROP_LOG, []);
  log.push({ when: Utilities.formatDate(new Date(), Session.getScriptTimeZone(), "HH:mm:ss"),
             name: name, result: result.checked.length ? "checked " + result.checked.join(", ") : "already checked" });
  acbt_save_(ACBT_PROP_LOG, log.slice(-20));
  return acbt_json_(result);
}

// ─── Setup sidebar ───────────────────────────────────────────────────────────
const ACBT_SIDEBAR_HTML = `<!DOCTYPE html>
<html><head><base target="_top">
<style>
  body { font: 13px Arial, sans-serif; margin: 0; color: #222; }
  .top { padding: 10px 12px; border-bottom: 1px solid #ddd; background: #fafafa; position: sticky; top: 0; z-index: 2; }
  h3 { margin: 0 0 6px; font-size: 15px; }
  .muted { color: #666; font-size: 12px; }
  .warn { background: #fff4e5; border: 1px solid #f0b46c; padding: 6px 8px; border-radius: 4px; margin-top: 6px; font-size: 12px; }
  .okbox { background: #e8f5e9; border: 1px solid #81c784; padding: 6px 8px; border-radius: 4px; margin-top: 6px; font-size: 12px; }
  .err { background: #fdecea; border: 1px solid #e57373; padding: 6px 8px; border-radius: 4px; margin-top: 6px; font-size: 12px; display: none; }
  button { font: 12px Arial; padding: 4px 8px; margin: 3px 3px 0 0; cursor: pointer; border: 1px solid #bbb; background: #fff; border-radius: 4px; }
  button.primary { background: #2e7d32; color: #fff; border-color: #2e7d32; }
  button:disabled { opacity: .45; cursor: default; }
  .bug { display: flex; gap: 8px; align-items: flex-start; padding: 6px 12px; border-bottom: 1px solid #eee; }
  .bug img { width: 28px; height: 28px; flex-shrink: 0; }
  .bug .info { flex: 1; min-width: 0; }
  .name { font-weight: bold; }
  .cells { font-size: 11px; color: #555; word-break: break-word; }
  .badge { font-size: 10px; padding: 1px 6px; border-radius: 8px; color: #fff; margin-left: 4px; }
  .sure { background: #2e7d32; } .check { background: #ef8f00; } .ambiguous { background: #c62828; } .missing { background: #9e9e9e; }
  .filters label { margin-right: 8px; font-size: 12px; }
</style></head>
<body>
<div class="top">
  <h3>Link bugs to checkboxes</h3>
  <div class="muted">Tab to set up:</div>
  <select id="tabs" style="width:100%;margin:3px 0"></select>
  <button id="detect" class="primary">Auto-detect on this tab</button>
  <div class="muted" id="setupOn" style="margin-top:4px"></div>
  <div class="muted" style="margin-top:6px">Or select the 64 checkboxes, then link them in game order:</div>
  <button id="orderCols">Column by column</button><button id="orderRows">Row by row</button>
  <div id="unknown" class="warn" style="display:none"></div>
  <div id="validated" class="okbox" style="display:none"></div>
  <div id="error" class="err"></div>
  <div class="filters" style="margin-top:8px">
    <label><input type="radio" name="f" value="todo" checked> To review</label>
    <label><input type="radio" name="f" value="all"> All</label>
  </div>
  <div class="muted" id="counts" style="margin-top:4px"></div>
  <button id="acbt_confirmAll">Confirm all orange</button>
  <button id="validate" class="primary">Validate setup</button>
  <button id="reset">Start over</button>
</div>
<div id="list"></div>
<script>
  var state = null;
  var LABELS = { sure: "OK", check: "to check", ambiguous: "ambiguous", missing: "not linked" };
  function $(id) { return document.getElementById(id); }
  function showError(e) { var el = $("error"); el.textContent = (e && e.message) ? e.message : String(e); el.style.display = "block"; }
  function call(fn, arg) {
    $("error").style.display = "none";
    var runner = google.script.run.withSuccessHandler(function (s) { if (s) { state = s; render(); } }).withFailureHandler(showError);
    if (arg === undefined) runner[fn](); else runner[fn](arg);
  }
  function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function render() {
    $("setupOn").textContent = state.sheet ? "Current setup: tab \u201c" + state.sheet + "\u201d" : "";
    var n = { sure: 0, check: 0, ambiguous: 0, missing: 0 };
    state.bugs.forEach(function (b) { n[b.status]++; });
    $("counts").innerHTML = n.sure + " OK, " + n.check + " to check, " + n.ambiguous + " ambiguous, " + n.missing + " not linked";
    $("validate").disabled = n.sure !== state.bugs.length;
    $("acbt_confirmAll").disabled = n.check === 0;
    var u = $("unknown");
    if (state.unknownCount > 0) {
      u.style.display = "block";
      var list = state.unknownList.map(function (x) {
        return '<a href="#" data-cell="' + esc(x.a1) + '">' + esc(x.a1) + '</a> ' + (x.text ? '"' + esc(x.text) + '"' : "<i>no text found</i>");
      }).join("<br>");
      u.innerHTML = state.unknownCount + " checkbox(es) not recognised on tab <b>" + esc(state.sheet) + "</b> (text read next to each box):<br>" + list +
        (state.unknownCount > state.unknownList.length ? "<br>..." : "") +
        "<br>Make sure this is your City Folk bug tab, then link anything left by hand.";
    } else u.style.display = "none";
    if (state.orderMismatches > 0) {
      u.style.display = "block";
      u.textContent = state.orderMismatches + " box(es) seem to name a different bug than expected: your list is probably not in the game's order. Check the red lines, or use Auto-detect instead.";
    }
    var v = $("validated");
    if (state.validated) { v.style.display = "block"; v.textContent = "Setup validated: AC Bug Tracker checks your boxes during runs (" + state.validatedCount + "/64)."; }
    else v.style.display = "none";
    var filter = document.querySelector("input[name=f]:checked").value;
    var html = "";
    state.bugs.forEach(function (b) {
      if (filter === "todo" && b.status === "sure") return;
      var cells = b.cells.map(function (x) { return x.a1 + (x.text ? " (" + esc(x.text) + ")" : ""); }).join(", ");
      html += '<div class="bug"><img src="' + b.icon + '"><div class="info">' +
        '<span class="name">' + esc(b.en) + '</span> <span class="muted">' + esc(b.ja) + '</span>' +
        '<span class="badge ' + b.status + '">' + LABELS[b.status] + '</span>' +
        '<div class="cells">' + (cells || "no checkbox linked") + '</div>' +
        (b.cells.length ? '<button data-a="acbt_selectBug" data-b="' + esc(b.en) + '">Show</button>' : '') +
        '<button data-a="acbt_assignSelection" data-b="' + esc(b.en) + '">Link selected box(es)</button>' +
        (b.status === "check" ? '<button data-a="acbt_confirmBug" data-b="' + esc(b.en) + '">Confirm</button>' : '') +
        (b.cells.length ? '<button data-a="acbt_clearBug" data-b="' + esc(b.en) + '">Clear</button>' : '') +
        '</div></div>';
    });
    $("list").innerHTML = html || '<div class="bug muted">Nothing left to review.</div>';
  }
  document.addEventListener("click", function (e) {
    var t = e.target;
    if (t.dataset && t.dataset.cell) { e.preventDefault(); google.script.run.withFailureHandler(showError).acbt_selectCell(t.dataset.cell); return; }
    if (t.tagName !== "BUTTON" || !t.dataset.a) return;
    if (t.dataset.a === "acbt_selectBug") { google.script.run.withFailureHandler(showError).acbt_selectBug(t.dataset.b); return; }
    call(t.dataset.a, t.dataset.b);
  });
  $("detect").onclick = function () { call("acbt_autoDetect", $("tabs").value); };
  google.script.run.withSuccessHandler(function (tabs) {
    google.script.run.withSuccessHandler(function (active) {
      var pick = (state && state.sheet) || active;
      $("tabs").innerHTML = tabs.map(function (t) {
        return '<option value="' + esc(t.name) + '"' + (t.name === pick ? " selected" : "") + '>' + esc(t.name) + " (" + t.checkboxes + " checkboxes)</option>";
      }).join("");
    }).acbt_activeTabName();
  }).withFailureHandler(showError).acbt_listTabs();
  $("orderCols").onclick = function () { call("acbt_assignInGameOrder", true); };
  $("orderRows").onclick = function () { call("acbt_assignInGameOrder", false); };
  $("acbt_confirmAll").onclick = function () { call("acbt_confirmAll"); };
  $("validate").onclick = function () { call("acbt_validateSetup"); };
  $("reset").onclick = function () { if (confirm("Delete all links and start over?")) call("acbt_resetSetup"); };
  Array.prototype.forEach.call(document.querySelectorAll("input[name=f]"), function (r) { r.onchange = render; });
  call("acbt_getState");
</script>
</body></html>`;
