zwoasi
======

Python binding to the ZWO ASI v2 camera SDK, enabling configuration, still-frame capture, and video streaming from ZWO USB cameras.

Features
--------

- Object-oriented ``Camera`` interface wrapping the ZWO ASI C SDK via ``ctypes``
- Still-frame capture (``Camera.capture()``) and continuous video mode (``Camera.capture_video_frame()``)
- Control of exposure, gain, gamma, offset/brightness, white balance, hardware/software binning, ROI, ST4 pulse guiding, and external triggers
- Pre-allocated ``bytearray`` buffer support for low-overhead frame acquisition
- Step-by-step IDE-friendly visual demos alongside headless command-line example scripts

Requirements
------------

- **ZWO ASI Camera SDK** (``ASICamera2.dll`` on Windows, ``libASICamera2.so`` on Linux, ``libASICamera2.dylib`` on macOS), available from `ZWO's Software & Drivers page <https://www.zwoastro.com/software/>`_ (under the *Developers* tab)
- **Python 3.7+**
- **Required Python package:** ``numpy>=1.7`` (installed automatically)
- **Optional Python packages:**

  - ``Pillow`` — required only when passing ``filename=...`` to ``capture()`` or ``capture_video_frame()``
  - ``matplotlib`` — required only to run the interactive visual demos in ``zwoasi/examples/ide_friendly_demos/``

Quickstart
----------

1. **Install the package:**

   From PyPI:

   .. code-block:: bash

      pip install zwoasi

   Or from a local clone of this repository (and optionally ``Pillow`` / ``matplotlib`` if saving images or running the visual demos):

   .. code-block:: bash

      pip install .
      pip install Pillow matplotlib

2. **Configure access to the ZWO ASI SDK library:**

   On ``import zwoasi``, the module automatically calls ``asi.init()`` to search standard system library paths for ``ASICamera2``.

   - If the SDK library is stored in a custom directory instead of a standard system path, ``import zwoasi`` will log a harmless ``ASI SDK library not found`` warning; call ``asi.init('/path/to/ASICamera2.dll')`` (or pass ``os.getenv('ZWO_ASI_LIB')``) before calling any camera functions.
   - Once the SDK library has been initialized (including when a system-wide ``ASICamera2`` library is found automatically on import), subsequent calls to ``asi.init(...)`` are no-ops and will not override the already-loaded library.

3. **Basic usage:**

   .. code-block:: python

      import os
      import zwoasi as asi

      asi.init(os.getenv('ZWO_ASI_LIB'))  # Or asi.init('/path/to/ASICamera2.dll')

      cameras = asi.list_cameras()
      if not cameras:
          raise RuntimeError('No ZWO ASI cameras found')

      camera = asi.Camera(0)
      try:
          camera.set_control_value(asi.ASI_EXPOSURE, 10000)  # 10,000 us (10 ms)
          camera.set_control_value(asi.ASI_GAIN, 50)
          image = camera.capture()
      finally:
          camera.close()

Example Scripts
---------------

Example scripts are organized under ``zwoasi/examples/`` into two suites depending on your workflow:

- **IDE-Friendly Demos** (``zwoasi/examples/ide_friendly_demos/``):

  - ``demo_basic.py`` — Minimal, easy-to-read script demonstrating camera initialization, exposure/gain/ROI adjustment, and side-by-side ``matplotlib`` visualization.
  - ``demo_advanced.py`` — Guided feature tour covering camera property/control inspection, gamma, pixel binning, offset/brightness, 8-bit vs. 16-bit modes, video mode streaming rates, and auto-exposure vs. manual exposure.

- **Legacy Headless / CLI Demos** (``zwoasi/examples/legacy_headless_demos/``):

  - ``zwoasi_demo.py`` — Command-line script (accepting the SDK path as a CLI argument or via ``ZWO_ASI_LIB``) demonstrating headless mono/color still and video capture and saving settings metadata to disk (requires ``Pillow``).
  - ``binning_demo.py`` — Command-line script demonstrating auto-exposure, white balance, and pixel binning while saving frames via ``Pillow``.

Directory Structure
-------------------

- ``zwoasi/`` : Main Python package (all SDK bindings and ``Camera`` logic in ``zwoasi/__init__.py``)
- ``zwoasi/examples/ide_friendly_demos/`` : Interactive ``matplotlib`` example scripts suited for IDEs
- ``zwoasi/examples/legacy_headless_demos/`` : Command-line example scripts suited for headless/SSH systems
- ``docs/`` : Sphinx API documentation sources
- ``misc/99-asi.rules`` : Linux ``udev`` rules granting non-root USB access to ZWO cameras
- ``pyproject.toml``, ``setup.py``, ``MANIFEST.in`` : Package build and distribution metadata

Troubleshooting
---------------

- ``ZWO_Error: ASI SDK library not found``: Verify that the ZWO ASI SDK shared library exists on your system path or pass its full file path explicitly to ``asi.init('/path/to/ASICamera2.dll')`` (note that ``import zwoasi`` logs a warning first when the library is not in a standard system directory, which can be ignored if a subsequent ``asi.init(...)`` call succeeds). On 64-bit Python, ensure you use the ``x64`` (64-bit) SDK library rather than the ``x86`` (32-bit) build.
- **Linux USB permissions:** On Linux, install ``misc/99-asi.rules`` into ``/etc/udev/rules.d/`` and reload ``udev`` rules (or reconnect the camera) so non-root users can open the USB device.
- **Matplotlib GUI backend issues:** If figure windows do not appear when running the IDE-friendly demos, uncomment and adjust the ``matplotlib.use(...)`` line near the top of ``demo_basic.py`` or ``demo_advanced.py`` for your environment (e.g. ``TkAgg`` or ``QtAgg``).

License
-------

MIT License. See ``LICENSE`` for details.
