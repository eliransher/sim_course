# -*- coding: utf-8 -*-
"""Warm orange style used by deck 12 (pseudo-random numbers).
Same box/rule treatment as restyle_teal, with a different palette.
Usage: python restyle_orange.py <deck.pptx> [<deck.pptx> ...]"""
import sys
from pptx import Presentation
import restyle_teal as base

base.FILL = {'2E86AB': 'EA580C', '1F3A5F': '7C2D12', 'E07A2F': 'F59E0B', 'F1F5F9': 'FFF7ED', 'E7EEF4': 'FFEDD5'}
base.TEXT = {'2E86AB': 'C2410C', 'E07A2F': 'FBBF24', '9FC0D8': 'FED7AA', 'C7D3DE': 'FFEDD5', 'C7D8E6': 'FFEDD5'}
base.LINE = {'D3DDE6': 'FDBA74'}

if __name__ == "__main__":
    for path in sys.argv[1:]:
        p = Presentation(path)
        base.restyle(p)
        p.save(path)
        print("restyled", path)
