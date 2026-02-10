"""
casts_torch_numpy.py

This module provides casting functions for converting between PyTorch tensors and NumPy arrays.
"""

from .core import add_acast, add_acast_if_supported

try:
    import numpy
    import torch
    add_acast_if_supported(
        "torch", "numpy", "Tensor", "ndarray",
        lambda x: x.detach().cpu().numpy()
    )
    add_acast(numpy.ndarray, torch.Tensor, torch.from_numpy)
    add_acast(numpy.ndarray, float, lambda x: float(x.item()) if x.size == 1 else float(x[0]))
except ImportError:
    pass
