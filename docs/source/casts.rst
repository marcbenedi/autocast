Supported Casts
===============

This page lists all automatically detected casting modules.

Type Graph
----------
The following graph shows all registered casting paths available in the library.

.. mermaid::

   graph LR
      list[list] --> open3d_geometry_PointCloud[open3d.geometry.PointCloud]
      list[list] --> tuple[tuple]
      numpy_ndarray[numpy.ndarray] --> float[float]
      numpy_ndarray[numpy.ndarray] --> open3d_utility_Vector3dVector[open3d.utility.Vector3dVector]
      numpy_ndarray[numpy.ndarray] --> torch_Tensor[torch.Tensor]
      object[object] --> str[str]
      omegaconf_listconfig_ListConfig[omegaconf.listconfig.ListConfig] --> list[list]
      omegaconf_listconfig_ListConfig[omegaconf.listconfig.ListConfig] --> object[object]
      str[str] --> int[int]
      torch_Tensor[torch.Tensor] --> numpy_ndarray[numpy.ndarray]
      tuple[tuple] --> open3d_geometry_PointCloud[open3d.geometry.PointCloud]

Casts Omegaconf
---------------
.. automodule:: autocast.casts_omegaconf
   :no-members:

**Registered Casts:**

.. list-table::
   :widths: 40 10 40
   :header-rows: 1

   * - Source
     - ->
     - Target
   * - ``omegaconf.listconfig.ListConfig``
     - ->
     - ``object``
   * - ``omegaconf.listconfig.ListConfig``
     - ->
     - ``list``

---

Casts Open3D
------------
.. automodule:: autocast.casts_open3d
   :no-members:

**Registered Casts:**

.. list-table::
   :widths: 40 10 40
   :header-rows: 1

   * - Source
     - ->
     - Target
   * - ``numpy.ndarray``
     - ->
     - ``open3d.utility.Vector3dVector``
   * - ``tuple``
     - ->
     - ``open3d.geometry.PointCloud``
   * - ``list``
     - ->
     - ``open3d.geometry.PointCloud``

---

Casts Python
------------
.. automodule:: autocast.casts_python
   :no-members:

**Registered Casts:**

.. list-table::
   :widths: 40 10 40
   :header-rows: 1

   * - Source
     - ->
     - Target
   * - ``str``
     - ->
     - ``int``
   * - ``object``
     - ->
     - ``str``
   * - ``list``
     - ->
     - ``tuple``

---

Casts Torch Numpy
-----------------
.. automodule:: autocast.casts_torch_numpy
   :no-members:

**Registered Casts:**

.. list-table::
   :widths: 40 10 40
   :header-rows: 1

   * - Source
     - ->
     - Target
   * - ``torch.Tensor``
     - ->
     - ``numpy.ndarray``
   * - ``numpy.ndarray``
     - ->
     - ``torch.Tensor``
   * - ``numpy.ndarray``
     - ->
     - ``float``

---
