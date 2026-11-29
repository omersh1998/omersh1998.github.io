/**
 * Tomato Games tester list: receives the website's "Join the testers" form.
 * Setup steps: _src/README.md, "Tester list (email wishlist)".
 *
 * Every new address is added as a row in the bound Google Sheet (tab "Wishlist").
 * If TESTER_GROUP is set, the address is also added to that Google Group right away,
 * so it can install the closed test on Google Play. Leave it empty to add people by hand.
 */
const TESTER_GROUP = ''; // e.g. 'testers@tomatotomatogames.com'
const SHEET = 'Wishlist';
const HEADER = ['email', 'date', 'game', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'page', 'added_to_group'];

function doPost(e) {
  const p = (e && e.parameter) || {};
  if (p.website) return reply({ ok: true }); // honeypot field: bots fill it, people never see it
  const email = String(p.email || '').trim().toLowerCase();
  if (email.length > 254 || !/^[^\s@,;<>"]+@[^\s@,;<>"]+\.[a-z]{2,}$/.test(email)) return reply({ ok: false, error: 'invalid' });

  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const sh = sheet();
    const known = sh.getLastRow() > 1 ? sh.getRange(2, 1, sh.getLastRow() - 1, 1).getValues().flat() : [];
    if (known.indexOf(email) === -1) {
      sh.appendRow([email, new Date(), cell(p.game), cell(p.utm_source), cell(p.utm_medium), cell(p.utm_campaign),
                    cell(p.utm_content), cell(p.page), addToGroup(email)]);
    }
  } finally {
    lock.releaseLock();
  }
  return reply({ ok: true });
}

/** Adds the address to TESTER_GROUP with the Admin SDK (Workspace admin only). Returns what happened, for the sheet. */
function addToGroup(email) {
  if (!TESTER_GROUP) return 'no (manual)';
  try {
    AdminDirectory.Members.insert({ email: email, role: 'MEMBER' }, TESTER_GROUP);
    return 'yes';
  } catch (err) {
    return /already exists/i.test(err.message) ? 'yes' : 'error: ' + err.message;
  }
}

function sheet() {
  const ss = SpreadsheetApp.getActive();
  const sh = ss.getSheetByName(SHEET) || ss.insertSheet(SHEET);
  if (sh.getLastRow() === 0) sh.appendRow(HEADER);
  return sh;
}

/** Short, plain text: a leading = + - @ would make Sheets run it as a formula. */
function cell(v) {
  const s = String(v || '').slice(0, 100);
  return /^[=+\-@]/.test(s) ? "'" + s : s;
}

function reply(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

/** Run once from the editor to check the setup: adds a test row (and a group member if TESTER_GROUP is set). */
function selfTest() {
  const out = doPost({ parameter: { email: 'selftest@example.com', game: 'selftest', page: '/' } }).getContent();
  if (JSON.parse(out).ok !== true) throw new Error('doPost failed: ' + out);
  const bad = doPost({ parameter: { email: 'not-an-email' } }).getContent();
  if (JSON.parse(bad).ok !== false) throw new Error('invalid email was accepted');
  Logger.log('OK. Delete the selftest@example.com row' + (TESTER_GROUP ? ' and remove it from the group.' : '.'));
}
