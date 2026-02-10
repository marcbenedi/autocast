"""
casts_python.py

This module provides casting functions for Python-native types, such as str, int, list, and tuple.
"""

from .core import add_acast

add_acast(str, int, int)
add_acast(object, str, str)
add_acast(list, tuple, tuple)