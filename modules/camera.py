import cv2
import numpy as np
from PIL import Image
import time
import os


class CameraHandler:
    """Handles web camera operations using OpenCV."""

    def __init__(self, camera_id: int = 0):
        self.camera_id = camera_id
        self.cap = None
        self.is_running = False

    def start(self) -> bool:
        """Initialize and start the camera."""
        if self.cap is not None:
            self.stop()

        self.cap = cv2.VideoCapture(self.camera_id)
        if not self.cap.isOpened():
            print(f"[ERROR] Camera {self.camera_id} could not be opened.")
            return False

        self.is_running = True
        return True

    def get_frame(self):
        """Capture a single frame from the camera.
        Returns:
            PIL.Image or None if frame could not be captured.
        """
        if not self.is_running or self.cap is None:
            return None

        ret, frame = self.cap.read()
        if not ret:
            print("[ERROR] Failed to capture frame.")
            return None

        # Convert BGR (OpenCV) to RGB (PIL)
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(frame_rgb)
        return pil_img

    def set_resolution(self, quality: str = "high"):
        """Set camera resolution based on quality setting."""
        if self.cap is None:
            return
        if quality == "high":
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        elif quality == "medium":
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        else:  # low
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)

    def capture_photo(self, save_dir: str = "assets/image", orientation: str = "landscape", mirror: bool = False, flash_callback=None) -> str | None:
        """Capture a photo and save it to disk.
        Args:
            save_dir: Directory to save the photo.
            orientation: "landscape" or "portrait". If portrait, rotates the image 90°.
            mirror: If True, flip the image horizontally.
            flash_callback: Optional function to call to show flash effect (must be thread-safe or called from main thread).
        Returns:
            File path of the saved photo, or None on failure.
        """
        pil_img = self.get_frame()
        if pil_img is None:
            return None

        # Apply mirror (selfie mode)
        if mirror:
            pil_img = pil_img.transpose(Image.FLIP_LEFT_RIGHT)

        # Apply orientation
        # Webcam default is landscape (wide). Only rotate if portrait mode requested.
        if orientation == "portrait":
            pil_img = pil_img.rotate(90, expand=True)
        # Landscape: keep as-is (webcam natively captures in landscape)

        os.makedirs(save_dir, exist_ok=True)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"photo_{timestamp}.png"
        filepath = os.path.join(save_dir, filename)
        pil_img.save(filepath, "PNG")
        print(f"[INFO] Photo saved: {filepath}")
        return filepath

    def capture_burst(self, count: int = 3, delay: float = 0.3, **kwargs) -> list[str]:
        """Capture multiple photos in quick succession.
        Args:
            count: Number of photos to take.
            delay: Delay between captures in seconds.
            **kwargs: Additional arguments passed to capture_photo.
        Returns:
            List of file paths captured.
        """
        paths = []
        for i in range(count):
            fp = self.capture_photo(**kwargs)
            if fp:
                paths.append(fp)
            if i < count - 1 and delay > 0:
                time.sleep(delay)
        return paths

    def stop(self):
        """Release the camera resource."""
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        self.is_running = False
        print("[INFO] Camera released.")

    def __del__(self):
        self.stop()