# Arenas in Blender

Each game's place is modelled and lit in Blender. The light is calculated once (Cycles) and stored in pictures, so a
phone only draws textured meshes without any lamp maths. Only players and moving things are lit live.

    pip install bpy scipy scikit-image && npm i gltfpack
    python blast.py out .3 view         # a quick picture from the game's camera: out/view.png
    python blast.py out .3              # a fast bake at low quality, to wire up and check the game
    python blast_actors.py out          # things that move
    GLTFPACK=…/gltfpack python pack.py out blast ARENA   # into a/ and into the ARENA line of blast.html
    python blast.py hq 1                # the final bake (10 to 25 minutes on 4 cores), then pack again

* `kit.py` parts (`box lathe ball tube plate`), painted materials, `camera()` (photographs a floor from above or a wall
  from the front: any detail is free there), `bake()` (props into one picture), `shade()` (moving things: paint and
  creases go into vertex colours), `export()`. Coordinates are the game's own: x right, y up, z toward the camera.
* `<game>.py` the place, `<game>_actors.py` what moves in it.
* `lib/zarena.js` loads and draws it: `bakedTex shapes baked fixed plant catcher bulbs`.

Rules that keep it fast: floor and wall pictures at most 2048 wide, one prop picture, static props under 60k triangles,
no live shadow from anything static, `AR.catcher` only where the floor needs the players' shadows. The solid shapes and
positions of the game (collision, lanes, spawn points) never change: model exactly on top of them.

Old drawing code that is still called somewhere fails only when that moment of the match comes. After removing it, check
the module for names that no longer exist (`npx eslint` with only the rule `no-undef`) and play a match to the end.

PUZZLE is a flat page: `puzzle.py` makes finished photographs (two tables, the frame, the edge of a piece, watch, buttons) and
the page puts them in place with CSS. `python puzzle.py hq 1 && python pack.py hq puzzle TABLE`; no gltfpack needed.

CLIMB is a 2D canvas: `climb.py` makes the floors (ten styles, three widths, each with a light-only picture that pulses with the beat)
and the things on them (jelly, belt, spring, chests, coin, hoverboard). `python climb.py hq 1 && python pack.py hq index CLIMB`.
