import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const html = fs.readFileSync(path.join(here, '..', 'dashboard.html'), 'utf8');

// Execute the production functions with controlled clocks and Firebase adapters.
function runtime(names, globals = {}) {
  const context = vm.createContext(globals);
  for (const name of names) {
    const start = html.search(new RegExp('    (?:async )?function ' + name + '\\('));
    assert.ok(start >= 0, name);
    const end = html.indexOf('\n    }', start) + 6;
    vm.runInContext(html.slice(start, end), context);
  }
  return context;
}

test('health never treats configuration flags or stale reports as active protection', () => {
  const now = 1800000000000;
  const c = runtime(['normaliseTimestamp', 'getDeviceHealth'], { _statusLoaded: true, HEARTBEAT_TIMEOUT_MS: 120000 });
  assert.equal(c.getDeviceHealth({ online: true, last_seen: now, guard_enabled: true }, now).protectionState, 'unknown');
  assert.equal(c.getDeviceHealth({ online: true, last_seen: now, protection_state: 'protected' }, now).protectionState, 'protected');
  assert.equal(c.getDeviceHealth({ last_seen: now - 120001, protection_active: true }, now).protectionState, 'attention');
  assert.equal(c.getDeviceHealth({ online: true, last_seen: now + 60000 }, now).online, false);
  assert.equal(c.getDeviceHealth({ last_seen: now, protection_state: 'partial' }, now).startupNeedsRepair, false);
});

test('pairing code parsing is strict and expiry is unit-safe at the boundary', () => {
  const c = runtime(['normalisePairingCode', 'timestampMs', 'pairingCodeExpiryMs', 'pairingCodeExpired']);
  assert.equal(c.normalisePairingCode('LG-1234'), 'LG-1234');
  assert.equal(c.normalisePairingCode('1234'), 'LG-1234');
  assert.equal(c.normalisePairingCode('layersguard://pair?code=1234'), 'LG-1234');
  assert.equal(c.normalisePairingCode('https://example.test/LG-1234'), '');
  assert.equal(c.normalisePairingCode('layersguard://pair?code=%E0%A4%A'), '');
  assert.equal(c.normalisePairingCode('LG-12A4'), '');

  const createdAtSeconds = 1800000000;
  const createdAtMs = createdAtSeconds * 1000;
  const record = { created_at: createdAtSeconds };
  assert.equal(c.pairingCodeExpiryMs(record), createdAtMs + 600000);
  assert.equal(c.pairingCodeExpired(record, createdAtMs + 599999), false);
  assert.equal(c.pairingCodeExpired(record, createdAtMs + 600000), true);
  assert.equal(c.pairingCodeExpired({ expires_at: createdAtMs + 600000 }, createdAtMs + 600000), true);
});

test('dashboard pairing uses one idempotent transaction path for both pairing entry points', () => {
  assert.equal((html.match(/async function submitPairingCode\(/g) || []).length, 1);
  const submitStart = html.indexOf('async function submitPairingCode');
  const submitEnd = html.indexOf('// ── MODE 1:', submitStart);
  const submit = html.slice(submitStart, submitEnd);
  assert.match(submit, /runTransaction\(ref\(db, firebasePath\(GUARD_ROOT, 'pairing_codes', code\)\)/);
  const { firebasePath } = runtime(['firebasePath']);
  assert.equal(firebasePath('guard', 'pairing_codes', 'LG-1234'), 'guard/pairing_codes/LG-1234');
  assert.equal(firebasePath('alert-id', 'read'), 'alert-id/read');
  assert.match(submit, /claimResult = 'idempotent'/);
  assert.match(submit, /parent_auth_uid: currentUser\.uid/);
  assert.match(submit, /new Set\(\[\.\.\.list, finalDeviceId\]\)/);
  assert.match(html, /settingsPairCode.*?submitPairingCode/s);
  assert.match(html, /let pairingDisplayCode = null/);
  assert.match(html, /staleCode/);
  assert.match(html, /stopPairingWebcam\(\);\s*stopPairingPolling\(\);/);
});

test('autosave coalesces edits and retains the original device after navigation', async () => {
  const timers = new Map();
  const writes = [];
  const feedback = [];
  let timerId = 0;
  let resolveWrite;
  const c = runtime(['firebasePath', 'scheduleFeedbackId', 'scheduleAutosave'], {
    currentDeviceId: 'child-a', _deviceSession: 1, _scheduleSaveTimers: {}, _scheduleSavePatches: {},
    db: {}, GUARD_ROOT: 'guard', ref: (_, path) => path,
    update: (path, patch) => { writes.push({ path, patch }); return new Promise(resolve => { resolveWrite = resolve; }); },
    setTimeout: fn => { timers.set(++timerId, fn); return timerId; }, clearTimeout: id => timers.delete(id),
    T: key => key, setScheduleFeedback: (...args) => feedback.push(args),
    getSettingSavedMessage: () => 'saved', renderHeroLimit: () => {}, showToast: () => {},
  });
  c.scheduleAutosave('time-limit', { daily_limit_enabled: true });
  c.scheduleAutosave('time-limit', { daily_limit_mins: 90 });
  assert.equal(timers.size, 1);
  c.currentDeviceId = 'child-b'; c._deviceSession++;
  const completion = [...timers.values()][0]();
  assert.equal(writes[0].path, 'guard/child-a/schedule');
  assert.equal(writes[0].patch.daily_limit_enabled, true);
  assert.equal(writes[0].patch.daily_limit_mins, 90);
  resolveWrite(); await completion;
  assert.equal(feedback.filter(args => args[2] === 'saved').length, 0);
});

test('command acknowledgement rejects missing, failed and stale outcomes', () => {
  const c = runtime(['normaliseTimestamp', 'getAckCandidates', 'isCommandAcknowledged']);
  const pending = { cmdName: 'extend_time', payload: { minutes: 15 }, timestamp: 1800000000000 };
  const ack = { command: 'extend_time', timestamp: pending.timestamp };
  assert.equal(c.isCommandAcknowledged(pending, { command_ack: ack }), false);
  assert.equal(c.isCommandAcknowledged(pending, { command_ack: { ...ack, status: 'failed' } }), false);
  assert.equal(c.isCommandAcknowledged(pending, { command_ack: { ...ack, status: 'applied', timestamp: pending.timestamp - 1 } }), false);
  assert.equal(c.isCommandAcknowledged(pending, { command_ack: { ...ack, status: 'applied' } }), true);
});

test('parent activity reports a request instead of device completion', () => {
  const c = runtime(['formatActivityCommand'], {
    T: key => key === 'command_requested' ? '{action} requested' : key,
    commandActionLabel: () => 'Lock', fillTemplate: (str, values) => str.replace('{action}', values.action),
  });
  assert.equal(c.formatActivityCommand({ source: 'web_dashboard', command: 'emergency_lock', status: 'sent', payload: { active: true } }), 'Lock requested');
});

test('inline action arguments preserve quotes without executing injected code', () => {
  const c = runtime(['escapeAttr', 'escapeInlineArgument']);
  const value = "child'); injected = true; //";
  const decoded = c.escapeInlineArgument(value).replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, '&');
  c.injected = false;
  vm.runInContext("received = '" + decoded + "'", c);
  assert.equal(c.received, value);
  assert.equal(c.injected, false);
});

test('remote command completion cannot update a different device screen', async () => {
  let finish;
  const feedback = [];
  const c = runtime(['actionKey', 'runRemoteCommand'], {
    currentDeviceId: 'a', _deviceSession: 1, _commandInFlight: new Set(), _commandRetry: null,
    _pendingCommands: {}, T: key => key, setCommandFeedback: (...args) => feedback.push(args),
    renderActionButtons: () => {}, writeCommand: () => new Promise(resolve => { finish = resolve; }),
  });
  const result = c.runRemoteCommand('emergency_lock', { active: true });
  c.currentDeviceId = 'b'; c._deviceSession++;
  finish({ ok: true, timestamp: 1800000000000 });
  await result;
  assert.equal(Object.keys(c._pendingCommands).length, 0);
  assert.equal(feedback.length, 1);
  assert.equal(c._commandInFlight.size, 0);
});

test('dashboard HTML has unique static IDs and no duplicate hero subtitle', () => {
  const ids = [...html.matchAll(/id="([A-Za-z][A-Za-z0-9_-]*)"/g)].map(match => match[1]);
  const duplicates = ids.filter((id, index) => ids.indexOf(id) !== index);
  assert.deepEqual([...new Set(duplicates)], []);
  assert.equal(html.includes('id="heroSub"'), false);
  assert.match(html, /id="headerSubtitle"/);
  assert.match(html, /id="heroSubtitle"/);
});

test('seven-day chart defines its geometry before calculating the limit line', () => {
  const chartStart = html.indexOf('function renderWeekChart');
  const chart = html.slice(chartStart, html.indexOf('// ── Activity log rendering', chartStart));
  assert.ok(chart.indexOf('var CHART_HEIGHT =') < chart.indexOf('var limitPx ='));
  assert.match(chart, /style\.bottom = limitPx \+ 'px'/);
  assert.equal(html.includes('NaNpx'), false);
  assert.match(chart, /Math\.max\.apply\(null/);
});

test('device health and command state are explicit and time-aware', () => {
  assert.match(html, /function getDeviceHealth\(status/);
  assert.match(html, /setInterval\(refreshDeviceHealth, 15000\)/);
  assert.match(html, /function settlePendingCommands\(status\)/);
  assert.match(html, /command_ack|last_command_ack/);
  assert.match(html, /status\.emergency_locked === pending\.payload\.active/);
  assert.match(html, /status\.internet_paused === pending\.payload\.active/);
  assert.match(html, /offline_child_device|command_offline/);

  const commandStart = html.indexOf('async function writeCommand');
  const commandEnd = html.indexOf('async function runRemoteCommand', commandStart);
  const writeCommand = html.slice(commandStart, commandEnd);
  assert.match(writeCommand, /return \{ ok: true/);
  assert.match(writeCommand, /return \{ ok: false/);
  assert.doesNotMatch(writeCommand, /update\(ref\(db, firebasePath\(GUARD_ROOT, did, 'status'\)/);
});

test('today hierarchy, controls, and mobile secondary navigation are present', () => {
  assert.equal(html.includes('class="summary-cards"'), false);
  assert.match(html, /id="protectionStrip"/);
  assert.match(html, /id="pendingRequestsCard"/);
  assert.match(html, /class="empty-state compact"[^>]*data-i18n="approval_empty_compact"/);
  assert.match(html, /id="popularAppsSearch"/);
  assert.match(html, /id="blockedAppForm"/);
  assert.match(html, /id="appLimitForm"/);
  assert.match(html, /id="mobileMoreOverlay"/);
  assert.match(html, /data-tab="more"/);
  assert.match(html, /id="mobileMoreSettings"/);
  assert.match(html, /id="mobileMoreLogout"/);
  assert.equal(html.includes('</div></button>`'), false);
});

test('semantic controls, dialog accessibility, focus treatment, and reduced motion exist', () => {
  assert.match(html, /role="switch" aria-checked="false"/);
  assert.match(html, /role="dialog" aria-modal="true"/);
  assert.match(html, /function openDialog\(id/);
  assert.match(html, /function closeDialog\(id/);
  assert.match(html, /if \(e\.key === 'Escape'\)/);
  assert.match(html, /:focus-visible/);
  assert.match(html, /prefers-reduced-motion: reduce/);
  assert.match(html, /const cell = document\.createElement\('button'\)/);
  assert.match(html, /const btn = document\.createElement\('button'\)/);
});

test('device selector resolves metadata before rendering and edit tooling is opt-in', () => {
  assert.match(html, /Promise\.all\(devices\.map\(async \(did\)/);
  assert.match(html, /const loadToken = \+\+_selectorLoadToken/);
  assert.match(html, /const editMode = params\.get\('edit'\) === '1'/);
  assert.match(html, /if \(!editMode\) return/);
  assert.equal(html.includes('type="text/babel"'), false);
});

test('family and inbox surfaces keep child grouping presentation-only', () => {
  assert.match(html, /id="tabFamily"/);
  assert.match(html, /id="tabInbox"/);
  assert.match(html, /function familyGroupsFromCache\(\)/);
  assert.match(html, /function renderFamilyPanel\(\)/);
  assert.match(html, /function renderInboxPanel\(\)/);
  assert.match(html, /Device records remain separate|Device records remain separate\./i);
  assert.match(html, /data-family-device/);
  assert.match(html, /data-inbox-filter="requests"/);
});

test('request resolution, outcome metadata, and undo use real additive state', () => {
  assert.match(html, /resolved_minutes: resolvedMinutes/);
  assert.match(html, /resolved_at: Date\.now\(\)/);
  assert.match(html, /const undoable = pending\.cmdName === 'emergency_lock' \|\| pending\.cmdName === 'internet_pause'/);
  assert.match(html, /runRemoteCommand\(undo\.cmdName, \{ active: !undo\.active \}/);
  assert.match(html, /firstRequestValue\(req, \['requested_minutes', 'minutes', 'value'\]\)/);
});

test('request cards use inline choices, normalize legacy messages, and keep failures actionable', () => {
  const c = runtime(['firstRequestValue', 'requestMinutesFor', 'requestMessageFor', 'requestTargetFor']);
  assert.equal(c.requestMinutesFor({ requested_minutes: 30, minutes: 15, value: 60 }), 30);
  assert.equal(c.requestMinutesFor({ minutes: 60 }), 60);
  assert.equal(c.requestMinutesFor({ value: 15 }), 15);
  assert.equal(c.requestMinutesFor({ requested_minutes: ' ', minutes: 60 }), 60);
  assert.equal(c.requestMessageFor({ child_message: 'Finishing a game', reason: 'legacy' }), 'Finishing a game');
  assert.equal(c.requestMessageFor({ child_message: ' ', reason: 'legacy reason' }), 'legacy reason');
  assert.equal(c.requestMessageFor({ message: 'older schema' }), 'older schema');
  assert.equal(c.requestMessageFor({}), '');
  assert.equal(c.requestTargetFor({ type: 'unblock_site', domain: 'youtube.com' }), 'youtube.com');
  assert.equal(c.requestTargetFor({ type: 'unblock_app', display_name: 'Discord', package_name: 'com.discord' }), 'Discord');

  const renderStart = html.indexOf('function renderPendingRequests');
  const renderEnd = html.indexOf('// ── 7-day bar chart rendering', renderStart);
  const render = html.slice(renderStart, renderEnd);
  assert.match(render, /request-amount-button/);
  assert.match(render, /requested-badge/);
  assert.match(render, /requestMessageFor/);
  assert.match(render, /disabled aria-disabled/);
  assert.doesNotMatch(render, /showConfirm/);

  const handlerStart = html.indexOf('window.approveRequest =');
  const handlerEnd = html.indexOf('// ── Block\/unblock site', handlerStart);
  const handler = html.slice(handlerStart, handlerEnd);
  assert.doesNotMatch(handler, /showConfirm/);
  assert.match(handler, /_pendingRequestBusy\.add\(key\)/);
  assert.match(handler, /_pendingRequestBusy\.delete\(key\)/);
  assert.match(handler, /approval_feedback_failed/);
  assert.match(handler, /kind: 'neutral'/);
  assert.match(handler, /resolved_minutes/);
});

test('inbox prioritizes action items and labels protection state semantically', () => {
  assert.match(html, /return items\.sort\(\(a, b\) => \(a\.priority - b\.priority\)/);
  assert.match(html, /kind: 'requests', priority: 0/);
  assert.match(html, /kind: 'safety', priority:/);
  assert.match(html, /inbox-item-kicker/);
  assert.match(html, /inbox_device_last_known_healthy/);
  assert.match(html, /inbox-item\.safety\.severity-high/);
  assert.match(html, /aria-pressed/);
});

test('family groups keep placeholders separate and count only outstanding activity', () => {
  const c = runtime(['getDeviceLabel','getChildLabel','getFamilyIdentity','aggregateFamilyHealth','familyGroupsFromCache'], {
    devices: ['a','b','c','d'], _deviceInfoCache: {
      a: {child_name:'My child'}, b:{child_name:'Child'}, c:{child_name:'Mia'}, d:{child_name:' mia '},
    }, _deviceStatusCache: {}, _devicePendingCache:{c:[{status:'pending'},{status:'approved'}]},
    _deviceAlertsCache:{d:[{read:true},{read:false}]}, T:key=>key,
    familyHealthFor:()=>({protectionState:'protected'}),
  });
  const groups = c.familyGroupsFromCache();
  assert.equal(groups.length, 3);
  assert.equal(groups[2].deviceCount, 2);
  assert.equal(groups[2].devices[0].pendingCount, 1);
  assert.equal(groups[2].devices[1].unreadAlerts, 1);
  assert.notEqual(c.getFamilyIdentity({child_id:'1',child_name:'Mia'},'a').key,
                  c.getFamilyIdentity({child_id:'2',child_name:'Mia'},'b').key);
});

test('a failed account read never triggers an account replacement', async () => {
  let writes = 0;
  const start = html.indexOf('onAuthStateChanged(auth, async (user)');
  const end = html.indexOf('\n    });', start) + 8;
  const context = { guardPaused:false, onAuthStateChanged: (_,fn)=>fn, auth:{}, document:{querySelectorAll:()=>[]},
    get:async()=>{ throw Error('offline'); }, ref:()=>{}, firebasePath:()=>{}, USERS_ROOT:'users', db:{},
    set:()=>writes++, runTransaction:()=>writes++, showToast:()=>{}, showScreen:()=>{}, T:key=>key,
    console:{error:()=>{}} };
  const handle = vm.runInNewContext(html.slice(start,end),context);
  await handle({uid:'parent'});
  assert.equal(writes,0);
});

test('pairing preserves child metadata and rejects account changes and reused codes', async () => {
  let record = {child_name:'Mia',paired_at:123};
  const c = runtime(['linkDeviceInfo','clearClaimedCode'], {
    currentUser:{uid:'parent'}, db:{}, GUARD_ROOT:'guard', ref:()=>{}, firebasePath:()=>{},
    runTransaction: async (_,change)=>{
      const next = change(record);
      if (next !== undefined) record = next;
      return {committed:next !== undefined};
    },
  });
  await c.linkDeviceInfo('pc','parent',456);
  assert.equal(record.child_name,'Mia');
  assert.equal(record.paired_at,123);
  c.currentUser = {uid:'other'};
  await assert.rejects(c.linkDeviceInfo('pc','other',789));
  await assert.rejects(c.linkDeviceInfo('pc','parent',789));
  record = {paired:true,parent_auth_uid:'parent',device_id:'pc',paired_at:456};
  await c.clearClaimedCode('LG-1234','parent','pc',123);
  assert.equal(record.paired_at,456);
  await c.clearClaimedCode('LG-1234','parent','pc',456);
  assert.equal(record,null);
});

test('adding another device waits for the current PIN and preserves an existing PIN', () => {
  const events = [];
  const c = runtime(['finishDeviceSetup'], {
    pairingSuccessDeviceId:'first', devices:['first'], needsPairingPin:true,
    document:{getElementById:()=>({style:{}})}, showScreen:id=>events.push(id),
    startPairing:()=>events.push('pair'), attachListeners:()=>events.push('listen'),
  });
  c.finishDeviceSetup(true);
  assert.deepEqual(events,['screenPinCreate']);
  c.needsPairingPin = false;
  c.finishDeviceSetup(c.addAfterPin);
  assert.deepEqual(events,['screenPinCreate','pair']);
  c.finishDeviceSetup(false);
  assert.deepEqual(events.slice(-2),['screenDashboard','listen']);
});

test('family allowance sums distinct fresh reports and sends only peer usage', () => {
  const c = runtime(['poolUsage','deviceAllowance'], { HEARTBEAT_TIMEOUT_MS:120000 });
  const now = 1800000000000;
  const a = {shared_time_version:1, online:true, usage_day:'2026-12-14', last_seen:now, screen_time_today_mins:25};
  const b = {...a,screen_time_today_mins:40};
  const usage = c.poolUsage(['a','b'], {a,b}, now);
  assert.equal(usage.total,65);
  assert.deepEqual([...usage.others],[40,25]);
  assert.equal(c.poolUsage(['a','a'],{a},now),null);
  for (const change of [{usage_day:'2026-12-15'},{last_seen:now-120000},{online:false},{shared_time_version:0},{screen_time_today_mins:-1}]) {
    assert.equal(c.poolUsage(['a','b'],{a,b:{...b,...change}},now),null);
  }
  const shared_time = {id:'pool',minutes:90,other_mins:40,day:a.usage_day};
  assert.equal(c.deviceAllowance({shared_time},a),50);
  assert.equal(c.deviceAllowance({shared_time,daily_limit_mins:20},a),20);
  assert.equal(c.deviceAllowance({shared_time},{...a,usage_day:'2026-12-15'}),90);
  shared_time.other_mins = 100;
  assert.equal(c.deviceAllowance({shared_time},a),0);
});

test('shared time sync cannot restore a removed or replaced group', async () => {
  const expected = {id:'old',minutes:60, day:'2026-12-14',other_mins:10};
  let live = null;
  const c = runtime(['syncPool'], {
    devices:['a'],sharedRules:new Map([['a',expected]]),syncingPools:new Set(),
    db:{},ref:()=>{},GUARD_ROOT:'guard',firebasePath:()=>{},
    runTransaction:async (_,change)=>{ const result = change(live); if(result !== undefined) live=result; },
  });
  const sync = ()=>c.syncPool('old',['a'],{day:expected.day,others:[20]});
  await sync();
  assert.equal(live,null);
  live = {...expected,id:'new'};
  await sync();
  assert.equal(live.other_mins,10);
  live = expected;
  await sync();
  assert.equal(live.other_mins,20);
});

test('Chrome transfer contains only distinct normalized domains', () => {
  const c = runtime(['normaliseDomain','chromeDomains'],{URL});
  assert.deepEqual([...c.chromeDomains(['https://www.example.org/path?q=family','example.org',null,{name:'Mia'},'invalid'])],['example.org']);
});

test('each dashboard language owns one set of shared time and Chrome labels', () => {
  const source = html.replace(/\r\n/g,'\n');
  const labels = ['Shared daily time','1日の共有時間','每日共享时长','Thời gian chung mỗi ngày'];
  for (const [index, lang] of ['en','ja','zh','vi'].entries()) {
    const start = source.indexOf('Object.assign(DASHBOARD_COPY.'+lang+', {\n      chrome_share:');
    assert.notEqual(start,-1);
    const block = source.slice(start,source.indexOf('\n    });',start));
    assert.equal((block.match(/pool_title:/g)||[]).length,1);
    assert.equal((block.match(/chrome_share:/g)||[]).length,1);
    assert.ok(block.includes(labels[index]));
  }
});

test('shared database maintenance allows sign-out without loading accounts or starting device listeners', async () => {
  const start = html.indexOf('onAuthStateChanged(auth, async (user)');
  const end = html.indexOf('\n    });', start) + 8;
  const maintenanceLogout = { hidden: true };
  const context = { guardPaused:true, maintenanceLogout, auth:{},
    onAuthStateChanged: (_, fn) => fn, showScreen: id => assert.equal(id,'screenAuth') };
  const handle = vm.runInNewContext(html.slice(start, end), context);
  await handle({uid:'parent'});
  assert.equal(maintenanceLogout.hidden, false);
  await handle(null);
  assert.equal(maintenanceLogout.hidden, true);
});
