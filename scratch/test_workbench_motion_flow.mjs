import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';

const html = readFileSync('data.html', 'utf8');
const names = ['pairedPreviewUrl', 'itemPreviewUrl', 'vrmaPreviewUrl', 'rowActionsHtml'];
const code = names.map((name) => {
  const fn = html.match(new RegExp('    function ' + name + '\\(item\\) \\{[\\s\\S]*?\\n    \\}'));
  assert.ok(fn, name);
  return fn[0];
}).join('\n');
const { itemPreviewUrl, rowActionsHtml } = runInNewContext(
  code + '\n({itemPreviewUrl, rowActionsHtml});',
  { assetUrl: (path) => path || '' },
);
const paired = { id: 28, source_kind: 'vrma', vrma_path: '/walk.vrma', pose_json_path: '/walk.json' };
assert.equal(itemPreviewUrl(paired), 'demo_vrma_vs_pose_json.html?poseId=28');
const actions = rowActionsHtml(paired);
assert.match(actions, /poseId=28/);
assert.doesNotMatch(actions, /demo_vrma\.html|pose_demo\.html/);
assert.match(actions, /convert-vrma-pose-json/);
assert.match(actions, /data-action="edit"/);
assert.equal(itemPreviewUrl({ ...paired, pose_json_path: '' }), 'demo_vrma.html?url=%2Fwalk.vrma');
assert.equal(itemPreviewUrl({ id: 2, source_kind: 'pose_json' }), 'pose_demo.html?id=2');
assert.equal(itemPreviewUrl({ ...paired, vrma_path: '' }), 'pose_demo.html?id=28');
assert.doesNotMatch(rowActionsHtml({ ...paired, id: 0 }), /對照動作/);
for (const [file, targets] of [
  ['character_pool.html', ['data.html', 'mascot_runtime.html']],
  ['data.html', ['character_pool.html', 'mascot_runtime.html']],
  ['mascot_runtime.html', ['character_pool.html', 'data.html']],
]) {
  const header = readFileSync(file, 'utf8').match(/<header\b[\s\S]*?<\/header>/)[0];
  for (const target of targets) assert.ok(header.includes('href="' + target + '"'), file + ': ' + target);
}
console.log('PASS workflow navigation and paired/single motion preview');