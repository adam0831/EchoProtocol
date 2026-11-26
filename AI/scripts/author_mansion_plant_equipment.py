"""Model fitted basement equipment at its installed dimensions in centimetres."""

from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from author_mansion_gym_weights import bar, block, save


def make_air_handler():
    for x in (-28, 28):
        block('Vibration isolation base', (x, 0, 1.5), (8, 71, 3), 'Rubber', .55)
        block('Formed base rail', (x, 0, 6.5), (6, 70, 7), 'Frame', .85)
    block('Insulated cabinet', (0, 0, 79.5), (65, 73, 139), 'Paint', 1.2)
    block('Lower filter panel', (33.6, 0, 42), (2.8, 69, 56), 'Paint', .9)
    block('Upper blower panel', (33.6, 0, 109), (2.8, 69, 73), 'Paint', .9)
    for y in (-27, 27):
        block('Stamped handle recess', (35.1, y, 132), (1.1, 4.5, 13), 'Rubber', .42)
        block('Door pull', (36, y, 132), (1.7, 2.1, 8), 'Frame', .4)
        for h in (18, 63, 77, 140):
            bar('Panel screw', (35, y, h), (35.45, y, h), .47, 'Frame', 16)
    block('Recessed intake backing', (35, 0, 40), (1.35, 49, 33), 'Rubber', .56)
    for h in range(26, 56, 3):
        block('Bent return grille louvre', (36.4, 0, h), (2.7, 48.5, .85), 'Frame', .17)
    block('Control recess', (35.5, -10, 111), (1.25, 19, 11), 'Rubber', .42)
    block('Control panel glass', (36.2, -10, 113), (.6, 11, 3.6), 'Display', .22)
    for y in (-15, -10, -5):
        bar('Service panel push button', (36, y, 108.5), (36.5, y, 108.5), .76, 'Frame', 14)
    block('Blank service-plate holder', (35.6, 14.5, 98), (.8, 17, 6), 'Frame', .28)
    block('Top access flange', (0, 0, 148.5), (66, 74, 3), 'Frame', .75)
    save('SM_Mansion_BasementAirHandler')


def make_roof_pad():
    block('Roof equipment plinth', (0, 0, 4.9), (96, 95, 10.2), 'Concrete', 1.25)
    save('SM_Mansion_RoofAirHandlerPad')


def make_monitoring_rack():
    for x in (-28, 28):
        for y in (-25, 25):
            bar('Levelling foot', (x, y, 0), (x, y, 4.5), 3.1, 'Rubber')
    block('Folded steel base', (0, 0, 7), (70, 59, 6), 'Frame', .8)
    block('Top panel', (0, 0, 153), (70, 59, 3), 'Frame', .8)
    block('Back service panel', (34, 0, 80), (2, 58, 143), 'Paint', .45)
    for side in (-1, 1):
        block('Steel side panel', (0, side * 29, 80), (69, 1, 144), 'Paint', .37)
        block('Front mounting rail', (-28, side * 24.8, 81), (3, 3, 141), 'Frame', .37)
        block('Frame front upright', (-34, side * 28.3, 80), (2, 2.4, 144), 'Frame', .5)
    for index, (bottom, height) in enumerate(((14, 20), (36, 15), (53, 17), (72, 12), (86, 9), (97, 12), (111, 16), (129, 16))):
        z = bottom + height * .5
        block('Independent equipment chassis', (-4, 0, z), (50, 45, height), 'Paint', .5)
        block('Screwed face plate', (-30, 0, z), (2.5, 50, height), 'Frame', .42)
        for y in (-23, 23):
            bar('Recessed rack mounting screw', (-31.2, y, z), (-31.6, y, z), .44, 'Screw', 14)
        if index in (4, 5):
            for y in range(-15, 16, 3):
                block('Inset socket rim', (-31.4, y, z), (1.05, 1.9, 1.52), 'Socket', .16)
            continue
        for y in (-13, -9, -5, -1, 3, 7):
            block('Recessed grille slot', (-31.35, y, z), (1.1, 1.2, height - 5), 'Socket', .15)
        block('Front release tab', (-31.4, 12, z), (1.35, 5.3, 2.6), 'Paint', .4)
        bar('Status lens', (-31.3, 17, z + 1.8), (-31.65, 17, z + 1.8), .39, 'Indicator', 14)
    save('SM_Mansion_MonitoringRack')


def make_monitor():
    block('Anti-slip base', (0, 0, .62), (20, 28, 1.24), 'Rubber', .46)
    block('Bevelled stand foot', (0, 0, 1.85), (19.7, 27.7, 1.5), 'Frame', .48)
    block('Lower stand neck', (-4.4, 0, 5.9), (3.8, 5, 8.2), 'Frame', .58)
    block('Upper stand neck', (-4.4, 0, 22.5), (3.8, 5, 11.5), 'Frame', .54)
    for side in (-1, 1):
        block('Cable opening upright', (-4.4, side * 1.93, 13.55), (3.8, 1.14, 7.6), 'Frame', .27)
    block('Tilt mount', (-2, 0, 29), (4.1, 9.3, 7), 'Frame', .58)
    block('Back electronics housing', (0, 0, 29), (3.8, 50.5, 28.8), 'Paint', .6)
    block('Thin metal bezel', (1.7, 0, 30), (1, 54.5, 32.5), 'Frame', .29)
    block('Anti-glare screen', (2.22, 0, 30.3), (.26, 52.2, 29.9), 'Glass', .09)
    for offset in range(-15, 16, 3):
        block('Back vent', (-2.02, offset, 39.4), (.38, 1.17, 3), 'Rubber', .11)
    for offset in (-22, -20.25, -18.5):
        block('Lower bezel control', (1.85, offset, 13.65), (.9, 1.05, .55), 'Paint', .14)
    save('SM_Mansion_MonitoringDisplay')


bpy.ops.wm.read_factory_settings(use_empty=True)
mode = sys.argv[sys.argv.index('--') + 2:]
builders = {'air_handler': make_air_handler, 'roof_pad': make_roof_pad,
            'rack': make_monitoring_rack, 'monitor': make_monitor}
builders[mode[0] if mode else 'air_handler']()
