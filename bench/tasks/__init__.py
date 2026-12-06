"""Task modules: NAME, CLASS (spec or function), CATEGORY and instance(seed)."""
from . import board, bracket, flange, hinge, house, lamp

TASKS = {m.NAME: m for m in (flange, board, house, lamp, bracket, hinge)}

__all__ = ["TASKS", "board", "bracket", "flange", "hinge", "house", "lamp"]
