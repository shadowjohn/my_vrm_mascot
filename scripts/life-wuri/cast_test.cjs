// node scripts/life-wuri/cast_test.cjs [--all] [--no-portraits]
const fs = require('node:fs'), path = require('node:path')
const { pathToFileURL } = require('node:url')
const assert = require('node:assert/strict')
const root = path.resolve(__dirname, '../..')
const { chromium } = require(path.join(root, 'skills/vrm-animation-director/scripts/node_modules/playwright'))
const out = path.join(root, 'output/life-wuri/cast')
const all = process.argv.includes('--all')
const waiting = process.argv.includes('--no-portraits')
const exe = process.env.CHROME_PATH || [
  path.join(process.env.PROGRAMFILES || 'C:/Program Files', 'Google/Chrome/Application/chrome.exe'),
  path.join(process.env.LOCALAPPDATA || '', 'ms-playwright/chromium-1223/chrome-win64/chrome.exe'),
].find(p => fs.existsSync(p))

async function test() {
  const browser = await chromium.launch({ executablePath: exe, headless: true,
    args: ['--disable-background-networking', '--enable-unsafe-swiftshader'] })
  try {
    const page = await browser.newPage({ viewport: { width: 1440, height: 930 } })
    const errors = []
    page.on('pageerror', e => errors.push(e.message.slice(0, 200)))
    page.on('console', m => {
      if (m.type() === 'error' && !(waiting && m.location().url.includes('/portraits/')))
        errors.push(m.text().slice(0, 200))
    })
    await page.route(/^https?:/, route => { errors.push('External HTTP'); return route.abort() })
    await page.goto(pathToFileURL(path.join(out, 'index.html')).href)
    const people = await page.evaluate(() => window.PEOPLE)
    assert.equal(people.length, 20)
    assert.equal(await page.locator('.person').count(), 20)
    if (!waiting) assert(await page.evaluate(() => [...document.images].every(img => img.naturalWidth > 0)))
    async function ready(index, look = people[index].look) {
      const key = String(people[index].id).padStart(2, '0') + '-' + look
      await page.waitForFunction(() => ['error', 'true'].includes(document.body.dataset.ready),
        null, { timeout: 15000 })
      const state = await page.evaluate(() => {
        const q = s => document.querySelector(s)
        return [document.body.dataset.ready, document.body.dataset.actor,
          q('.person[aria-pressed="true"]').textContent, q('[data-look][aria-pressed="true"]').dataset.look,
          q('#download').getAttribute('href'), document.documentElement.scrollWidth - innerWidth]
      })
      if (state[0] === 'error') throw Error(errors.join(' | '))
      assert.deepEqual(state, ['true', key, people[index].name, String(look), 'vrm/' + key + '.vrm', 0])
    }
    async function capture(name) {
      if (!waiting) await page.screenshot({ path: path.join(out, 'viewer-' + name + '.png') })
    }
    await ready(0)
    await capture('desktop')
    for (const view of ['threequarter', 'side', 'back', 'face', 'front']) {
      await page.locator('[data-view="' + view + '"]').click()
      assert.equal(await page.locator('body').getAttribute('data-view'), view)
      if (view === 'face') await capture(view)
    }
    const first = people[0].look
    // Switch rapidly without intermediate waits, including a repeated key.
    await page.evaluate(() => {
      const buttons = document.querySelectorAll('.person')
      for (const n of [2, 4, 11, 4, 1]) buttons[n].click()
      document.querySelector('[data-look="0"]').click()
    })
    await ready(1, 0)
    await page.locator('#prev').click()
    await ready(0, first)
    await page.locator('#next').click()
    await ready(1, 0)
    const download = page.waitForEvent('download', { timeout: 5000 })
    await page.locator('#download').click()
    const got = await download
    assert(fs.readFileSync(await got.path()).equals(fs.readFileSync(path.join(out, 'vrm/02-0.vrm'))))
    console.log('Views, rapid changes, remembered outfit, VRM download OK')
    const checked = all ? people.length : 2
    for (let i = 0; i < checked; i++) {
      await page.locator('.person').nth(i).click()
      for (let j = 0; j < 4; j++) {
        await page.locator('[data-look="' + j + '"]').click()
        await ready(i, j)
      }
    }
    console.log(checked * 4, 'outfits displayed')
    assert.deepEqual(errors, [])
    // A corrupt payload must disable download and allow retry.
    await page.evaluate(() => {
      const original = window.castData
      window.castData = id => { window.castData = original; original(id + '-broken', '') }
      document.querySelector('[data-look="1"]').click()
    })
    await page.waitForFunction(() => document.body.dataset.ready === 'error')
    assert.equal(await page.locator('#download').getAttribute('href'), null)
    assert.equal(errors.length, 1)
    assert.match(errors.pop(), /Cannot load outfit/)
    await page.locator('[data-look="1"]').click()
    await ready(checked - 1, 1)
    await page.setViewportSize({ width: 390, height: 844 })
    await page.locator('.person').nth(14).click()
    await ready(14, all ? 3 : people[14].look)
    await page.locator('[data-look="' + people[14].look + '"]').click()
    await ready(14)
    await capture('phone')
    const box = await page.locator('#studio').boundingBox()
    await page.mouse.move(box.x + 120, box.y + box.height * .5)
    await page.mouse.down()
    await page.mouse.move(box.x + 180, box.y + box.height * .5)
    await page.mouse.up()
    assert.equal(await page.locator('body').getAttribute('data-view'), 'custom')
    await page.locator('#studio').press('Home')
    assert.equal(await page.locator('body').getAttribute('data-view'), 'front')
    for (const [width, height] of [[320, 640], [667, 375], [768, 1024], [1366, 768]]) {
      await page.setViewportSize({ width, height })
      const check = await page.evaluate(() => {
        const box = document.getElementById('studio').getBoundingClientRect()
        return [document.documentElement.scrollWidth - innerWidth,
          document.documentElement.scrollHeight - innerHeight, box.height > 112]
      })
      assert.deepEqual(check, [0, 0, true], 'Layout ' + width + 'x' + height + ' ' + check)
    }
    assert.deepEqual(errors, [])
    console.log('Recovery, phone layout, drag & Home OK')
  } finally { await browser.close() }
}
test().catch(e => { console.error(e); process.exitCode = 1 })
