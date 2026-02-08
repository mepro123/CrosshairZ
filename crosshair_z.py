"""
Crosshair Z - Advanced Crosshair Overlay Application
Modern UI with custom title bar, rounded corners, and smooth animations
"""

import tkinter as tk
from tkinter import ttk, colorchooser, filedialog, messagebox
from PIL import Image, ImageDraw, ImageTk, ImageFilter
import json
import os
import math

class ModernButton(tk.Canvas):
    """Custom modern button with hover effects"""
    def __init__(self, parent, text, command=None, width=120, height=35, **kwargs):
        super().__init__(parent, width=width, height=height, 
                        bg='#1e1e1e', highlightthickness=0, **kwargs)
        
        self.text = text
        self.command = command
        self.width = width
        self.height = height
        self.bg_color = '#2d2d30'
        self.hover_color = '#3e3e42'
        self.click_color = '#007acc'
        self.text_color = '#ffffff'
        
        self.draw_button()
        
        self.bind('<Enter>', self.on_enter)
        self.bind('<Leave>', self.on_leave)
        self.bind('<Button-1>', self.on_click)
        self.bind('<ButtonRelease-1>', self.on_release)
    
    def draw_button(self, color=None):
        """Draw the button with rounded corners"""
        if color is None:
            color = self.bg_color
        
        self.delete('all')
        
        # Draw rounded rectangle
        radius = 5
        self.create_polygon(
            radius, 0,
            self.width - radius, 0,
            self.width, radius,
            self.width, self.height - radius,
            self.width - radius, self.height,
            radius, self.height,
            0, self.height - radius,
            0, radius,
            smooth=True, fill=color, outline=''
        )
        
        # Draw text
        self.create_text(self.width // 2, self.height // 2, 
                        text=self.text, fill=self.text_color, 
                        font=('Segoe UI', 9))
    
    def on_enter(self, e):
        self.draw_button(self.hover_color)
    
    def on_leave(self, e):
        self.draw_button(self.bg_color)
    
    def on_click(self, e):
        self.draw_button(self.click_color)
    
    def on_release(self, e):
        self.draw_button(self.hover_color)
        if self.command:
            self.command()


class CustomTitleBar(tk.Frame):
    """Custom title bar for frameless window"""
    def __init__(self, parent, title="Crosshair Z"):
        super().__init__(parent, bg='#2d2d30', height=40)
        self.parent = parent
        
        # Icon and title
        title_label = tk.Label(self, text=f"⊕  {title}", 
                              bg='#2d2d30', fg='#ffffff',
                              font=('Segoe UI', 10, 'bold'))
        title_label.pack(side='left', padx=15, pady=10)
        
        # Control buttons frame
        controls = tk.Frame(self, bg='#2d2d30')
        controls.pack(side='right', padx=5)
        
        # Minimize button
        min_btn = tk.Label(controls, text='─', bg='#2d2d30', fg='#ffffff',
                          font=('Segoe UI', 12), width=3, cursor='hand2')
        min_btn.pack(side='left', padx=2)
        min_btn.bind('<Button-1>', self.minimize_window)
        min_btn.bind('<Enter>', lambda e: min_btn.config(bg='#3e3e42'))
        min_btn.bind('<Leave>', lambda e: min_btn.config(bg='#2d2d30'))
        
        # Close button
        close_btn = tk.Label(controls, text='✕', bg='#2d2d30', fg='#ffffff',
                           font=('Segoe UI', 12), width=3, cursor='hand2')
        close_btn.pack(side='left', padx=2)
        close_btn.bind('<Button-1>', self.close_window)
        close_btn.bind('<Enter>', lambda e: close_btn.config(bg='#e81123'))
        close_btn.bind('<Leave>', lambda e: close_btn.config(bg='#2d2d30'))
        
        # Make draggable
        self.bind('<Button-1>', self.start_move)
        self.bind('<B1-Motion>', self.on_move)
        title_label.bind('<Button-1>', self.start_move)
        title_label.bind('<B1-Motion>', self.on_move)
        
        self.x = 0
        self.y = 0
    
    def start_move(self, event):
        self.x = event.x
        self.y = event.y
    
    def on_move(self, event):
        deltax = event.x - self.x
        deltay = event.y - self.y
        x = self.parent.winfo_x() + deltax
        y = self.parent.winfo_y() + deltay
        self.parent.geometry(f"+{x}+{y}")
    
    def close_window(self, event):
        self.parent.on_closing()
    
    def minimize_window(self, event):
        # Temporarily restore window decorations to allow minimize
        self.parent.overrideredirect(False)
        self.parent.iconify()
        # When window is restored, re-apply frameless style
        self.parent.bind('<Map>', self.restore_frameless)
    
    def restore_frameless(self, event):
        self.parent.overrideredirect(True)
        self.parent.unbind('<Map>')


class TabButton(tk.Canvas):
    """Custom tab button"""
    def __init__(self, parent, text, command=None, width=140, height=40):
        super().__init__(parent, width=width, height=height,
                        bg='#1e1e1e', highlightthickness=0)
        
        self.text = text
        self.command = command
        self.width = width
        self.height = height
        self.is_active = False
        
        self.inactive_color = '#2d2d30'
        self.active_color = '#007acc'
        self.hover_color = '#3e3e42'
        
        self.draw_tab()
        
        self.bind('<Enter>', self.on_enter)
        self.bind('<Leave>', self.on_leave)
        self.bind('<Button-1>', self.on_click)
    
    def draw_tab(self):
        """Draw the tab"""
        self.delete('all')
        
        if self.is_active:
            color = self.active_color
        else:
            color = self.inactive_color
        
        # Draw rectangle
        self.create_rectangle(0, 0, self.width, self.height, 
                             fill=color, outline='')
        
        # Draw text
        self.create_text(self.width // 2, self.height // 2,
                        text=self.text, fill='#ffffff',
                        font=('Segoe UI', 10))
        
        # Draw bottom indicator if active
        if self.is_active:
            self.create_rectangle(0, self.height - 3, self.width, self.height,
                                 fill='#007acc', outline='')
    
    def set_active(self, active):
        """Set tab active state"""
        self.is_active = active
        self.draw_tab()
    
    def on_enter(self, e):
        if not self.is_active:
            self.delete('all')
            self.create_rectangle(0, 0, self.width, self.height,
                                 fill=self.hover_color, outline='')
            self.create_text(self.width // 2, self.height // 2,
                            text=self.text, fill='#ffffff',
                            font=('Segoe UI', 10))
    
    def on_leave(self, e):
        self.draw_tab()
    
    def on_click(self, e):
        if self.command:
            self.command()


class CrosshairOverlay(tk.Toplevel):
    """Transparent overlay window with fade animation"""
    def __init__(self, parent, crosshair_image, position):
        super().__init__(parent)
        
        self.attributes('-alpha', 0.0)
        self.attributes('-topmost', True)
        self.overrideredirect(True)
        
        self.crosshair_image = crosshair_image
        self.photo = None
        self.target_alpha = 1.0
        self.current_alpha = 0.0
        
        self.label = tk.Label(self, bg='black')
        self.label.pack()
        
        self.update_crosshair(crosshair_image, position)
        
        try:
            self.attributes('-transparentcolor', 'black')
        except:
            pass
        
        # Start fade in animation
        self.fade_in()
    
    def fade_in(self):
        """Smooth fade in animation"""
        if self.current_alpha < self.target_alpha:
            self.current_alpha += 0.05
            self.attributes('-alpha', self.current_alpha)
            self.after(20, self.fade_in)
    
    def fade_out(self, callback=None):
        """Smooth fade out animation"""
        if self.current_alpha > 0:
            self.current_alpha -= 0.05
            self.attributes('-alpha', max(0, self.current_alpha))
            self.after(20, lambda: self.fade_out(callback))
        elif callback:
            callback()
    
    def update_crosshair(self, crosshair_image, position):
        """Update crosshair with fade"""
        self.crosshair_image = crosshair_image
        self.photo = ImageTk.PhotoImage(crosshair_image)
        self.label.config(image=self.photo)
        
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        img_width, img_height = crosshair_image.size
        
        if position == 'center':
            x = (screen_width - img_width) // 2
            y = (screen_height - img_height) // 2
        elif position == 'custom':
            x = getattr(self, 'custom_x', screen_width // 2)
            y = getattr(self, 'custom_y', screen_height // 2)
        
        self.geometry(f'{img_width}x{img_height}+{x}+{y}')
    
    def set_custom_position(self, x, y):
        """Set custom position"""
        self.custom_x = x
        self.custom_y = y
        img_width, img_height = self.crosshair_image.size
        self.geometry(f'+{x}+{y}')


class CrosshairDrawer(tk.Toplevel):
    """Modern drawing window"""
    def __init__(self, parent, callback):
        super().__init__(parent)
        self.title("Draw Custom Crosshair")
        self.geometry("550x650")
        self.configure(bg='#1e1e1e')
        self.callback = callback
        
        self.draw_color = '#00FF00'
        self.brush_size = 2
        self.canvas_size = 100
        
        self.create_widgets()
        
        self.image = Image.new('RGBA', (self.canvas_size, self.canvas_size), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.image)
        
        self.last_x = None
        self.last_y = None
    
    def create_widgets(self):
        """Create drawing interface"""
        # Header
        header = tk.Frame(self, bg='#2d2d30', height=50)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        title = tk.Label(header, text="🎨 Draw Your Crosshair",
                        bg='#2d2d30', fg='#ffffff',
                        font=('Segoe UI', 14, 'bold'))
        title.pack(pady=12)
        
        # Controls
        control_frame = tk.Frame(self, bg='#1e1e1e')
        control_frame.pack(pady=15, padx=20, fill='x')
        
        # Brush size
        size_frame = tk.Frame(control_frame, bg='#1e1e1e')
        size_frame.pack(fill='x', pady=5)
        
        tk.Label(size_frame, text="Brush Size", bg='#1e1e1e', fg='#ffffff',
                font=('Segoe UI', 9)).pack(side='left', padx=5)
        
        self.size_slider = tk.Scale(size_frame, from_=1, to=10, orient='horizontal',
                                    bg='#2d2d30', fg='#ffffff', highlightthickness=0,
                                    command=self.update_brush_size, troughcolor='#3e3e42')
        self.size_slider.set(self.brush_size)
        self.size_slider.pack(side='left', fill='x', expand=True, padx=10)
        
        # Color and clear buttons
        btn_frame = tk.Frame(control_frame, bg='#1e1e1e')
        btn_frame.pack(fill='x', pady=10)
        
        ModernButton(btn_frame, "Choose Color", command=self.choose_color,
                    width=120).pack(side='left', padx=5)
        ModernButton(btn_frame, "Clear Canvas", command=self.clear_canvas,
                    width=120).pack(side='left', padx=5)
        
        # Canvas size
        size_select = tk.Frame(control_frame, bg='#1e1e1e')
        size_select.pack(fill='x', pady=5)
        
        tk.Label(size_select, text="Canvas Size:", bg='#1e1e1e', fg='#ffffff',
                font=('Segoe UI', 9)).pack(side='left', padx=5)
        
        self.size_var = tk.IntVar(value=100)
        for size in [50, 100, 150, 200]:
            rb = tk.Radiobutton(size_select, text=str(size), variable=self.size_var,
                               value=size, bg='#1e1e1e', fg='#ffffff',
                               selectcolor='#007acc', activebackground='#1e1e1e',
                               activeforeground='#ffffff', command=self.resize_canvas)
            rb.pack(side='left', padx=5)
        
        # Canvas
        canvas_container = tk.Frame(self, bg='#2d2d30', relief='flat')
        canvas_container.pack(pady=15, padx=20, expand=True, fill='both')
        
        self.canvas = tk.Canvas(canvas_container, bg='#0e0e0e',
                               highlightthickness=2, highlightbackground='#3e3e42')
        self.canvas.pack(expand=True, fill='both', padx=2, pady=2)
        
        self.canvas.bind('<Button-1>', self.start_draw)
        self.canvas.bind('<B1-Motion>', self.draw_line)
        self.canvas.bind('<ButtonRelease-1>', self.end_draw)
        
        self.draw_grid()
        
        # Save button
        ModernButton(self, "Save Crosshair", command=self.save_crosshair,
                    width=200, height=40).pack(pady=15)
    
    def draw_grid(self):
        """Draw reference grid"""
        self.canvas.delete('grid')
        self.canvas.update()
        canvas_w = self.canvas.winfo_width()
        canvas_h = self.canvas.winfo_height()
        
        # Center lines
        self.canvas.create_line(canvas_w//2, 0, canvas_w//2, canvas_h,
                               fill='#3e3e42', tags='grid', dash=(3, 3))
        self.canvas.create_line(0, canvas_h//2, canvas_w, canvas_h//2,
                               fill='#3e3e42', tags='grid', dash=(3, 3))
    
    def update_brush_size(self, value):
        self.brush_size = int(float(value))
    
    def choose_color(self):
        color = colorchooser.askcolor(self.draw_color)
        if color[1]:
            self.draw_color = color[1]
    
    def resize_canvas(self):
        new_size = self.size_var.get()
        if new_size != self.canvas_size:
            self.canvas_size = new_size
            self.image = Image.new('RGBA', (self.canvas_size, self.canvas_size), (0, 0, 0, 0))
            self.draw = ImageDraw.Draw(self.image)
            self.canvas.delete('drawing')
    
    def clear_canvas(self):
        self.canvas.delete('drawing')
        self.image = Image.new('RGBA', (self.canvas_size, self.canvas_size), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.image)
    
    def start_draw(self, event):
        self.last_x = event.x
        self.last_y = event.y
    
    def draw_line(self, event):
        if self.last_x and self.last_y:
            self.canvas.create_line(self.last_x, self.last_y, event.x, event.y,
                                   fill=self.draw_color, width=self.brush_size,
                                   capstyle='round', smooth=True, tags='drawing')
            
            canvas_w = self.canvas.winfo_width()
            scale_x = self.canvas_size / canvas_w
            scale_y = self.canvas_size / self.canvas.winfo_height()
            
            x1 = int(self.last_x * scale_x)
            y1 = int(self.last_y * scale_y)
            x2 = int(event.x * scale_x)
            y2 = int(event.y * scale_y)
            
            self.draw.line([x1, y1, x2, y2], fill=self.draw_color,
                          width=int(self.brush_size * scale_x))
        
        self.last_x = event.x
        self.last_y = event.y
    
    def end_draw(self, event):
        self.last_x = None
        self.last_y = None
    
    def save_crosshair(self):
        if self.callback:
            self.callback(self.image.copy())
        self.destroy()


class CrosshairZ(tk.Tk):
    """Main application with modern UI"""
    def __init__(self):
        super().__init__()
        
        # Configure window first
        self.configure(bg='#1e1e1e')
        
        # Center the window on screen
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        window_width = 700
        window_height = 750
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        
        self.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        # Add rounded corners effect (Windows 11 style)
        try:
            self.attributes('-alpha', 0.0)
        except:
            pass
        
        # Remove default title bar AFTER positioning
        self.update()
        self.overrideredirect(True)
        
        # State
        self.overlay = None
        self.current_crosshair = None
        self.crosshair_position = 'center'
        self.custom_crosshairs = []
        self.selecting_position = False
        self.current_tab = 'presets'
        
        # Create UI
        self.create_widgets()
        self.load_settings()
        
        # Fade in
        self.fade_in()
    
    def fade_in(self):
        """Fade in animation for main window"""
        alpha = self.attributes('-alpha')
        if alpha < 1.0:
            self.attributes('-alpha', alpha + 0.05)
            self.after(20, self.fade_in)
    
    def create_widgets(self):
        """Create modern UI"""
        # Custom title bar
        self.title_bar = CustomTitleBar(self)
        self.title_bar.pack(fill='x', side='top')
        
        # Main container with rounded effect
        main_container = tk.Frame(self, bg='#1e1e1e')
        main_container.pack(fill='both', expand=True)
        
        # Tab bar
        tab_bar = tk.Frame(main_container, bg='#2d2d30', height=45)
        tab_bar.pack(fill='x')
        tab_bar.pack_propagate(False)
        
        self.tab_buttons = {}
        tabs = [
            ('presets', '🎯 Presets'),
            ('custom', '🎨 Custom'),
            ('settings', '⚙️ Settings')
        ]
        
        tab_container = tk.Frame(tab_bar, bg='#2d2d30')
        tab_container.pack(side='left', padx=10)
        
        for tab_id, tab_name in tabs:
            btn = TabButton(tab_container, tab_name,
                          command=lambda t=tab_id: self.switch_tab(t),
                          width=140, height=45)
            btn.pack(side='left', padx=2)
            self.tab_buttons[tab_id] = btn
        
        self.tab_buttons['presets'].set_active(True)
        
        # Content area
        self.content_area = tk.Frame(main_container, bg='#1e1e1e')
        self.content_area.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Create tab contents
        self.create_presets_tab()
        self.create_custom_tab()
        self.create_settings_tab()
        
        # Show presets tab
        self.preset_frame.pack(fill='both', expand=True)
        
        # Control panel at bottom
        self.create_control_panel()
    
    def create_presets_tab(self):
        """Create presets tab"""
        self.preset_frame = tk.Frame(self.content_area, bg='#1e1e1e')
        
        # Header
        header = tk.Label(self.preset_frame, text="Choose a Preset Crosshair",
                         bg='#1e1e1e', fg='#ffffff',
                         font=('Segoe UI', 12, 'bold'))
        header.pack(pady=(0, 20))
        
        # Preset grid
        grid = tk.Frame(self.preset_frame, bg='#1e1e1e')
        grid.pack(fill='both', expand=True)
        
        presets = [
            ('Classic +', self.create_classic_cross),
            ('Dot', self.create_dot),
            ('Circle', self.create_circle),
            ('T-Shape', self.create_t_shape),
            ('Cross + Dot', self.create_cross_dot),
            ('Square', self.create_square),
            ('Crosshair V2', self.create_v2),
            ('Brackets', self.create_brackets),
            ('Diamond', self.create_diamond)
        ]
        
        for i, (name, func) in enumerate(presets):
            btn = ModernButton(grid, name,
                             command=lambda f=func: self.apply_preset(f),
                             width=200, height=45)
            btn.grid(row=i//3, column=i%3, padx=10, pady=10, sticky='ew')
        
        for i in range(3):
            grid.columnconfigure(i, weight=1)
    
    def create_custom_tab(self):
        """Create custom tab"""
        self.custom_frame = tk.Frame(self.content_area, bg='#1e1e1e')
        
        header = tk.Label(self.custom_frame, text="Create Custom Crosshair",
                         bg='#1e1e1e', fg='#ffffff',
                         font=('Segoe UI', 12, 'bold'))
        header.pack(pady=(0, 20))
        
        # Options
        options = tk.Frame(self.custom_frame, bg='#1e1e1e')
        options.pack(fill='x', pady=20)
        
        ModernButton(options, "🎨 Draw Crosshair",
                    command=self.open_drawer,
                    width=250, height=50).pack(pady=10)
        
        ModernButton(options, "📁 Load Image",
                    command=self.load_image,
                    width=250, height=50).pack(pady=10)
    
    def create_settings_tab(self):
        """Create settings tab"""
        self.settings_frame = tk.Frame(self.content_area, bg='#1e1e1e')
        
        header = tk.Label(self.settings_frame, text="Customization",
                         bg='#1e1e1e', fg='#ffffff',
                         font=('Segoe UI', 12, 'bold'))
        header.pack(pady=(0, 20))
        
        # Color
        color_section = self.create_setting_section(self.settings_frame, "Color")
        color_btn_frame = tk.Frame(color_section, bg='#2d2d30')
        color_btn_frame.pack(fill='x', pady=10, padx=15)
        
        self.color_var = tk.StringVar(value='#00FF00')
        ModernButton(color_btn_frame, "Choose Color",
                    command=self.choose_crosshair_color,
                    width=150).pack(side='left', padx=5)
        
        self.color_display = tk.Canvas(color_btn_frame, width=100, height=35,
                                       bg=self.color_var.get(),
                                       highlightthickness=2,
                                       highlightbackground='#555555')
        self.color_display.pack(side='left', padx=10)
        
        # Size
        size_section = self.create_setting_section(self.settings_frame, "Size")
        self.size_var = tk.IntVar(value=30)
        self.create_slider(size_section, self.size_var, 10, 100)
        
        # Thickness
        thick_section = self.create_setting_section(self.settings_frame, "Thickness")
        self.thickness_var = tk.IntVar(value=2)
        self.create_slider(thick_section, self.thickness_var, 1, 10)
        
        # Opacity
        opacity_section = self.create_setting_section(self.settings_frame, "Opacity")
        self.opacity_var = tk.IntVar(value=100)
        self.create_slider(opacity_section, self.opacity_var, 10, 100)
        
        # Position
        pos_section = self.create_setting_section(self.settings_frame, "Position")
        pos_frame = tk.Frame(pos_section, bg='#2d2d30')
        pos_frame.pack(fill='x', pady=10, padx=15)
        
        ModernButton(pos_frame, "Center Screen",
                    command=lambda: self.set_position('center'),
                    width=150).pack(side='left', padx=5)
        
        ModernButton(pos_frame, "Select Position",
                    command=self.select_position,
                    width=150).pack(side='left', padx=5)
    
    def create_setting_section(self, parent, title):
        """Create a settings section"""
        section = tk.Frame(parent, bg='#2d2d30', relief='flat')
        section.pack(fill='x', pady=10, padx=10)
        
        tk.Label(section, text=title, bg='#2d2d30', fg='#ffffff',
                font=('Segoe UI', 10, 'bold')).pack(anchor='w', padx=15, pady=(10, 5))
        
        return section
    
    def create_slider(self, parent, variable, min_val, max_val):
        """Create a modern slider"""
        slider_frame = tk.Frame(parent, bg='#2d2d30')
        slider_frame.pack(fill='x', pady=10, padx=15)
        
        value_label = tk.Label(slider_frame, text=str(variable.get()),
                              bg='#2d2d30', fg='#00FF00',
                              font=('Segoe UI', 10, 'bold'),
                              width=5)
        value_label.pack(side='right', padx=10)
        
        slider = tk.Scale(slider_frame, from_=min_val, to=max_val,
                         orient='horizontal', variable=variable,
                         bg='#2d2d30', fg='#ffffff',
                         highlightthickness=0, troughcolor='#3e3e42',
                         showvalue=0,
                         command=lambda v: value_label.config(text=str(int(float(v)))))
        slider.pack(fill='x', side='left', expand=True)
        
        return slider
    
    def create_control_panel(self):
        """Create bottom control panel"""
        panel = tk.Frame(self, bg='#2d2d30', height=70)
        panel.pack(fill='x', side='bottom')
        panel.pack_propagate(False)
        
        btn_container = tk.Frame(panel, bg='#2d2d30')
        btn_container.pack(expand=True)
        
        self.toggle_btn = ModernButton(btn_container, "▶ Show Crosshair",
                                      command=self.toggle_overlay,
                                      width=180, height=45)
        self.toggle_btn.pack(side='left', padx=10)
        
        ModernButton(btn_container, "💾 Save Settings",
                    command=self.save_settings,
                    width=180, height=45).pack(side='left', padx=10)
    
    def switch_tab(self, tab_id):
        """Switch between tabs"""
        # Hide all tabs
        self.preset_frame.pack_forget()
        self.custom_frame.pack_forget()
        self.settings_frame.pack_forget()
        
        # Update tab buttons
        for tid, btn in self.tab_buttons.items():
            btn.set_active(tid == tab_id)
        
        # Show selected tab
        if tab_id == 'presets':
            self.preset_frame.pack(fill='both', expand=True)
        elif tab_id == 'custom':
            self.custom_frame.pack(fill='both', expand=True)
        elif tab_id == 'settings':
            self.settings_frame.pack(fill='both', expand=True)
        
        self.current_tab = tab_id
    
    # Crosshair creation methods
    def create_classic_cross(self, size, color, thickness, opacity):
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        center = size // 2
        length = size // 2 - 2
        r, g, b = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
        rgba = (r, g, b, int(255 * opacity / 100))
        draw.line([(center, center - length), (center, center + length)],
                 fill=rgba, width=thickness)
        draw.line([(center - length, center), (center + length, center)],
                 fill=rgba, width=thickness)
        return img
    
    def create_dot(self, size, color, thickness, opacity):
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        center = size // 2
        radius = thickness * 2
        r, g, b = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
        rgba = (r, g, b, int(255 * opacity / 100))
        draw.ellipse([center - radius, center - radius,
                     center + radius, center + radius], fill=rgba)
        return img
    
    def create_circle(self, size, color, thickness, opacity):
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        center = size // 2
        radius = size // 3
        r, g, b = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
        rgba = (r, g, b, int(255 * opacity / 100))
        draw.ellipse([center - radius, center - radius,
                     center + radius, center + radius],
                    outline=rgba, width=thickness)
        dot_r = thickness
        draw.ellipse([center - dot_r, center - dot_r,
                     center + dot_r, center + dot_r], fill=rgba)
        return img
    
    def create_t_shape(self, size, color, thickness, opacity):
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        center = size // 2
        length = size // 2 - 2
        r, g, b = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
        rgba = (r, g, b, int(255 * opacity / 100))
        draw.line([(center, center), (center, center + length)],
                 fill=rgba, width=thickness)
        draw.line([(center - length, center), (center + length, center)],
                 fill=rgba, width=thickness)
        return img
    
    def create_cross_dot(self, size, color, thickness, opacity):
        img = self.create_classic_cross(size, color, thickness, opacity)
        draw = ImageDraw.Draw(img)
        center = size // 2
        r, g, b = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
        rgba = (r, g, b, int(255 * opacity / 100))
        dot_r = thickness * 2
        draw.ellipse([center - dot_r, center - dot_r,
                     center + dot_r, center + dot_r], fill=rgba)
        return img
    
    def create_square(self, size, color, thickness, opacity):
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        center = size // 2
        box_size = size // 3
        r, g, b = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
        rgba = (r, g, b, int(255 * opacity / 100))
        draw.rectangle([center - box_size, center - box_size,
                       center + box_size, center + box_size],
                      outline=rgba, width=thickness)
        return img
    
    def create_v2(self, size, color, thickness, opacity):
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        center = size // 2
        gap = 5
        length = size // 3
        r, g, b = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
        rgba = (r, g, b, int(255 * opacity / 100))
        # Top
        draw.line([(center, center - gap - length), (center, center - gap)],
                 fill=rgba, width=thickness)
        # Bottom
        draw.line([(center, center + gap), (center, center + gap + length)],
                 fill=rgba, width=thickness)
        # Left
        draw.line([(center - gap - length, center), (center - gap, center)],
                 fill=rgba, width=thickness)
        # Right
        draw.line([(center + gap, center), (center + gap + length, center)],
                 fill=rgba, width=thickness)
        return img
    
    def create_brackets(self, size, color, thickness, opacity):
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        center = size // 2
        bracket_size = size // 4
        r, g, b = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
        rgba = (r, g, b, int(255 * opacity / 100))
        
        # Four brackets
        positions = [
            (center - bracket_size, center - bracket_size),  # Top left
            (center + bracket_size, center - bracket_size),  # Top right
            (center - bracket_size, center + bracket_size),  # Bottom left
            (center + bracket_size, center + bracket_size)   # Bottom right
        ]
        
        for x, y in positions:
            draw.line([(x, y), (x + (bracket_size//2 if x < center else -bracket_size//2), y)],
                     fill=rgba, width=thickness)
            draw.line([(x, y), (x, y + (bracket_size//2 if y < center else -bracket_size//2))],
                     fill=rgba, width=thickness)
        
        return img
    
    def create_diamond(self, size, color, thickness, opacity):
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        center = size // 2
        diamond_size = size // 4
        r, g, b = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
        rgba = (r, g, b, int(255 * opacity / 100))
        
        points = [
            (center, center - diamond_size),
            (center + diamond_size, center),
            (center, center + diamond_size),
            (center - diamond_size, center),
            (center, center - diamond_size)
        ]
        
        draw.line(points, fill=rgba, width=thickness)
        return img
    
    def apply_preset(self, preset_func):
        size = self.size_var.get()
        color = self.color_var.get()
        thickness = self.thickness_var.get()
        opacity = self.opacity_var.get()
        
        self.current_crosshair = preset_func(size, color, thickness, opacity)
        
        if self.overlay:
            self.overlay.update_crosshair(self.current_crosshair, self.crosshair_position)
    
    def choose_crosshair_color(self):
        color = colorchooser.askcolor(self.color_var.get())
        if color[1]:
            self.color_var.set(color[1])
            self.color_display.config(bg=color[1])
    
    def set_position(self, position):
        self.crosshair_position = position
        if self.overlay and self.current_crosshair:
            self.overlay.update_crosshair(self.current_crosshair, position)
    
    def select_position(self):
        self.selecting_position = True
        self.crosshair_position = 'custom'
        
        selector = tk.Toplevel(self)
        selector.attributes('-fullscreen', True)
        selector.attributes('-alpha', 0.3)
        selector.configure(bg='black')
        selector.attributes('-topmost', True)
        
        label = tk.Label(selector, text="Click anywhere to place crosshair",
                        font=('Segoe UI', 20), fg='white', bg='black')
        label.pack(expand=True)
        
        def on_click(event):
            if self.overlay:
                img_width, img_height = self.current_crosshair.size
                x = event.x_root - img_width // 2
                y = event.y_root - img_height // 2
                self.overlay.set_custom_position(x, y)
            selector.destroy()
            self.selecting_position = False
        
        selector.bind('<Button-1>', on_click)
    
    def open_drawer(self):
        CrosshairDrawer(self, self.on_custom_crosshair)
    
    def on_custom_crosshair(self, image):
        self.current_crosshair = image
        self.custom_crosshairs.append(image)
        
        if self.overlay:
            self.overlay.update_crosshair(self.current_crosshair, self.crosshair_position)
    
    def load_image(self):
        filename = filedialog.askopenfilename(
            title="Select Crosshair Image",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif *.bmp"),
                      ("All files", "*.*")]
        )
        
        if filename:
            try:
                img = Image.open(filename)
                img = img.convert('RGBA')
                self.current_crosshair = img
                self.custom_crosshairs.append(img)
                
                if self.overlay:
                    self.overlay.update_crosshair(self.current_crosshair, self.crosshair_position)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load image: {str(e)}")
    
    def toggle_overlay(self):
        if self.overlay:
            self.overlay.fade_out(lambda: self.finish_hide())
            self.toggle_btn.text = "▶ Show Crosshair"
            self.toggle_btn.draw_button()
        else:
            if not self.current_crosshair:
                self.apply_preset(self.create_classic_cross)
            
            self.overlay = CrosshairOverlay(self, self.current_crosshair,
                                          self.crosshair_position)
            self.toggle_btn.text = "⏸ Hide Crosshair"
            self.toggle_btn.draw_button()
    
    def finish_hide(self):
        if self.overlay:
            self.overlay.destroy()
            self.overlay = None
    
    def save_settings(self):
        settings = {
            'color': self.color_var.get(),
            'size': self.size_var.get(),
            'thickness': self.thickness_var.get(),
            'opacity': self.opacity_var.get(),
            'position': self.crosshair_position
        }
        
        try:
            with open('crosshair_z_settings.json', 'w') as f:
                json.dump(settings, f)
            
            # Visual feedback
            original_text = self.toggle_btn.text
            self.toggle_btn.text = "✓ Saved!"
            self.toggle_btn.draw_button()
            self.after(1500, lambda: self.reset_save_button(original_text))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save settings: {str(e)}")
    
    def reset_save_button(self, original_text):
        pass  # Settings button is separate now
    
    def load_settings(self):
        if os.path.exists('crosshair_z_settings.json'):
            try:
                with open('crosshair_z_settings.json', 'r') as f:
                    settings = json.load(f)
                
                self.color_var.set(settings.get('color', '#00FF00'))
                self.size_var.set(settings.get('size', 30))
                self.thickness_var.set(settings.get('thickness', 2))
                self.opacity_var.set(settings.get('opacity', 100))
                self.crosshair_position = settings.get('position', 'center')
                
                self.color_display.config(bg=self.color_var.get())
            except Exception as e:
                print(f"Failed to load settings: {str(e)}")
    
    def on_closing(self):
        if self.overlay:
            self.overlay.destroy()
        self.destroy()


if __name__ == '__main__':
    import sys
    
    # Hide console window on Windows
    if sys.platform == 'win32':
        import ctypes
        ctypes.windll.user32.ShowWindow(ctypes.windll.kernel32.GetConsoleWindow(), 0)
    
    app = CrosshairZ()
    
    # Make sure app appears in taskbar
    try:
        # Set window to appear in taskbar (Windows)
        if sys.platform == 'win32':
            import ctypes
            GWL_EXSTYLE = -20
            WS_EX_APPWINDOW = 0x00040000
            WS_EX_TOOLWINDOW = 0x00000080
            
            hwnd = ctypes.windll.user32.GetParent(app.winfo_id())
            style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            style = style & ~WS_EX_TOOLWINDOW
            style = style | WS_EX_APPWINDOW
            ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)
            app.withdraw()
            app.after(10, app.deiconify)
    except:
        pass
    
    app.mainloop()
