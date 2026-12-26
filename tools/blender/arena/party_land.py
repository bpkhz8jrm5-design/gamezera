"""The island of ZERA! PARTY in numbers: the same height of the land as land() in party.html (that one decides where people walk)."""
import json, pathlib, math
import numpy as np
D = json.loads((pathlib.Path(__file__).parent / 'party_layout.json').read_text())
WP = np.array(D['wp']); NM = D['nmain']; CZ = -2; BAY = (27, 28.5, 9.4); HILL = D['hill']; KNOLL = ((HILL[0], HILL[1], 5.6, 5.2, 14.6), (40, -17, 2.4, 3, 12), (-37, -14, 1.7, 3, 11))
def smooth(a, b, v): v = np.clip((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v)
def mixn(a, b, k): return a + (b - a) * k
def inland(x, z):
    a = np.arctan2(z - CZ, x); c = np.abs(np.cos(a)) / 52.5; s = np.abs(np.sin(a)) / 33; r = (c ** 2.7 + s ** 2.7) ** (-1 / 2.7) * (1 + .04 * np.sin(a * 5 + 1) + .03 * np.sin(a * 9 + 2.2) + .015 * np.sin(a * 17))
    return np.minimum((r - np.hypot(x, z - CZ)) * .85, np.hypot(x - BAY[0], z - BAY[1]) - BAY[2])
def river(x, z):
    b = np.full(np.shape(x), 1e9)
    for (ax, az), (bx, bz) in zip(D['riv'], D['riv'][1:]): u, v = bx - ax, bz - az; k = np.clip(((x - ax) * u + (z - az) * v) / (u * u + v * v), 0, 1); b = np.minimum(b, np.hypot(x - ax - u * k, z - az - v * k))
    return b - 1.75 - np.maximum(0, z - 14) * .09
def road(x, z):
    b = np.full(np.shape(x), 1e9)
    for q in WP[:NM]: b = np.minimum(b, np.hypot(q[0] - x, q[2] - z))
    return b
def ground(x, z):
    y = 1.55 + .4 * np.sin(x * .13 + .6) * np.cos(z * .17)
    for u, v, h, a, b in KNOLL: y = y + h * (1 - smooth(a, b, np.hypot(x - u, (z - v) * np.where(z < v, .7, 1))))
    return y
def land(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float); s = inland(x, z); w = smooth(1.7, 4.4, road(x, z)); y = ground(x, z) - .1 + w * (.2 * np.sin(x * .8 + z * .5) + .18 * np.sin(z * 1.05 - x * .45 + 2) + .1)
    for u, v, h, q in D['peak']: d = np.hypot(x - u, z - v) / q; y = y + np.where(d < 1, h * np.maximum(1 - d, 0) ** 1.25 * w * (1 + .16 * np.sin(x * 1.7 + z) + .12 * np.sin(z * 2.3 - x)), 0)
    y = mixn(-.12, y, smooth(.1, 4.4, s)); v = river(x, z); y = np.where(v < 1.6, mixn(-1.25, y, smooth(-1.1, 1.5, v)), y); return np.where(s < 0, np.maximum(-3.2, s * .5 - .12), y)
