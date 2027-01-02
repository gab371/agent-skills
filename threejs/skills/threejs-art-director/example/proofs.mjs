import { chromium } from 'playwright'
import { createServer } from 'vite'
import { mkdirSync } from 'node:fs'
import { looks } from './studio/looks.js'
import assert from 'node:assert/strict'

const model = process.argv.includes('--model')
const out = model ? 'proofs/model' : 'proofs'
mkdirSync(out, { recursive: true })
const server = await createServer({ server: { host: '127.0.0.1' } })
let browser
try {
  await server.listen()
  const base = new URL(server.resolvedUrls.local[0])
  if (model) base.searchParams.set('model', '1')
  browser = await chromium.launch({ channel: 'chrome', args: ['--enable-gpu'] })
  const page = await browser.newPage({ viewport: { width: 1200, height: 750 } })
  const errors = []
  page.on('console', (m) => {
    if (m.type() === 'error' || /shader error/i.test(m.text())) errors.push(m.text())
  })
  page.on('pageerror', (e) => {
    console.error(e.message)
    errors.push(e.message)
  })
  for (const look of Object.keys(looks)) {
    base.searchParams.set('look', look)
    base.searchParams.set('still', '1')
    await page.goto(base.href)
    await page.waitForFunction(() => window.__gameDebug__?.getMetrics().drawCalls > 0, null, {
      timeout: 10000,
    })
    const metrics = await page.evaluate(() => window.__gameDebug__.getMetrics())
    console.log(look, metrics)
    assert.equal(metrics.style, look)
    assert.ok(metrics.drawCalls <= 150)
    await page.screenshot({ path: `${out}/${look}.jpg`, quality: 94 })
    assert.deepEqual(errors, [])
  }
} finally {
  await browser?.close()
  await server.close()
}
