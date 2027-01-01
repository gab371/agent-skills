import assert from 'node:assert/strict'
import * as T from 'three'
import { direction, looks } from './studio/looks.js'
import { finish, velvet } from './studio/finish.js'
import { chase } from './studio/motion.js'

for (const key of Object.keys(looks)) assert.equal(direction(key).title, looks[key].title)
assert.equal(direction('feature', { main: '#ac2030' }).main, '#ac2030')
assert.equal(direction().title, 'Nintendo Premium PBR')
assert.equal(direction('feature').title, 'Animated Feature')
assert.equal(direction('photoreal').photoreal, true)
for (const override of [{ main: 'unknown' }, { ao: 3 }, { fov: 0 }, { oops: true }]) {
  assert.throws(() => direction('feature', override))
}
assert.throws(() => direction('missing'))
assert.throws(() => finish(direction(), 'typo', '#ffffff'))
const root = new T.Group()
const a = velvet(root, '#ffac00', { count: 1000, mask: (_x, y) => +(y <= 0) })
const b = velvet(root, '#ffac00', { count: 1000, mask: (_x, y) => +(y <= 0) })
const g = a.mesh.geometry
assert.ok(g.instanceCount > 400 && g.instanceCount < 600)
assert.deepEqual(g.attributes.root.array, b.mesh.geometry.attributes.root.array)
for (let i = 0; i < g.instanceCount; i++) assert.ok(g.attributes.root.getY(i) <= 0)
const camera = new T.PerspectiveCamera()
const follow = chase(camera)
follow(new T.Vector3(), 0, 0, 1 / 60)
assert.equal(camera.position.z, 6)
a.mesh.onBeforeRender(null, null, camera)
assert.ok(g.instanceCount > 0)
camera.position.z = 25
a.mesh.onBeforeRender(null, null, camera)
assert.equal(g.instanceCount, 0)
a.dispose()
b.dispose()
assert.equal(root.children.length, 0)
console.log(
  'Directions, custom palette validation, mask, deterministic roots, camera, LOD and disposal passed',
)
