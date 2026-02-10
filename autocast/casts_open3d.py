"""
casts_open3d.py

This module provides casting functions for converting NumPy arrays and tuples to Open3D objects.
"""

from .core import add_acast, acast

try:
    import open3d
    import numpy

    def numpy_array_to_vector3d(x):
        """
        Convert a NumPy array to an Open3D Vector3dVector.

        Args:
            x (np.ndarray): The input array with shape (..., 3).

        Returns:
            open3d.utility.Vector3dVector: The converted Open3D vector.
        """
        array_shape = x.shape
        if len(array_shape) != 2 or array_shape[-1] != 3:
            assert array_shape[-1] == 3, "Input array must have shape (..., 3)"
            x = x.reshape(-1, 3)
        return open3d.utility.Vector3dVector(numpy.asarray(x))

    add_acast(numpy.ndarray, open3d.utility.Vector3dVector, numpy_array_to_vector3d)

    def tuple_to_pointcloud(x):
        """
        Convert a tuple of points and colors to an Open3D PointCloud.

        Args:
            x (tuple): A tuple (points, colors), where both elements are arrays.

        Returns:
            open3d.geometry.PointCloud: The created Open3D PointCloud.
        """
        assert isinstance(x, (tuple, list)) and len(x) == 2, "Input must be (points, colors)"
        pts, cols = x
        pcd = open3d.geometry.PointCloud()
        pcd.points = acast(pts, open3d.utility.Vector3dVector)
        pcd.colors = acast(cols, open3d.utility.Vector3dVector)
        return pcd

    add_acast(tuple, open3d.geometry.PointCloud, tuple_to_pointcloud)
    add_acast(list, open3d.geometry.PointCloud, tuple_to_pointcloud)

except ImportError:
    pass
