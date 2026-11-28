"""
Bare minimum ZWO ASI camera demo.

Demonstrates basic camera connection, parameter control, ROI cropping, and
side-by-side image plotting with minimal overhead.

Locates the ZWO ASI SDK via the ZWO_ASI_LIB environment variable if set,
or falls back to standard system library paths.
"""

import os
# import matplotlib
# matplotlib.use('QtAgg')  # Optional: uncomment to force a specific interactive GUI backend
import matplotlib.pyplot as plt
import zwoasi as asi

# Initialize SDK (uses ZWO_ASI_LIB if set and not already loaded from system paths)
asi.init(os.getenv('ZWO_ASI_LIB'))
# asi.init('/path/to/ASICamera2.dll')  # Or pass the path to the SDK library directly

# Connect to first available camera and set to 16-bit mode
cameras = asi.list_cameras()
if not cameras:
    raise RuntimeError('No ZWO ASI cameras found.')

camera = asi.Camera(0)
try:
    camera.set_image_type(asi.ASI_IMG_RAW16)

    # Capture baseline image
    image_baseline = camera.capture()

    # Change exposure, gain, and ROI (256x256 satisfies the 1024-pixel multiple required by ASI120 cameras)
    camera.set_control_value(asi.ASI_EXPOSURE, 1000)  # microseconds
    camera.set_control_value(asi.ASI_GAIN, 50)
    camera.set_roi(start_x=100, start_y=100, width=256, height=256)
    image_final = camera.capture()
finally:
    camera.close()

# Plot the baseline and final image side-by-side
fig, ax = plt.subplots(1, 2, figsize=(12, 5))
im0 = ax[0].imshow(image_baseline, cmap='gray')
ax[0].set_title('Baseline Image')
plt.colorbar(im0, ax=ax[0])
im1 = ax[1].imshow(image_final, cmap='gray')
ax[1].set_title('Final Image')
plt.colorbar(im1, ax=ax[1])
fig.tight_layout()
plt.show()
