"""
core.py

This module contains the core logic for the autocast library, including the graph-based
casting mechanism and the registration of casting functions.
"""

import importlib
from collections import defaultdict, deque
from loguru import logger

__g_mappings__ = defaultdict(dict)

def __find_path__(from_type, to_type):
    """
    Find a path from one type to another using Breadth-First Search (BFS).

    Args:
        from_type (type): The source type.
        to_type (type): The target type.

    Returns:
        list[type] or None: A list of types representing the path, or None if no path exists.
    """
    queue = deque([(from_type, [from_type])])
    visited = set()

    while queue:
        current, path = queue.popleft()

        if current in visited:
            continue

        visited.add(current)

        if current == to_type:
            return path

        for t in __g_mappings__[current]:
            if t not in path:
                queue.append((t, path + [t]))

        # We can try casting from parents of current to type
        for t in current.__bases__:
            if t not in path:
                queue.append((t, path + [t]))

    return None


def remove_acast(from_type, to_type):
    """
    Removes a registered cast function between two types.

    Args:
        from_type (type): The source type.
        to_type (type): The target type.

    Raises:
        KeyError: If no cast exists between the specified types.

    Examples:
        >>> add_acast(int, str, lambda x: str(x))
        >>> remove_acast(int, str)
    """
    if to_type in __g_mappings__[from_type]:
        del __g_mappings__[from_type][to_type]
        logger.debug(f"Removed acast from {from_type} to {to_type}")
    else:
        raise KeyError(f"No cast exists from {from_type} to {to_type}")

def add_acast(from_type, to_type, function):
    """
    Registers a function that casts from one type to another.

    Args:
        from_type (type): The source type (input).
        to_type (type): The target type (output).
        function (callable): The function that performs the casting. It must accept
            an instance of ``from_type`` and return an instance of ``to_type``.

    Examples:
        Registering a cast from ``int`` to ``str``:

        >>> add_acast(int, str, lambda x: str(x))
        >>> acast(10, str)
        '10'
    """
    if to_type in __g_mappings__[from_type]:
        # raise ValueError(f"Mapping {from_type} - {to_type} already exists")
        logger.debug(f"Overwriting existing cast: {from_type} -> {to_type}")
    __g_mappings__[from_type][to_type] = function


def acaster(from_type, to_type):
    """Decorator for a function that casts from one type to another.

    Args:
        from_type (type): The source class/type you are converting from.
        to_type (type): The target class/type you are converting to.
        
    Examples:
        Registering a simple float-to-int caster:

        .. code-block:: python

            @acaster(float, int)
            def float_to_int(x):
                return int(x)

            # usage
            result = acast(3.5, int)  # returns 3
    """

    def decorator(func):
        # Run function with default input
        try:
            res = func()
            assert type(res) is to_type, f"Function {func} does not return type {to_type}"
            add_acast(from_type, to_type, func)
            logger.debug(f"Registered acast from {from_type} to {to_type} with {func}")
        except Exception as e:
            logger.error(f"Failed to register acast from {from_type} to {to_type} with {func}: {e}")
        return func
    
    return decorator


def acast(instance, *to_type_list, debug=False, **kwargs):
    """
    Casts an instance to one of the target types using the shortest available path.

    If the instance is a list or dict and no direct path exists, it attempts to
    cast the elements recursively.

    Args:
        instance (Any): The object to be cast.
        *to_type_list (type): One or more target types. The function tries to cast
            to the first type for which a path exists.
        debug (bool, optional): If True, prints debug information about the casting path.
        **kwargs: Additional keyword arguments passed to the casting functions.

    Returns:
        Any: The cast object.

    Raises:
        ValueError: If no casting path is found to any of the target types.

    Examples:
        >>> acast("123", int)
        123
        >>> acast(["1", "2"], int)
        [1, 2]
    """
    from_type = instance.__class__

    if debug:
        logger.debug(f"acast from {from_type} to {to_type_list}")

    for to_type in to_type_list:

        if from_type != to_type:

            path = __find_path__(from_type, to_type)
            if debug:
                logger.debug(f"acast path from {from_type} to {to_type}: {path}")

            if path is not None:

                for i in range(len(path) - 1):
                    s = path[i]
                    t = path[i + 1]

                    if debug:
                        logger.debug(f"acast step {from_type} -> {to_type}: {s} -> {t}")

                    # If mapping exists, use it
                    if s in __g_mappings__ and t in __g_mappings__[s]:
                        instance = __g_mappings__[s][t](instance, **kwargs)
                        # continue

                    # If it's a parent, do nothing
                    # if isinstance(instance, t):
                    #     continue

                from_type = t
                continue

            else:
                # If there is no path, do this for dicts and lists
                # This can be a bit confusing, if we map dict to str, what should we do?
                # a) dict -> obj -> str
                # b) below
                if from_type is dict:
                    return {k: acast(v, *to_type_list, debug=debug, **kwargs) for k, v in instance.items()}

                if from_type is list:
                    return [acast(v, *to_type_list, debug=debug, **kwargs) for v in instance]

            if from_type not in __g_mappings__:
                raise ValueError(f"Mapping from {from_type} not found")

            if to_type not in __g_mappings__[from_type]:
                raise ValueError(f"Mapping to {to_type} not found in {from_type}")

    return instance

def add_acast_if_supported(lib1, lib2, t1, t2, f):
    """
    Registers a cast between types from two libraries only if both are installed.

    This is useful for optional dependencies (e.g., numpy to torch) without
    forcing the user to install them.

    Args:
        lib1 (str): The name of the source library (e.g., "numpy").
        lib2 (str): The name of the target library (e.g., "torch").
        t1 (str): The name of the source type inside lib1 (e.g., "ndarray").
        t2 (str): The name of the target type inside lib2 (e.g., "Tensor").
        f (callable): The function that performs the cast.
    Examples:
        Registering a cast from NumPy array to PyTorch Tensor:

        >>> # This will only run if user has both numpy and torch installed
        >>> add_acast_if_supported("numpy", "torch", "ndarray", "Tensor", torch.from_numpy)
    """
    try:
        lib1 = importlib.import_module(lib1)
        lib2 = importlib.import_module(lib2)
        add_acast(getattr(lib1, t1), getattr(lib2, t2), f)
    except ImportError:
        pass