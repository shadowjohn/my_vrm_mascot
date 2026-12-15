import assert from 'node:assert/strict';
import { runInNewContext } from 'node:vm';
import { existsSync, readFileSync, readdirSync } from 'node:fs';

const INDEX_PATH = 'index.html';
const PORTAL_PATH = 'portal.html';
const RUNTIME_PATH = 'mascot_runtime.html';
const RUN_SERVER_PATH = 'run_server.bat';
const RUN_SERVER_DEBUG_PATH = 'run_server_debug.bat';
const STOP_SERVER_PATH = 'stop_server.bat';
const OPEN_PORTAL_PATH = 'open_portal.bat';

function read(path) {
  return readFileSync(path, 'utf8');
}

function testIndexExistsAndIsChineseFirstWorkbench() {
  assert.equal(existsSync(INDEX_PATH), true, `${INDEX_PATH} should exist`);
  assert.equal(existsSync(PORTAL_PATH), true, `${PORTAL_PATH} should remain as a compatibility entry`);
  assert.equal(existsSync(RUNTIME_PATH), true, `${RUNTIME_PATH} should preserve the original runtime demo`);

  const html = read(INDEX_PATH);
  assert.match(html, /My VRM Mascot Workbench/);
  assert.match(html, /正式 `index\.html`/);
  assert.match(html, /本地工作台/);
  assert.match(html, /展示區/);
  assert.match(html, /Motion Mining/);
  assert.match(html, /Skill Tree/);
  assert.match(html, /Advanced Tools/);
  assert.match(html, /Runtime Demo/);
  assert.match(html, /使用方法/);
  assert.match(html, /Server/);
}

function testIndexLinksKnownMascotSurfaces() {
  const html = read(INDEX_PATH);

  for (const href of [
    'mascot_runtime.html',
    'motion_template_lab.html',
    'motion_capture_lab.html',
    'character_pool.html',
    'm6_acting_bridge_demo.html',
    'README.md',
    'examples/m6_7_vrma_samples/README.md',
    'examples/m6_7_motion_mining/mining_log.json',
    'examples/m6_7_motion_mining/mining_report.json',
  ]) {
    const pattern = new RegExp(`href="${href.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}"`);
    assert.match(html, pattern);
  }

  assert.match(html, /Motion Capture Lab/);
  assert.match(html, /Character Pool/);
}

function testLegacyPortalPreservesBookmarks() {
  const html = read(PORTAL_PATH);
  assert.match(html, /href="\.\/index\.html"/);
  assert.match(html, /src="\.\/js\/WorkbenchRedirect\.js"/);
  const legacy = new URL('http://127.0.0.1:8765/demo/portal.html?mode=local#advanced-tools');
  let target;
  legacy.replace = (href) => { target = href; };
  runInNewContext(read('js/WorkbenchRedirect.js'), { URL, window: { location: legacy } });
  assert.equal(target, 'http://127.0.0.1:8765/demo/index.html?mode=local#advanced-tools');
}

function testHeroStartsWithCharacterMotionAndRuntime() {
  const html = read(INDEX_PATH);
  const hero = html.match(/class="hero-actions">([\s\S]*?)<\/div>/)[1];
  const links = [...hero.matchAll(/href="([^"]+)"/g)].map((match) => match[1]);
  assert.deepEqual(links.slice(0, 3), ['character_pool.html', 'data.html', 'mascot_runtime.html']);
  assert.ok(existsSync('docs/workbench-guide.md'));
}
function testIndexDocumentsLocalServerAndApacheBoundary() {
  const html = read(INDEX_PATH);

  assert.match(html, /run_server\.bat/);
  assert.match(html, /open_portal\.bat/);
  assert.match(html, /stop_server\.bat/);
  assert.match(html, /python \.\\server\.py/);
  assert.match(html, /http:\/\/127\.0\.0\.1:8765\//);
  assert.match(html, /Apache2/);
  assert.match(html, /3wa/);
  assert.match(html, /靜態展示可直接搬移/);
  assert.match(html, /寫入.*PHP API|寫入.*Python API/);
}

function testIndexShowsMotionMiningDashboard() {
  const html = read(INDEX_PATH);

  assert.match(html, /來源 VRMA/);
  assert.match(html, /已挖 Pose/);
  assert.match(html, /Future Candidate/);
  assert.match(html, /Reject/);
  assert.match(html, /Top Categories/);
  assert.match(html, /Think/);
  assert.match(html, /Point/);
  assert.match(html, /先選 VRMA|先選\s*VRMA/);
  assert.match(html, /Advanced Tools/);
  assert.match(html, /Motion Template Importer/);
}

function testToolPagesLinkBackToIndex() {
  const toolPages = readdirSync('.')
    .filter((path) => path.endsWith('.html'))
    .filter((path) => !['index.html', 'portal.html'].includes(path));

  for (const path of toolPages) {
    assert.match(read(path), /href=["'](?:\.\/)?index\.html["']/, `${path} should link back to index.html`);
  }
}

function testServerScriptsExistAndUseLocalPort() {
  for (const path of [RUN_SERVER_PATH, RUN_SERVER_DEBUG_PATH, STOP_SERVER_PATH, OPEN_PORTAL_PATH]) {
    assert.equal(existsSync(path), true, `${path} should exist`);
  }

  const runServer = read(RUN_SERVER_PATH);
  assert.match(runServer, /cd \/d "%~dp0"/);
  assert.match(runServer, /server\.py/);
  assert.match(runServer, /127\.0\.0\.1:8765/);

  const runServerDebug = read(RUN_SERVER_DEBUG_PATH);
  assert.match(runServerDebug, /set FLASK_DEBUG=1/);
  assert.match(runServerDebug, /python server\.py/);

  const stopServer = read(STOP_SERVER_PATH);
  assert.match(stopServer, /PORT=8765/);
  assert.match(stopServer, /stop_server\.py/);

  const openPortal = read(OPEN_PORTAL_PATH);
  assert.match(openPortal, /start "" "http:\/\/127\.0\.0\.1:8765\/"/);
}

function run() {
  const tests = [
    testIndexExistsAndIsChineseFirstWorkbench,
    testIndexLinksKnownMascotSurfaces,
    testLegacyPortalPreservesBookmarks,
    testHeroStartsWithCharacterMotionAndRuntime,
    testIndexDocumentsLocalServerAndApacheBoundary,
    testIndexShowsMotionMiningDashboard,
    testToolPagesLinkBackToIndex,
    testServerScriptsExistAndUseLocalPort,
  ];

  for (const test of tests) {
    test();
    console.log(`PASS ${test.name}`);
  }
}

run();
