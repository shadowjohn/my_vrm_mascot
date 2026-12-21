// Run against the repository assets, independent of the author's output directory.
const path = require('node:path')
const { pathToFileURL } = require('node:url')
const fs = require('node:fs')
const assert = require('node:assert/strict')
const { createHash } = require('node:crypto')
const { chromium } = require('../../skills/vrm-animation-director/scripts/node_modules/playwright')
const root = path.resolve(__dirname, '../..')
const dir = path.resolve(root, 'docs/tall-cast-v1')
const actors = require('../../docs/tall-cast-v1/sources.json')
const origins = require('../../docs/tall-cast-v1/BLEND-ORIGINS.json')
const digest = file => createHash('sha256').update(fs.readFileSync(file)).digest('hex')
async function main() {
  assert.equal(Object.keys(actors).length, 10)
  assert.equal(Object.keys(origins).length, 7)
  for (const [name, {vrm, vrma}] of Object.entries(actors)) {
    for (const asset of [vrm, vrma]) assert.equal(digest(path.resolve(root, asset.path)), asset.sha256, asset.path)
    if (!(name in origins)) continue
    const base = path.join(dir, name)
    const info = require(path.join(base, 'manifest.json'))
    assert.equal(digest(path.join(base, name + '-Multiview.blend')), origins[name].portable_blend_sha256)
    assert.equal(digest(path.join(base, name + '-Multiview.html')), info.html)
    assert.equal(info.model, vrm.sha256)
    assert.equal(info.motion.Relax, vrma.sha256)
    const palms = path.resolve(root, vrma.path.replace('-relax.', '-palms.'))
    assert.equal(digest(palms), info.motion.Palms)
    if (name === 'Hayama') assert.equal(digest(path.resolve(root, 'motions/gestures/hayama-tall-wave.vrma')), info.motion.Wave)
  }
  const browser = await chromium.launch({ channel:'chrome' })
  try {
    const context = await browser.newContext({ offline:true, viewport:{ width:1600, height:900 } })
    const errors = []
    context.on('page', p => p.on('pageerror', e => errors.push(e.message)))
    const page = await context.newPage()
    await page.goto(pathToFileURL(path.resolve(dir, 'index.html')).href)
    for (const url of await page.locator('a').evaluateAll(links => links.map(a => a.href))) {
      assert.ok(fs.existsSync(new URL(url)), url)
    }
    assert.equal(await page.locator('main img').count(), 20)
    assert(await page.evaluate(() => [...document.images].every(img => img.naturalWidth > 0)))
    for (const id of ['Tall','Q','both']) {
      await page.locator('button[data-view="'+id+'"]').click()
      assert.equal(await page.locator('main a:visible').count(), id === 'both' ? 20 : 10)
    }
    await page.getByRole('link',{name:'七人表情表'}).click()
    await page.getByRole('button',{name:'眨眼'}).click()
    assert.equal(await page.locator('main a:visible').count(), 7)
    assert(await page.evaluate(() => [...document.images].every(img => img.naturalWidth > 0)))
    const seen = new Set()
    for (const link of await page.locator('main a:visible').all()) {
      const [popup] = await Promise.all([page.waitForEvent('popup'), link.click()])
      await popup.waitForSelector('body[data-ready="true"]', {timeout:45000})
      await popup.locator('[data-lens=face]').click()
      await popup.locator('[data-mouth=laugh]').click()
      assert.equal(await popup.evaluate(() => window.guide.expression().happy), 1)
      seen.add(popup.url())
      console.log(await popup.title())
      await popup.close()
    }
    assert.equal(seen.size,7)
    await page.getByRole('link',{name:'全員站姿'}).click()
    await page.getByRole('link',{name:'魏小姐 1v9'}).click()
    await page.waitForFunction(() => document.querySelector('video')?.readyState >= 2)
    assert.deepEqual(await page.locator('video').evaluate(v => [v.videoWidth,v.videoHeight,v.duration]), [1920,1080,60])
    assert.deepEqual(errors,[])
    console.log('Ten pairs, seven players and offline film link passed.')
  } finally { await browser.close() }
}
main().catch(e => { console.error(e); process.exitCode = 1 })
