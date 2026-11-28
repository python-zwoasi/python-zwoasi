"""
Advanced demo script for ZWO ASI camera control using python-zwoasi.

This script demonstrates:
- Printing detailed camera specifications
- Changing gamma, binning, brightness/offset, and image modes (RAW8 vs RAW16)
- Using video mode and demonstrating its advantages
- Auto-exposure functionality and comparison with manual exposure
- Restoring original camera settings and closing the camera when finished

Recommended to run from an IDE (e.g., Spyder, PyCharm, VS Code), though it can
also be executed directly from a terminal.
"""

import os
import time
# import matplotlib
# matplotlib.use('TkAgg')  # Optional: uncomment to force a specific interactive GUI backend
import matplotlib.pyplot as plt
import zwoasi as asi

# ==============================================================================
# CAMERA INITIALIZATION AND DETAILED SPECIFICATIONS
# ==============================================================================

# Close any existing plots
plt.close('all')

# Find and connect to the first available camera
asi.init(os.getenv('ZWO_ASI_LIB'))
# asi.init('/path/to/ASICamera2.dll')  # Optionally specify the path to the SDK library directly
cameras = asi.list_cameras()
if not cameras:
    raise RuntimeError('No ZWO ASI cameras found.')
print(f'Found {len(cameras)} camera(s): {cameras}')

camera = asi.Camera(0)
orig_roi = None
has_gamma = False
has_brightness = False
brightness_ctrl_name = None

try:
    # Print detailed camera specifications
    print('\n' + '=' * 50)
    print('DETAILED CAMERA SPECIFICATIONS')
    print('=' * 50)

    info = camera.get_camera_property()
    print('\nCamera Properties:')
    for k, v in info.items():
        print(f'  {k}: {v}')

    print('\nAvailable Controls:')
    controls = camera.get_controls()
    for parameter, ctrl in controls.items():
        print(f'  {parameter}:')
        for key, value in ctrl.items():
            print(f'    {key}: {value}')

    # ==========================================================================
    # STORE ORIGINAL SETTINGS
    # ==========================================================================

    # Record original camera state before applying demo defaults
    orig_exposure = camera.get_control_value(asi.ASI_EXPOSURE)[0]
    orig_gain = camera.get_control_value(asi.ASI_GAIN)[0]
    orig_roi = camera.get_roi()
    orig_bin = camera.get_bin()
    orig_image_type = camera.get_image_type()

    # Check if gamma control is available
    has_gamma = 'Gamma' in controls
    if has_gamma:
        orig_gamma = camera.get_control_value(asi.ASI_GAMMA)[0]

    # Check if offset/brightness control is available ('Offset' in newer SDKs, 'Brightness' in older SDKs)
    if 'Offset' in controls:
        brightness_ctrl_name = 'Offset'
    elif 'Brightness' in controls:
        brightness_ctrl_name = 'Brightness'
    has_brightness = brightness_ctrl_name is not None
    if has_brightness:
        orig_brightness = camera.get_control_value(asi.ASI_OFFSET)[0]

    print('\nOriginal Settings:')
    print(f'  Exposure: {orig_exposure} us')
    print(f'  Gain: {orig_gain}')
    if has_gamma:
        print(f'  Gamma: {orig_gamma}')
    if has_brightness:
        print(f'  {brightness_ctrl_name}: {orig_brightness}')
    print(f'  ROI: {orig_roi}')
    print(f'  Binning: {orig_bin}')
    print(f'  Image type: {orig_image_type}')

    # ==========================================================================
    # DEFAULT CAMERA SETTINGS (MODIFY AS NEEDED)
    # ==========================================================================

    # Set default exposure, gain, and 16-bit mode for consistent demo behavior
    # Modify these values based on your camera and lighting conditions
    DEFAULT_EXPOSURE = 320  # microseconds
    DEFAULT_GAIN = 0        # gain value

    print('\nSetting default camera parameters for demo...')
    print(f'  Setting exposure to: {DEFAULT_EXPOSURE} us')
    print(f'  Setting gain to: {DEFAULT_GAIN}')

    camera.set_image_type(asi.ASI_IMG_RAW16)
    camera.set_control_value(asi.ASI_EXPOSURE, DEFAULT_EXPOSURE)
    camera.set_control_value(asi.ASI_GAIN, DEFAULT_GAIN)

    # ==========================================================================
    # GAMMA DEMONSTRATION
    # ==========================================================================

    if has_gamma:
        print('\n' + '=' * 30)
        print('GAMMA DEMONSTRATION')
        print('=' * 30)

        # Capture baseline image
        image_original = camera.capture()

        # Change gamma
        print(f'Original gamma: {orig_gamma}')
        new_gamma = min(orig_gamma + 20, controls['Gamma']['MaxValue'])
        camera.set_control_value(asi.ASI_GAMMA, new_gamma)
        image_gamma = camera.capture()

        # Restore original gamma
        camera.set_control_value(asi.ASI_GAMMA, orig_gamma)

        # Plot before/after for gamma
        fig, axes = plt.subplots(1, 2, figsize=(12, 5))
        im0 = axes[0].imshow(image_original, cmap='gray')
        axes[0].set_title(f'Original Gamma: {orig_gamma}')
        axes[0].axis('off')
        plt.colorbar(im0, ax=axes[0], fraction=0.046, pad=0.04)
        im1 = axes[1].imshow(image_gamma, cmap='gray')
        axes[1].set_title(f'Increased Gamma: {new_gamma}')
        axes[1].axis('off')
        plt.colorbar(im1, ax=axes[1], fraction=0.046, pad=0.04)
        plt.suptitle('Effects of Changing Gamma', fontsize=14)
        fig.tight_layout()
        plt.show(block=False)
    else:
        print('\nGamma control not available on this camera. Skipping gamma demo.')

    # ==========================================================================
    # BINNING DEMONSTRATION
    # ==========================================================================

    print('\n' + '=' * 30)
    print('BINNING DEMONSTRATION')
    print('=' * 30)

    # Get supported binning modes from camera info
    supported_bins = [bin_val for bin_val in info['SupportedBins'] if bin_val > 0]
    print(f'Supported binning modes: {supported_bins}')

    if len(supported_bins) > 1:
        # Capture with binning 1 (no binning)
        camera.set_roi(bins=1)
        image_no_bin = camera.capture()
        print(f'Captured image with binning=1, size: {image_no_bin.shape}')

        # Capture with the next supported binning mode
        bin_mode = supported_bins[1]
        camera.set_roi(bins=bin_mode)
        image_bin = camera.capture()
        print(f'Captured image with binning={bin_mode}, size: {image_bin.shape}')

        # Plot before/after for binning
        fig, axes = plt.subplots(1, 2, figsize=(12, 5))
        im0 = axes[0].imshow(image_no_bin, cmap='gray')
        axes[0].set_title(f'No Binning (1x1)\nSize: {image_no_bin.shape}')
        axes[0].axis('off')
        plt.colorbar(im0, ax=axes[0], fraction=0.046, pad=0.04)
        im1 = axes[1].imshow(image_bin, cmap='gray')
        axes[1].set_title(f'{bin_mode}x{bin_mode} Binning\nSize: {image_bin.shape}')
        axes[1].axis('off')
        plt.colorbar(im1, ax=axes[1], fraction=0.046, pad=0.04)
        plt.suptitle('Effects of Binning', fontsize=14)
        fig.tight_layout()
        plt.show(block=False)

        # Restore unbinned mode for subsequent sections
        camera.set_roi(bins=1)
    else:
        print('Only one binning mode supported. Skipping binning demo.')

    # ==========================================================================
    # BRIGHTNESS / OFFSET DEMONSTRATION
    # ==========================================================================

    if has_brightness:
        print('\n' + '=' * 30)
        print(f'{brightness_ctrl_name.upper()} DEMONSTRATION')
        print('=' * 30)

        # Capture baseline image
        image_original = camera.capture()

        # Change brightness/offset
        print(f'Original {brightness_ctrl_name.lower()}: {orig_brightness}')
        new_brightness = min(orig_brightness + 30, controls[brightness_ctrl_name]['MaxValue'])
        camera.set_control_value(asi.ASI_OFFSET, new_brightness)
        image_brightness = camera.capture()

        # Restore original brightness/offset
        camera.set_control_value(asi.ASI_OFFSET, orig_brightness)

        # Plot before/after for brightness/offset
        fig, axes = plt.subplots(1, 2, figsize=(12, 5))
        im0 = axes[0].imshow(image_original, cmap='gray')
        axes[0].set_title(f'Original {brightness_ctrl_name}: {orig_brightness}')
        axes[0].axis('off')
        plt.colorbar(im0, ax=axes[0], fraction=0.046, pad=0.04)
        im1 = axes[1].imshow(image_brightness, cmap='gray')
        axes[1].set_title(f'Increased {brightness_ctrl_name}: {new_brightness}')
        axes[1].axis('off')
        plt.colorbar(im1, ax=axes[1], fraction=0.046, pad=0.04)
        plt.suptitle(f'Effects of Changing {brightness_ctrl_name}', fontsize=14)
        fig.tight_layout()
        plt.show(block=False)
    else:
        print('\nBrightness/Offset control not available on this camera. Skipping brightness demo.')

    # ==========================================================================
    # IMAGE MODE DEMONSTRATION (RAW8 vs RAW16)
    # ==========================================================================

    print('\n' + '=' * 30)
    print('IMAGE MODE DEMONSTRATION')
    print('=' * 30)

    # Capture in 16-bit mode (current mode)
    image_16bit = camera.capture()
    print(f'Captured image in 16-bit mode, min: {image_16bit.min()}, max: {image_16bit.max()}')

    # Switch to 8-bit mode
    camera.set_image_type(asi.ASI_IMG_RAW8)
    image_8bit = camera.capture()
    print(f'Captured image in 8-bit mode, min: {image_8bit.min()}, max: {image_8bit.max()}')

    # Plot comparison of 8-bit vs 16-bit
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    im0 = axes[0].imshow(image_8bit, cmap='gray')
    axes[0].set_title('8-bit Mode (RAW8)')
    axes[0].axis('off')
    plt.colorbar(im0, ax=axes[0], fraction=0.046, pad=0.04)

    im1 = axes[1].imshow(image_16bit, cmap='gray')
    axes[1].set_title('16-bit Mode (RAW16)')
    axes[1].axis('off')
    plt.colorbar(im1, ax=axes[1], fraction=0.046, pad=0.04)

    plt.suptitle('8-bit vs 16-bit Image Modes', fontsize=14)
    fig.tight_layout()
    plt.show(block=False)

    # Restore to 16-bit mode
    camera.set_image_type(asi.ASI_IMG_RAW16)

    # ==========================================================================
    # VIDEO MODE DEMONSTRATION
    # ==========================================================================

    print('\n' + '=' * 30)
    print('VIDEO MODE DEMONSTRATION')
    print('=' * 30)

    print('Video mode advantages:')
    print('- Faster frame rates for live preview')
    print('- Continuous streaming capability')
    print('- Lower latency between captures')
    print('- Required for auto-exposure/auto-gain features')

    # Stop any ongoing exposure and start video mode
    camera.stop_exposure()

    print('\nStarting video capture mode...')
    camera.start_video_capture()

    # SDK recommends timeout (ms) = 2 * exposure (ms) + 500 ms
    video_timeout_ms = int((camera.get_control_value(asi.ASI_EXPOSURE)[0] / 1000) * 2 + 500)

    # Capture a series of video frames to show speed
    print('\nCapturing video frames...')
    num_frames = 10

    start_time = time.time()
    for _ in range(num_frames):
        frame = camera.capture_video_frame(timeout=video_timeout_ms)
    end_time = time.time()

    avg_frame_time = (end_time - start_time) / num_frames
    fps = 1.0 / avg_frame_time if avg_frame_time > 0 else float('inf')
    print(f'Approximate frame rate: {fps:.1f} FPS')

    # Capture final video frame
    final_frame = camera.capture_video_frame(timeout=video_timeout_ms)
    print(f'Captured video frame with shape: {final_frame.shape}')

    # Stop video mode
    camera.stop_video_capture()

    # ==========================================================================
    # AUTO-EXPOSURE DEMONSTRATION
    # ==========================================================================

    print('\n' + '=' * 30)
    print('AUTO-EXPOSURE DEMONSTRATION')
    print('=' * 30)

    print('Auto-exposure automatically adjusts exposure time based on image brightness.')
    print('This is useful for changing lighting conditions or when you want optimal exposure.')
    print('The auto-exposure logic is compiled into the ZWO SDK and cannot be adjusted here.')

    # Check if auto-exposure is supported
    if 'Exposure' in controls and controls['Exposure']['IsAutoSupported']:
        print('\nAuto-exposure is supported on this camera.')

        # Capture baseline image with manual exposure
        print('\nCapturing image with manual exposure...')
        manual_exposure_image = camera.capture()
        manual_exposure_value = camera.get_control_value(asi.ASI_EXPOSURE)[0]

        # Enable auto-exposure (requires video mode; camera.auto_exposure() defaults to ('Exposure', 'Gain'))
        print('Enabling auto-exposure...')
        camera.start_video_capture()
        camera.auto_exposure(auto=('Exposure',))

        # Continuously pull video frames so the SDK's frame-driven auto-exposure loop converges
        current_exposure = camera.get_control_value(asi.ASI_EXPOSURE)[0]
        for i in range(15):
            auto_timeout_ms = max(int((current_exposure / 1000) * 2 + 500), 2000)
            frame = camera.capture_video_frame(timeout=auto_timeout_ms)
            current_exposure = camera.get_control_value(asi.ASI_EXPOSURE)[0]
            print(f'Auto-exposure frame {i + 1}: {current_exposure} us')
            time.sleep(0.1)

        # Capture final auto-exposed image
        auto_timeout_ms = max(int((current_exposure / 1000) * 2 + 500), 2000)
        auto_exposure_image = camera.capture_video_frame(timeout=auto_timeout_ms)
        final_auto_exposure = camera.get_control_value(asi.ASI_EXPOSURE)[0]

        # Stop video mode and return exposure to manual control
        camera.stop_video_capture()
        camera.set_control_value(asi.ASI_EXPOSURE, DEFAULT_EXPOSURE, auto=False)

        # Show comparison
        print('\nComparison:')
        print(f'  Manual exposure: {manual_exposure_value} us')
        print(f'  Auto-exposure final: {final_auto_exposure} us')

        # Plot before/after for auto-exposure
        fig, axes = plt.subplots(1, 2, figsize=(12, 5))
        im0 = axes[0].imshow(manual_exposure_image, cmap='gray')
        axes[0].set_title(f'Manual Exposure\n{manual_exposure_value} us')
        axes[0].axis('off')
        plt.colorbar(im0, ax=axes[0], fraction=0.046, pad=0.04)
        im1 = axes[1].imshow(auto_exposure_image, cmap='gray')
        axes[1].set_title(f'Auto-Exposure\n{final_auto_exposure} us')
        axes[1].axis('off')
        plt.colorbar(im1, ax=axes[1], fraction=0.046, pad=0.04)
        plt.suptitle('Manual vs Auto-Exposure Comparison', fontsize=14)
        fig.tight_layout()
        plt.show(block=False)
    else:
        print('\nAuto-exposure is not supported on this camera. Skipping auto-exposure demo.')

finally:
    # ==========================================================================
    # RESTORE ALL SETTINGS AND CLOSE CAMERA
    # ==========================================================================
    try:
        try:
            camera.stop_video_capture()
        except Exception:
            pass
        try:
            camera.stop_exposure()
        except Exception:
            pass

        if orig_roi is not None:
            print('\n' + '=' * 30)
            print('RESTORING ORIGINAL SETTINGS')
            print('=' * 30)

            camera.set_control_value(asi.ASI_EXPOSURE, orig_exposure, auto=False)
            camera.set_control_value(asi.ASI_GAIN, orig_gain, auto=False)

            if has_gamma:
                camera.set_control_value(asi.ASI_GAMMA, orig_gamma)

            if has_brightness:
                camera.set_control_value(asi.ASI_OFFSET, orig_brightness)

            camera.set_roi(
                start_x=orig_roi[0],
                start_y=orig_roi[1],
                width=orig_roi[2],
                height=orig_roi[3],
                bins=orig_bin,
                image_type=orig_image_type,
            )
            print('All settings have been restored to their original values.')
    finally:
        camera.close()

print('\nAdvanced demo complete!')
plt.show()
