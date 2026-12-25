"""Zera's 20 moves: keyed on Blender curves, feet planted with two-bone IK, then a spring pass so head, arms and hair follow through.

    python tools/blender/animate_zera.py zera_raw.glb zera.glb

Controls of a clip (each a function of p = 0..1, or a list of (p, value) keys that Blender interpolates):
  hip (x, y, z) metres off the rest pose   hr / sp / hd (rx, ry, rz) turn hips / spine / head: X+ nods forward, Y+ turns left, Z+ leans right
  aL aR (drop, forward, elbow, out, up): drop 1 = arm hangs, 0 = straight out, -1 = up     hL hR (rx, ry, rz) wrist     fist 0..1 (or fL fR)
  tL tR (out, y, z, pitch, yaw) foot off its rest place, rolls over ball or heel           lL lR (forward, knee, foot, out) legs without IK
  sq stretch, eye 1 open 0 shut, joy 0..1 laughing closed eyes, mouth 0..1, brow up, mad + angry - sad, frown 0..1
Durations and the moment of each hit / throw / landing are the ones the games were tuned to: do not move them."""
import sys, os, json, struct, math; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../rig'))
import bpy, numpy as np
from glb import GLB, worlds, m2q
TAU = 2 * math.pi; S, C = math.sin, math.cos; cl = lambda v: max(0., min(1., v)); ez = lambda v: cl(v) ** 2 * (3 - 2 * cl(v)); pos = lambda v: max(0., v)
def R(a, t): c, s = C(t), S(t); return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[a])
E3 = lambda v: R('y', v[1]) @ R('x', v[0]) @ R('z', v[2])
unit = lambda v: v / (np.linalg.norm(v) or 1)

# ---------------------------------------------------------------- Blender curves
act = bpy.data.actions.new('keys'); slot = act.slots.new('OBJECT', 'k'); strip = act.layers.new('l').strips.new(type='KEYFRAME'); bag = strip.channelbag(slot, ensure=True); NC = [0]
def curve(keys, loop):
    keys = [(k[0], k[1] if isinstance(k[1], (tuple, list)) else (k[1],)) for k in keys]; out = []
    for i in range(len(keys[0][1])):
        NC[0] += 1; f = bag.fcurves.new(f'["c{NC[0]}"]'); f.auto_smoothing = 'CONT_ACCEL'
        for p, v in keys: kp = f.keyframe_points.insert(p * 100, v[i]); kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO' if loop else 'AUTO_CLAMPED'
        if loop: f.modifiers.new('CYCLES')
        f.update(); out.append(f)
    return lambda p: [f.evaluate(p * 100) for f in out]

# ---------------------------------------------------------------- the moves
swing = lambda p, k: S((p + k) * TAU)
REL = (1.02, .1, .42, 0, 0)          # a relaxed arm
def feet(l=0, y=.0): return {'tL': [(0, (l, 0, 0, 0, .12))], 'tR': [(0, (l, 0, 0, 0, .12))]}
def add(a, b): return tuple(x + y for x, y in zip(a, b))
def gait(keys): f = curve(keys, True); return (lambda p: f(p)), (lambda p: f(p + .5))
RUN = gait([(0, (0, 0, .15, -.22, 0)), (.07, (0, 0, .1, 0, 0)), (.2, (0, 0, -.03, .06, 0)), (.35, (0, .004, -.17, .8, 0)), (.49, (0, .13, -.21, 1.3, 0)), (.67, (0, .155, -.03, .75, 0)), (.84, (0, .08, .15, .0, 0)), (.94, (0, .022, .175, -.28, 0))])
WALK = gait([(0, (0, 0, .125, -.34, .08)), (.08, (0, 0, .09, 0, .08)), (.3, (0, 0, -.04, 0, .08)), (.5, (0, .002, -.125, .5, .08)), (.62, (0, .045, -.125, .75, .05)), (.78, (0, .06, .02, .25, .02)), (.92, (0, .028, .13, -.25, .06))])
blinks = lambda *at: (lambda p: min(1 - .94 * max(0, 1 - abs(p - a) / w) ** .6 for a, w in at))
CLIPS = {
 # weight rolls from foot to foot, a look around, a small smile
 'idle': dict(d=4, loop=1, fps=15, hip=lambda p: (.014 * swing(p, 0), -.014 + .005 * swing(p * 2, .1), .004), hr=lambda p: (0, .05 * swing(p, .1), -.035 * swing(p, 0)), sp=lambda p: (.03 + .03 * swing(p * 2, .15), -.05 * swing(p, .1), .05 * swing(p, -.03)),
   hd=[(0, (.0, 0, 0)), (.2, (.02, .04, .02)), (.29, (.06, .1, .02)), (.36, (-.03, .52, .09)), (.5, (-.01, .5, .07)), (.57, (.07, .1, .0)), (.65, (-.02, -.46, -.08)), (.78, (0, -.43, -.06)), (.88, (.04, -.05, 0))],
   aL=lambda p: (1.04 - .05 * swing(p * 2, .0), .09 + .06 * swing(p, .2), .4 + .06 * swing(p * 2, -.1), 0, 0), aR=lambda p: (1.04 - .05 * swing(p * 2, .0), .09 - .06 * swing(p, .2), .4 + .06 * swing(p * 2, -.15), 0, 0), fist=.35, **feet(.012),
   sq=lambda p: .012 * swing(p * 2, .12), eye=blinks((.12, .03), (.3, .035), (.345, .02), (.585, .035), (.86, .03)), brow=[(0, 0), (.3, 0), (.38, .012), (.5, .008), (.6, 0), (.68, .01), (.85, 0)], mad=0),
 'run': dict(d=.625, loop=1, v=1.566, hip=lambda p: (.014 * C(p * TAU), -.022 + .034 * C(2 * TAU * (p - .43)), 0), hr=lambda p: (.14, .24 * C(p * TAU), .06 * S(p * TAU)), sp=lambda p: (.2 + .05 * C(2 * TAU * (p - .15)), -.46 * C(p * TAU - .15), -.06 * S(p * TAU)), hd=lambda p: (-.27 - .05 * C(2 * TAU * (p - .2)), .2 * C(p * TAU - .2), .04 * S(p * TAU)),
   aL=lambda p: (.86, -.15 - 1.12 * C(p * TAU - .1), 1.3 - .32 * C(p * TAU), -.1, 0), aR=lambda p: (.86, -.15 + 1.12 * C(p * TAU - .1), 1.3 + .32 * C(p * TAU), -.1, 0), fist=1, tL=RUN[0], tR=RUN[1], sq=lambda p: .05 * C(2 * TAU * (p - .38)), brow=.0, mad=.35, mouth=.62),
 'walk': dict(d=.92, loop=1, v=.66, hip=lambda p: (.022 * S(p * TAU), -.022 + .012 * C(2 * TAU * (p - .27)), 0), hr=lambda p: (.03, .15 * C(p * TAU), -.07 * S(p * TAU)), sp=lambda p: (.05, -.27 * C(p * TAU - .1), .1 * S(p * TAU)), hd=lambda p: (-.03 + .04 * C(2 * TAU * (p - .1)), .13 * C(p * TAU), -.05 * S(p * TAU)),
   aL=lambda p: (1.0, .02 - .72 * C(p * TAU - .2), .5 - .25 * C(p * TAU - .5), .04, 0), aR=lambda p: (1.0, .02 + .72 * C(p * TAU - .2), .5 + .25 * C(p * TAU - .5), .04, 0), fist=.4, tL=WALK[0], tR=WALK[1], sq=lambda p: .022 * C(2 * TAU * (p - .25)), eye=blinks((.55, .07)), brow=.004),
 # take off at 0, top at .5, touch down at .92: the game lifts the body
 'zıplama': dict(d=.8, hip=[(0, (0, .012, 0)), (.5, (0, 0, 0)), (.9, (0, 0, 0)), (1, (0, -.045, 0))], hr=[(0, (.1, 0, 0)), (.45, (-.06, .12, 0)), (.9, (.08, 0, 0))], sp=[(0, (-.14, 0, 0)), (.35, (.16, -.12, 0)), (.65, (.02, -.05, 0)), (.92, (.16, 0, 0)), (1, (.3, 0, 0))], hd=[(0, (-.28, 0, 0)), (.35, (-.02, 0, 0)), (.7, (.22, 0, 0)), (1, (-.12, 0, 0))],
   aL=[(0, (-.45, .25, .2, 0, 0)), (.22, (-.95, .2, .3, 0, 0)), (.5, (-.45, .1, .7, .1, 0)), (.75, (-.8, .15, .35, 0, 0)), (.92, (-.1, .25, .4, .1, 0)), (1, (.75, .3, .6, .1, 0))], aR=[(0, (-.45, .25, .2, 0, 0)), (.22, (-.95, .2, .3, 0, 0)), (.5, (-.3, .15, .8, .1, 0)), (.75, (-.8, .15, .35, 0, 0)), (.92, (-.1, .25, .4, .1, 0)), (1, (.75, .3, .6, .1, 0))], fist=[(0, .9), (.4, .2), (1, .4)],
   lL=[(0, (-.12, .1, .75, .05)), (.38, (1.2, 1.75, .35, .1)), (.62, (1.05, 1.3, .1, .12)), (.9, (.22, .25, -.1, .1)), (1, (.62, 1.12, 0, .12))], lR=[(0, (-.3, .25, .9, .05)), (.38, (.5, 1.45, .5, .1)), (.62, (.6, 1.15, .2, .12)), (.9, (.1, .22, .0, .1)), (1, (.62, 1.12, 0, .12))], sq=[(0, .13), (.3, .03), (.5, -.02), (.88, .09), (1, -.13)], mouth=[(0, .6), (.4, 1), (1, .7)], brow=[(0, .0), (.4, .02), (1, .005)]),
 'dash': dict(d=.5, hip=[(0, (0, -.03, 0)), (.22, (0, .01, .03)), (.75, (0, .015, .03)), (1, (0, -.02, 0))], hr=[(0, (.12, 0, 0)), (.2, (.4, 0, 0)), (.75, (.38, 0, 0)), (1, (.14, 0, 0))], sp=[(0, (.1, 0, 0)), (.2, (.42, .1, 0)), (.75, (.38, .08, 0)), (1, (.12, 0, 0))], hd=[(0, (-.1, 0, 0)), (.2, (-.62, 0, 0)), (.75, (-.58, 0, 0)), (1, (-.2, 0, 0))],
   aL=[(0, (.9, .2, .6, 0, 0)), (.2, (.72, -1.35, .1, .25, 0)), (.75, (.74, -1.25, .12, .25, 0)), (1, (.95, -.3, .4, 0, 0))], aR=[(0, (.9, .2, .6, 0, 0)), (.2, (.72, -1.35, .1, .25, 0)), (.75, (.74, -1.25, .12, .25, 0)), (1, (.95, -.3, .4, 0, 0))], fist=.9, lL=[(0, (.3, .5, .1, .06)), (.2, (1.0, .85, .1, .06)), (.75, (.9, .75, .1, .06)), (1, (.35, .4, 0, .06))], lR=[(0, (-.1, .4, .3, .06)), (.2, (-.85, .3, .8, .06)), (.75, (-.75, .3, .7, .06)), (1, (-.2, .3, .3, .06))], sq=[(0, -.08), (.2, .13), (.7, .08), (1, -.02)], mad=1, brow=-.004, mouth=[(0, .3), (.2, .8), (1, .4)]),
 'get hit': dict(d=.6, hip=[(0, (0, -.01, 0)), (.12, (0, .03, -.03)), (.3, (0, .02, -.05)), (.5, (0, -.055, -.03)), (.75, (0, -.01, 0)), (1, (0, -.014, 0))], hr=[(0, (0, 0, 0)), (.12, (-.2, .4, 0)), (.35, (-.16, .3, 0)), (.6, (.1, -.08, 0)), (1, (0, 0, 0))], sp=[(0, (0, 0, 0)), (.12, (-.55, .3, .1)), (.35, (-.42, .22, .08)), (.6, (.34, -.1, 0)), (.82, (-.06, 0, 0)), (1, (0, 0, 0))], hd=[(0, (0, 0, 0)), (.14, (.3, .1, .32)), (.3, (-.5, .15, .3)), (.6, (.3, -.1, -.08)), (.82, (-.08, 0, 0)), (1, (0, 0, 0))],
   aL=[(0, REL), (.14, (-.1, .95, .25, .1, 0)), (.35, (.05, .8, .5, .1, 0)), (.65, (1.12, -.3, .5, 0, 0)), (1, REL)], aR=[(0, REL), (.14, (-.3, .75, .25, .1, 0)), (.35, (-.1, .6, .5, .1, 0)), (.65, (1.12, -.3, .5, 0, 0)), (1, REL)], fist=[(0, .4), (.14, 0), (.5, .5), (1, .4)], tL=[(0, (0, 0, 0, 0, .1)), (.14, (.03, .11, .13, -.5, .2)), (.35, (.03, .07, .07, -.3, .2)), (.5, (.02, 0, -.01, 0, .15)), (1, (.01, 0, 0, 0, .12))], tR=[(0, (0, 0, 0, 0, .1)), (.14, (.03, .03, -.03, .2, .2)), (.35, (.03, .0, -.05, .1, .2)), (1, (.01, 0, 0, 0, .12))],
   sq=[(0, -.08), (.12, .08), (.32, .05), (.5, -.12), (.7, .04), (1, 0)], eye=[(0, .9), (.1, .06), (.6, .06), (.72, 1), (1, 1)], mouth=[(0, .3), (.1, .9), (.5, .7), (.75, 0), (1, 0)], brow=.01, mad=-.6),
 'push': dict(d=.55, hip=[(0, (0, -.02, 0)), (.17, (0, -.055, -.05)), (.34, (0, -.04, .075)), (.62, (0, -.04, .07)), (1, (0, -.014, 0))], hr=[(0, (0, 0, 0)), (.17, (-.12, 0, 0)), (.34, (.2, 0, 0)), (.62, (.17, 0, 0)), (1, (0, 0, 0))], sp=[(0, (.02, 0, 0)), (.17, (-.3, 0, 0)), (.34, (.4, 0, 0)), (.62, (.32, 0, 0)), (1, (.03, 0, 0))], hd=[(0, (0, 0, 0)), (.17, (.2, 0, 0)), (.34, (-.5, 0, 0)), (.62, (-.4, 0, 0)), (1, (0, 0, 0))],
   aL=[(0, REL), (.17, (.62, -.6, 1.95, .1, 0)), (.34, (.08, .5, .02, 1.42, 0)), (.62, (.12, .45, .1, 1.35, 0)), (1, REL)], aR=[(0, REL), (.17, (.62, -.6, 1.95, .1, 0)), (.34, (.08, .5, .02, 1.42, 0)), (.62, (.12, .45, .1, 1.35, 0)), (1, REL)], hL=[(0, (0, 0, 0)), (.17, (0, 0, .5)), (.34, (0, 0, 1.0)), (.62, (0, 0, .9)), (1, (0, 0, 0))], hR=[(0, (0, 0, 0)), (.17, (0, 0, -.5)), (.34, (0, 0, -1.0)), (.62, (0, 0, -.9)), (1, (0, 0, 0))], fist=[(0, .4), (.2, .1), (.34, 0), (.62, 0), (1, .4)],
   tL=[(0, (0, 0, 0, 0, .1)), (.18, (0, .035, .04, -.2, .05)), (.32, (0, 0, .15, 0, .05)), (.65, (0, 0, .15, 0, .05)), (.82, (0, .03, .06, 0, .1)), (1, (.01, 0, 0, 0, .12))], tR=[(0, (0, 0, 0, 0, .1)), (.34, (.01, 0, -.08, .45, .2)), (.62, (.01, 0, -.08, .4, .2)), (.85, (.01, .01, -.03, .2, .15)), (1, (.01, 0, 0, 0, .12))], sq=[(0, 0), (.17, -.1), (.34, .07), (.6, .02), (1, 0)], mad=[(0, .4), (.2, 1), (.7, 1), (1, 0)], mouth=[(0, 0), (.18, 0), (.32, 1), (.65, .8), (.85, 0), (1, 0)]),
 'throw': dict(d=.65, hip=[(0, (0, -.014, 0)), (.33, (-.02, -.04, -.045)), (.52, (.01, -.05, .06)), (.72, (.01, -.05, .06)), (1, (0, -.014, 0))], hr=[(0, (0, 0, 0)), (.33, (-.08, -.55, 0)), (.5, (.12, .4, 0)), (.72, (.12, .45, 0)), (1, (0, 0, 0))], sp=[(0, (.02, 0, 0)), (.35, (-.24, -.5, -.12)), (.52, (.4, .45, .1)), (.72, (.42, .5, .08)), (1, (.03, 0, 0))], hd=[(0, (0, 0, 0)), (.33, (.08, .95, .05)), (.52, (-.32, -.6, 0)), (.72, (-.3, -.7, 0)), (1, (0, 0, 0))],
   aR=[(0, REL), (.2, (.5, -.5, 1.0, -.4, 0)), (.36, (-.45, -.1, .7, -.75, 1.0)), (.45, (-.55, .1, .5, .3, 1.0)), (.53, (-.12, .3, .1, 1.35, .1)), (.72, (.75, .5, .4, 1.3, 0)), (1, REL)], aL=[(0, REL), (.34, (.08, .35, .15, 1.0, 0)), (.53, (.85, -.55, 1.3, 0, 0)), (.75, (.95, -.5, 1.2, 0, 0)), (1, REL)], fL=[(0, .4), (.34, .1), (.55, .8), (1, .4)], fR=[(0, .5), (.44, 1), (.52, 0), (.75, .1), (1, .4)],
   tL=[(0, (0, 0, 0, 0, .1)), (.2, (0, .1, .06, -.2, .05)), (.34, (0, .09, .14, -.4, .05)), (.45, (0, 0, .15, 0, .05)), (.75, (0, 0, .15, 0, .05)), (.88, (0, .03, .06, 0, .1)), (1, (.01, 0, 0, 0, .12))], tR=[(0, (0, 0, 0, 0, .1)), (.34, (.02, 0, -.04, 0, .5)), (.52, (.01, 0, -.09, .6, .2)), (.75, (.01, .005, -.08, .75, .15)), (1, (.01, 0, 0, 0, .12))], sq=[(0, 0), (.33, -.05), (.5, .07), (.7, 0), (1, 0)], mad=[(0, .2), (.3, 1), (.7, 1), (1, 0)], mouth=[(0, 0), (.4, .1), (.5, 1), (.7, .8), (.88, 0), (1, 0)]),
 'jump punch': dict(d=.7, hip=[(0, (0, -.014, 0)), (.23, (0, -.095, -.03)), (.42, (0, .07, .05)), (.55, (0, .11, .06)), (.72, (0, .04, .05)), (.82, (0, -.05, .02)), (1, (0, -.014, 0))], hr=[(0, (0, 0, 0)), (.23, (.1, -.6, 0)), (.42, (.08, .55, 0)), (.68, (.08, .5, 0)), (1, (0, 0, 0))], sp=[(0, (.02, 0, 0)), (.23, (.22, -.45, 0)), (.42, (.12, .55, .1)), (.68, (.12, .45, .06)), (.84, (.25, .1, 0)), (1, (.03, 0, 0))], hd=[(0, (0, 0, 0)), (.23, (-.25, .9, 0)), (.42, (-.2, -.95, 0)), (.68, (-.18, -.85, 0)), (1, (0, 0, 0))],
   aR=[(0, REL), (.24, (.62, -.75, 2.0, 0, 0)), (.42, (-.02, .15, .02, 1.5, 0)), (.66, (.02, .12, .1, 1.45, 0)), (.84, (.8, .3, .9, .4, 0)), (1, REL)], aL=[(0, REL), (.24, (.35, .4, 1.2, .9, 0)), (.42, (.75, -.7, 1.75, 0, 0)), (.68, (.75, -.6, 1.6, 0, 0)), (1, REL)], fist=1,
   tL=[(0, (0, 0, 0, 0, .1)), (.26, (0, 0, .03, 0, .1)), (.4, (0, .14, .14, -.2, .05)), (.62, (0, .14, .12, 0, .05)), (.8, (0, 0, .07, 0, .1)), (1, (.01, 0, 0, 0, .12))], tR=[(0, (0, 0, 0, 0, .1)), (.28, (0, 0, -.04, .4, .2)), (.42, (0, .06, -.14, 1.1, .1)), (.62, (0, .13, -.13, 1.0, .1)), (.82, (0, 0, -.04, .3, .1)), (1, (.01, 0, 0, 0, .12))], sq=[(0, 0), (.22, -.15), (.4, .13), (.6, .04), (.82, -.1), (1, 0)], mad=1, brow=-.003, mouth=[(0, 0), (.3, 0), (.4, 1), (.7, .8), (.9, 0), (1, 0)]),
 'yerden alma': dict(d=.8, hip=[(0, (0, -.014, 0)), (.42, (0, -.15, -.045)), (.58, (0, -.145, -.045)), (.85, (0, .004, 0)), (1, (0, -.014, 0))], hr=[(0, (0, 0, 0)), (.42, (.42, 0, 0)), (.58, (.4, 0, 0)), (.85, (-.04, 0, 0)), (1, (0, 0, 0))], sp=[(0, (.02, 0, 0)), (.42, (.62, 0, 0)), (.58, (.58, 0, 0)), (.85, (-.12, 0, 0)), (1, (.03, 0, 0))], hd=[(0, (0, 0, 0)), (.15, (.35, 0, 0)), (.42, (-.4, 0, 0)), (.58, (-.35, 0, 0)), (.8, (.1, 0, 0)), (1, (0, 0, 0))],
   aL=[(0, REL), (.42, (1.05, 1.05, .3, .1, 0)), (.6, (1.05, 1.05, .5, .1, 0)), (.85, (.9, .5, 1.2, .2, 0)), (1, REL)], aR=[(0, REL), (.42, (1.05, 1.05, .3, .1, 0)), (.6, (1.05, 1.05, .5, .1, 0)), (.85, (.9, .5, 1.2, .2, 0)), (1, REL)], fist=[(0, .4), (.38, 0), (.55, 1), (.9, .9), (1, .5)], tL=[(0, (.01, 0, 0, 0, .12)), (.42, (.035, 0, .02, .15, .45)), (.6, (.035, 0, .02, .15, .45)), (1, (.01, 0, 0, 0, .12))], tR=[(0, (.01, 0, 0, 0, .12)), (.42, (.035, 0, -.03, .5, .45)), (.6, (.035, 0, -.03, .5, .45)), (1, (.01, 0, 0, 0, .12))], sq=[(0, 0), (.4, -.03), (.75, .06), (1, 0)], eye=blinks((.12, .06)), brow=[(0, 0), (.5, .008), (1, 0)], mouth=[(0, 0), (.6, 0), (.75, .7), (.95, .5), (1, 0)]),
 # thrown on the back, bounces once, lies there
 'fall down + get up': dict(d=1.4, hip=[(0, (0, -.01, 0)), (.1, (0, .12, -.03)), (.2, (0, .06, -.07)), (.32, (0, -.265, -.12)), (.42, (0, -.17, -.13)), (.52, (0, -.27, -.14)), (.6, (0, -.25, -.14)), (.68, (0, -.27, -.14)), (1, (0, -.27, -.14))], hr=[(0, (0, 0, 0)), (.12, (-.5, .1, 0)), (.32, (-1.55, .05, 0)), (.42, (-1.32, .03, 0)), (.52, (-1.55, 0, 0)), (1, (-1.55, 0, 0))], sp=[(0, (0, 0, 0)), (.12, (.35, 0, 0)), (.32, (-.06, 0, 0)), (.42, (.14, 0, 0)), (.55, (-.03, 0, 0)), (1, (-.03, 0, 0))], hd=[(0, (0, 0, 0)), (.14, (.45, 0, 0)), (.33, (-.05, 0, 0)), (.42, (.35, 0, 0)), (.54, (-.04, 0, 0)), (.75, (0, .3, .05)), (1, (0, .34, .06))],
   aL=[(0, REL), (.12, (-.7, .5, .2, 0, 0)), (.32, (.1, .1, .2, 0, 0)), (.42, (-.25, .5, .2, 0, 0)), (.55, (.05, -.08, .25, 0, 0)), (1, (.05, -.08, .25, 0, 0))], aR=[(0, REL), (.12, (-.7, .5, .2, 0, 0)), (.32, (-.1, .1, .2, 0, 0)), (.42, (-.4, .5, .2, 0, 0)), (.55, (-.15, -.08, .5, 0, 0)), (1, (-.15, -.08, .5, 0, 0))], fist=[(0, .4), (.12, 0), (.6, .1), (1, .35)],
   lL=[(0, (.05, .1, 0, .1)), (.14, (1.15, .6, -.2, .15)), (.32, (.35, .3, .2, .2)), (.43, (.75, .65, .1, .2)), (.55, (.12, .32, .3, .26)), (1, (.12, .32, .3, .26))], lR=[(0, (.05, .1, 0, .1)), (.14, (.9, .9, -.2, .15)), (.32, (.3, .2, .2, .2)), (.43, (.65, .5, .1, .2)), (.55, (.03, .1, .35, .24)), (1, (.03, .1, .35, .24))], sq=[(0, -.06), (.1, .08), (.31, .0), (.34, -.05), (.44, .03), (.54, -.02), (.62, 0), (1, 0)], eye=[(0, 1), (.28, 1), (.32, .06), (1, .06)], mouth=[(0, .4), (.1, 1), (.36, .8), (.6, 0), (1, 0)], brow=[(0, .015), (.3, .015), (.5, 0), (1, 0)], mad=-.7, frown=[(0, 0), (.6, 0), (.68, 1), (1, 1)]),
 'stunned': dict(d=1.6, loop=1, hip=lambda p: (.024 * C(p * TAU), -.035 + .006 * C(2 * p * TAU), .018 * S(p * TAU)), hr=lambda p: (.06 * S(p * TAU), 0, .08 * C(p * TAU)), sp=lambda p: (.14 + .09 * S(p * TAU - .3), 0, .11 * C(p * TAU - .3)), hd=lambda p: (.12 + .24 * S(p * TAU - .9), .1 * S(p * TAU), .28 * C(p * TAU - .9)),
   aL=lambda p: (.95 + .06 * S(2 * p * TAU), .22 + .25 * S(p * TAU - .8), .35, 0, 0), aR=lambda p: (.95 - .06 * S(2 * p * TAU), .22 + .25 * C(p * TAU - .8), .35, 0, 0), fist=.15, **feet(.035), eye=lambda p: .42 + .08 * S(2 * p * TAU), brow=.008, mad=-.9, mouth=.55),
 'dizzy': dict(d=1.4, loop=1, hip=lambda p: (.055 * C(p * TAU), -.03 + .01 * C(2 * p * TAU), .02 * S(p * TAU)), hr=lambda p: (.12 * S(p * TAU), 0, .14 * C(p * TAU)), sp=lambda p: (.08 + .16 * S(p * TAU - .3), 0, .18 * C(p * TAU - .3)), hd=lambda p: (.32 * S(p * TAU - 1.0), .12 * C(p * TAU), .36 * C(p * TAU - 1.0)),
   aL=lambda p: (.5 + .32 * C(p * TAU - .5), .2 + .35 * S(p * TAU - .5), .45, 0, 0), aR=lambda p: (.5 - .32 * C(p * TAU - .5), .2 + .35 * S(p * TAU + .6), .45, 0, 0), fist=.05, tL=lambda p: (.03, .09 * pos(S(p * TAU)), .05 * S(p * TAU), .0, .2), tR=lambda p: (.03, .09 * pos(-S(p * TAU)), -.05 * S(p * TAU), .0, .2), eye=lambda p: .3 + .12 * S(2 * p * TAU), brow=.01, mad=-.9, mouth=.75),
 'sad': dict(d=3, loop=1, fps=15, hip=lambda p: (.006 * swing(p, 0), -.024 + .004 * swing(2 * p, 0), -.005), hr=(.04, 0, 0), sp=lambda p: (.36 + .04 * swing(2 * p, .1) + .05 * pos(S(p * TAU * 5)) * ez((p - .35) / .1) * (1 - ez((p - .62) / .1)), .04 * swing(p, 0), 0), hd=lambda p: (.36 + .03 * swing(2 * p, 0) - .06 * pos(S(p * TAU * 5)) * ez((p - .35) / .1) * (1 - ez((p - .62) / .1)), .26 * swing(p, 0), .06 * swing(p, .1)),
   aL=lambda p: (1.12, .34 + .04 * swing(2 * p, 0), .14, 0, 0), aR=lambda p: (1.12, .34 + .04 * swing(2 * p, .05), .14, 0, 0), fist=.2, tL=(-.012, 0, 0, 0, -.08), tR=(-.012, 0, 0, 0, -.08), sq=lambda p: -.02 + .012 * swing(2 * p, .1), eye=lambda p: min(.62, blinks((.2, .05), (.75, .05))(p)), brow=.006, mad=-1, frown=1),
 # stamps, then drops the head
 'kaybetme': dict(d=2.6, hip=[(0, (0, -.014, 0)), (.06, (-.02, -.005, 0)), (.13, (0, -.05, 0)), (.2, (-.02, -.005, 0)), (.27, (0, -.055, 0)), (.38, (0, -.02, 0)), (.55, (0, -.035, -.005)), (.8, (0, -.03, -.005)), (1, (0, -.034, -.005))], hr=[(0, (0, 0, 0)), (.06, (0, .14, 0)), (.13, (.05, -.05, 0)), (.2, (0, .16, 0)), (.27, (.05, -.05, 0)), (.4, (0, 0, 0)), (1, (.03, 0, 0))], sp=[(0, (.02, 0, 0)), (.06, (-.05, .1, 0)), (.13, (.24, 0, 0)), (.2, (-.05, .1, 0)), (.27, (.26, 0, 0)), (.4, (-.12, 0, 0)), (.56, (.42, 0, 0)), (.75, (.36, 0, 0)), (1, (.4, 0, 0))],
   hd=[(0, (0, 0, 0)), (.06, (-.12, -.2, 0)), (.13, (.12, .1, 0)), (.2, (-.12, -.2, 0)), (.27, (.12, .1, 0)), (.4, (-.42, 0, 0)), (.57, (.5, 0, 0)), (.68, (.44, .25, .05)), (.8, (.44, -.25, -.05)), (.92, (.44, .1, 0)), (1, (.46, 0, 0))], aL=[(0, (.95, .1, .6, 0, 0)), (.06, (.7, -.3, 1.5, 0, 0)), (.13, (1.0, .15, .7, 0, 0)), (.2, (.7, -.3, 1.5, 0, 0)), (.27, (1.0, .15, .7, 0, 0)), (.4, (.75, .1, .6, 0, 0)), (.58, (1.14, .4, .12, 0, 0)), (1, (1.12, .38, .14, 0, 0))], aR=[(0, (.95, .1, .6, 0, 0)), (.06, (.7, -.3, 1.5, 0, 0)), (.13, (1.0, .15, .7, 0, 0)), (.2, (.7, -.3, 1.5, 0, 0)), (.27, (1.0, .15, .7, 0, 0)), (.4, (.75, .1, .6, 0, 0)), (.58, (1.14, .4, .12, 0, 0)), (1, (1.12, .38, .14, 0, 0))], fist=[(0, 1), (.36, 1), (.55, .15), (1, .15)],
   tL=[(0, (.01, 0, 0, 0, .1)), (.06, (.01, .12, .07, 0, .1)), (.125, (.01, 0, .02, 0, .1)), (.2, (.01, .12, .07, 0, .1)), (.265, (.01, 0, .02, 0, .1)), (1, (0, 0, 0, 0, 0))], tR=[(0, (.01, 0, 0, 0, .1)), (1, (0, 0, 0, 0, 0))], sq=[(0, 0), (.06, .04), (.14, -.07), (.2, .04), (.28, -.07), (.4, .05), (.56, -.04), (1, -.02)], eye=[(0, 1), (.34, 1), (.38, .06), (.5, .06), (.58, .55), (1, .55)], mad=[(0, 1), (.32, 1), (.45, -1), (1, -1)], brow=[(0, -.004), (.35, -.004), (.5, .006), (1, .006)], mouth=[(0, .5), (.32, .7), (.4, .3), (.48, 0), (1, 0)], frown=[(0, 0), (.46, 0), (.5, 1), (1, 1)]),
 # two jumps with both arms up, knees tucked
 'victory': dict(d=1.6, loop=1, hip=lambda p: (0, (lambda s: .27 * pos(s) ** .85 - .085 * pos(-s) - .01)(S(p * TAU * 2 - .55)), 0), hr=lambda p: (0, .25 * S(p * TAU), 0), sp=lambda p: (-.12 * pos(S(p * TAU * 2 - .5)) + .24 * pos(-S(p * TAU * 2 - .35)), 0, .07 * S(p * TAU)), hd=lambda p: (-.22 * pos(S(p * TAU * 2 - .8)) + .14 * pos(-S(p * TAU * 2 - .6)), 0, .13 * S(p * TAU)),
   aL=lambda p: (lambda j, c: (-.42 - .6 * j + 1.0 * c, .15 + .35 * c, .85 - .75 * j + .6 * c, .1, 0))(pos(S(p * TAU * 2 - .75)), pos(-S(p * TAU * 2 - .75))), aR=lambda p: (lambda j, c: (-.42 - .6 * j + 1.0 * c, .15 + .35 * c, .85 - .75 * j + .6 * c, .1, 0))(pos(S(p * TAU * 2 - .75)), pos(-S(p * TAU * 2 - .75))), fist=1,
   tL=lambda p: (lambda j: (.02, (.27 * j ** .85 + .11 * j ** 1.5) if j else 0, .05 * j, .75 * j, .15))(pos(S(p * TAU * 2 - .55))), tR=lambda p: (lambda j: (.02, (.27 * j ** .85 + .05 * j ** 1.5) if j else 0, -.07 * j, 1.05 * j, .15))(pos(S(p * TAU * 2 - .55))), sq=lambda p: (lambda s: .1 * pos(s) * (1 - pos(s) * .6) - .13 * pos(-s))(S(p * TAU * 2 - .35)), joy=1, mouth=1, brow=.012),
 # the winner's dance: hips swing, one arm pumps at a time
 'kazanma': dict(d=2, loop=1, hip=lambda p: (.045 * S(p * TAU * 2), -.045 + .028 * C(p * TAU * 4), 0), hr=lambda p: (0, .28 * S(p * TAU * 2 - .3), -.14 * S(p * TAU * 2)), sp=lambda p: (.05 + .06 * C(p * TAU * 4 + .6), -.3 * S(p * TAU * 2 - .4), .2 * S(p * TAU * 2 - .2)), hd=lambda p: (-.06 + .12 * C(p * TAU * 4 - .6), .12 * S(p * TAU * 2), -.16 * S(p * TAU * 2 - .7)),
   aL=lambda p: (lambda on, k: (.82 - 1.5 * on - .3 * on * k, .1 + .25 * on - .35 * (1 - on) * k, 1.5 - .95 * on * k - .2 * on, .1, 0))(ez(.5 + 1.4 * S(p * TAU)), .5 + .5 * C(p * TAU * 4 - .5)), aR=lambda p: (lambda on, k: (.82 - 1.5 * on - .3 * on * k, .1 + .25 * on - .35 * (1 - on) * k, 1.5 - .95 * on * k - .2 * on, .1, 0))(ez(.5 - 1.4 * S(p * TAU)), .5 + .5 * C(p * TAU * 4 - .5)), fist=1,
   tL=lambda p: (.045, 0, 0, .42 * pos(-S(p * TAU * 2)) , .2), tR=lambda p: (.045, 0, 0, .42 * pos(S(p * TAU * 2)), .2), sq=lambda p: .04 * C(p * TAU * 4 - .3), joy=lambda p: 1. if .06 < p < .56 else 0., mouth=1, brow=.01),
 'cheer': dict(d=1.2, loop=1, hip=lambda p: (.012 * S(p * TAU), .13 * abs(S(p * TAU)) ** 1.2 - .05 * (1 - abs(S(p * TAU))) ** 2 - .01, 0), hr=lambda p: (0, .18 * S(p * TAU), 0), sp=lambda p: (-.06 + .16 * (1 - abs(S(p * TAU))) ** 2, 0, .13 * S(p * TAU - .3)), hd=lambda p: (-.16, 0, -.17 * S(p * TAU - .6)), aL=lambda p: (-.92 + .24 * S(p * TAU * 2 - .4), .1, .4 + .25 * S(p * TAU * 2 - 1.1), .05, 0), aR=lambda p: (-.92 + .24 * S(p * TAU * 2 + .6), .1, .4 + .25 * S(p * TAU * 2 - .1), .05, 0), fist=.0,
   hL=lambda p: (0, 0, .3 * S(p * TAU * 4)), hR=lambda p: (0, 0, .3 * S(p * TAU * 4 + 1)), tL=lambda p: (lambda j: (.02, .13 * j ** 1.2, 0, .6 * j, .12))(abs(S(p * TAU))), tR=lambda p: (lambda j: (.02, .13 * j ** 1.2, 0, .6 * j, .12))(abs(S(p * TAU))), sq=lambda p: .09 * abs(S(p * TAU)) - .07, joy=lambda p: 1. if p < .5 else 0., mouth=1, brow=.013),
 # hand on the hip, "come on" with the other
 'taunt': dict(d=1.8, hip=[(0, (0, -.014, 0)), (.14, (.03, -.03, 0)), (.86, (.03, -.028, 0)), (1, (0, -.014, 0))], hr=[(0, (0, 0, 0)), (.14, (0, -.3, .14)), (.86, (0, -.28, .13)), (1, (0, 0, 0))], sp=lambda p: (lambda a: (-.1 * a + .04 * a * S(p * TAU * 4), .1 * a, -.2 * a))(ez(p / .14) * (1 - ez((p - .86) / .14))), hd=lambda p: (lambda a: ((-.12 + .08 * S(p * TAU * 4 - .5)) * a, .24 * a, .2 * a))(ez(p / .16) * (1 - ez((p - .84) / .15))),
   aR=lambda p: (lambda a, b: (1.02 - .82 * a, .1, .42 + (.45 + .75 * b) * a, 1.2 * a, .25 * a))(ez(p / .14) * (1 - ez((p - .86) / .14)), .5 + .5 * S(p * TAU * 4)), aL=[(0, REL), (.14, (.72, -.42, 1.65, -.1, -.25)), (.86, (.72, -.42, 1.65, -.1, -.25)), (1, REL)], fR=lambda p: .4 + (.55 * (.5 + .5 * S(p * TAU * 4 - .4)) - .3) * ez(p / .14) * (1 - ez((p - .86) / .14)), fL=[(0, .4), (.15, .9), (.85, .9), (1, .4)],
   tL=[(0, (.01, 0, 0, 0, .12)), (.07, (.03, .03, .02, 0, .2)), (.14, (.05, 0, .04, 0, .35)), (.86, (.05, 0, .04, 0, .35)), (.94, (.03, .025, .02, 0, .2)), (1, (.01, 0, 0, 0, .12))], tR=[(0, (.01, 0, 0, 0, .12)), (.2, (.015, 0, 0, 0, .2)), (.86, (.015, 0, 0, 0, .2)), (1, (.01, 0, 0, 0, .12))], mad=[(0, 0), (.12, .8), (.88, .8), (1, 0)], brow=[(0, 0), (.15, .006), (.85, .006), (1, 0)], mouth=[(0, 0), (.14, .75), (.86, .75), (.96, 0), (1, 0)], eye=blinks((.5, .035))),
 'wave': dict(d=1.6, hip=[(0, (0, -.014, 0)), (.16, (.018, -.008, 0)), (.84, (.018, -.01, 0)), (1, (0, -.014, 0))], hr=[(0, (0, 0, 0)), (.16, (0, .05, -.06)), (.84, (0, .05, -.06)), (1, (0, 0, 0))], sp=lambda p: (lambda a: (-.05 * a, .06 * a, (.13 + .03 * S(p * TAU * 4)) * a))(ez(p / .18) * (1 - ez((p - .82) / .18))), hd=lambda p: (lambda a: (-.07 * a, -.05 * a, (-.2 + .05 * S(p * TAU * 4 - .5)) * a))(ez(p / .2) * (1 - ez((p - .82) / .18))),
   aR=lambda p: (lambda a, w: (1.02 - 1.42 * a, .1, .42 * (1 - a), .15 * a, (.95 + .42 * w) * a))(ez(p / .17) * (1 - ez((p - .84) / .16)), S(p * TAU * 4)), hR=lambda p: (0, 0, .34 * S(p * TAU * 4 - .9) * ez(p / .17) * (1 - ez((p - .84) / .16))), aL=[(0, REL), (.2, (.98, .06, .5, 0, 0)), (.8, (.98, .06, .5, 0, 0)), (1, REL)], fR=[(0, .4), (.14, 0), (.86, 0), (1, .4)], fL=.4,
   tL=[(0, (.01, 0, 0, 0, .12))], tR=lambda p: (.01, 0, 0, .3 * ez(p / .2) * (1 - ez((p - .82) / .18)), .12), sq=lambda p: .02 * S(p * TAU * 4) * ez(p / .2) * (1 - ez((p - .8) / .2)), joy=lambda p: 1. if .3 < p < .62 else 0., mouth=lambda p: 1. if .1 < p < .9 else 0., brow=[(0, 0), (.15, .012), (.85, .012), (1, 0)]),
}

# ---------------------------------------------------------------- skeleton
M = GLB(sys.argv[1]); j = M.j; W, par = worlds(j); N = j['nodes']; nm = lambda i: N[i].get('name', '').replace('mixamorig:', ''); ID = {nm(i): i for i in range(len(N))}; P0 = {n: W[i][:3, 3].copy() for n, i in ID.items()}; PAR = {n: nm(par[i]) if i in par else None for n, i in ID.items()}
RW = {n: W[i][:3, :3] / np.linalg.norm(W[i][:3, :3], axis=0) for n, i in ID.items()}; SCL = 40
CHAIN = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'LeftShoulder', 'LeftArm', 'LeftForeArm', 'LeftHand', 'RightShoulder', 'RightArm', 'RightForeArm', 'RightHand']
def arm(d, a): drop, fwd, el, out, up = a; return R('x', -fwd) @ R('y', -d * out) @ R('z', -d * drop), R('z', d * up) @ R('y', -d * el)
def aim(rest, side, to, pole):
    """rotation that takes a limb from its rest direction to a new one, knee towards the pole"""
    a = unit(rest); b = unit(side - a * (side @ a)); A = np.stack([a, b, np.cross(a, b)], 1); c = unit(to); e = unit(np.cross(pole, c)); return np.stack([c, e, np.cross(c, e)], 1) @ A.T
def pose(c, w):
    """one frame: controls -> turn of every bone around the hero's axes"""
    w['Hips'] = E3(c['hr'])
    for b, k in (('Spine', .32), ('Spine1', .3), ('Spine2', .38)): w[b] = E3([v * k for v in c['sp']])
    w['Neck'] = E3([v * .3 for v in c['hd']]); w['Head'] = E3([v * .7 for v in c['hd']])
    for s, d in (('Left', 1), ('Right', -1)):
        a, f = arm(d, c['a' + s[0]]); w[s + 'Shoulder'] = R('z', -d * (c['a' + s[0]][0] - .6) * .16); w[s + 'Arm'] = w[s + 'Shoulder'].T @ a; w[s + 'ForeArm'] = f; w[s + 'Hand'] = E3(c['h' + s[0]]); q = c['f' + s[0]]
        for g, k in (('Index', .92), ('Middle', 1), ('Pinky', 1.08)): w[f'{s}Hand{g}1'] = R('z', -d * (.12 + 1.25 * q) * k); w[f'{s}Hand{g}2'] = R('z', -d * (.1 + 1.45 * q) * k)
        w[s + 'HandThumb1'] = R('y', d * .75 * q) @ R('z', -d * .25 * q); w[s + 'HandThumb2'] = R('y', d * .75 * q)
def solve(c, w, sq):
    """legs: feet stay where the controls put them, whatever hips and squash do"""
    H = P0['Hips'] + np.array(c['hip']); D = w['Hips']; k = 1 + sq; Sc = D @ np.diag([k ** -.5, k, k ** -.5]) @ D.T; H[1] = (H[1]) * k if not c.get('fk') else H[1]
    for s, d in (('Left', 1), ('Right', -1)):
        if c.get('l' + s[0]) is not None:
            fwd, kn, ft, out = c['l' + s[0]]; w[s + 'UpLeg'] = R('x', -fwd) @ R('z', d * out); w[s + 'Leg'] = R('x', kn); w[s + 'Foot'] = R('x', fwd - kn + ft); w[s + 'ToeBase'] = np.eye(3); continue
        ox, oy, oz, pt, yaw = c['t' + s[0]]; F = R('y', d * yaw) @ R('x', pt); ank, ball = P0[s + 'Foot'], P0[s + 'ToeBase']; pv = np.array([ball[0], 0, ball[2]]) if pt > 0 else np.array([ank[0], 0, ank[2] - .045]); tgt = pv + np.array([d * ox, oy, oz]) + F @ (ank - pv)
        t = H + np.linalg.inv(Sc) @ (tgt - H); a = H + D @ (P0[s + 'UpLeg'] - P0['Hips']); v = t - a; l1, l2 = np.linalg.norm(P0[s + 'Leg'] - P0[s + 'UpLeg']), np.linalg.norm(ank - P0[s + 'Leg']); L = min(np.linalg.norm(v), (l1 + l2) * .9985); u = unit(v); pole = unit(D @ R('y', d * (.12 + yaw * .5)) @ np.array([0, .0, 1.])); pole = unit(pole - u * (pole @ u))
        ca = np.clip((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1); kn = u * ca * l1 + pole * math.sqrt(1 - ca * ca) * l1; X = np.array([1., 0, 0]); D1 = aim(P0[s + 'Leg'] - P0[s + 'UpLeg'], X, kn, pole); D2 = aim(ank - P0[s + 'Leg'], X, u * L - kn, pole)
        w[s + 'UpLeg'] = D.T @ D1; w[s + 'Leg'] = D1.T @ D2; w[s + 'Foot'] = D2.T @ F; w[s + 'ToeBase'] = R('x', -min(pt, .9) * .8) if pt > 0 and oy < .02 else np.eye(3)
    return H
def lookup(c, k, p, dflt):
    v = c.get(k, dflt)
    if callable(v): v = v(p)
    return v
def m_log(m): q = m2q(m); q = -q if q[3] < 0 else q; s = np.linalg.norm(q[:3]); return q[:3] * (2 * math.atan2(s, q[3]) / s if s > 1e-9 else 2)
def m_exp(v): a = np.linalg.norm(v); k = v / a if a > 1e-9 else v; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + S(a) * K + (1 - C(a)) * K @ K

def bake(name, c):
    loop, d, fps = c.get('loop'), c['d'], c.get('fps', 24); F = round(d * fps); c = dict(c)
    for k, v in list(c.items()):
        if isinstance(v, list): c[k] = (lambda f, one: (lambda p: f(p)[0] if one else f(p)))(curve(v, loop), not isinstance(v[0][1], tuple))
    sub = 4; dt = d / F / sub; seq = []; laps = 3 if loop else 1; st = {}
    for n in range((laps - 1) * F * sub if loop else -12 * sub, laps * F * sub - (0 if loop else F * sub - F * sub) + 1): seq.append(n)
    if loop: seq = list(range(0, laps * F * sub + 1))
    out = []
    for n in seq:
        p = n / sub / F; p = (p % 1.0 if loop else cl(p)); f = lambda k, z: lookup(c, k, p, z); fi = f('fist', .35); q = {'hip': f('hip', (0, 0, 0)), 'hr': f('hr', (0, 0, 0)), 'sp': f('sp', (0, 0, 0)), 'hd': f('hd', (0, 0, 0)), 'aL': f('aL', REL), 'aR': f('aR', REL), 'hL': f('hL', (0, 0, 0)), 'hR': f('hR', (0, 0, 0)), 'fL': f('fL', fi), 'fR': f('fR', fi), 'tL': f('tL', (0, 0, 0, 0, .1)), 'tR': f('tR', (0, 0, 0, 0, .1)), 'lL': f('lL', None), 'lR': f('lR', None)}
        w = {}; pose(q, w); sq = f('sq', 0)
        # follow-through: a soft spring pulls each loose part after its parent's motion
        D = {}
        for b in CHAIN: D[b] = (D[PAR[b]] if PAR[b] in D else np.eye(3)) @ w[b]
        for b, hz, zt, amt in (('Head', 5.2, .55, .35), ('LeftHand', 5.5, .5, .8), ('RightHand', 5.5, .5, .8)):
            T = D[b]; s0 = st.setdefault(b, [T.copy(), np.zeros(3)]); e = m_log(T @ s0[0].T); om = hz * TAU; s0[1] = s0[1] + (om * om * e - 2 * zt * om * s0[1]) * dt; s0[0] = m_exp(s0[1] * dt) @ s0[0]; lag = m_log(s0[0] @ T.T) * amt; lag = lag * min(1, .45 / (np.linalg.norm(lag) + 1e-9)); w[b] = (D[PAR[b]].T @ m_exp(lag) @ D[b]); D[b] = D[PAR[b]] @ w[b]
        H = solve(q, w, sq)
        # hair: a weight on a spring, driven by how the head turns and flies
        hp = H + D['Hips'] @ (P0['Spine'] - P0['Hips']); hp = hp + D['Spine2'] @ (P0['Head'] - P0['Spine']); hp = hp * [1, 1 + sq, 1]
        for b, l, hz, zt in (('HairF', np.array([0, .02, .16]), 3.6, .32), ('HairB', np.array([0, .1, -.16]), 3.0, .3)):
            T = hp + D['Head'] @ (P0[b] - P0['Head'] + l); s0 = st.setdefault(b, [T.copy(), np.zeros(3)]); om = hz * TAU; s0[1] = s0[1] + (om * om * (T - s0[0]) - 2 * zt * om * s0[1]) * dt; s0[0] = s0[0] + s0[1] * dt; off = D['Head'].T @ (s0[0] - T); off = off * min(1, .07 / (np.linalg.norm(off) + 1e-9)); ax = np.cross(unit(l), off) / np.linalg.norm(l) * .85; w[b] = m_exp(ax)
        # the scarf hangs behind the back, trails when the hero runs and flutters a little
        cp = H + D['Hips'] @ (P0['Spine'] - P0['Hips']); cp = cp + D['Spine2'] @ (P0['Tail1'] - P0['Spine']); wind = c.get('v', 0) * .22 + (.22 if name == 'dash' else 0); T = cp + D['Spine2'] @ np.array([-.05, -.12, -.12]) + np.array([.012 * S(p * TAU * (2 if loop else 1)), .55 * wind * .3, -wind * .15])
        s0 = st.setdefault('Tail', [T.copy(), np.zeros(3), T.copy(), np.zeros(3)]); om = 2.6 * TAU; s0[1] = s0[1] + (om * om * (T - s0[0]) - 2 * .3 * om * s0[1]) * dt; s0[0] = s0[0] + s0[1] * dt; s0[3] = s0[3] + (om * om * (s0[0] - s0[2]) - 2 * .3 * om * s0[3]) * dt; s0[2] = s0[2] + s0[3] * dt; l = np.array([-.05, -.12, -.12])
        o1 = D['Spine2'].T @ (s0[0] - cp) - l; o2 = D['Spine2'].T @ (s0[2] - cp) - l; o1 *= min(1, .1 / (np.linalg.norm(o1) + 1e-9)); o2 *= min(1, .13 / (np.linalg.norm(o2) + 1e-9)); w['Tail1'] = m_exp(np.cross(unit(l), o1) / .18); w['Tail2'] = m_exp(np.cross(unit(l), o2 - o1) / .14)
        if n % sub or (loop and n < (laps - 1) * F * sub) or n < 0: continue
        joy, mo, ey = f('joy', 0), f('mouth', 0), f('eye', 1); joy = joy if joy > .5 else 0; show = mo > .12; br, md, fr = f('brow', 0), f('mad', 0), f('frown', 0)
        fx = {'Eyes': (.02,) * 3 if joy else (1 + (1 - ey) * .06, max(.06, ey), 1), 'Happy': (SCL,) * 3 if joy else (1,) * 3, 'Smile': (.02,) * 3 if show else (1,) * 3, 'Mouth': (SCL * (.72 + .28 * mo), SCL * (.35 + .65 * mo), SCL * (1 + .11 * (1 - mo))) if show else (1,) * 3}
        w['Smile'] = R('z', math.pi) if fr > .5 else np.eye(3); pb = {}
        for b, s in (('BrowL', 1), ('BrowR', -1)): w[b] = R('z', s * .42 * md); pb[b] = np.array([-s * .006 * pos(md), br - .012 * pos(md), 0])
        k = 1 + sq; out.append((H + [0, 0, c.get('v', 0) * p_time(n, laps, F, sub, d) if c.get('v') else 0], (k ** -.5, k, k ** -.5), {b: m.copy() for b, m in w.items()}, fx, pb))
    if loop:   # the last key equals the first
        out[-1] = (out[0][0] * [1, 1, 0] + out[-1][0] * [0, 0, 1], *out[0][1:])
    return out, d, F
def p_time(n, laps, F, sub, d): return (n / sub - (laps - 1) * F) / F * d

# ---------------------------------------------------------------- write: only keys that matter
binb = bytearray(M.bin)
def acc(a, typ, mm=False):
    while len(binb) % 4: binb.append(0)
    a = np.ascontiguousarray(a, 'f'); j['bufferViews'].append({'buffer': 0, 'byteOffset': len(binb), 'byteLength': a.nbytes}); binb.extend(a.tobytes()); d = {'bufferView': len(j['bufferViews']) - 1, 'componentType': 5126, 'count': len(a), 'type': typ}
    if mm: d['min'], d['max'] = [float(a.min())], [float(a.max())]
    j['accessors'].append(d); return len(j['accessors']) - 1
def thin(t, v, eps):
    keep = [0]; i = 0; n = len(t)
    while i < n - 1:
        k = i + 1
        while k + 1 < n and k + 1 - i < 24:
            u = (t[i + 1:k + 1] - t[i]) / (t[k + 1] - t[i]); e = np.abs(v[i] + (v[k + 1] - v[i]) * u[:, None] - v[i + 1:k + 1]).max()
            if e > eps: break
            k += 1
        keep.append(k); i = k
    return keep
j['animations'] = []; TI = {}
L0 = {n: (np.linalg.inv(W[par[i]]) @ W[i])[:3, 3] if i in par else W[i][:3, 3] for n, i in ID.items()}
for name, c in CLIPS.items():
    out, d, F = bake(name, c); t = np.arange(F + 1) / F * d; an = {'name': name, 'samplers': [], 'channels': []}; assert len(out) == F + 1, (name, len(out), F)
    def put(b, path, v, eps):
        v = np.array(v, float)
        if path == 'rotation':
            for i in range(1, len(v)):
                if v[i] @ v[i - 1] < 0: v[i] *= -1
        k = thin(t, v, eps)
        if len(k) == 2 and np.abs(v - v[0]).max() < eps: 
            rest = N[ID[b]].get(path, [0, 0, 0, 1] if path == 'rotation' else [1, 1, 1] if path == 'scale' else [0, 0, 0])
            if path != 'rotation' and np.abs(v[0] - rest).max() < 1e-4 and b != 'Hips': return
        T, V = [t[k[0]]], [v[k[0]]]
        for a, b2 in zip(k, k[1:]):      # a piece of the face that swaps does it in an instant, or the face is empty for a moment
            if b in ('Eyes', 'Happy', 'Smile', 'Mouth') and not .1 < v[a].max() / v[b2].max() < 10: T.append(t[b2] - .002); V.append(v[a])
            T.append(t[b2]); V.append(v[b2])
        T = np.array(T); key = tuple(T.round(5))
        if key not in TI: TI[key] = acc(T, 'SCALAR', True)
        an['samplers'].append({'input': TI[key], 'output': acc(np.array(V), 'VEC4' if path == 'rotation' else 'VEC3'), 'interpolation': 'LINEAR'}); an['channels'].append({'sampler': len(an['samplers']) - 1, 'target': {'node': ID[b], 'path': path}})
    put('Hips', 'translation', [o[0] for o in out], .0008); put('Hips', 'scale', [o[1] for o in out], .003)
    for b in out[0][2]:
        PR = RW[PAR[b]] if PAR[b] in RW else np.eye(3); put(b, 'rotation', [m2q(PR.T @ o[2][b] @ RW[b]) for o in out], .0035)
    for b in ('Eyes', 'Happy', 'Smile', 'Mouth'): put(b, 'scale', [o[3][b] for o in out], .01)
    for b in ('BrowL', 'BrowR'):
        PH = np.linalg.inv(W[ID['Head']])[:3, :3]; put(b, 'translation', [L0[b] + PH @ o[4][b] for o in out], .0006)
    j['animations'].append(an)
while len(binb) % 4: binb.append(0)
j['buffers'] = [{'byteLength': len(binb)}]; js = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); js += b' ' * (-len(js) % 4)
open(sys.argv[2], 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(binb)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(binb), 0x004E4942) + bytes(binb)); print(sys.argv[2], (28 + len(js) + len(binb)) >> 10, 'KB', len(CLIPS), 'clips')
