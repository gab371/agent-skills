import { cpSync, mkdirSync, writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { resolve, dirname, join } from 'node:path'
import { direction, looks } from '../studio/looks.js'

const [folder, look = 'nintendo', mode = 'demo', ...rest] = process.argv.slice(2)
if (!folder || !['demo', 'modules'].includes(mode) || rest.length) {
  console.error(`node create.mjs NEW_DIRECTORY [${Object.keys(looks).join('|')}] [demo|modules]`)
  process.exit(2)
}
const palette = direction(look)
const dest = resolve(folder),
  src = fileURLToPath(new URL('..', import.meta.url))
mkdirSync(dirname(dest), { recursive: true })
mkdirSync(dest) // EEXIST is intentional: don't replace the user's scene.
const write = (path, data) =>
  writeFileSync(join(dest, path), JSON.stringify(data, null, 2) + '\n', { flag: 'wx' })
cpSync(join(src, 'studio'), join(dest, 'studio'), { recursive: true })
write('art.json', { look, custom: {}, seed: 73, quality: 'high' })
write('palette.json', palette)
if (mode === 'demo') {
  cpSync(join(src, 'example'), dest, { recursive: true })
  write('package.json', {
    name: 'airmail',
    private: true,
    type: 'module',
    scripts: {
      dev: 'vite',
      build: 'vite build',
      test: 'node test.mjs',
      proofs: 'node proofs.mjs',
      palette: 'node palette.mjs',
    },
    dependencies: { three: '0.188.0' },
    devDependencies: { vite: '7.3.8', playwright: '1.59.0' },
  })
  writeFileSync(join(dest, '.gitignore'), 'node_modules/\ndist/\n', { flag: 'wx' })
}
console.log(dest, mode === 'demo' ? '→ npm install && npm run dev' : '→ import ./studio/stage.js')
