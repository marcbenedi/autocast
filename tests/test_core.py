import pytest
import numpy as np
import autocast
from autocast import acast, add_acast, remove_acast

try:
    import torch
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False

@pytest.mark.skipif(not HAS_TORCH, reason="Torch not installed")
def test_torch_to_numpy():
    a = torch.rand(1, 3)
    b = acast(a, np.ndarray)
    assert isinstance(b, np.ndarray)
    assert np.allclose(a.numpy(), b)

def test_dict_recursion():
    a = {"k": np.random.rand(1)}
    b = acast(a, float)
    
    assert isinstance(b, dict)
    assert "k" in b
    assert isinstance(b["k"], float)

def test_remove_acast():
    a = np.random.rand(1)
    add_acast(np.ndarray, float, lambda x: float(x.item()) if x.size == 1 else float(x[0]))
    b = acast(a, float)
    assert isinstance(b, float)
    assert np.isclose(a.item(), b)
    remove_acast(np.ndarray, float)
    
    with pytest.raises(ValueError):
        c = acast(a, float)