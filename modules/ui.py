import customtkinter as ctk
from PIL import Image, ImageDraw, ImageTk
import threading
import os
import time
import shutil
from .camera import CameraHandler
from .drive_uploader import DriveUploader
from .frame_handler import FrameHandler


class PhotoboothUI:
    """Main UI for the Photobooth application with tabbed camera & gallery."""

    # ── Modern Color Palette ──────────────────────────────────────
    BG_DARK = "#090D16"
    BG_CARD = "#121829"
    BG_CARD2 = "#1A2238"
    ACCENT_1 = "#6366F1"
    ACCENT_2 = "#8B5CF6"
    ACCENT_3 = "#EC4899"
    TEXT_PRIMARY = "#F8FAFC"
    TEXT_SECONDARY = "#94A3B8"
    BORDER_COLOR = "#263352"
    SUCCESS = "#10B981"
    DANGER = "#EF4444"
    WARNING = "#F59E0B"

    def __init__(self, root: ctk.CTk):
        self.root = root
        self.root.title("📸 Modern Photobooth Studio")
        self.root.geometry("1380x860")
        self.root.minsize(1150, 700)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # ── Settings ────────────────────────────────────────────
        self.settings = {
            "orientation": "landscape",
            "capture_delay": 3,
            "auto_upload": True,
            "flash": True,
            "grid": False,
            "mirror": True,
            "burst_count": 1,
            "quality": "high",
        }
        self.settings_open = False
        self.current_tab = "camera"

        # ── Modules ─────────────────────────────────────────────
        self.camera = CameraHandler(camera_id=0)
        self.drive = DriveUploader()
        self.drive_authenticated = False

        # ── State ───────────────────────────────────────────────
        self.captured_photos: list[str] = []
        self.photo_originals: dict[str, str] = {}  # framed_path -> original_path
        self.selected_for_upload: set[str] = set()
        self.selected_frame = "none"
        self.preview_after_id = None
        self.is_capturing = False
        self.is_counting_down = False
        self.countdown_value = 0
        self.flash_after_id = None

        # ── Trash / Recycle Bin ────────────────────────────────
        self.trash_folder = "assets/trash/"
        os.makedirs(self.trash_folder, exist_ok=True)
        self.trashed_photos: list[dict] = []

        # ── Frame Handler ───────────────────────────────────────
        self.frame_handler = FrameHandler()

        # ── Configure Root Grid ─────────────────────────────────
        self.root.configure(fg_color=self.BG_DARK)
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(1, weight=1)

        # ══════════════════════════════════════════════════════════
        #  TOP NAVBAR / TOOLBAR
        # ══════════════════════════════════════════════════════════
        self.toolbar = ctk.CTkFrame(
            root, fg_color=self.BG_CARD, height=64, corner_radius=0
        )
        self.toolbar.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        self.toolbar.grid_columnconfigure(0, weight=0)
        self.toolbar.grid_columnconfigure(1, weight=0)
        self.toolbar.grid_columnconfigure(2, weight=1)
        self.toolbar.grid_columnconfigure(3, weight=0)
        self.toolbar.grid_propagate(False)

        # App title
        title_frame = ctk.CTkFrame(self.toolbar, fg_color="transparent")
        title_frame.grid(row=0, column=0, padx=(24, 10), pady=12, sticky="w")

        title_icon = ctk.CTkLabel(
            title_frame,
            text="✨ PHOTOBOOTH",
            font=ctk.CTkFont(family="Inter", size=20, weight="bold"),
            text_color=self.TEXT_PRIMARY,
        )
        title_icon.pack(side="left")

        # ── Tab buttons ────────────────────────────────────────────
        self.tab_frame = ctk.CTkFrame(self.toolbar, fg_color="transparent")
        self.tab_frame.grid(row=0, column=1, padx=10, pady=12, sticky="w")

        self.tab_camera_btn = ctk.CTkButton(
            self.tab_frame,
            text="📷  Kamera",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=36,
            corner_radius=10,
            fg_color=self.ACCENT_1,
            hover_color=self.ACCENT_2,
            border_width=0,
            command=lambda: self._switch_tab("camera"),
        )
        self.tab_camera_btn.pack(side="left", padx=4)

        self.tab_gallery_btn = ctk.CTkButton(
            self.tab_frame,
            text="🖼️  Galeri",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=36,
            corner_radius=10,
            fg_color=self.BG_CARD2,
            hover_color=self.ACCENT_2,
            border_width=1,
            border_color=self.BORDER_COLOR,
            command=lambda: self._switch_tab("gallery"),
        )
        self.tab_gallery_btn.pack(side="left", padx=4)

        self.tab_trash_btn = ctk.CTkButton(
            self.tab_frame,
            text="🗑️  Sampah",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=36,
            corner_radius=10,
            fg_color=self.BG_CARD2,
            hover_color=self.DANGER,
            border_width=1,
            border_color=self.BORDER_COLOR,
            command=lambda: self._switch_tab("trash"),
        )
        self.tab_trash_btn.pack(side="left", padx=4)

        # Orientation badge indicator
        self.orientation_indicator = ctk.CTkLabel(
            self.toolbar,
            text="🌅 Landscape",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=self.ACCENT_1,
            fg_color=self.BG_CARD2,
            corner_radius=20,
            padx=14,
            pady=6,
        )
        self.orientation_indicator.grid(row=0, column=2, padx=12, pady=12, sticky="e")

        # Settings toggle button
        self.settings_btn = ctk.CTkButton(
            self.toolbar,
            text="⚙️  Pengaturan",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=40,
            corner_radius=10,
            fg_color=self.BG_CARD2,
            hover_color=self.ACCENT_1,
            border_width=1,
            border_color=self.BORDER_COLOR,
            command=self.toggle_settings,
        )
        self.settings_btn.grid(row=0, column=3, padx=(5, 24), pady=12, sticky="e")

        # ══════════════════════════════════════════════════════════
        #  MAIN CONTENT AREA (stacked containers for tab switching)
        # ══════════════════════════════════════════════════════════
        self.main_content = ctk.CTkFrame(root, fg_color="transparent")
        self.main_content.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        self.main_content.grid_rowconfigure(0, weight=1)
        self.main_content.grid_columnconfigure(0, weight=1)

        # ══════════════════════════════════════════════════════════
        #  TAB 1: CAMERA VIEW
        # ══════════════════════════════════════════════════════════
        self.camera_view = ctk.CTkFrame(self.main_content, fg_color="transparent")
        self.camera_view.grid_rowconfigure(0, weight=1)
        self.camera_view.grid_columnconfigure(0, weight=3)
        self.camera_view.grid_columnconfigure(1, weight=2)

        # ── LEFT: Viewfinder Panel ─────────────────────────────
        self.left_panel = ctk.CTkFrame(
            self.camera_view, fg_color=self.BG_CARD, corner_radius=20,
            border_width=1, border_color=self.BORDER_COLOR,
        )
        self.left_panel.grid(row=0, column=0, padx=12, pady=12, sticky="nsew")
        self.left_panel.grid_rowconfigure(0, weight=1)
        self.left_panel.grid_columnconfigure(0, weight=1)

        self.preview_container = ctk.CTkFrame(
            self.left_panel, fg_color=self.BG_DARK, corner_radius=16,
            border_width=1, border_color=self.BORDER_COLOR,
        )
        self.preview_container.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="nsew")
        self.preview_container.grid_rowconfigure(0, weight=1)
        self.preview_container.grid_columnconfigure(0, weight=1)

        self.preview_label = ctk.CTkLabel(
            self.preview_container,
            text="",
            font=ctk.CTkFont(size=16),
            fg_color="transparent",
        )
        self.preview_label.grid(row=0, column=0, sticky="nsew", padx=6, pady=6)

        # Flash overlay
        self.flash_label = ctk.CTkLabel(
            self.preview_container,
            text="",
            fg_color="white",
            corner_radius=0,
        )
        self.flash_label.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.flash_label.lower()

        # Shutter button
        self.capture_btn = ctk.CTkButton(
            self.left_panel,
            text="📸  AMBIL FOTO",
            font=ctk.CTkFont(size=18, weight="bold"),
            height=62,
            corner_radius=16,
            fg_color=self.ACCENT_1,
            hover_color=self.ACCENT_2,
            text_color=self.TEXT_PRIMARY,
            command=self.start_capture,
        )
        self.capture_btn.grid(row=1, column=0, padx=20, pady=(10, 20), sticky="ew")

        # ── RIGHT: Gallery Sidebar ─────────────────────────────
        self.right_panel = ctk.CTkFrame(
            self.camera_view, fg_color=self.BG_CARD, corner_radius=20,
            border_width=1, border_color=self.BORDER_COLOR,
        )
        self.right_panel.grid(row=0, column=1, padx=12, pady=12, sticky="nsew")
        self.right_panel.grid_rowconfigure(1, weight=1)
        self.right_panel.grid_columnconfigure(0, weight=1)

        # Gallery Header with upload button
        gallery_header_frame = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        gallery_header_frame.grid(row=0, column=0, padx=16, pady=(16, 5), sticky="ew")
        gallery_header_frame.grid_columnconfigure(0, weight=1)
        gallery_header_frame.grid_columnconfigure(1, weight=0)

        ctk.CTkLabel(
            gallery_header_frame,
            text="🖼️  Hasil Foto",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=self.TEXT_PRIMARY,
        ).grid(row=0, column=0, sticky="w")

        self.upload_selected_btn = ctk.CTkButton(
            gallery_header_frame,
            text="☁️ Upload",
            font=ctk.CTkFont(size=11, weight="bold"),
            height=28,
            corner_radius=8,
            fg_color=self.ACCENT_1,
            hover_color=self.ACCENT_2,
            command=self._upload_selected,
        )
        self.upload_selected_btn.grid(row=0, column=1, padx=(5, 0))

        # Scrollable gallery sidebar
        self.gallery_scroll = ctk.CTkScrollableFrame(
            self.right_panel, fg_color="transparent",
            scrollbar_button_color=self.ACCENT_1,
            scrollbar_button_hover_color=self.ACCENT_2,
            corner_radius=12,
        )
        self.gallery_scroll.grid(row=1, column=0, padx=12, pady=5, sticky="nsew")
        self.gallery_scroll.grid_columnconfigure(0, weight=1)

        # ── Drive Footer ───────────────────────────────────────
        self.drive_footer = ctk.CTkFrame(
            self.right_panel, fg_color=self.BG_CARD2, height=54, corner_radius=12,
            border_width=1, border_color=self.BORDER_COLOR,
        )
        self.drive_footer.grid(row=2, column=0, padx=16, pady=(8, 16), sticky="ew")
        self.drive_footer.grid_columnconfigure(0, weight=1)
        self.drive_footer.grid_columnconfigure(1, weight=0)
        self.drive_footer.grid_columnconfigure(2, weight=0)
        self.drive_footer.grid_propagate(False)

        self.drive_status = ctk.CTkLabel(
            self.drive_footer,
            text="☁️ Drive: Unconnected",
            font=ctk.CTkFont(size=12),
            text_color=self.TEXT_SECONDARY,
        )
        self.drive_status.grid(row=0, column=0, padx=12, pady=10, sticky="w")

        self.upload_toggle = ctk.CTkSwitch(
            self.drive_footer,
            text="Auto Upload",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=self.TEXT_PRIMARY,
            progress_color=self.ACCENT_1,
            button_color=self.TEXT_PRIMARY,
            command=self._on_upload_toggle,
            switch_width=36,
            height=20,
        )
        self.upload_toggle.select()
        self.upload_toggle.grid(row=0, column=1, padx=8, pady=10, sticky="e")

        self.drive_connect_btn = ctk.CTkButton(
            self.drive_footer,
            text="Connect",
            font=ctk.CTkFont(size=12, weight="bold"),
            height=32,
            corner_radius=8,
            fg_color=self.ACCENT_1,
            hover_color=self.ACCENT_2,
            command=self.authenticate_drive,
        )
        self.drive_connect_btn.grid(row=0, column=2, padx=(4, 12), pady=10, sticky="e")

        # ══════════════════════════════════════════════════════════
        #  TAB 2: GALLERY FULL VIEW
        # ══════════════════════════════════════════════════════════
        self.gallery_view = ctk.CTkFrame(self.main_content, fg_color="transparent")
        self.gallery_view.grid_rowconfigure(1, weight=1)
        self.gallery_view.grid_columnconfigure(0, weight=1)

        # Gallery header bar
        gallery_full_header = ctk.CTkFrame(
            self.gallery_view, fg_color=self.BG_CARD, corner_radius=16,
            border_width=1, border_color=self.BORDER_COLOR,
        )
        gallery_full_header.grid(row=0, column=0, padx=12, pady=(12, 4), sticky="ew")
        gallery_full_header.grid_columnconfigure(0, weight=1)
        gallery_full_header.grid_columnconfigure(1, weight=0)
        gallery_full_header.grid_columnconfigure(2, weight=0)

        ctk.CTkLabel(
            gallery_full_header,
            text="🖼️  Galeri Foto",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=self.TEXT_PRIMARY,
        ).grid(row=0, column=0, padx=20, pady=16, sticky="w")

        self.gallery_upload_btn = ctk.CTkButton(
            gallery_full_header,
            text="☁️  Upload Terpilih",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=36,
            corner_radius=10,
            fg_color=self.ACCENT_1,
            hover_color=self.ACCENT_2,
            command=self._upload_selected,
        )
        self.gallery_upload_btn.grid(row=0, column=1, padx=8, pady=12)

        self.gallery_delete_all_btn = ctk.CTkButton(
            gallery_full_header,
            text="🗑️  Hapus Semua",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=36,
            corner_radius=10,
            fg_color="transparent",
            hover_color=self.DANGER,
            border_width=1,
            border_color=self.DANGER,
            command=self._delete_all_photos,
        )
        self.gallery_delete_all_btn.grid(row=0, column=2, padx=(0, 20), pady=12)

        # Scrollable grid
        self.gallery_full_scroll = ctk.CTkScrollableFrame(
            self.gallery_view, fg_color="transparent",
            scrollbar_button_color=self.ACCENT_1,
            scrollbar_button_hover_color=self.ACCENT_2,
            corner_radius=12,
        )
        self.gallery_full_scroll.grid(row=1, column=0, padx=12, pady=5, sticky="nsew")
        # Configure grid columns (3 columns)
        self.gallery_full_scroll.grid_columnconfigure(0, weight=1, uniform="gcol")
        self.gallery_full_scroll.grid_columnconfigure(1, weight=1, uniform="gcol")
        self.gallery_full_scroll.grid_columnconfigure(2, weight=1, uniform="gcol")

        # ══════════════════════════════════════════════════════════
        #  TAB 3: TRASH / RECYCLE BIN VIEW
        # ══════════════════════════════════════════════════════════
        self.trash_view = ctk.CTkFrame(self.main_content, fg_color="transparent")
        self.trash_view.grid_rowconfigure(1, weight=1)
        self.trash_view.grid_columnconfigure(0, weight=1)

        # Trash header bar
        trash_full_header = ctk.CTkFrame(
            self.trash_view, fg_color=self.BG_CARD, corner_radius=16,
            border_width=1, border_color=self.BORDER_COLOR,
        )
        trash_full_header.grid(row=0, column=0, padx=12, pady=(12, 4), sticky="ew")
        trash_full_header.grid_columnconfigure(0, weight=1)
        trash_full_header.grid_columnconfigure(1, weight=0)
        trash_full_header.grid_columnconfigure(2, weight=0)

        self.trash_header_label = ctk.CTkLabel(
            trash_full_header,
            text="🗑️  Tempat Sampah (0)",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=self.TEXT_PRIMARY,
        )
        self.trash_header_label.grid(row=0, column=0, padx=20, pady=16, sticky="w")

        self.trash_restore_all_btn = ctk.CTkButton(
            trash_full_header,
            text="♻️  Kembalikan Semua",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=36,
            corner_radius=10,
            fg_color="transparent",
            hover_color=self.SUCCESS,
            border_width=1,
            border_color=self.SUCCESS,
            command=self._restore_all_from_trash,
        )
        self.trash_restore_all_btn.grid(row=0, column=1, padx=8, pady=12)

        self.trash_empty_btn = ctk.CTkButton(
            trash_full_header,
            text="🗑️  Kosongkan Sampah",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=36,
            corner_radius=10,
            fg_color="transparent",
            hover_color=self.DANGER,
            border_width=1,
            border_color=self.DANGER,
            command=self._empty_trash,
        )
        self.trash_empty_btn.grid(row=0, column=2, padx=(0, 20), pady=12)

        # Scrollable grid for trash items
        self.trash_scroll = ctk.CTkScrollableFrame(
            self.trash_view, fg_color="transparent",
            scrollbar_button_color=self.ACCENT_1,
            scrollbar_button_hover_color=self.ACCENT_2,
            corner_radius=12,
        )
        self.trash_scroll.grid(row=1, column=0, padx=12, pady=5, sticky="nsew")
        # Configure grid columns (3 columns)
        self.trash_scroll.grid_columnconfigure(0, weight=1, uniform="tcol")
        self.trash_scroll.grid_columnconfigure(1, weight=1, uniform="tcol")
        self.trash_scroll.grid_columnconfigure(2, weight=1, uniform="tcol")

        # Show camera tab by default
        self._switch_tab("camera")

        # ══════════════════════════════════════════════════════════
        #  SETTINGS DRAWER
        # ══════════════════════════════════════════════════════════
        self.settings_drawer = ctk.CTkFrame(
            self.root, fg_color=self.BG_CARD, corner_radius=0,
            border_width=2, border_color=self.BORDER_COLOR,
        )

        settings_header_fixed = ctk.CTkFrame(
            self.settings_drawer, fg_color=self.BG_CARD2, corner_radius=0, height=64,
        )
        settings_header_fixed.pack(fill="x", padx=0, pady=0)
        settings_header_fixed.pack_propagate(False)

        ctk.CTkLabel(
            settings_header_fixed,
            text="⚙️ Pengaturan Studio",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=self.TEXT_PRIMARY,
        ).pack(side="left", padx=20)

        close_settings_btn = ctk.CTkButton(
            settings_header_fixed,
            text="✕",
            font=ctk.CTkFont(size=16, weight="bold"),
            width=36,
            height=36,
            corner_radius=10,
            fg_color="transparent",
            text_color=self.TEXT_SECONDARY,
            hover_color=self.DANGER,
            command=self.toggle_settings,
        )
        close_settings_btn.pack(side="right", padx=16)

        ctk.CTkFrame(self.settings_drawer, fg_color=self.BORDER_COLOR, height=1).pack(fill="x")

        self.settings_scroll = ctk.CTkScrollableFrame(
            self.settings_drawer, fg_color="transparent",
            scrollbar_button_color=self.ACCENT_1,
            scrollbar_button_hover_color=self.ACCENT_2,
            corner_radius=12,
        )
        self.settings_scroll.pack(fill="both", expand=True, padx=12, pady=12)

        def _make_card(parent):
            return ctk.CTkFrame(
                parent, fg_color=self.BG_CARD2, corner_radius=14,
                border_width=1, border_color=self.BORDER_COLOR,
            )

        def _make_section_label(parent, text):
            lbl = ctk.CTkLabel(
                parent, text=text,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=self.ACCENT_1,
            )
            lbl.pack(anchor="w", padx=8, pady=(16, 6))

        # ── SECTION 1: KAMERA & VISUAL ──
        _make_section_label(self.settings_scroll, "KAMERA & VISUAL")

        orient_card = _make_card(self.settings_scroll)
        orient_card.pack(fill="x", pady=6)

        ctk.CTkLabel(
            orient_card, text="📐 Format Orientasi",
            font=ctk.CTkFont(size=13, weight="bold"), text_color=self.TEXT_PRIMARY,
        ).pack(anchor="w", padx=14, pady=(12, 6))

        self.orient_btn = ctk.CTkSegmentedButton(
            orient_card,
            values=["🌅 Landscape", "📱 Portrait"],
            font=ctk.CTkFont(size=12, weight="bold"),
            selected_color=self.ACCENT_1,
            selected_hover_color=self.ACCENT_2,
            unselected_color=self.BG_CARD,
            height=36,
            command=self._on_orient_change,
        )
        self.orient_btn.set("🌅 Landscape")
        self.orient_btn.pack(fill="x", padx=14, pady=(0, 12))

        display_card = _make_card(self.settings_scroll)
        display_card.pack(fill="x", pady=6)

        m_frame = ctk.CTkFrame(display_card, fg_color="transparent")
        m_frame.pack(fill="x", padx=14, pady=(12, 6))
        ctk.CTkLabel(m_frame, text="🔄 Mirror Mode (Selfie)", font=ctk.CTkFont(size=13, weight="bold")).pack(side="left")
        self.mirror_toggle = ctk.CTkSwitch(m_frame, text="", progress_color=self.ACCENT_1, command=self._on_mirror_toggle)
        self.mirror_toggle.select()
        self.mirror_toggle.pack(side="right")

        ctk.CTkFrame(display_card, fg_color=self.BORDER_COLOR, height=1).pack(fill="x", padx=14, pady=4)

        g_frame = ctk.CTkFrame(display_card, fg_color="transparent")
        g_frame.pack(fill="x", padx=14, pady=(6, 12))
        ctk.CTkLabel(g_frame, text="🔲 Grid Overlay", font=ctk.CTkFont(size=13, weight="bold")).pack(side="left")
        self.grid_toggle = ctk.CTkSwitch(g_frame, text="", progress_color=self.ACCENT_1, command=self._on_grid_toggle)
        self.grid_toggle.pack(side="right")

        # ── SECTION 2: PEMOTRETRAN & TIMER ──
        _make_section_label(self.settings_scroll, "PEMOTRETRAN & TIMER")

        shutter_card = _make_card(self.settings_scroll)
        shutter_card.pack(fill="x", pady=6)

        ctk.CTkLabel(shutter_card, text="⏱ Hitung Mundur (Timer)", font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w", padx=14, pady=(12, 6))
        timer_options = ["0s (Instant)", "3 Detik", "5 Detik", "10 Detik"]
        self.timer_var = ctk.StringVar(value="3 Detik")
        self.timer_menu = ctk.CTkOptionMenu(
            shutter_card, values=timer_options, variable=self.timer_var,
            fg_color=self.BG_CARD, button_color=self.ACCENT_1, height=36,
            command=self._on_timer_change,
        )
        self.timer_menu.pack(fill="x", padx=14, pady=(0, 10))

        ctk.CTkLabel(shutter_card, text="📸 Mode Burst (Jumlah Foto)", font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w", padx=14, pady=(6, 6))
        self.burst_var = ctk.StringVar(value="1")
        self.burst_menu = ctk.CTkOptionMenu(
            shutter_card, values=["1", "3", "5", "10"], variable=self.burst_var,
            fg_color=self.BG_CARD, button_color=self.ACCENT_1, height=36,
            command=self._on_burst_change,
        )
        self.burst_menu.pack(fill="x", padx=14, pady=(0, 12))

        flash_card = _make_card(self.settings_scroll)
        flash_card.pack(fill="x", pady=6)
        f_frame = ctk.CTkFrame(flash_card, fg_color="transparent")
        f_frame.pack(fill="x", padx=14, pady=12)
        ctk.CTkLabel(f_frame, text="💡 Flash Layar", font=ctk.CTkFont(size=13, weight="bold")).pack(side="left")
        self.flash_toggle = ctk.CTkSwitch(f_frame, text="", progress_color=self.ACCENT_1, command=self._on_flash_toggle)
        self.flash_toggle.select()
        self.flash_toggle.pack(side="right")

        # ── SECTION 3: BINGKAI FOTO ──
        _make_section_label(self.settings_scroll, "🖼️ BINGKAI FOTO")

        frame_card = _make_card(self.settings_scroll)
        frame_card.pack(fill="x", pady=6)

        ctk.CTkLabel(
            frame_card, text="Pilih Bingkai Foto",
            font=ctk.CTkFont(size=13, weight="bold"), text_color=self.TEXT_PRIMARY,
        ).pack(anchor="w", padx=14, pady=(12, 4))

        # Frame grid: 2 rows x 3 cols
        frame_grid = ctk.CTkFrame(frame_card, fg_color="transparent")
        frame_grid.pack(fill="x", padx=10, pady=(4, 12))
        for col_idx in range(3):
            frame_grid.grid_columnconfigure(col_idx, weight=1)

        self.frame_thumbnails: dict[str, ctk.CTkLabel] = {}
        self.frame_buttons: dict[str, ctk.CTkButton] = {}

        frame_names = self.frame_handler.get_frame_list()
        for idx, fname in enumerate(frame_names):
            row = idx // 3
            col = idx % 3

            # Generate thumbnail for frame
            thumb = self.frame_handler.get_thumbnail_preview(fname, (120, 80))
            ctk_thumb = ctk.CTkImage(light_image=thumb, dark_image=thumb, size=(100, 70))

            btn = ctk.CTkButton(
                frame_grid,
                text="",
                image=ctk_thumb,
                compound="top",
                width=100,
                height=100,
                corner_radius=10,
                fg_color=self.BG_CARD if fname == self.selected_frame else "transparent",
                hover_color=self.ACCENT_2,
                border_width=2,
                border_color=self.ACCENT_1 if fname == self.selected_frame else self.BORDER_COLOR,
                command=lambda n=fname: self._on_frame_select(n),
            )
            btn.grid(row=row * 2, column=col, padx=4, pady=(6, 2), sticky="ew")

            # Label nama frame
            display_name = self.frame_handler.get_display_name(fname).split(" ")[-1]
            lbl = ctk.CTkLabel(
                frame_grid,
                text=display_name,
                font=ctk.CTkFont(size=10),
                text_color=self.TEXT_SECONDARY,
            )
            lbl.grid(row=row * 2 + 1, column=col, padx=4, pady=(0, 6))

            self.frame_buttons[fname] = btn

        # ── SECTION 4: KUALITAS & SISTEM ──
        _make_section_label(self.settings_scroll, "KUALITAS & SISTEM")

        sys_card = _make_card(self.settings_scroll)
        sys_card.pack(fill="x", pady=(6, 20))

        ctk.CTkLabel(sys_card, text="🖼 Kualitas Foto", font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w", padx=14, pady=(12, 6))
        quality_options = ["High (720p)", "Medium (480p)", "Low (240p)"]
        self.quality_var = ctk.StringVar(value="High (720p)")
        self.quality_menu = ctk.CTkOptionMenu(
            sys_card, values=quality_options, variable=self.quality_var,
            fg_color=self.BG_CARD, button_color=self.ACCENT_1, height=36,
            command=self._on_quality_change,
        )
        self.quality_menu.pack(fill="x", padx=14, pady=(0, 12))

        # Bindings
        self.root.bind_all("<Button-1>", self._on_click_outside, "+")
        self.root.bind("<Escape>", self._on_escape)

        # Start Camera
        self.start_camera()

    # ══════════════════════════════════════════════════════════════
    #  NOTIFICATION SYSTEM
    # ══════════════════════════════════════════════════════════════
    def _show_notification(self, message: str, is_success: bool = True):
        """Tampilkan notifikasi toast di bagian atas layar.
        Auto-hide setelah 3 detik.
        """
        bg_color = self.SUCCESS if is_success else self.DANGER
        icon = "✅" if is_success else "❌"

        # Destroy existing notification if any
        if hasattr(self, "_toast_label") and self._toast_label:
            try:
                self._toast_label.destroy()
            except Exception:
                pass

        self._toast_label = ctk.CTkLabel(
            self.root,
            text=f" {icon}  {message}",
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=bg_color,
            text_color=self.TEXT_PRIMARY,
            corner_radius=12,
            padx=24,
            pady=12,
        )
        self._toast_label.place(relx=0.5, rely=0.06, anchor="center")
        self._toast_label.lift()

        # Auto-hide after 3 seconds
        self.root.after(3000, self._hide_notification)

    def _hide_notification(self):
        if hasattr(self, "_toast_label") and self._toast_label:
            try:
                self._toast_label.destroy()
            except Exception:
                pass
            self._toast_label = None

    # ══════════════════════════════════════════════════════════════
    #  TAB NAVIGATION
    # ══════════════════════════════════════════════════════════════
    def _switch_tab(self, tab: str):
        """Switch between camera, gallery and trash views."""
        self.current_tab = tab
        # Hide all views first
        self.camera_view.grid_forget()
        self.gallery_view.grid_forget()
        self.trash_view.grid_forget()
        # Reset all tab buttons to inactive
        btn_cfg = {"fg_color": self.BG_CARD2, "border_width": 1, "border_color": self.BORDER_COLOR}
        self.tab_camera_btn.configure(**btn_cfg)
        self.tab_gallery_btn.configure(**btn_cfg)
        self.tab_trash_btn.configure(**btn_cfg)

        if tab == "camera":
            self.camera_view.grid(row=0, column=0, sticky="nsew")
            self.tab_camera_btn.configure(fg_color=self.ACCENT_1, border_width=0)
            # Resume camera preview if not running
            if self.camera.is_running and not self.preview_after_id:
                self.update_preview()
        elif tab == "trash":
            self.trash_view.grid(row=0, column=0, sticky="nsew")
            self.tab_trash_btn.configure(fg_color=self.DANGER, border_width=0)
            self._refresh_trash_view()
        else:
            self.gallery_view.grid(row=0, column=0, sticky="nsew")
            self.tab_gallery_btn.configure(fg_color=self.ACCENT_1, border_width=0)
            self._refresh_gallery_full()

    # ══════════════════════════════════════════════════════════════
    #  SETTINGS TOGGLE & LOGIC
    # ══════════════════════════════════════════════════════════════
    def toggle_settings(self):
        self.settings_open = not self.settings_open
        if self.settings_open:
            self.settings_drawer.place(
                relx=1.0, rely=0.0, anchor="ne", relheight=1.0, relwidth=0.38,
            )
            self.settings_drawer.lift()
            self.settings_btn.configure(fg_color=self.ACCENT_1)
        else:
            self.settings_drawer.place_forget()
            self.settings_btn.configure(fg_color=self.BG_CARD2)

    def _on_click_outside(self, event):
        if not self.settings_open:
            return
        try:
            widget = event.widget
            w = widget
            while w:
                if w in (self.settings_drawer, self.settings_btn):
                    return
                try:
                    w = w.master
                except AttributeError:
                    break
            self.toggle_settings()
        except Exception:
            pass

    def _on_escape(self, event):
        if self.settings_open:
            self.toggle_settings()

    def _on_orient_change(self, val: str):
        if "Landscape" in val:
            self.settings["orientation"] = "landscape"
            self.orientation_indicator.configure(text="🌅 Landscape")
        else:
            self.settings["orientation"] = "portrait"
            self.orientation_indicator.configure(text="📱 Portrait")

    def _on_timer_change(self, val: str):
        if "0" in val:
            self.settings["capture_delay"] = 0
        elif "10" in val:
            self.settings["capture_delay"] = 10
        elif "5" in val:
            self.settings["capture_delay"] = 5
        else:
            self.settings["capture_delay"] = 3

    def _on_flash_toggle(self):
        self.settings["flash"] = bool(self.flash_toggle.get())

    def _on_grid_toggle(self):
        self.settings["grid"] = bool(self.grid_toggle.get())

    def _on_mirror_toggle(self):
        self.settings["mirror"] = bool(self.mirror_toggle.get())

    def _on_burst_change(self, val: str):
        self.settings["burst_count"] = int(val)

    def _on_quality_change(self, val: str):
        if "High" in val:
            self.settings["quality"] = "high"
        elif "Medium" in val:
            self.settings["quality"] = "medium"
        else:
            self.settings["quality"] = "low"
        self.camera.set_resolution(self.settings["quality"])

    def _on_upload_toggle(self):
        val = bool(self.upload_toggle.get())
        self.settings["auto_upload"] = val

    # ══════════════════════════════════════════════════════════════
    #  FRAME SELECTION
    # ══════════════════════════════════════════════════════════════
    def _on_frame_select(self, frame_name: str):
        """Select a frame and update UI buttons."""
        self.selected_frame = frame_name
        # Update button visuals
        for fname, btn in self.frame_buttons.items():
            is_selected = fname == frame_name
            btn.configure(
                fg_color=self.BG_CARD if is_selected else "transparent",
                border_color=self.ACCENT_1 if is_selected else self.BORDER_COLOR,
            )
        self._show_notification(f"Bingkai: {self.frame_handler.get_display_name(frame_name)}", True)

    # ══════════════════════════════════════════════════════════════
    #  CAMERA & CAPTURE LOGIC
    # ══════════════════════════════════════════════════════════════
    def _draw_grid_overlay(self, pil_img: Image.Image) -> Image.Image:
        if not self.settings["grid"]:
            return pil_img
        draw = ImageDraw.Draw(pil_img)
        w, h = pil_img.size
        color = (255, 255, 255, 90)

        draw.line([(w // 3, 0), (w // 3, h)], fill=color, width=1)
        draw.line([(w * 2 // 3, 0), (w * 2 // 3, h)], fill=color, width=1)
        draw.line([(0, h // 3), (w, h // 3)], fill=color, width=1)
        draw.line([(0, h * 2 // 3), (w, h * 2 // 3)], fill=color, width=1)
        return pil_img

    def start_camera(self):
        if self.camera.start():
            self.camera.set_resolution(self.settings["quality"])
            self.update_preview()
        else:
            self.preview_label.configure(
                text="❌ Kamera tidak ditemukan.\nPeriksa koneksi webcam Anda.",
                font=ctk.CTkFont(size=16),
                text_color=self.TEXT_SECONDARY,
            )

    def update_preview(self):
        if not self.camera.is_running:
            return

        frame = self.camera.get_frame()
        if frame is not None:
            if self.settings["mirror"]:
                frame = frame.transpose(Image.FLIP_LEFT_RIGHT)

            frame = self._draw_grid_overlay(frame)

            # Apply selected frame to preview
            if self.selected_frame != "none":
                frame = self.frame_handler.apply_frame(frame, self.selected_frame)

            self.preview_container.update_idletasks()
            avail_w = self.preview_container.winfo_width() - 12
            avail_h = self.preview_container.winfo_height() - 12

            if avail_w > 0 and avail_h > 0:
                fw, fh = frame.size
                scale = max(avail_w / fw, avail_h / fh)
                new_w = int(fw * scale)
                new_h = int(fh * scale)
                frame_resized = frame.resize((new_w, new_h), Image.Resampling.LANCZOS)

                left = (new_w - avail_w) // 2
                top = (new_h - avail_h) // 2
                right = left + avail_w
                bottom = top + avail_h
                frame_cropped = frame_resized.crop((left, top, right, bottom))

                ctk_img = ctk.CTkImage(
                    light_image=frame_cropped,
                    dark_image=frame_cropped,
                    size=(avail_w, avail_h),
                )
                self.preview_label.configure(image=ctk_img, text="")
                self.preview_label.image = ctk_img

        self.preview_after_id = self.root.after(30, self.update_preview)

    def _flash_effect(self):
        if not self.settings["flash"]:
            return
        self.flash_label.lift()
        self.flash_label.configure(fg_color="white", text="")
        if self.flash_after_id:
            self.root.after_cancel(self.flash_after_id)
        self.flash_after_id = self.root.after(150, self._flash_off)

    def _flash_off(self):
        self.flash_label.lower()

    def start_capture(self):
        if self.is_capturing or self.is_counting_down:
            return

        delay = self.settings["capture_delay"]
        if delay <= 0:
            self._do_burst_capture()
            return

        self.is_counting_down = True
        self.countdown_value = delay
        self.capture_btn.configure(state="disabled", text=f"⏳ {delay}")

        self._animate_countdown(delay)

    def _animate_countdown(self, remaining: int):
        if remaining <= 0:
            self.is_counting_down = False
            self._do_burst_capture()
            return

        self.capture_btn.configure(text=f"⏳ {remaining}")
        self.root.after(1000, self._animate_countdown, remaining - 1)

    def _do_burst_capture(self):
        if self.is_capturing:
            return
        self.is_capturing = True

        burst_count = self.settings["burst_count"]
        if burst_count > 1:
            self.capture_btn.configure(state="disabled", text=f"📸 Mengambil Burst ({burst_count})...")
        else:
            self.capture_btn.configure(state="disabled", text="📸 Mengambil Foto...")

        # Flash from main thread before background capture
        if self.settings["flash"]:
            self._flash_effect()

        # Simpan frame yang sedang aktif untuk dipakai di thread
        active_frame = self.selected_frame

        def _capture():
            kwargs = {
                "orientation": self.settings["orientation"],
                "mirror": self.settings["mirror"],
            }

            if burst_count > 1:
                paths = self.camera.capture_burst(count=burst_count, delay=0.3, **kwargs)
                for fp in paths:
                    if fp:
                        # Apply frame dan simpan versi ber-frame
                        framed_path = self._save_with_frame(fp, active_frame)
                        if framed_path:
                            self.root.after(0, self._on_photo_captured, framed_path, fp)
                self.root.after(0, self._burst_done)
            else:
                filepath = self.camera.capture_photo(**kwargs)
                if filepath:
                    # Apply frame dan simpan versi ber-frame
                    framed_path = self._save_with_frame(filepath, active_frame)
                    if framed_path:
                        self.root.after(0, self._on_photo_captured, framed_path, filepath)
                else:
                    self.root.after(0, self._capture_error)
                self.root.after(0, self._burst_done)

        threading.Thread(target=_capture, daemon=True).start()

    def _save_with_frame(self, original_path: str, frame_name: str) -> str | None:
        """Apply frame ke foto asli dan simpan sebagai file baru.
        Returns path ke file ber-frame, atau None jika gagal.
        """
        try:
            # Buka foto asli
            img = Image.open(original_path)
            # Apply frame
            framed_img = self.frame_handler.apply_frame(img, frame_name)
            # Simpan dengan nama berbeda (framed_ prefix)
            dir_name = os.path.dirname(original_path)
            base_name = os.path.basename(original_path)
            name, ext = os.path.splitext(base_name)
            framed_filename = f"{name}_framed{ext}"
            framed_path = os.path.join(dir_name, framed_filename)
            framed_img.save(framed_path, "PNG")
            return framed_path
        except Exception as e:
            print(f"[ERROR] Gagal apply frame: {e}")
            return None

    def _on_photo_captured(self, framed_path: str, original_path: str = None):
        self.captured_photos.append(framed_path)
        if original_path:
            self.photo_originals[framed_path] = original_path
        self.selected_for_upload.add(framed_path)
        self._refresh_gallery()
        self._refresh_gallery_full()

        # Auto upload jika diaktifkan
        if self.settings["auto_upload"] and self.drive_authenticated and self.drive.service is not None:
            threading.Thread(target=self._upload_to_drive, args=(framed_path,), daemon=True).start()

    def _burst_done(self):
        self.is_capturing = False
        self.capture_btn.configure(state="normal", text="📸  AMBIL FOTO")

    def _capture_error(self):
        self.is_capturing = False
        self.capture_btn.configure(state="normal", text="📸  AMBIL FOTO")

    # ══════════════════════════════════════════════════════════════
    #  GALLERY SIDEBAR (camera view - right panel)
    # ══════════════════════════════════════════════════════════════
    def _refresh_gallery(self):
        for widget in self.gallery_scroll.winfo_children():
            widget.destroy()

        if not self.captured_photos:
            no_photo_label = ctk.CTkLabel(
                self.gallery_scroll,
                text="📭 Belum ada foto.\nKlik AMBIL FOTO untuk memulai!",
                font=ctk.CTkFont(size=15),
                text_color=self.TEXT_SECONDARY,
                justify="center",
            )
            no_photo_label.grid(row=0, column=0, padx=20, pady=50)
            return

        for i, photo_path in enumerate(reversed(self.captured_photos)):
            actual_index = len(self.captured_photos) - 1 - i
            try:
                img = Image.open(photo_path)
                img.thumbnail((140, 100), Image.Resampling.LANCZOS)
                ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(img.width, img.height))

                card = ctk.CTkFrame(
                    self.gallery_scroll, fg_color=self.BG_CARD2, corner_radius=12,
                    border_width=1, border_color=self.BORDER_COLOR,
                )
                card.grid(row=i, column=0, padx=6, pady=5, sticky="ew")
                card.grid_columnconfigure(1, weight=1)

                # Checkbox untuk pilih upload
                is_selected = photo_path in self.selected_for_upload
                cb = ctk.CTkCheckBox(
                    card, text="",
                    width=24, height=24,
                    checkbox_width=20, checkbox_height=20,
                    corner_radius=4,
                    fg_color=self.ACCENT_1,
                    hover_color=self.ACCENT_2,
                    command=lambda p=photo_path: self._toggle_selection(p),
                )
                if is_selected:
                    cb.select()
                cb.grid(row=0, column=0, padx=(8, 4), pady=10)

                thumb_label = ctk.CTkLabel(card, image=ctk_img, text="")
                thumb_label.image = ctk_img
                thumb_label.grid(row=0, column=1, padx=4, pady=10)

                # Bind double-click for preview
                card.bind("<Double-Button-1>", lambda e, path=photo_path: self._preview_photo(path))
                thumb_label.bind("<Double-Button-1>", lambda e, path=photo_path: self._preview_photo(path))

                # Tombol hapus langsung (tanpa konfirmasi)
                del_btn = ctk.CTkButton(
                    card, text="✕", font=ctk.CTkFont(size=12, weight="bold"),
                    width=28, height=28, corner_radius=8,
                    fg_color="transparent", hover_color=self.DANGER,
                    text_color=self.TEXT_SECONDARY,
                    command=lambda path=photo_path: self._delete_photo(path),
                )
                del_btn.grid(row=0, column=2, padx=(4, 8), pady=10)

            except Exception as e:
                print(f"[ERROR] Gagal memuat gambar: {e}")

    def _toggle_selection(self, path: str):
        if path in self.selected_for_upload:
            self.selected_for_upload.discard(path)
        else:
            self.selected_for_upload.add(path)

    def _delete_photo(self, photo_path: str):
        """Pindahkan foto ke tempat sampah (trash) alih-alih menghapus permanen."""
        try:
            self._move_to_trash(photo_path)
            self._refresh_gallery()
            self._refresh_gallery_full()
            self._show_notification("Foto dipindahkan ke tempat sampah", True)
        except Exception as e:
            print(f"[ERROR] Gagal memindahkan ke trash: {e}")
            self._show_notification("Gagal memindahkan foto!", False)

    # ══════════════════════════════════════════════════════════════
    #  GALLERY FULL VIEW (tab Galeri)
    # ══════════════════════════════════════════════════════════════
    def _refresh_gallery_full(self):
        for widget in self.gallery_full_scroll.winfo_children():
            widget.destroy()

        if not self.captured_photos:
            no_gallery_label = ctk.CTkLabel(
                self.gallery_full_scroll,
                text="📭 Belum ada foto.\nAmbil foto dari tab Kamera!",
                font=ctk.CTkFont(size=16),
                text_color=self.TEXT_SECONDARY,
                justify="center",
            )
            no_gallery_label.grid(row=0, column=0, padx=20, pady=80)
            return

        # Grid 3 kolom
        cols = 3
        for i, photo_path in enumerate(reversed(self.captured_photos)):
            actual_index = len(self.captured_photos) - 1 - i
            row = i // cols
            col = i % cols

            try:
                img = Image.open(photo_path)
                img.thumbnail((200, 150), Image.Resampling.LANCZOS)
                ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(img.width, img.height))

                card = ctk.CTkFrame(
                    self.gallery_full_scroll, fg_color=self.BG_CARD2, corner_radius=14,
                    border_width=1, border_color=self.BORDER_COLOR,
                )
                card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
                card.grid_columnconfigure(1, weight=1)

                # Checkbox
                is_selected = photo_path in self.selected_for_upload
                cb = ctk.CTkCheckBox(
                    card, text="",
                    width=24, height=24,
                    checkbox_width=20, checkbox_height=20,
                    corner_radius=4,
                    fg_color=self.ACCENT_1,
                    hover_color=self.ACCENT_2,
                    command=lambda p=photo_path: self._toggle_selection(p),
                )
                if is_selected:
                    cb.select()
                cb.grid(row=0, column=0, padx=(10, 4), pady=(10, 2), sticky="n")

                # Thumbnail
                thumb_label = ctk.CTkLabel(card, image=ctk_img, text="")
                thumb_label.image = ctk_img
                thumb_label.grid(row=0, column=1, padx=4, pady=(10, 2), sticky="w")

                # Nama file
                fname = os.path.basename(photo_path)
                ctk.CTkLabel(
                    card, text=fname,
                    font=ctk.CTkFont(size=10),
                    text_color=self.TEXT_SECONDARY,
                ).grid(row=1, column=0, columnspan=3, padx=10, pady=(2, 6), sticky="w")

                # Bind double-click for preview
                card.bind("<Double-Button-1>", lambda e, path=photo_path: self._preview_photo(path))
                thumb_label.bind("<Double-Button-1>", lambda e, path=photo_path: self._preview_photo(path))

                # Action buttons row
                btn_frame = ctk.CTkFrame(card, fg_color="transparent")
                btn_frame.grid(row=2, column=0, columnspan=3, padx=10, pady=(0, 10), sticky="ew")
                btn_frame.grid_columnconfigure(0, weight=1)
                btn_frame.grid_columnconfigure(1, weight=1)

                # Tombol ganti bingkai
                frame_btn = ctk.CTkButton(
                    btn_frame, text="🖼️  Frame", font=ctk.CTkFont(size=11),
                    width=60, height=28, corner_radius=8,
                    fg_color="transparent", hover_color=self.ACCENT_2,
                    border_width=1, border_color=self.ACCENT_1,
                    text_color=self.ACCENT_1,
                    command=lambda path=photo_path: self._change_frame_dialog(path),
                )
                frame_btn.grid(row=0, column=0, padx=(0, 4), sticky="ew")

                # Tombol hapus
                del_btn = ctk.CTkButton(
                    btn_frame, text="🗑️", font=ctk.CTkFont(size=11),
                    width=40, height=28, corner_radius=8,
                    fg_color="transparent", hover_color=self.DANGER,
                    border_width=1, border_color=self.DANGER,
                    text_color=self.DANGER,
                    command=lambda path=photo_path: self._delete_photo(path),
                )
                del_btn.grid(row=0, column=1, padx=(4, 0), sticky="ew")

            except Exception as e:
                print(f"[ERROR] Gagal memuat gambar: {e}")

    def _change_frame_dialog(self, photo_path: str):
        """Open a dialog to change frame on an existing photo."""
        # Cari file asli (tanpa frame)
        original_path = self.photo_originals.get(photo_path, photo_path)

        # Buat popup window
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("🖼️ Ganti Bingkai Foto")
        dialog.geometry("500x420")
        dialog.configure(fg_color=self.BG_DARK)
        dialog.transient(self.root)
        dialog.grab_set()

        # Center on parent
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - 500) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 420) // 2
        dialog.geometry(f"+{x}+{y}")

        # Header
        ctk.CTkLabel(
            dialog, text="🖼️ Pilih Bingkai Baru",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=self.TEXT_PRIMARY,
        ).pack(pady=(16, 8))

        ctk.CTkLabel(
            dialog, text=f"Foto: {os.path.basename(photo_path)}",
            font=ctk.CTkFont(size=11),
            text_color=self.TEXT_SECONDARY,
        ).pack(pady=(0, 12))

        # Frame grid in popup
        frame_grid = ctk.CTkFrame(dialog, fg_color="transparent")
        frame_grid.pack(fill="both", expand=True, padx=20, pady=10)
        for col_idx in range(3):
            frame_grid.grid_columnconfigure(col_idx, weight=1)

        frame_names = self.frame_handler.get_frame_list()
        for idx, fname in enumerate(frame_names):
            row = idx // 3
            col = idx % 3

            thumb = self.frame_handler.get_thumbnail_preview(fname, (120, 80))
            ctk_thumb = ctk.CTkImage(light_image=thumb, dark_image=thumb, size=(90, 65))

            btn = ctk.CTkButton(
                frame_grid,
                text=self.frame_handler.get_display_name(fname),
                image=ctk_thumb,
                compound="top",
                width=120,
                height=110,
                corner_radius=10,
                fg_color=self.BG_CARD2,
                hover_color=self.ACCENT_2,
                border_width=1,
                border_color=self.BORDER_COLOR,
                command=lambda n=fname: self._do_change_frame(original_path, photo_path, n, dialog),
            )
            btn.grid(row=row * 2, column=col, padx=6, pady=(6, 2), sticky="ew")

        # Cancel button
        cancel_btn = ctk.CTkButton(
            dialog, text="Batal",
            font=ctk.CTkFont(size=13),
            height=36, corner_radius=10,
            fg_color="transparent",
            hover_color=self.DANGER,
            border_width=1, border_color=self.BORDER_COLOR,
            command=dialog.destroy,
        )
        cancel_btn.pack(pady=(10, 16))

    def _do_change_frame(self, original_path: str, old_framed_path: str, new_frame_name: str, dialog: ctk.CTkToplevel):
        """Apply new frame to original photo and replace the old framed version."""
        try:
            # Buka original
            img = Image.open(original_path)

            # Apply frame baru
            framed_img = self.frame_handler.apply_frame(img, new_frame_name)

            # Simpan dengan nama yang sama (overwrite old framed)
            framed_img.save(old_framed_path, "PNG")

            # Update mapping jika original_path berbeda dari old_framed_path
            if original_path != old_framed_path:
                self.photo_originals[old_framed_path] = original_path

            # Tutup dialog
            dialog.destroy()

            # Refresh gallery
            self._refresh_gallery()
            self._refresh_gallery_full()

            frame_name = self.frame_handler.get_display_name(new_frame_name)
            self._show_notification(f"Bingkai diubah ke: {frame_name}", True)
        except Exception as e:
            print(f"[ERROR] Gagal ganti bingkai: {e}")
            self._show_notification("Gagal mengganti bingkai!", False)

    def _delete_all_photos(self):
        """Pindahkan semua foto ke tempat sampah sekaligus."""
        if not self.captured_photos:
            self._show_notification("Tidak ada foto untuk dipindahkan!", False)
            return
        try:
            count = 0
            for path in list(self.captured_photos):
                self._move_to_trash(path)
                count += 1
            self._refresh_gallery()
            self._refresh_gallery_full()
            self._show_notification(f"{count} foto dipindahkan ke tempat sampah", True)
        except Exception as e:
            print(f"[ERROR] Gagal pindahkan ke trash: {e}")
            self._show_notification("Gagal memindahkan foto!", False)

    # ══════════════════════════════════════════════════════════════
    #  PHOTO PREVIEW (double-click)
    # ══════════════════════════════════════════════════════════════
    def _preview_photo(self, photo_path: str):
        """Open a popup window to preview the photo in full resolution."""
        dialog = ctk.CTkToplevel(self.root)
        dialog.title(f"📷 Preview - {os.path.basename(photo_path)}")
        dialog.geometry("1000x750")
        dialog.configure(fg_color=self.BG_DARK)
        dialog.transient(self.root)

        # Center on parent
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - 1000) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 750) // 2
        dialog.geometry(f"+{x}+{y}")

        # Delay grab_set until window is visible
        dialog.after(100, dialog.grab_set)

        # Main frame
        preview_frame = ctk.CTkFrame(dialog, fg_color=self.BG_CARD, corner_radius=16, border_width=1, border_color=self.BORDER_COLOR)
        preview_frame.pack(fill="both", expand=True, padx=20, pady=20)

        preview_frame.grid_rowconfigure(0, weight=1)
        preview_frame.grid_columnconfigure(0, weight=1)

        # Label for image
        img_label = ctk.CTkLabel(preview_frame, text="", fg_color="transparent")
        img_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="nsew")

        # Load and display image
        try:
            img = Image.open(photo_path)
            # Calculate max display size
            avail_w = 960
            avail_h = 620
            fw, fh = img.size
            scale = min(avail_w / fw, avail_h / fh)
            display_w = int(fw * scale)
            display_h = int(fh * scale)
            img_resized = img.resize((display_w, display_h), Image.Resampling.LANCZOS)

            ctk_img = ctk.CTkImage(light_image=img_resized, dark_image=img_resized, size=(display_w, display_h))
            img_label.configure(image=ctk_img, text="")
            img_label.image = ctk_img
        except Exception as e:
            img_label.configure(text=f"❌ Gagal memuat gambar:\n{e}")

        # Info bar at bottom
        info_frame = ctk.CTkFrame(preview_frame, fg_color="transparent")
        info_frame.grid(row=1, column=0, padx=20, pady=(0, 16), sticky="ew")
        info_frame.grid_columnconfigure(0, weight=1)
        info_frame.grid_columnconfigure(1, weight=0)
        info_frame.grid_columnconfigure(2, weight=0)

        # File info
        file_size = os.path.getsize(photo_path) if os.path.exists(photo_path) else 0
        size_str = f"{file_size / 1024:.1f} KB" if file_size < 1024 * 1024 else f"{file_size / (1024*1024):.1f} MB"
        file_info = f"📄 {os.path.basename(photo_path)}  |  {size_str}"
        if photo_path in self.photo_originals:
            file_info += "  |  🖼️ Dengan Frame"
        ctk.CTkLabel(
            info_frame, text=file_info,
            font=ctk.CTkFont(size=12),
            text_color=self.TEXT_SECONDARY,
        ).grid(row=0, column=0, sticky="w")

        # Close button
        close_btn = ctk.CTkButton(
            info_frame, text="✕ Tutup", font=ctk.CTkFont(size=12, weight="bold"),
            width=90, height=32, corner_radius=8,
            fg_color=self.ACCENT_1, hover_color=self.ACCENT_2,
            command=dialog.destroy,
        )
        close_btn.grid(row=0, column=2, padx=(10, 0))

        # Bind Escape to close
        dialog.bind("<Escape>", lambda e: dialog.destroy())

    # ══════════════════════════════════════════════════════════════
    #  DRIVE UPLOAD
    # ══════════════════════════════════════════════════════════════
    def _upload_selected(self):
        """Upload foto yang terpilih (checkbox) ke Google Drive."""
        if not self.selected_for_upload:
            self._show_notification("Tidak ada foto yang dipilih!", False)
            return
        if not self.drive_authenticated or self.drive.service is None:
            self._show_notification("Drive belum terautentikasi! Hubungkan dulu.", False)
            return

        paths_to_upload = list(self.selected_for_upload)

        def _upload_all():
            for fp in paths_to_upload:
                self._upload_to_drive(fp)
                self.root.after(0, lambda p=fp: self.selected_for_upload.discard(p))
            self.root.after(0, self._refresh_gallery)
            self.root.after(0, self._refresh_gallery_full)

        threading.Thread(target=_upload_all, daemon=True).start()

    def _upload_to_drive(self, filepath: str):
        success = self.drive.upload_photo(filepath)
        if success:
            print(f"[INFO] Uploaded {os.path.basename(filepath)} to Drive.")
            self.root.after(0, self._show_notification, "Berhasil diupload!", True)
        else:
            print(f"[WARN] Failed to upload {os.path.basename(filepath)} to Drive.")
            self.root.after(0, self._show_notification, "Gagal upload!", False)

    def authenticate_drive(self):
        def _auth():
            self.drive_connect_btn.configure(state="disabled", text="Connecting...")
            result = self.drive.authenticate()
            if result:
                folder_id = self.drive.find_or_create_folder("Photobooth Captures")
                if folder_id:
                    self.drive.set_folder(folder_id)
                    self.drive_authenticated = True
                    self.root.after(0, self._drive_auth_success)
                else:
                    self.root.after(0, self._drive_auth_failed, "Folder Error")
            else:
                self.root.after(0, self._drive_auth_failed, "Auth Error")

        threading.Thread(target=_auth, daemon=True).start()

    def _drive_auth_success(self):
        self.drive_status.configure(text="☁️ Drive: Terhubung ✅")
        self.drive_connect_btn.configure(state="normal", text="Terhubung", fg_color=self.SUCCESS)

    def _drive_auth_failed(self, reason: str):
        self.drive_status.configure(text=f"☁️ Drive: {reason}")
        self.drive_connect_btn.configure(state="normal", text="Connect")

    # ══════════════════════════════════════════════════════════════
    #  TRASH / RECYCLE BIN METHODS
    # ══════════════════════════════════════════════════════════════

    def _move_to_trash(self, photo_path: str):
        """Pindahkan foto (framed + original) ke folder trash."""
        if not os.path.exists(photo_path):
            return

        base_name = os.path.basename(photo_path)
        trash_path = os.path.join(self.trash_folder, base_name)
        counter = 1
        while os.path.exists(trash_path):
            name, ext = os.path.splitext(base_name)
            trash_path = os.path.join(self.trash_folder, f"{name}_{counter}{ext}")
            counter += 1

        shutil.move(photo_path, trash_path)

        orig_path = self.photo_originals.get(photo_path)
        orig_trash_path = None
        if orig_path and os.path.exists(orig_path):
            orig_base = os.path.basename(orig_path)
            orig_trash_path = os.path.join(self.trash_folder, orig_base)
            co = 1
            while os.path.exists(orig_trash_path):
                oname, oext = os.path.splitext(orig_base)
                orig_trash_path = os.path.join(self.trash_folder, f"{oname}_{co}{oext}")
                co += 1
            shutil.move(orig_path, orig_trash_path)

        entry = {
            "framed_path": trash_path,
            "original_path": orig_trash_path,
            "original_framed_path": photo_path,
            "original_original_path": orig_path,
            "original_filename": base_name,
            "deleted_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
        self.trashed_photos.append(entry)

        if photo_path in self.captured_photos:
            self.captured_photos.remove(photo_path)
        if photo_path in self.photo_originals:
            del self.photo_originals[photo_path]
        self.selected_for_upload.discard(photo_path)

    def _refresh_trash_view(self):
        """Render ulang tampilan tempat sampah."""
        for widget in self.trash_scroll.winfo_children():
            widget.destroy()

        count = len(self.trashed_photos)
        self.trash_header_label.configure(text=f"🗑️  Tempat Sampah ({count})")

        if not self.trashed_photos:
            no_trash_label = ctk.CTkLabel(
                self.trash_scroll,
                text="🗑️ Tempat sampah kosong.\nFoto yang dihapus akan muncul di sini.",
                font=ctk.CTkFont(size=16),
                text_color=self.TEXT_SECONDARY,
                justify="center",
            )
            no_trash_label.grid(row=0, column=0, padx=20, pady=80)
            self.trash_empty_btn.configure(state="disabled")
            self.trash_restore_all_btn.configure(state="disabled")
            return

        self.trash_empty_btn.configure(state="normal")
        self.trash_restore_all_btn.configure(state="normal")

        cols = 3
        for i, entry in enumerate(reversed(self.trashed_photos)):
            row = i // cols
            col = i % cols
            trash_path = entry["framed_path"]

            try:
                if not os.path.exists(trash_path):
                    continue

                img = Image.open(trash_path)
                img.thumbnail((200, 150), Image.Resampling.LANCZOS)
                ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(img.width, img.height))

                card = ctk.CTkFrame(
                    self.trash_scroll, fg_color=self.BG_CARD2, corner_radius=14,
                    border_width=1, border_color=self.BORDER_COLOR,
                )
                card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")

                thumb_label = ctk.CTkLabel(card, image=ctk_img, text="")
                thumb_label.image = ctk_img
                thumb_label.grid(row=0, column=0, columnspan=2, padx=10, pady=(10, 2))

                fname = entry.get("original_filename", os.path.basename(trash_path))
                ctk.CTkLabel(
                    card, text=fname,
                    font=ctk.CTkFont(size=10),
                    text_color=self.TEXT_SECONDARY,
                ).grid(row=1, column=0, columnspan=2, padx=10, pady=(2, 4), sticky="w")

                ctk.CTkLabel(
                    card, text=f"🗑️ {entry.get('deleted_at', '')}",
                    font=ctk.CTkFont(size=9),
                    text_color=self.DANGER,
                ).grid(row=2, column=0, columnspan=2, padx=10, pady=(0, 6), sticky="w")

                btn_frame = ctk.CTkFrame(card, fg_color="transparent")
                btn_frame.grid(row=3, column=0, columnspan=2, padx=10, pady=(0, 10), sticky="ew")
                btn_frame.grid_columnconfigure(0, weight=1)
                btn_frame.grid_columnconfigure(1, weight=1)

                restore_btn = ctk.CTkButton(
                    btn_frame, text="♻️ Kembalikan", font=ctk.CTkFont(size=11, weight="bold"),
                    height=30, corner_radius=8,
                    fg_color="transparent", hover_color=self.SUCCESS,
                    border_width=1, border_color=self.SUCCESS,
                    text_color=self.SUCCESS,
                    command=lambda e=entry: self._restore_from_trash(e),
                )
                restore_btn.grid(row=0, column=0, padx=(0, 3), sticky="ew")

                del_perm_btn = ctk.CTkButton(
                    btn_frame, text="🗑️ Hapus", font=ctk.CTkFont(size=11, weight="bold"),
                    height=30, corner_radius=8,
                    fg_color="transparent", hover_color=self.DANGER,
                    border_width=1, border_color=self.DANGER,
                    text_color=self.DANGER,
                    command=lambda e=entry: self._permanently_delete(e),
                )
                del_perm_btn.grid(row=0, column=1, padx=(3, 0), sticky="ew")

                card.bind("<Double-Button-1>", lambda e, p=trash_path: self._preview_photo(p))
                thumb_label.bind("<Double-Button-1>", lambda e, p=trash_path: self._preview_photo(p))

            except Exception as e:
                print(f"[ERROR] Gagal memuat trash item: {e}")

    def _restore_from_trash(self, entry: dict):
        """Kembalikan foto dari tempat sampah ke galeri utama."""
        try:
            framed_path = entry["framed_path"]
            orig_path = entry.get("original_path")
            orig_framed_path = entry.get("original_framed_path", "")
            orig_orig_path = entry.get("original_original_path")

            if os.path.exists(framed_path):
                restore_framed = orig_framed_path or os.path.join("assets/image/", entry["original_filename"])
                os.makedirs(os.path.dirname(restore_framed), exist_ok=True)
                shutil.move(framed_path, restore_framed)
                self.captured_photos.append(restore_framed)

                if orig_path and os.path.exists(orig_path) and orig_orig_path:
                    os.makedirs(os.path.dirname(orig_orig_path), exist_ok=True)
                    shutil.move(orig_path, orig_orig_path)
                    self.photo_originals[restore_framed] = orig_orig_path

            self.trashed_photos.remove(entry)
            self._refresh_trash_view()
            self._refresh_gallery()
            self._refresh_gallery_full()
            self._show_notification(f"✅ {entry['original_filename']} dikembalikan", True)
        except Exception as e:
            print(f"[ERROR] Gagal mengembalikan: {e}")
            self._show_notification("Gagal mengembalikan foto!", False)

    def _restore_all_from_trash(self):
        """Kembalikan semua foto dari sampah ke galeri."""
        if not self.trashed_photos:
            return
        entries = list(self.trashed_photos)
        for entry in entries:
            self._restore_from_trash(entry)
        self._refresh_trash_view()
        self._show_notification(f"✅ {len(entries)} foto dikembalikan", True)

    def _permanently_delete(self, entry: dict):
        """Hapus foto secara permanen dengan konfirmasi dialog."""
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("⚠️ Hapus Permanen")
        dialog.geometry("420x200")
        dialog.configure(fg_color=self.BG_DARK)
        dialog.transient(self.root)
        dialog.grab_set()

        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - 420) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 200) // 2
        dialog.geometry(f"+{x}+{y}")

        ctk.CTkLabel(
            dialog,
            text="⚠️  PERINGATAN",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=self.DANGER,
        ).pack(pady=(20, 4))

        ctk.CTkLabel(
            dialog,
            text=f"Yakin ingin menghapus permanen foto ini?\n\n📄 {entry['original_filename']}\n\nTindakan ini tidak dapat dibatalkan!",
            font=ctk.CTkFont(size=13),
            text_color=self.TEXT_PRIMARY,
            justify="center",
        ).pack(pady=8)

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=(12, 20))

        cancel_btn = ctk.CTkButton(
            btn_frame, text="❌ Tidak / Batal",
            font=ctk.CTkFont(size=13, weight="bold"),
            width=140, height=38, corner_radius=10,
            fg_color="transparent", hover_color=self.ACCENT_1,
            border_width=1, border_color=self.BORDER_COLOR,
            command=dialog.destroy,
        )
        cancel_btn.pack(side="left", padx=8)

        def _confirm_delete():
            try:
                for path_key in ["framed_path", "original_path"]:
                    p = entry.get(path_key)
                    if p and os.path.exists(p):
                        os.remove(p)
                if entry in self.trashed_photos:
                    self.trashed_photos.remove(entry)
                dialog.destroy()
                self._refresh_trash_view()
                self._show_notification(f"🗑️ {entry['original_filename']} dihapus permanen", True)
            except Exception as e:
                print(f"[ERROR] Gagal hapus permanen: {e}")
                self._show_notification("Gagal menghapus permanen!", False)

        confirm_btn = ctk.CTkButton(
            btn_frame, text="✅ Ya, Hapus Permanen",
            font=ctk.CTkFont(size=13, weight="bold"),
            width=170, height=38, corner_radius=10,
            fg_color=self.DANGER, hover_color="#B91C1C",
            text_color=self.TEXT_PRIMARY,
            command=_confirm_delete,
        )
        confirm_btn.pack(side="right", padx=8)

        dialog.bind("<Escape>", lambda e: dialog.destroy())

    def _empty_trash(self):
        """Kosongkan semua isi sampah dengan konfirmasi."""
        if not self.trashed_photos:
            return

        dialog = ctk.CTkToplevel(self.root)
        dialog.title("⚠️ Kosongkan Sampah")
        dialog.geometry("420x180")
        dialog.configure(fg_color=self.BG_DARK)
        dialog.transient(self.root)
        dialog.grab_set()

        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - 420) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 180) // 2
        dialog.geometry(f"+{x}+{y}")

        ctk.CTkLabel(
            dialog,
            text="⚠️  KOSONGKAN SAMPAH",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=self.DANGER,
        ).pack(pady=(20, 4))

        ctk.CTkLabel(
            dialog,
            text=f"Yakin ingin menghapus permanen SEMUA\n{len(self.trashed_photos)} foto di tempat sampah?\n\nTindakan ini tidak dapat dibatalkan!",
            font=ctk.CTkFont(size=13),
            text_color=self.TEXT_PRIMARY,
            justify="center",
        ).pack(pady=8)

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=(12, 20))

        ctk.CTkButton(
            btn_frame, text="❌ Batal",
            font=ctk.CTkFont(size=13, weight="bold"),
            width=140, height=38, corner_radius=10,
            fg_color="transparent", hover_color=self.ACCENT_1,
            border_width=1, border_color=self.BORDER_COLOR,
            command=dialog.destroy,
        ).pack(side="left", padx=8)

        def _confirm_empty():
            try:
                count = len(self.trashed_photos)
                for entry in list(self.trashed_photos):
                    for path_key in ["framed_path", "original_path"]:
                        p = entry.get(path_key)
                        if p and os.path.exists(p):
                            os.remove(p)
                    self.trashed_photos.remove(entry)
                dialog.destroy()
                self._refresh_trash_view()
                self._show_notification(f"🗑️ {count} foto dihapus permanen", True)
            except Exception as e:
                print(f"[ERROR] Gagal kosongkan sampah: {e}")
                self._show_notification("Gagal mengosongkan sampah!", False)

        ctk.CTkButton(
            btn_frame, text="✅ Ya, Hapus Semua",
            font=ctk.CTkFont(size=13, weight="bold"),
            width=170, height=38, corner_radius=10,
            fg_color=self.DANGER, hover_color="#B91C1C",
            text_color=self.TEXT_PRIMARY,
            command=_confirm_empty,
        ).pack(side="right", padx=8)

        dialog.bind("<Escape>", lambda e: dialog.destroy())

    def stop(self):
        if self.preview_after_id:
            self.root.after_cancel(self.preview_after_id)
        if self.flash_after_id:
            self.root.after_cancel(self.flash_after_id)
        self.camera.stop()
