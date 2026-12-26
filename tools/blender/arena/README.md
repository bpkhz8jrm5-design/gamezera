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

## PAINT, WARS and BRIDGE

These three do not use `lib/zarena.js`; their places are pictures or one small model, so there is nothing to light live.
All three stand things from `props.py` around (every prop is a function with its foot at y = 0; `fit()` puts it in place).

    python paint.py out 1 0        # one arena (0..5) as a single picture with the slant of the game, plus its water mask
    python paint.py out 1 sprites  # what stands on the decks, the gull and the buoy
    python pack.py out paint PART
    python wars.py out 1.5 kanyon  # one battlefield: the land (f) and the wall behind it (b); layouts come from wars.json
    python pack.py out wars LAND
    python bridge.py out 1 3 look  # a quick picture of mood 3; without look: bakes the model and its picture
    python pack.py out bridge SETS

`wars.json` is a copy of the outlines in `MAPS` of `wars.html`. If a map changes there, change it here too and render that
map again: the game works out what is solid from its own outlines, the picture is only laid over them.
Old drawing code that is still called somewhere fails only when that moment of the match comes. After removing it, check
the module for names that no longer exist (`npx eslint` with only the rule `no-undef`) and play a match to the end.
