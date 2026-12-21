// Render only trusted local scenes. Playwright supplies the files without opening a server.
import { chromium } from 'playwright'
import { parseArgs } from 'node:util'
import { fileURLToPath } from 'node:url'
import { dirname, extname, join, resolve, sep } from 'node:path'
import { tmpdir } from 'node:os'
import { spawnSync } from 'node:child_process'
import {
  constants, copyFileSync, existsSync, mkdirSync, mkdtempSync, realpathSync, rmSync, writeFileSync,
} from 'node:fs'

const here = dirname(fileURLToPath(import.meta.url))
const skills = resolve(here, '../..')
const names = { motion: 'vrm-character-animation', action: 'vrm-action-choreography' }
const { values: args } = parseArgs({
  options: Object.fromEntries(
    'scene at out duration fps width height browser audio verify'.split(' ').map(k => [k, { type: 'string' }]),
  ),
})
const aliases = {
  three: '/deps/three/build/three.module.js',
  'three/addons/': '/deps/three/examples/jsm/',
  '@pixiv/three-vrm': '/deps/@pixiv/three-vrm/lib/three-vrm.module.js',
  '@pixiv/three-vrm-animation': '/deps/@pixiv/three-vrm-animation/lib/three-vrm-animation.module.js',
  '@3wa/actor': '/skills/vrm-character-animation/scripts/cast.js',
  '@3wa/fight': '/skills/vrm-action-choreography/scripts/fight.js',
  '@3wa/contact': '/skills/vrm-action-choreography/scripts/contact.js',
  '@3wa/stage': '/skills/vrm-animation-director/scripts/stage.js',
}

function number(key, fallback, min, max, multiple = 0) {
  const input = args[key] ?? fallback
  const n = Number(input)
  if (!String(input).trim() || !Number.isFinite(n) || n < min || n > max || (multiple && n % multiple))
    throw Error('Invalid --' + key + ' ' + input)
  return n
}

function settings() {
  const browser = args.browser ?? 'chrome'
  if (!['chrome', 'msedge', 'chromium'].includes(browser)) throw Error('Expected chrome, msedge or chromium')
  if (args.verify !== undefined) {
    if (![...Object.keys(names), 'all'].includes(args.verify) ||
        Object.keys(args).some(k => !['verify', 'browser'].includes(k)))
      throw Error('Use --verify motion|action|all [--browser chrome|msedge|chromium]')
    return { browser, checks: args.verify === 'all' ? Object.keys(names) : [args.verify] }
  }
  const still = args.at !== undefined
  if (!args.scene || !args.out || extname(args.out).toLowerCase() !== (still ? '.png' : '.mp4'))
    throw Error('Use --scene motion|action|file.mjs with --at SEC --out image.png or --out video.mp4')
  if (existsSync(args.out)) throw Error('Output already exists: ' + args.out)
  if (still && ['duration', 'audio', 'fps'].some(k => k in args)) throw Error('PNG accepts --at only')
  const width = number('width', 1280, 2, 8192, 2)
  const height = number('height', 720, 2, 8192, 2)
  const fps = number('fps', 30, 1, 120, 1)
  const duration = number('duration', 4, 1 / fps, 3600)
  const frames = Math.round(fps * duration)
  if (Math.abs(frames - fps * duration) > 1e-6) throw Error('Duration must span a whole number of frames')
  const custom = !Object.hasOwn(names, args.scene)
  if (custom && !/\.m?js$/i.test(args.scene)) throw Error('Expected motion, action or a JS module')
  const entry = custom ? '/take/main.mjs' : '/skills/vrm-animation-director/scripts/' + args.scene + '.js'
  return {
    browser, width, height, fps, duration, frames, entry,
    source: custom ? realpathSync(args.scene) : null,
    at: still ? number('at', 0, 0, 3600) : null,
    audio: args.audio === undefined ? null : realpathSync(args.audio),
    out: resolve(args.out),
  }
}

async function localPage(browser, config) {
  const page = await browser.newPage({ serviceWorkers: 'block', offline: true })
  const origin = 'http://vrm.local'
  const dirs = [
    ['/deps/', join(here, 'node_modules'), /\.js$/],
    ['/models/', resolve('models'), /\.vrm$/i],
    ['/motions/', resolve('motions'), /\.vrma$/i],
    ...[...Object.values(names), 'vrm-animation-director'].map(name =>
      ['/skills/' + name + '/scripts/', join(skills, name, 'scripts'), /\.m?js$/]),
  ]
  if (config.source) dirs.push(['/take/', dirname(config.source), /\.(m?js|vrma?)$/i])
  const errors = []
  page.on('pageerror', e => errors.push(e.message))
  page.on('console', m => {
    if (m.type() === 'error') errors.push(m.text())
    if (m.type() === 'log') console.log(m.text())
  })
  await page.route('**/*', async route => {
    const url = new URL(route.request().url())
    if (url.origin !== origin) return route.abort()
    if (url.pathname === '/') return route.fulfill({
      contentType: 'text/html',
      body: '<!doctype html><link rel="icon" href="data:,"><script type="importmap">' +
        JSON.stringify({ imports: aliases }) + '</script>',
    })
    try {
      const path = decodeURIComponent(url.pathname)
      const rule = dirs.find(([prefix, , allowed]) => path.startsWith(prefix) && allowed.test(path))
      if (!rule) throw Error('Unsupported asset')
      const [prefix, folder] = rule
      const root = realpathSync(folder)
      const file = path === '/take/main.mjs' ? config.source : realpathSync(resolve(root, path.slice(prefix.length)))
      if (!file.startsWith(root + sep)) throw Error('Outside asset directory')
      return await route.fulfill({ path: file, contentType: /\.m?js$/i.test(file) ? 'text/javascript' : 'application/octet-stream' })
    } catch (e) {
      console.error(url.pathname, e.message)
      return route.abort()
    }
  })
  await page.goto(origin + '/')
  return { page, check() { if (errors.length) throw Error(errors.join('\n')) } }
}

function run(cmd, argv) {
  const result = spawnSync(cmd, argv, { encoding: 'utf8', windowsHide: true })
  if (result.error) throw result.error
  if (result.status !== 0) throw Error(cmd + ': ' + result.stderr)
  return result.stdout
}

function encode(folder, { audio, fps, frames, duration, out }) {
  const target = join(folder, 'take.mp4')
  const sound = audio ? ['-i', audio, '-map', '0:v:0', '-map', '1:a:0', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000'] : []
  run('ffmpeg', [
    '-v', 'error', '-framerate', String(fps), '-i', join(folder, '%06d.jpg'), ...sound,
    '-t', String(duration), '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
    '-colorspace', 'bt709', '-c:v', 'libx264', '-preset', 'fast', '-crf', '16', '-movflags', '+faststart', target,
  ])
  const { streams } = JSON.parse(run('ffprobe', ['-v', 'error', '-of', 'json', '-show_streams', target]))
  const video = streams.find(s => s.codec_type === 'video')
  const track = streams.find(s => s.codec_type === 'audio')
  if (Number(video?.nb_frames) !== frames || !(Math.abs(video.duration - duration) < 0.001))
    throw Error('Unexpected video frame count or duration')
  if (audio && !(Math.abs(track?.duration - duration) < 0.03)) throw Error('Audio does not cover this take')
  run('ffmpeg', ['-v', 'error', '-xerror', '-i', target, '-f', 'null', '-'])
  copyFileSync(target, out, constants.COPYFILE_EXCL)
  console.log({ frames, fps, seconds: video.duration, audio: track?.codec_name ?? 'silent', out })
}

async function take({ page, check }, config) {
  const { entry, width, height, frames, at, out, fps, checks } = config
  if (checks) {
    for (const key of checks) {
      const url = '/skills/' + names[key] + '/scripts/verify.js'
      const result = await page.evaluate(async path => (await import(path)).verify(), url)
      check()
      console.log(key, JSON.stringify(result, null, 2))
    }
    return
  }
  await page.evaluate(async ({ entry, width, height }) => {
    const scene = await import(entry)
    const draw = await scene.setup(width, height)
    window.snapshot = async (t, still) => {
      const frame = await draw(t)
      if (!(frame instanceof HTMLCanvasElement) || frame.width !== width || frame.height !== height)
        throw Error('Expected a canvas of ' + width + ' x ' + height)
      return frame.toDataURL(still ? 'image/png' : 'image/jpeg', 0.97).split(',')[1]
    }
  }, { entry, width, height })
  check()
  mkdirSync(dirname(out), { recursive: true })
  const still = at !== null
  const folder = still ? null : mkdtempSync(join(tmpdir(), 'vrm-take-'))
  try {
    for (let i = 0; i < (still ? 1 : frames); i++) {
      const data = await page.evaluate(([t, png]) => window.snapshot(t, png), [at ?? i / fps, still])
      check()
      const file = still ? out : join(folder, String(i).padStart(6, '0') + '.jpg')
      writeFileSync(file, Buffer.from(data, 'base64'), { flag: 'wx' })
    }
    if (still) console.log({ at, width, height, out })
    else encode(folder, config)
  } finally {
    if (folder) rmSync(folder, { recursive: true, force: true })
  }
}

async function main() {
  const config = settings()
  const browser = await chromium.launch({
    channel: config.browser === 'chromium' ? undefined : config.browser,
    args: ['--ignore-gpu-blocklist', '--enable-unsafe-swiftshader'],
  })
  try {
    await take(await localPage(browser, config), config)
  } finally {
    await browser.close()
  }
}
main().catch(error => {
  console.error(error.message)
  process.exitCode = 1
})
