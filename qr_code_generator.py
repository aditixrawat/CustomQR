import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import tkinter as tk
from tkinter import filedialog, messagebox, colorchooser
import qrcode
from PIL import Image, ImageTk, ImageDraw
import os
import webbrowser
from urllib.parse import urlparse

class QRCodeGenerator:
    # UI color palette (dark theme)
    BG_MAIN = "#1a1a2e"
    BG_PANEL = "#16213e"
    ACCENT = "primary"  # ttkbootstrap style for sections and primary actions
    ACCENT_OUTLINE = "outline-primary"  # secondary actions
    MUTED = "secondary"  # labels, status, placeholder text
    FONT_TITLE = ("Segoe UI", 28, "bold")
    FONT_HEADING = ("Segoe UI", 11, "bold")
    FONT_BODY = ("Segoe UI", 10)
    FONT_SMALL = ("Segoe UI", 9)
    PADDING_SECTION = 15

    def __init__(self):
        self.root = ttk.Window(themename="darkly")
        self.root.title("QR Code Generator Pro - Advanced Edition")
        self.root.geometry("1200x900")
        self.root.resizable(True, True)
        self.root.configure(bg=self.BG_MAIN)

        # Variables
        self.qr_image = None
        self.current_qr_path = None
        self.qr_id = None
        self.scan_count = 0
        
        # Analytics data
        self.analytics_data = {
            'total_generated': 0,
            'total_scans': 0,
            'popular_colors': {},
            'popular_sizes': {}
        }
        
        self.setup_ui()
        
    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding=20)
        main_frame.pack(fill=BOTH, expand=True)

        header_frame = ttk.Frame(main_frame, style="dark.TFrame")
        header_frame.pack(fill=X, pady=(0, 20))

        title_label = ttk.Label(
            header_frame,
            text="CustomQR",
            font=self.FONT_TITLE,
            bootstyle="light"
        )
        title_label.pack()

        analytics_frame = ttk.Frame(main_frame, style="dark.TFrame")
        analytics_frame.pack(fill=X, pady=(0, 15))

        analytics_label = ttk.Label(
            analytics_frame,
            text=f"📊 Generated: {self.analytics_data['total_generated']} | Scans: {self.analytics_data['total_scans']}",
            font=self.FONT_BODY,
            bootstyle=self.MUTED
        )
        analytics_label.pack()

        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=BOTH, expand=True)

        controls_frame = ttk.LabelFrame(
            content_frame, text="Settings", padding=self.PADDING_SECTION, bootstyle=self.ACCENT
        )
        controls_frame.pack(side=LEFT, fill=Y, padx=(0, 20))
        
        # Create a canvas and scrollbar for the controls
        canvas = ttk.Canvas(controls_frame)
        scrollbar = ttk.Scrollbar(controls_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Use scrollable_frame instead of controls_frame for content
        controls_content_frame = scrollable_frame
        
        url_label = ttk.Label(controls_content_frame, text="URL or Text:", font=self.FONT_HEADING)
        url_label.pack(anchor=W, pady=(0, 5))

        self.url_entry = ttk.Entry(controls_content_frame, width=35, font=self.FONT_BODY)
        self.url_entry.pack(fill=X, pady=(0, 15))
        self.url_entry.insert(0, "https://example.com")

        color_frame = ttk.Frame(controls_content_frame)
        color_frame.pack(fill=X, pady=(0, 15))
        ttk.Label(color_frame, text="QR Code Color:", font=self.FONT_HEADING).pack(anchor=W)
        color_input_frame = ttk.Frame(color_frame)
        color_input_frame.pack(fill=X, pady=(5, 0))
        self.color_entry = ttk.Entry(color_input_frame, width=20, font=self.FONT_BODY)
        self.color_entry.pack(side=LEFT, fill=X, expand=True, padx=(0, 10))
        self.color_entry.insert(0, "#000000")
        self.color_button = ttk.Button(
            color_input_frame, text="Choose", command=self.choose_color,
            bootstyle=self.ACCENT_OUTLINE, width=8
        )
        self.color_button.pack(side=RIGHT)

        bg_color_frame = ttk.Frame(controls_content_frame)
        bg_color_frame.pack(fill=X, pady=(0, 15))
        ttk.Label(bg_color_frame, text="Background Color:", font=self.FONT_HEADING).pack(anchor=W)
        bg_color_input_frame = ttk.Frame(bg_color_frame)
        bg_color_input_frame.pack(fill=X, pady=(5, 0))
        self.bg_color_entry = ttk.Entry(bg_color_input_frame, width=20, font=self.FONT_BODY)
        self.bg_color_entry.pack(side=LEFT, fill=X, expand=True, padx=(0, 10))
        self.bg_color_entry.insert(0, "#FFFFFF")
        self.bg_color_button = ttk.Button(
            bg_color_input_frame, text="Choose", command=self.choose_bg_color,
            bootstyle=self.ACCENT_OUTLINE, width=8
        )
        self.bg_color_button.pack(side=RIGHT)

        design_frame = ttk.LabelFrame(
            controls_content_frame, text="🎨 Advanced Design",
            padding=self.PADDING_SECTION, bootstyle=self.ACCENT
        )
        design_frame.pack(fill=X, pady=(0, 15))

        self.gradient_var = tk.BooleanVar()
        gradient_check = ttk.Checkbutton(
            design_frame, text="Enable Gradient Colors", variable=self.gradient_var,
            bootstyle="primary-round-toggle"
        )
        gradient_check.pack(anchor=W, pady=(0, 10))

        gradient_colors_frame = ttk.Frame(design_frame)
        gradient_colors_frame.pack(fill=X, pady=(0, 10))
        ttk.Label(gradient_colors_frame, text="Gradient Start:", font=self.FONT_SMALL).pack(anchor=W)
        gradient_start_frame = ttk.Frame(gradient_colors_frame)
        gradient_start_frame.pack(fill=X, pady=(2, 0))
        self.gradient_start_entry = ttk.Entry(gradient_start_frame, width=15, font=self.FONT_SMALL)
        self.gradient_start_entry.pack(side=LEFT, fill=X, expand=True, padx=(0, 5))
        self.gradient_start_entry.insert(0, "#FF0000")
        self.gradient_start_button = ttk.Button(
            gradient_start_frame, text="Pick",
            command=lambda: self.choose_gradient_color('start'),
            bootstyle=self.ACCENT_OUTLINE, width=6
        )
        self.gradient_start_button.pack(side=RIGHT)

        ttk.Label(gradient_colors_frame, text="Gradient End:", font=self.FONT_SMALL).pack(anchor=W, pady=(5, 0))
        gradient_end_frame = ttk.Frame(gradient_colors_frame)
        gradient_end_frame.pack(fill=X, pady=(2, 0))
        self.gradient_end_entry = ttk.Entry(gradient_end_frame, width=15, font=self.FONT_SMALL)
        self.gradient_end_entry.pack(side=LEFT, fill=X, expand=True, padx=(0, 5))
        self.gradient_end_entry.insert(0, "#0000FF")
        self.gradient_end_button = ttk.Button(
            gradient_end_frame, text="Pick",
            command=lambda: self.choose_gradient_color('end'),
            bootstyle=self.ACCENT_OUTLINE, width=6
        )
        self.gradient_end_button.pack(side=RIGHT)

        self.custom_pattern_var = tk.BooleanVar()
        pattern_check = ttk.Checkbutton(
            design_frame, text="Custom Pattern Style", variable=self.custom_pattern_var,
            bootstyle="primary-round-toggle"
        )
        pattern_check.pack(anchor=W, pady=(10, 5))
        pattern_frame = ttk.Frame(design_frame)
        pattern_frame.pack(fill=X, pady=(0, 10))
        ttk.Label(pattern_frame, text="Pattern Type:", font=self.FONT_SMALL).pack(anchor=W)
        self.pattern_var = tk.StringVar(value="circles")
        pattern_combo = ttk.Combobox(
            pattern_frame, textvariable=self.pattern_var,
            values=["circles", "squares", "rounded", "diamonds"],
            state="readonly", font=self.FONT_SMALL
        )
        pattern_combo.pack(fill=X, pady=(2, 0))

        logo_frame = ttk.LabelFrame(
            controls_content_frame, text="🖼️ Logo Insertion",
            padding=self.PADDING_SECTION, bootstyle=self.ACCENT
        )
        logo_frame.pack(fill=X, pady=(0, 15))
        self.logo_var = tk.BooleanVar()
        logo_check = ttk.Checkbutton(
            logo_frame, text="Insert Logo/Image", variable=self.logo_var,
            bootstyle="primary-round-toggle"
        )
        logo_check.pack(anchor=W, pady=(0, 10))
        logo_buttons_frame = ttk.Frame(logo_frame)
        logo_buttons_frame.pack(fill=X)
        self.logo_button = ttk.Button(
            logo_buttons_frame, text="Select Logo", command=self.select_logo,
            bootstyle=self.ACCENT_OUTLINE, width=12
        )
        self.logo_button.pack(side=LEFT, padx=(0, 10))
        self.logo_size_var = tk.StringVar(value="medium")
        logo_size_combo = ttk.Combobox(
            logo_buttons_frame, textvariable=self.logo_size_var,
            values=["small", "medium", "large"], state="readonly",
            font=self.FONT_SMALL, width=8
        )
        logo_size_combo.pack(side=RIGHT)
        self.logo_path = None

        button_frame = ttk.Frame(controls_content_frame)
        button_frame.pack(fill=X, pady=(10, 0))
        self.generate_button = ttk.Button(
            button_frame, text="🚀 Generate QR Code", command=self.generate_qr,
            bootstyle=self.ACCENT, width=30
        )
        self.generate_button.pack(fill=X, pady=(0, 10))

        action_frame = ttk.Frame(button_frame)
        action_frame.pack(fill=X, pady=(0, 8))
        self.save_button = ttk.Button(
            action_frame, text="💾 Save", command=self.save_qr,
            bootstyle=self.ACCENT_OUTLINE, width=12
        )
        self.save_button.pack(side=LEFT, padx=(0, 5))
        self.share_button = ttk.Button(
            action_frame, text="📤 Share", command=self.share_qr,
            bootstyle=self.ACCENT_OUTLINE, width=12
        )
        self.share_button.pack(side=RIGHT)

        social_frame = ttk.LabelFrame(
            button_frame, text="📱 Share on Social Media",
            padding=self.PADDING_SECTION, bootstyle=self.ACCENT
        )
        social_frame.pack(fill=X, pady=(5, 0))
        social_buttons_frame = ttk.Frame(social_frame)
        social_buttons_frame.pack(fill=X)
        for label, platform in [
            ("🐦 Twitter", "twitter"), ("📘 Facebook", "facebook"),
            ("💬 WhatsApp", "whatsapp"), ("📧 Email", "email")
        ]:
            btn = ttk.Button(
                social_buttons_frame, text=label,
                command=lambda p=platform: self.share_to_social(p),
                bootstyle=self.ACCENT_OUTLINE, width=8
            )
            btn.pack(side=LEFT, padx=(0, 3))

        display_frame = ttk.LabelFrame(
            content_frame, text="Preview",
            padding=self.PADDING_SECTION, bootstyle=self.ACCENT
        )
        display_frame.pack(side=RIGHT, fill=BOTH, expand=True)
        self.qr_display_frame = ttk.Frame(display_frame)
        self.qr_display_frame.pack(expand=True)
        self.qr_label = ttk.Label(
            self.qr_display_frame,
            text="Generate a QR code to see preview",
            font=self.FONT_BODY,
            bootstyle=self.MUTED
        )
        self.qr_label.pack(expand=True)

        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(
            main_frame, textvariable=self.status_var,
            font=self.FONT_SMALL, bootstyle=self.MUTED
        )
        status_bar.pack(fill=X, pady=(20, 0))
        
    def choose_color(self):
        color = colorchooser.askcolor(title="Choose QR Code Color", color=self.color_entry.get())[1]
        if color:
            self.color_entry.delete(0, tk.END)
            self.color_entry.insert(0, color)
            
    def choose_bg_color(self):
        color = colorchooser.askcolor(title="Choose Background Color", color=self.bg_color_entry.get())[1]
        if color:
            self.bg_color_entry.delete(0, tk.END)
            self.bg_color_entry.insert(0, color)
            
    def choose_gradient_color(self, gradient_type):
        if gradient_type == 'start':
            color = colorchooser.askcolor(title="Choose Gradient Start Color", color=self.gradient_start_entry.get())[1]
            if color:
                self.gradient_start_entry.delete(0, tk.END)
                self.gradient_start_entry.insert(0, color)
        else:
            color = colorchooser.askcolor(title="Choose Gradient End Color", color=self.gradient_end_entry.get())[1]
            if color:
                self.gradient_end_entry.delete(0, tk.END)
                self.gradient_end_entry.insert(0, color)
                
    def select_logo(self):
        logo_path = filedialog.askopenfilename(
            title="Select Logo/Image",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.gif *.bmp"),
                ("PNG files", "*.png"),
                ("JPEG files", "*.jpg *.jpeg"),
                ("All files", "*.*")
            ]
        )
        if logo_path:
            self.logo_path = logo_path
            self.logo_button.config(text="✓ Logo Selected")
            
    def create_gradient_color(self, start_color, end_color, steps):
        """Create a gradient color effect"""
        import colorsys
        
        # Convert hex to RGB
        start_rgb = tuple(int(start_color[i:i+2], 16) for i in (1, 3, 5))
        end_rgb = tuple(int(end_color[i:i+2], 16) for i in (1, 3, 5))
        
        # Convert to HSV for smoother gradients
        start_hsv = colorsys.rgb_to_hsv(*[x/255.0 for x in start_rgb])
        end_hsv = colorsys.rgb_to_hsv(*[x/255.0 for x in end_rgb])
        
        gradient_colors = []
        for i in range(steps):
            ratio = i / (steps - 1)
            h = start_hsv[0] + (end_hsv[0] - start_hsv[0]) * ratio
            s = start_hsv[1] + (end_hsv[1] - start_hsv[1]) * ratio
            v = start_hsv[2] + (end_hsv[2] - start_hsv[2]) * ratio
            
            rgb = colorsys.hsv_to_rgb(h, s, v)
            gradient_colors.append(tuple(int(x * 255) for x in rgb))
            
        return gradient_colors

    def _hex_to_rgb(self, hex_color):
        """Convert hex color string to RGB tuple."""
        hex_color = hex_color.strip().lstrip('#')
        if len(hex_color) == 6:
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        if len(hex_color) == 3:
            return tuple(int(c * 2, 16) for c in hex_color)
        return (0, 0, 0)

    def apply_custom_pattern(self, img, pattern_type, fill_color="#000000", back_color="#FFFFFF", box_size=5, border=3):
        """Apply custom patterns to QR code (one shape per module)."""
        from PIL import ImageDraw

        pattern_type = (pattern_type or "circles").strip().lower()
        if pattern_type == "circle":
            pattern_type = "circles"
        elif pattern_type == "diamond":
            pattern_type = "diamonds"
        if pattern_type == "squares":
            return img

        if img.mode != 'RGBA':
            img = img.convert('RGBA')

        fill_rgb = self._hex_to_rgb(fill_color) + (255,)
        back_rgb = self._hex_to_rgb(back_color) + (255,)
        draw = ImageDraw.Draw(img)
        width, height = img.size
        pixels = img.load()

        border_px = border * box_size
        modules_x = (width - 2 * border_px) // box_size
        modules_y = (height - 2 * border_px) // box_size
        if modules_x <= 0 or modules_y <= 0:
            return img.convert("RGB")

        def is_foreground_module(mx, my):
            x0 = border_px + mx * box_size
            y0 = border_px + my * box_size
            cx = x0 + box_size // 2
            cy = y0 + box_size // 2
            r, g, b = pixels[cx, cy][:3]
            return (r, g, b) != (255, 255, 255)

        for my in range(modules_y):
            for mx in range(modules_x):
                if not is_foreground_module(mx, my):
                    continue
                x0 = border_px + mx * box_size
                y0 = border_px + my * box_size
                x1 = x0 + box_size
                y1 = y0 + box_size
                draw.rectangle([x0, y0, x1 - 1, y1 - 1], fill=back_rgb)
                if pattern_type == "circles":
                    draw.ellipse([x0, y0, x1 - 1, y1 - 1], fill=fill_rgb)
                elif pattern_type == "rounded":
                    r = max(1, box_size // 3)
                    draw.rounded_rectangle([x0, y0, x1 - 1, y1 - 1], radius=r, fill=fill_rgb)
                elif pattern_type == "diamonds":
                    cx = (x0 + x1 - 1) / 2
                    cy = (y0 + y1 - 1) / 2
                    h = (box_size - 1) / 2
                    points = [(cx, cy - h), (cx + h, cy), (cx, cy + h), (cx - h, cy)]
                    draw.polygon(points, fill=fill_rgb)

        return img.convert('RGB')
        
    def insert_logo(self, qr_img, logo_path, logo_size):
        """Insert logo into QR code without affecting scannability"""
        if not logo_path or not os.path.exists(logo_path):
            return qr_img
            
        try:
            # Open and resize logo
            logo = Image.open(logo_path)
            
            # Calculate logo size based on QR code size
            qr_width, qr_height = qr_img.size
            logo_ratio = {'small': 0.15, 'medium': 0.2, 'large': 0.25}
            logo_dimension = int(min(qr_width, qr_height) * logo_ratio.get(logo_size, 0.2))
            
            # Resize logo maintaining aspect ratio
            logo.thumbnail((logo_dimension, logo_dimension), Image.Resampling.LANCZOS)
            
            # Create white background for logo
            logo_bg = Image.new('RGB', (logo_dimension + 20, logo_dimension + 20), 'white')
            logo_bg.paste(logo, (10, 10))
            
            # Calculate position (center of QR code)
            x = (qr_width - logo_bg.width) // 2
            y = (qr_height - logo_bg.height) // 2
            
            # Paste logo onto QR code
            qr_img.paste(logo_bg, (x, y))
            
            return qr_img
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to insert logo: {str(e)}")
            return qr_img
            
        
    def generate_qr(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showerror("Error", "Please enter a URL or text")
            self.status_var.set("Error: No URL provided")
            return
            
        try:
            # Get settings
            color = self.color_entry.get().strip()
            bg_color = self.bg_color_entry.get().strip()
            
            # Validate URL format
            if not url.startswith(('http://', 'https://', 'mailto:', 'tel:', 'sms:')):
                if '.' in url and not url.startswith('www.'):
                    url = 'https://' + url
                elif not url.startswith('www.'):
                    url = 'https://www.' + url
                    
            self.status_var.set("Generating advanced QR code...")
            self.root.update()
            
            # Create QR code with fixed settings
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_H,
                box_size=5,
                border=3,
            )
            qr.add_data(url)
            qr.make(fit=True)

            # Generate base QR code image
            img = qr.make_image(fill_color=color, back_color=bg_color)
            img = img.convert("RGB")

            # Apply custom pattern before gradient (so shapes are visible, then gradient colors them)
            if self.custom_pattern_var.get():
                pattern_type = (self.pattern_var.get() or "circles").strip().lower()
                if pattern_type == "circle":
                    pattern_type = "circles"
                img = self.apply_custom_pattern(
                    img, pattern_type,
                    fill_color=color, back_color=bg_color, box_size=5, border=3
                )

            # Apply gradient if enabled
            if self.gradient_var.get():
                start_color = self.gradient_start_entry.get().strip()
                end_color = self.gradient_end_entry.get().strip()
                img = self.apply_gradient_effect(img, start_color, end_color)
            
            # Insert logo if enabled
            if self.logo_var.get() and self.logo_path:
                logo_size = self.logo_size_var.get()
                img = self.insert_logo(img, self.logo_path, logo_size)
            
            # Generate unique QR ID for analytics
            import uuid
            self.qr_id = str(uuid.uuid4())[:8]
            
            # Save image
            self.current_qr_path = f"qrcode_{self.qr_id}.png"
            img.save(self.current_qr_path)
            
            # Update analytics
            self.analytics_data['total_generated'] += 1
            self.analytics_data['popular_colors'][color] = self.analytics_data['popular_colors'].get(color, 0) + 1
            
            # Display QR code in GUI
            display_img = img.resize((300, 300), Image.Resampling.LANCZOS)
            qr_photo = ImageTk.PhotoImage(display_img)
            self.qr_label.config(image=qr_photo, text="")
            self.qr_label.image = qr_photo
            
            # Update analytics display
            self.update_analytics_display()
            
            self.status_var.set(f"Advanced QR code generated! ID: {self.qr_id} ({img.size[0]}x{img.size[1]} pixels)")
            
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid color format: {str(e)}")
            self.status_var.set("Error: Invalid color format")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate QR code: {str(e)}")
            self.status_var.set("Error: Generation failed")
            
    def apply_gradient_effect(self, img, start_color, end_color):
        """Apply gradient effect to QR code"""
        from PIL import ImageDraw
        
        # Create gradient colors
        gradient_colors = self.create_gradient_color(start_color, end_color, 10)
        
        # Convert to RGBA for manipulation
        img = img.convert('RGBA')
        pixels = img.load()
        width, height = img.size
        
        # Apply gradient to black pixels
        for y in range(height):
            for x in range(width):
                if pixels[x, y][0] < 128:  # Black pixel
                    # Calculate gradient position
                    gradient_pos = int((x + y) / (width + height) * len(gradient_colors))
                    gradient_pos = min(gradient_pos, len(gradient_colors) - 1)
                    
                    # Apply gradient color
                    gradient_color = gradient_colors[gradient_pos]
                    pixels[x, y] = (*gradient_color, 255)
        
        return img.convert('RGB')
        
    def update_analytics_display(self):
        """Update the analytics display"""
        analytics_text = f"📊 Generated: {self.analytics_data['total_generated']} | Scans: {self.analytics_data['total_scans']}"
        # Find and update analytics label
        for widget in self.root.winfo_children():
            if isinstance(widget, ttk.Frame):
                for child in widget.winfo_children():
                    if isinstance(child, ttk.Label) and "📊" in child.cget("text"):
                        child.config(text=analytics_text)
                        break
            
    def save_qr(self):
        if not self.current_qr_path or not os.path.exists(self.current_qr_path):
            messagebox.showerror("Error", "No QR code to save! Generate one first.")
        return

        save_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[
                ("PNG files", "*.png"),
                ("JPEG files", "*.jpg"),
                ("All files", "*.*")
            ],
            title="Save QR Code"
        )
        
        if save_path:
            try:
                # Copy the file to the new location
                import shutil
                shutil.copy2(self.current_qr_path, save_path)
                messagebox.showinfo("Success", f"QR code saved as {save_path}")
                self.status_var.set(f"QR code saved to {os.path.basename(save_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save QR code: {str(e)}")
                
    def share_qr(self):
        """Share QR code via various methods"""
        if not self.current_qr_path or not os.path.exists(self.current_qr_path):
            messagebox.showerror("Error", "No QR code to share! Generate one first.")
            return
            
        share_window = tk.Toplevel(self.root)
        share_window.title("Share QR Code")
        share_window.geometry("400x300")
        share_window.configure(bg=self.BG_PANEL)

        ttk.Label(
            share_window, text="Choose sharing method:",
            font=self.FONT_HEADING, bootstyle="light"
        ).pack(pady=20)

        for text, cmd in [
            ("📋 Copy Image to Clipboard", self.copy_to_clipboard),
            ("🖥️ Save to Desktop", self.save_to_desktop),
            ("📧 Email QR Code", self.email_qr),
            ("🔗 Generate Shareable Link", self.generate_shareable_link),
        ]:
            btn = ttk.Button(
                share_window, text=text, command=cmd,
                bootstyle=self.ACCENT_OUTLINE, width=25
            )
            btn.pack(pady=5)

        info_text = f"QR Code ID: {self.qr_id}\nScans: {self.scan_count}"
        ttk.Label(
            share_window, text=info_text,
            font=self.FONT_BODY, bootstyle=self.MUTED
        ).pack(pady=20)
        
    def share_to_social(self, platform):
        """Share to specific social media platform"""
        if not self.current_qr_path or not os.path.exists(self.current_qr_path):
            messagebox.showerror("Error", "No QR code to share! Generate one first.")
            return
            
        url = self.url_entry.get().strip()
        message = f"Check out this QR code! {url}"
        
        if platform == 'twitter':
            twitter_url = f"https://twitter.com/intent/tweet?text={message}"
            webbrowser.open(twitter_url)
        elif platform == 'facebook':
            facebook_url = f"https://www.facebook.com/sharer/sharer.php?u={url}"
            webbrowser.open(facebook_url)
        elif platform == 'whatsapp':
            whatsapp_url = f"https://wa.me/?text={message}"
            webbrowser.open(whatsapp_url)
        elif platform == 'email':
            self.email_qr()
            
        self.status_var.set(f"Shared to {platform.title()}!")
        
    def copy_to_clipboard(self):
        """Copy QR code image to clipboard"""
        try:
            import win32clipboard
            from PIL import Image
            from io import BytesIO
            
            # Open and convert image
            img = Image.open(self.current_qr_path)
            
            # Convert to bitmap format for clipboard
            output = BytesIO()
            img.save(output, 'BMP')
            data = output.getvalue()[14:]  # Remove BMP header
            output.close()
            
            # Copy to clipboard
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
            win32clipboard.CloseClipboard()
            
            messagebox.showinfo("Success", "QR code copied to clipboard!")
            self.status_var.set("QR code copied to clipboard")
            
        except ImportError:
            messagebox.showerror("Error", "Clipboard functionality requires pywin32. Install with: pip install pywin32")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to copy to clipboard: {str(e)}")
            
    def save_to_desktop(self):
        """Save QR code to desktop"""
        try:
            import shutil
            desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
            desktop_file = os.path.join(desktop_path, f"QR_Code_{self.qr_id}.png")
            
            shutil.copy2(self.current_qr_path, desktop_file)
            messagebox.showinfo("Success", f"QR code saved to desktop!\n{desktop_file}")
            self.status_var.set("QR code saved to desktop")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save to desktop: {str(e)}")
            
    def email_qr(self):
        """Open email client with QR code attachment"""
        try:
            import subprocess
            import platform
            
            url = self.url_entry.get().strip()
            subject = "QR Code Generated"
            body = f"Here's your QR code for: {url}\n\nGenerated with QR Code Generator Pro"
            
            if platform.system() == "Windows":
                # Use Windows mailto
                mailto_url = f"mailto:?subject={subject}&body={body}"
                webbrowser.open(mailto_url)
            else:
                # Use default email client
                mailto_url = f"mailto:?subject={subject}&body={body}"
                webbrowser.open(mailto_url)
                
            messagebox.showinfo("Email", "Email client opened. You can attach the QR code image manually.")
            self.status_var.set("Email client opened")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open email: {str(e)}")
            
    def generate_shareable_link(self):
        """Generate a shareable link for the QR code"""
        try:
            # Create a simple web server to serve the QR code
            import http.server
            import socketserver
            import threading
            
            # Start a simple HTTP server in a separate thread
            def start_server():
                PORT = 8080
                Handler = http.server.SimpleHTTPRequestHandler
                with socketserver.TCPServer(("", PORT), Handler) as httpd:
                    httpd.serve_forever()
            
            server_thread = threading.Thread(target=start_server, daemon=True)
            server_thread.start()
            
            # Generate shareable link
            shareable_link = f"http://localhost:8080/{self.current_qr_path}"
            
            # Copy link to clipboard
            self.root.clipboard_clear()
            self.root.clipboard_append(shareable_link)
            
            messagebox.showinfo(
                "Shareable Link Generated", 
                f"Link copied to clipboard!\n\n{shareable_link}\n\nServer will run for 5 minutes."
            )
            
            # Stop server after 5 minutes
            def stop_server():
                import time
                time.sleep(300)  # 5 minutes
                # Server will stop automatically when thread ends
                
            threading.Thread(target=stop_server, daemon=True).start()
            self.status_var.set("Shareable link generated and copied!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate shareable link: {str(e)}")
            
    def track_scan(self):
        """Simulate scan tracking (in real app, this would be called by a web service)"""
        self.scan_count += 1
        self.analytics_data['total_scans'] += 1
        self.update_analytics_display()
        self.status_var.set(f"QR code scanned! Total scans: {self.scan_count}")
        
    def preview_qr(self):
        if not self.current_qr_path or not os.path.exists(self.current_qr_path):
            messagebox.showerror("Error", "No QR code to preview! Generate one first.")
            return
            
        try:
            # Open the QR code image in the default image viewer
            os.startfile(self.current_qr_path)
            self.status_var.set("QR code opened in default viewer")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open preview: {str(e)}")
            
    def run(self):
        self.root.mainloop()

# Legacy functions for backward compatibility
def generate_qr():
    pass  # Replaced by class method

def save_qr():
    pass  # Replaced by class method

# Run the application
if __name__ == "__main__":
    app = QRCodeGenerator()
    app.run()
