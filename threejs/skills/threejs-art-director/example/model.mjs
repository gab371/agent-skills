import { readFileSync, mkdirSync, writeFileSync } from 'node:fs'
import assert from 'node:assert/strict'

if (process.argv.length !== 3) throw Error('node model.mjs path/to/asset.glb')
const bytes = readFileSync(process.argv[2])
assert.equal(bytes.toString('ascii', 0, 4), 'glTF')
assert.equal(bytes.readUInt32LE(4), 2)
assert.equal(bytes.readUInt32LE(8), bytes.length)
const doc = JSON.parse(bytes.toString('utf8', 20, 20 + bytes.readUInt32LE(12)))
assert.ok(doc.meshes?.length, 'Expected a mesh')
assert.ok(!doc.extensionsRequired?.length, 'Decode compressed assets before importing')
assert.ok(![...(doc.buffers ?? []), ...(doc.images ?? [])].some((x) => x.uri), 'Use an embedded GLB')
mkdirSync('public', { recursive: true })
writeFileSync('public/hero.glb', bytes, { flag: 'wx' })
console.log('Open /?model=1 · to replace it, first move public/hero.glb aside.')
