"""
casts_omegaconf.py

This module provides casting functions for converting OmegaConf objects to native Python types.
"""

from .core import add_acast

try:
    import omegaconf
    from omegaconf import OmegaConf
    
    add_acast(omegaconf.listconfig.ListConfig, object, OmegaConf.to_object)
    add_acast(omegaconf.listconfig.ListConfig, list, OmegaConf.to_container)
    
except ImportError:
    pass
