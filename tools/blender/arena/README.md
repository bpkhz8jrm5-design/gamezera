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

Party and Snow draw with their own small renderer, so they have their own files:

    python party_island.py out 1 land; python party_island.py out 1 props      # the island: two floor pictures, the props' picture and party.bin
    python party_actors.py out; python party_hall.py out 1       # things that move, the throne room of the finale
    python party_slim.py out                                     # drops faces of the island no camera can see
    python party_put.py out                                      # into a/ and into the ART line of party.html
    python snow.py out 0..4 w|u .9; python snow_sprites.py out2  # the five places (wide, upright), the small characters and the ice drum
    python snow_put.py out out2                                  # into a/ and into snow.html (names, crystals, colour below)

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

    python wars_things.py out 1     # barrel, chest, grenades, targets...: strips of poses for THINGS in wars.html

`wars.json` is a copy of the outlines in `MAPS` of `wars.html`. If a map changes there, change it here too and render that
map again: the game works out what is solid from its own outlines, the picture is only laid over them.

## Keeping it fast

- `slim.py out_dir game` runs between the bake and `pack.py`: it drops every face no camera of the game can see. Add the game's camera range to `CAM` first.
- Draw the big baked model with `AR.tiles` instead of `AR.fixed`; parts outside the picture are then skipped.
- When the camera looks down steeply, set the pictures' `anisotropy` to 1. In BLAST that alone was worth a fifth of the frame.
- Compare the frame time with the version before the change, one game at a time on an idle machine.

## Games with several places: TICK and DISCO

    python tick.py out kum .3 view      # kum win lav sek ay dip; "floor" or "props" instead of view bakes one half
    python disco.py out orman .3 view   # sahne (the stage) sehir orman retro uzay deniz kis
    SI=0.5 SIG=kum,win,lav,sek,ay,dip python pack.py out tick ARENA
    SI=0.5 SIG=sehir,orman,retro,deniz,kis python pack.py out disco ARENA

Bake every place into the same `out`, then pack once. `party.py` holds what the places share (palms, pines, snowmen,
igloos, castles, mushrooms, corals, planets…). In the games only two places are in memory: the one being played and the
next, which loads quietly a few seconds after the match has started (`fetchPlace` in the html).

PUZZLE is a flat page: `puzzle.py` makes finished photographs (two tables, the frame, the edge of a piece, watch, buttons) and
the page puts them in place with CSS. `python puzzle.py hq 1 && python pack.py hq puzzle TABLE`; no gltfpack needed.

CLIMB is a 2D canvas: `climb.py` makes the floors (ten styles, three widths, each with a light-only picture that pulses with the beat)
and the things on them (jelly, belt, spring, chests, coin, hoverboard). `python climb.py hq 1 && python pack.py hq index CLIMB`.
`climb_things.py` makes everything that stands, rolls or flies there (one strip of poses each) and `climb_places.py` the ten scenes behind.
Both take the same `out quality [name]`; put all their `*.json` into one folder with those of `climb.py`, then pack once.

`things.py` makes everything that comes and goes during the event rounds of Snow, Bridge and Paint: animals, prizes, powers, crowns,
balloons, Paint's obstacles. No light is baked into them; colour, gloss and glow sit in the corners of the meshes, and
`lib/zthings.js` lights and draws them; ROCK's stage, crowd, notes and instruments come from there too and are drawn by `lib/zrock.js`. `python tools/blender/arena/things.py out snow bridge paint rock ortak` writes `a/<hash>.bin` and the
`const THINGS = ...` line of each game; add `view` to get a picture of all models instead.
