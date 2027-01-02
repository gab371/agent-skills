# Shape recipes

Copy [shapes.py](scripts/shapes.py) beside the two scripts. Inside a builder:

```python
from shapes import shell, rosette
green = paint("Glaze", palette["main"], .08, .24)
warm = paint("Petals", palette["accent"])
shell("Vase", green, (0,0,0), [(0,.24,.24,0), (.08,.29,.29,0),
      (.48,.36,.36,0), (.66,.14,.14,.02), (.73,.17,.17,.02)])
shell("Stem", green, (0,0,.7), [(0,.034,.034,0), (.45,.03,.03,.06),
      (.71,.025,.025,.02)], sides=10)
rosette("Bloom", warm, (.02,0,1.4), petals=11, radius=.44).rotation_euler.x = 1.03
dial("Pollen", paint("Gold", "#ffc54e"), (.02,-.05,1.42), .127,.128)
```

Use `(z, radiusX, radiusY, centerX)` rings from bottom to top. Keep the end radius small but positive. Give bases thickness and overlap adjacent parts. `shell()` returns an object; rotate it to align a fuselage or wheel. `rosette()` creates genuine double surfaces after applying the modifier.

- **Architecture:** three footprints: plinth (1.06× width), recessed entrance (0.90×), overshooting roof (1.14×). Stagger rows of actual tiles over a continuous roof. Counterbalance a bulky tower with a small awning and asymmetric sign. Only two highly detailed areas per façade.
- **Transport:** profile the shell with 7–12 rings including a chin, shoulder and waist. Assemble tire, rim, recessed hub, bolts and axle as nested shapes; use separate objects in Blender. Grouping for static export removes steering pivots. For live vehicles export moving parts separately.
- **Soft character:** skull about half the standing height, cheeks inset into the face, visibly thick ears and isolated dark eye sockets. Model straps over the surface rather than through the head. Preserve small negative spaces behind accessories. Save head center and radii for `velvet()` in Three.js.
- **Nature:** vary petal length, tilt and rhythm; use a second offset ring only near camera. Alternate continuous stems and low ground cover. A backlit edge should reveal an actual curled surface.
- **Low poly:** use 7–10 sides and `facets=True`; keep long planes clean. **Miniature:** use 24–40 sides, a broad rolled edge and two scales of hardware. **Cel:** simplify seams, don't stack dark outlines on thin antennae.
