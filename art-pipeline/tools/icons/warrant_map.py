"""Death Warrant pieces for the world map (MGDD 11b): the hero node (a hero's camp beside a cleared region: a striped
tent, the hero's pennant, a campfire), the same node once hunted (the tent torn, the fire dead, a soul-lit skull on a
stake: the legion's mark) and the dot of the dotted path that leads to it. Character maps like the alpha icons
(tools/icons/icons_alpha.py: 2-3 tones per material, lit from the upper left, a 1 px dark outline so they read on the
painted map). Sizes: nodes 26x26, path dot 6x6, drawn at the map's own pixel scale.
usage: python tools/icons/warrant_map.py <out dir>"""
import sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from tools.icons.icons_alpha import grid, outline

TENT = {'w': '#e8e2d2', 'W': '#b4aa96', 'r': '#c43a2c', 'R': '#7e1c16', 'p': '#5a4030', 'P': '#3a2a20',
        'f': '#ffd24a', 'F': '#f07a1a', 'e': '#c43c0a', 'g': '#6a5e50', 'G': '#463e36', 'y': '#e0b050', 'Y': '#9a6a24'}
NODE = [
    "......Y.................",
    "......yrrr..............",
    "......yrrrr.............",
    "......yrR...............",
    "......p.................",
    "......p.................",
    ".....wWr................",
    "....wwrWr...............",
    "...wwrrWrr..............",
    "..wwwrrWrrr.............",
    ".wwwwrrPrrrR............",
    "wwwwrrPPPrrRR...........",
    "wwwwrrPPPrrRR...........",
    "WWWWRRPPPRRRR...........",
    "..............F.........",
    ".............FfF........",
    ".............Ffe........",
    "............FffeF.......",
    "...........gGeeeGg......",
    "...........gG.gG........",
]
HUNTED_PAL = {**TENT, 'w': '#8a8478', 'W': '#5e584e', 'r': '#6e2a22', 'R': '#44160e', 's': '#5cf6ea', 'S': '#18c8cc',
              'b': '#d8d2c0', 'B': '#9a927e', 'd': '#2a2420'}
HUNTED = [
    "..................bbb...",
    ".................bsbsb..",
    ".................bbbbb..",
    "..................BbB...",
    "...................p....",
    "......p............p....",
    ".....WWp...........p....",
    "....wWrWp..........p....",
    "...wwrRrWr.........p....",
    "..wwrRPRrr.........p....",
    ".wwrrPPP.rR........p....",
    "wwwrPPPP..rR.......p....",
    "wWrrPPPP.rRR.......p....",
    "WWRRPPPPRRRR.......p....",
    "..............d.........",
    "............dGdGd.......",
    "...........gGdddGg......",
    "...........gG.gG........",
]
DOT = {'r': '#c43a2c', 'R': '#7e1c16'}


def build():
    out = {}
    out['warrant_node'] = outline(grid(NODE, TENT, size=26), '#160c08')
    out['warrant_node_hunted'] = outline(grid(HUNTED, HUNTED_PAL, size=26), '#100c0a')
    out['warrant_path_dot'] = outline(grid(["rr", "rR"], DOT, size=6), '#160c08')
    return out


if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for k, a in build().items(): Image.fromarray(a).save(f'{o}/{k}.png')
