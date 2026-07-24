"""
🖼️ Frame Handler Module
Manages photo frames/bingkai for the Photobooth app.
"""

import os
from PIL import Image, ImageDraw, ImageFont
from typing import Optional


class FrameHandler:
    """Handles loading, generating, and applying frames to photos."""

    FRAMES_DIR = "assets/frames"
    FRAME_NAMES = [
        "none",
        "klasik",
        "vintage",
        "neon",
        "film",
        "emas",
    ]

    FRAME_DISPLAY_NAMES = {
        "none": "❌ Tanpa Bingkai",
        "klasik": "⬛ Klasik",
        "vintage": "🟫 Vintage",
        "neon": "💜 Neon",
        "film": "🎞️ Film",
        "emas": "👑 Emas",
    }

    def __init__(self):
        os.makedirs(self.FRAMES_DIR, exist_ok=True)
        self._ensure_frames_exist()

    def _ensure_frames_exist(self):
        """Generate frame images if they don't exist."""
        for name in self.FRAME_NAMES:
            if name == "none":
                continue
            path = os.path.join(self.FRAMES_DIR, f"{name}.png")
            if not os.path.exists(path):
                self._generate_frame(name, path)

    def _generate_frame(self, name: str, path: str):
        """Generate a frame PNG image programmatically."""
        # Base size for generation (will be resized when applied)
        base_w, base_h = 800, 600
        frame = Image.new("RGBA", (base_w, base_h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(frame)

        border = 30  # border thickness

        if name == "klasik":
            # Black thick border with white corners
            draw.rectangle([0, 0, base_w - 1, base_h - 1], outline=(0, 0, 0, 230), width=border)
            # White inner line
            draw.rectangle([border, border, base_w - border - 1, base_h - border - 1],
                           outline=(255, 255, 255, 60), width=2)
            # Corner accents
            corner_size = 50
            for (cx, cy) in [(0, 0), (base_w, 0), (0, base_h), (base_w, base_h)]:
                if cx == 0 and cy == 0:  # top-left
                    coords = [cx, cy, cx + corner_size, cy + corner_size]
                elif cx > 0 and cy == 0:  # top-right
                    coords = [cx - corner_size, cy, cx, cy + corner_size]
                elif cx == 0 and cy > 0:  # bottom-left
                    coords = [cx, cy - corner_size, cx + corner_size, cy]
                else:  # bottom-right
                    coords = [cx - corner_size, cy - corner_size, cx, cy]
                draw.rectangle(coords, fill=(255, 255, 255, 40))

        elif name == "vintage":
            # Brown border with rounded corners effect
            brown = (139, 90, 43, 220)
            light_brown = (210, 180, 140, 120)
            draw.rectangle([0, 0, base_w - 1, base_h - 1], outline=brown, width=border)
            draw.rectangle([border, border, base_w - border - 1, base_h - border - 1],
                           outline=light_brown, width=2)
            # Vintage corner ornaments
            orn_size = 60
            for (cx, cy) in [(0, 0), (base_w, 0)]:
                points = [
                    (cx, cy + orn_size),
                    (cx + 15, cy + orn_size - 15),
                    (cx + orn_size, cy),
                ]
                draw.polygon(points, fill=(210, 180, 140, 80))
            for (cx, cy) in [(0, base_h), (base_w, base_h)]:
                points = [
                    (cx, cy - orn_size),
                    (cx + 15, cy - orn_size + 15),
                    (cx + orn_size, cy),
                ]
                draw.polygon(points, fill=(210, 180, 140, 80))

        elif name == "neon":
            # Neon colored border with glow effect
            neon_colors = [(99, 102, 241), (139, 92, 246), (236, 72, 153)]
            # Outer glow
            for i in range(border, border - 12, -2):
                alpha = max(0, 60 - (border - i) * 5)
                draw.rectangle([i, i, base_w - i - 1, base_h - i - 1],
                               outline=(*neon_colors[(border - i) % 3], alpha), width=2)
            # Main neon line
            draw.rectangle([border - 6, border - 6, base_w - border + 5, base_h - border + 5],
                           outline=(99, 102, 241, 230), width=4)
            # Inner bright line
            draw.rectangle([border, border, base_w - border - 1, base_h - border - 1],
                           outline=(139, 92, 246, 180), width=2)

        elif name == "film":
            # Film strip style
            draw.rectangle([0, 0, base_w - 1, base_h - 1], fill=(30, 30, 30, 200))
            draw.rectangle([0, 0, base_w - 1, base_h - 1], outline=(50, 50, 50, 255), width=border)
            # Sprocket holes (top and bottom)
            hole_size = 12
            hole_spacing = 40
            hole_color = (20, 20, 20, 230)
            # Top holes
            for x in range(20, base_w - 20, hole_spacing):
                draw.rectangle([x, 5, x + hole_size, 5 + hole_size],
                               fill=hole_color, outline=(60, 60, 60, 150))
            # Bottom holes
            for x in range(20, base_w - 20, hole_spacing):
                draw.rectangle([x, base_h - 5 - hole_size, x + hole_size, base_h - 5],
                               fill=hole_color, outline=(60, 60, 60, 150))
            # Film title bar at bottom
            draw.rectangle([border, base_h - 45, base_w - border - 1, base_h - border],
                           fill=(40, 40, 40, 220))
            # Inner frame
            draw.rectangle([border, border, base_w - border - 1, base_h - border - 1],
                           outline=(80, 80, 80, 100), width=1)

        elif name == "emas":
            # Gold/royal frame
            gold_primary = (212, 175, 55, 230)
            gold_light = (255, 215, 0, 150)
            gold_dark = (184, 134, 11, 200)

            draw.rectangle([0, 0, base_w - 1, base_h - 1], outline=gold_dark, width=border)
            # Inner gold gradient effect
            draw.rectangle([border, border, base_w - border - 1, base_h - border - 1],
                           outline=gold_light, width=3)
            # Corner flourishes
            flourish_size = 70
            for (cx, cy) in [(0, 0), (base_w - 1, 0), (0, base_h - 1), (base_w - 1, base_h - 1)]:
                # Arc in corner
                draw.arc(
                    [cx - flourish_size // 2 if cx == 0 else cx - flourish_size // 2,
                     cy - flourish_size // 2 if cy == 0 else cy - flourish_size // 2,
                     cx + flourish_size // 2 if cx == 0 else cx + flourish_size // 2,
                     cy + flourish_size // 2 if cy == 0 else cy + flourish_size // 2],
                    start=0 if cx > 0 else 90 if cy > 0 else 180,
                    end=90 if cx > 0 else 180 if cy > 0 else 270,
                    fill=gold_primary, width=4
                )
            # Middle ornamental border line
            mid = border // 2
            draw.rectangle([mid, mid, base_w - mid - 1, base_h - mid - 1],
                           outline=(212, 175, 55, 80), width=1)

        frame.save(path, "PNG")
        print(f"[INFO] Generated frame: {name} -> {path}")

    def get_frame_list(self) -> list[str]:
        """Get list of available frame names."""
        return self.FRAME_NAMES.copy()

    def get_display_name(self, frame_name: str) -> str:
        """Get human-readable display name for a frame."""
        return self.FRAME_DISPLAY_NAMES.get(frame_name, frame_name)

    def get_frame_path(self, frame_name: str) -> Optional[str]:
        """Get file path for a frame, or None for 'none'."""
        if frame_name == "none":
            return None
        path = os.path.join(self.FRAMES_DIR, f"{frame_name}.png")
        return path if os.path.exists(path) else None

    def apply_frame(self, photo: Image.Image, frame_name: str) -> Image.Image:
        """Apply a frame overlay to a photo.
        Args:
            photo: PIL Image (RGB or RGBA)
            frame_name: Name of the frame to apply ('none' to skip)
        Returns:
            PIL Image with frame applied (RGB)
        """
        if frame_name == "none":
            return photo.convert("RGB")

        frame_path = self.get_frame_path(frame_name)
        if frame_path is None:
            return photo.convert("RGB")

        try:
            # Load frame
            frame = Image.open(frame_path).convert("RGBA")

            # Resize frame to match photo dimensions
            photo_w, photo_h = photo.size
            frame_resized = frame.resize((photo_w, photo_h), Image.Resampling.LANCZOS)

            # Threshold alpha to prevent dark halos from semi-transparent borders
            r, g, b, a = frame_resized.split()
            a = a.point(lambda v: 255 if v > 127 else 0)
            frame_resized = Image.merge("RGBA", (r, g, b, a))

            # Composite: photo as background, frame overlaid using alpha as mask
            photo_rgba = photo.convert("RGBA")
            mask = frame_resized.split()[3]
            result = Image.composite(frame_resized, photo_rgba, mask)
            return result.convert("RGB")
        except Exception as e:
            print(f"[ERROR] Failed to apply frame '{frame_name}': {e}")
            return photo.convert("RGB")

    def get_thumbnail_preview(self, frame_name: str, size: tuple = (120, 90)) -> Image.Image:
        """Generate a preview thumbnail of a frame (for frame selection UI).
        Returns a PIL Image showing just the frame pattern.
        """
        if frame_name == "none":
            img = Image.new("RGB", size, (30, 30, 40))
            draw = ImageDraw.Draw(img)
            draw.text((size[0] // 2 - 20, size[1] // 2 - 8), "❌", fill=(255, 255, 255))
            return img

        frame_path = self.get_frame_path(frame_name)
        if frame_path:
            try:
                frame = Image.open(frame_path).convert("RGBA")
                frame_resized = frame.resize(size, Image.Resampling.LANCZOS)
                # Composite over dark background
                bg = Image.new("RGBA", size, (20, 25, 35, 255))
                result = Image.alpha_composite(bg, frame_resized)
                return result.convert("RGB")
            except Exception:
                pass

        # Fallback
        img = Image.new("RGB", size, (30, 30, 40))
        return img