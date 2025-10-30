"""
MT5 Trading Analyzer - Interfaz Moderna Ultra Premium
Versión con diseño visual profesional y experiencia de usuario mejorada

CARACTERÍSTICAS:
- Diseño moderno con gradientes y efectos visuales
- Tema oscuro profesional
- Animaciones suaves
- Paneles con sombras y profundidad
- Tipografía moderna y legible
- Indicadores visuales intuitivos
- Gráficos mejorados con efectos

INSTALACIÓN REQUERIDA:
pip install MetaTrader5 numpy Pillow
"""

from typing import Any
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import MetaTrader5 as mt5
import tkinter as tk
from tkinter import ttk, messagebox, Menu, Canvas
import time
import numpy as np
from datetime import datetime
import json
import base64
from pathlib import Path
import math
import os
from collections import deque


class ModernStyle:
    """Estilos modernos para la aplicación"""

    # Paleta de colores moderna
    BG_PRIMARY = "#0a0e27"      # Azul muy oscuro
    BG_SECONDARY = "#151a30"    # Azul oscuro
    BG_CARD = "#1e2439"         # Azul medio oscuro
    BG_ELEVATED = "#252b42"     # Azul medio

    # Colores de acento
    ACCENT_PRIMARY = "#667eea"  # Púrpura vibrante
    ACCENT_SECONDARY = "#764ba2" # Púrpura oscuro
    ACCENT_SUCCESS = "#10b981"  # Verde
    ACCENT_DANGER = "#ef4444"   # Rojo
    ACCENT_WARNING = "#f59e0b"  # Amarillo
    ACCENT_INFO = "#3b82f6"     # Azul

    # Textos
    TEXT_PRIMARY = "#f9fafb"    # Blanco casi puro
    TEXT_SECONDARY = "#9ca3af"  # Gris claro
    TEXT_MUTED = "#6b7280"      # Gris medio

    # Bordes
    BORDER_COLOR = "#2d3548"
    BORDER_LIGHT = "#374151"

    # Gradientes
    GRADIENT_BUY = ["#10b981", "#059669"]
    GRADIENT_SELL = ["#ef4444", "#dc2626"]
    GRADIENT_WAIT = ["#f59e0b", "#d97706"]
    GRADIENT_PRIMARY = ["#667eea", "#764ba2"]

    # Sombras
    SHADOW_SM = "2 2 8"
    SHADOW_MD = "4 4 16"
    SHADOW_LG = "8 8 24"


class ModernFrame(tk.Canvas):
    """Frame moderno con gradiente y sombra"""

    def __init__(self, parent, width, height, gradient_colors=None, **kwargs):
        super().__init__(parent, width=width, height=height,
                        bg=ModernStyle.BG_CARD, highlightthickness=0, **kwargs)

        if gradient_colors and len(gradient_colors) == 2:
            self.create_gradient(gradient_colors[0], gradient_colors[1])

    def create_gradient(self, color1, color2):
        """Crear gradiente vertical"""
        height = self.winfo_reqheight()
        if height <= 1:
            height = 400

        r1, g1, b1 = self.hex_to_rgb(color1)
        r2, g2, b2 = self.hex_to_rgb(color2)

        steps = height
        for i in range(steps):
            ratio = i / steps
            r = int(r1 + (r2 - r1) * ratio)
            g = int(g1 + (g2 - g1) * ratio)
            b = int(b1 + (b2 - b1) * ratio)
            color = f'#{r:02x}{g:02x}{b:02x}'
            self.create_line(0, i, self.winfo_reqwidth(), i, fill=color, width=1)

    @staticmethod
    def hex_to_rgb(hex_color):
        """Convertir hex a RGB"""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


class AnimatedProgressBar(tk.Canvas):
    """Barra de progreso animada"""

    def __init__(self, parent, width, height, color=ModernStyle.ACCENT_PRIMARY):
        super().__init__(parent, width=width, height=height,
                        bg=ModernStyle.BG_ELEVATED, highlightthickness=0)
        self.width = width
        self.height = height
        self.color = color
        self.value = 0
        self.bar = None

    def set_value(self, value):
        """Establecer valor con animación"""
        target = max(0, min(100, value))
        self.animate_to(target)

    def animate_to(self, target):
        """Animar hasta el valor objetivo"""
        current = self.value
        if abs(target - current) < 1:
            self.value = target
            self.draw()
            return

        step = (target - current) * 0.2
        self.value += step
        self.draw()

        self.after(30, lambda: self.animate_to(target))

    def draw(self):
        """Dibujar barra"""
        self.delete("all")
        bar_width = (self.width * self.value) / 100

        # Fondo con borde redondeado
        self.create_rounded_rect(0, 0, self.width, self.height,
                                 radius=self.height//2, fill=ModernStyle.BG_SECONDARY)

        # Barra con gradiente
        if bar_width > 0:
            self.create_rounded_rect(0, 0, bar_width, self.height,
                                     radius=self.height//2, fill=self.color)

    def create_rounded_rect(self, x1, y1, x2, y2, radius=25, **kwargs):
        """Crear rectángulo con bordes redondeados"""
        points = [
            x1+radius, y1,
            x2-radius, y1,
            x2, y1,
            x2, y1+radius,
            x2, y2-radius,
            x2, y2,
            x2-radius, y2,
            x1+radius, y2,
            x1, y2,
            x1, y2-radius,
            x1, y1+radius,
            x1, y1
        ]
        return self.create_polygon(points, **kwargs, smooth=True)


class ModernButton(tk.Canvas):
    """Botón moderno con hover y efectos"""

    def __init__(self, parent, text, command=None, width=120, height=40,
                 bg_color=ModernStyle.ACCENT_PRIMARY, text_color=ModernStyle.TEXT_PRIMARY):
        super().__init__(parent, width=width, height=height,
                        bg=ModernStyle.BG_CARD, highlightthickness=0, cursor="hand2")

        self.text = text
        self.command = command
        self.bg_color = bg_color
        self.text_color = text_color
        self.width = width
        self.height = height
        self.hover = False
        self.enabled = True

        self.draw()
        self.bind("<Button-1>", self.on_click)
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)

    def draw(self):
        """Dibujar botón"""
        self.delete("all")

        # Color según estado
        if not self.enabled:
            color = ModernStyle.BG_ELEVATED
            text_col = ModernStyle.TEXT_MUTED
        elif self.hover:
            color = self.lighten_color(self.bg_color, 1.2)
            text_col = self.text_color
        else:
            color = self.bg_color
            text_col = self.text_color

        # Rectángulo redondeado
        self.create_rounded_rect(2, 2, self.width-2, self.height-2,
                                radius=8, fill=color, outline="")

        # Texto
        self.create_text(self.width//2, self.height//2,
                        text=self.text, fill=text_col,
                        font=('Segoe UI', 10, 'bold'))

    def create_rounded_rect(self, x1, y1, x2, y2, radius=25, **kwargs):
        """Crear rectángulo redondeado"""
        points = [
            x1+radius, y1,
            x2-radius, y1,
            x2, y1,
            x2, y1+radius,
            x2, y2-radius,
            x2, y2,
            x2-radius, y2,
            x1+radius, y2,
            x1, y2,
            x1, y2-radius,
            x1, y1+radius,
            x1, y1
        ]
        return self.create_polygon(points, **kwargs, smooth=True)

    def on_click(self, event):
        """Manejar click"""
        if self.enabled and self.command:
            self.command()

    def on_enter(self, event):
        """Mouse enter"""
        if self.enabled:
            self.hover = True
            self.draw()

    def on_leave(self, event):
        """Mouse leave"""
        self.hover = False
        self.draw()

    def set_enabled(self, enabled):
        """Habilitar/deshabilitar"""
        self.enabled = enabled
        self.draw()

    @staticmethod
    def lighten_color(hex_color, factor):
        """Aclarar color"""
        hex_color = hex_color.lstrip('#')
        r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        r = min(255, int(r * factor))
        g = min(255, int(g * factor))
        b = min(255, int(b * factor))
        return f'#{r:02x}{g:02x}{b:02x}'


class MT5TradingAnalyzerModern:
    """Analizador MT5 con interfaz moderna"""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("MT5 Trading Analyzer Pro")
        self.root.geometry("1800x1000")
        self.root.configure(bg=ModernStyle.BG_PRIMARY)

        # Variables de estado
        self.connected: bool = False
        self.analyzing: bool = False
        self.selected_symbol: str | None = None
        self.credentials_file = Path.home() / ".mt5_credentials.dat"

        # Variables de análisis
        self.price_data: np.ndarray | None = None
        self.bid_ask_data: list = []
        self.gap_analysis: dict[str, float] = {
            'high': 0.0, 'low': 0.0, 'width': 0.0, 'price_gap': 0.0,
            'volume_gap': 0.0, 'pressure': 0.0, 'velocity': 0.0,
            'angle': 0.0, 'amplitude': 0.0, 'power': 0.0
        }

        self.extra_metrics: dict[str, float] = {
            'atr14': 0.0, 'vol_sigma': 0.0, 'spread': 0.0,
            'spread_pct': 0.0, 'tick_rate': 0.0, 'trend_strength': 0.0,
            'entropy': 0.0, 'grad_power': 0.0, 'pressure_asym': 0.0,
            'vol_rel': 0.0, 'score': 0.0
        }

        # Suavizado EMA
        self._angle_ema: float = 0.0
        self._pressure_ema: float = 0.0
        self._velocity_ema: float = 0.0
        self._power_ema: float = 0.0
        self._ema_alpha: float = 0.2

        # Análisis MTF
        self.timeframes = {
            'M1': mt5.TIMEFRAME_M1, 'M5': mt5.TIMEFRAME_M5,
            'M15': mt5.TIMEFRAME_M15, 'M30': mt5.TIMEFRAME_M30,
            'H1': mt5.TIMEFRAME_H1, 'H4': mt5.TIMEFRAME_H4,
            'D1': mt5.TIMEFRAME_D1, 'W1': mt5.TIMEFRAME_W1,
            'MN1': mt5.TIMEFRAME_MN1
        }

        self.mtf_analysis: dict[str, dict[str, float]] = {}
        self.coherencia_temporal: float = 0.0
        self.probabilidad_mtf: float = 50.0

        # Decisión de trading
        self.decision_signal: str = "WAIT"
        self.decision_confidence: float = 0.0
        self.market_condition: str = "Neutra"
        self.signal_history: deque[str] = deque(maxlen=20)
        self.prev_power: float = 0.0

        # Thread de análisis
        self.analysis_thread: threading.Thread | None = None
        self.stop_analysis_flag: bool = False

        # TensorFlow
        self.tf_enabled: bool = True
        self.tf_model = None
        self.tf_norm = None
        self.tf_buffer: list = []
        self.tf_max_buffer: int = 8000
        self.tf_last_train: float = 0.0
        self.tf_minibatch: int = 768
        self.tf_warmup: int = 2000
        self.tf_model_dir: str = str(Path.home() / ".byfox_tf")
        self.tf_model_path: str = os.path.join(self.tf_model_dir, "byfox_model.keras")
        self.tf_norm_path: str = os.path.join(self.tf_model_dir, "byfox_norm.npy")

        self.bt_horizon: int = 10
        self.bt_eval: dict[str, Any] = {
            "n": 0,
            "acc_trend": deque(maxlen=1000),
            "acc_pullback": deque(maxlen=1000),
            "calib_err": deque(maxlen=1000),
        }

        self.create_modern_ui()
        self.load_credentials()

    def create_modern_ui(self) -> None:
        """Crear interfaz moderna"""
        # Frame principal
        main_container = tk.Frame(self.root, bg=ModernStyle.BG_PRIMARY)
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Header
        self.create_header(main_container)

        # Contenido principal
        content = tk.Frame(main_container, bg=ModernStyle.BG_PRIMARY)
        content.pack(fill=tk.BOTH, expand=True, pady=(20, 0))

        # Tres columnas
        left_column = tk.Frame(content, bg=ModernStyle.BG_PRIMARY, width=400)
        left_column.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10))
        left_column.pack_propagate(False)

        center_column = tk.Frame(content, bg=ModernStyle.BG_PRIMARY)
        center_column.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)

        right_column = tk.Frame(content, bg=ModernStyle.BG_PRIMARY, width=400)
        right_column.pack(side=tk.LEFT, fill=tk.BOTH, padx=(10, 0))
        right_column.pack_propagate(False)

        # Crear secciones
        self.create_connection_panel(left_column)
        self.create_symbol_scanner(left_column)
        self.create_control_panel(left_column)

        self.create_decision_panel(center_column)
        self.create_market_analysis(center_column)

        self.create_live_chart(right_column)
        self.create_metrics_panel(right_column)

    def create_header(self, parent):
        """Crear header moderno"""
        header = tk.Frame(parent, bg=ModernStyle.BG_SECONDARY, height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        # Título
        title_frame = tk.Frame(header, bg=ModernStyle.BG_SECONDARY)
        title_frame.pack(side=tk.LEFT, padx=30, pady=20)

        tk.Label(title_frame, text="MT5 Trading Analyzer",
                font=('Segoe UI', 24, 'bold'),
                fg=ModernStyle.TEXT_PRIMARY,
                bg=ModernStyle.BG_SECONDARY).pack(anchor='w')

        tk.Label(title_frame, text="Análisis Profesional en Tiempo Real",
                font=('Segoe UI', 11),
                fg=ModernStyle.TEXT_SECONDARY,
                bg=ModernStyle.BG_SECONDARY).pack(anchor='w')

        # Status
        status_frame = tk.Frame(header, bg=ModernStyle.BG_SECONDARY)
        status_frame.pack(side=tk.RIGHT, padx=30)

        self.status_indicator = tk.Canvas(status_frame, width=16, height=16,
                                         bg=ModernStyle.BG_SECONDARY, highlightthickness=0)
        self.status_indicator.pack(side=tk.LEFT, padx=(0, 10))
        self.status_indicator.create_oval(2, 2, 14, 14, fill=ModernStyle.ACCENT_DANGER, outline="")

        self.status_label = tk.Label(status_frame, text="Desconectado",
                                     font=('Segoe UI', 12, 'bold'),
                                     fg=ModernStyle.TEXT_SECONDARY,
                                     bg=ModernStyle.BG_SECONDARY)
        self.status_label.pack(side=tk.LEFT)

    def create_connection_panel(self, parent):
        """Panel de conexión moderno"""
        panel = self.create_card(parent, "Conexión MT5")
        panel.pack(fill=tk.X, pady=(0, 15))

        # Usuario
        self.create_input_field(panel, "Usuario", 0)
        self.user_entry = panel.winfo_children()[-1]

        # Contraseña
        self.create_input_field(panel, "Contraseña", 1, show="*")
        self.pass_entry = panel.winfo_children()[-1]

        # Servidor
        self.create_input_field(panel, "Servidor", 2)
        self.server_entry = panel.winfo_children()[-1]

        # Checkbox
        check_frame = tk.Frame(panel, bg=ModernStyle.BG_CARD)
        check_frame.grid(row=3, column=0, columnspan=2, sticky="w", padx=20, pady=(10, 0))

        self.save_creds_var = tk.BooleanVar()
        tk.Checkbutton(check_frame, text="Guardar credenciales",
                      variable=self.save_creds_var,
                      bg=ModernStyle.BG_CARD,
                      fg=ModernStyle.TEXT_SECONDARY,
                      selectcolor=ModernStyle.BG_ELEVATED,
                      activebackground=ModernStyle.BG_CARD,
                      activeforeground=ModernStyle.TEXT_PRIMARY,
                      font=('Segoe UI', 9)).pack(anchor='w')

        # Botones
        btn_frame = tk.Frame(panel, bg=ModernStyle.BG_CARD)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=20, padx=20)

        self.login_btn = ModernButton(btn_frame, "Conectar",
                                      command=self.login_mt5,
                                      bg_color=ModernStyle.ACCENT_SUCCESS,
                                      width=140, height=45)
        self.login_btn.pack(side=tk.LEFT, padx=5)

        self.disconnect_btn = ModernButton(btn_frame, "Desconectar",
                                          command=self.disconnect_mt5,
                                          bg_color=ModernStyle.ACCENT_DANGER,
                                          width=140, height=45)
        self.disconnect_btn.pack(side=tk.LEFT, padx=5)
        self.disconnect_btn.set_enabled(False)

    def create_symbol_scanner(self, parent):
        """Scanner de símbolos"""
        panel = self.create_card(parent, "Símbolos Disponibles")
        panel.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        # Lista
        list_container = tk.Frame(panel, bg=ModernStyle.BG_ELEVATED)
        list_container.grid(row=0, column=0, sticky="nsew", padx=20, pady=(10, 10))
        panel.grid_rowconfigure(0, weight=1)
        panel.grid_columnconfigure(0, weight=1)

        scrollbar = tk.Scrollbar(list_container, bg=ModernStyle.BG_ELEVATED)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.symbols_listbox = tk.Listbox(list_container,
                                          yscrollcommand=scrollbar.set,
                                          bg=ModernStyle.BG_ELEVATED,
                                          fg=ModernStyle.TEXT_PRIMARY,
                                          selectbackground=ModernStyle.ACCENT_PRIMARY,
                                          selectforeground=ModernStyle.TEXT_PRIMARY,
                                          font=('Consolas', 10),
                                          borderwidth=0,
                                          highlightthickness=0)
        self.symbols_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.symbols_listbox.yview)

        self.symbols_listbox.bind('<<ListboxSelect>>', self.on_symbol_select)

        # Botón escanear
        btn_container = tk.Frame(panel, bg=ModernStyle.BG_CARD)
        btn_container.grid(row=1, column=0, pady=(0, 20))

        self.scan_btn = ModernButton(btn_container, "Escanear Símbolos",
                                     command=self.scan_symbols,
                                     bg_color=ModernStyle.ACCENT_INFO,
                                     width=200, height=45)
        self.scan_btn.pack()
        self.scan_btn.set_enabled(False)

    def create_control_panel(self, parent):
        """Panel de control"""
        panel = self.create_card(parent, "Control de Análisis")
        panel.pack(fill=tk.X)

        # Símbolo seleccionado
        symbol_frame = tk.Frame(panel, bg=ModernStyle.BG_CARD)
        symbol_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(10, 20))

        tk.Label(symbol_frame, text="Símbolo:",
                font=('Segoe UI', 10),
                fg=ModernStyle.TEXT_SECONDARY,
                bg=ModernStyle.BG_CARD).pack(side=tk.LEFT)

        self.selected_symbol_label = tk.Label(symbol_frame, text="Ninguno",
                                             font=('Segoe UI', 12, 'bold'),
                                             fg=ModernStyle.ACCENT_PRIMARY,
                                             bg=ModernStyle.BG_CARD)
        self.selected_symbol_label.pack(side=tk.LEFT, padx=10)

        # Botones
        btn_frame = tk.Frame(panel, bg=ModernStyle.BG_CARD)
        btn_frame.grid(row=1, column=0, pady=(0, 20))

        self.start_btn = ModernButton(btn_frame, "▶ Iniciar",
                                      command=self.start_analysis,
                                      bg_color=ModernStyle.ACCENT_SUCCESS,
                                      width=120, height=45)
        self.start_btn.pack(side=tk.LEFT, padx=5)
        self.start_btn.set_enabled(False)

        self.stop_btn = ModernButton(btn_frame, "■ Detener",
                                     command=self.stop_analysis,
                                     bg_color=ModernStyle.ACCENT_DANGER,
                                     width=120, height=45)
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        self.stop_btn.set_enabled(False)

        self.reset_btn = ModernButton(btn_frame, "↻ Reset",
                                      command=self.reset_analysis,
                                      bg_color=ModernStyle.ACCENT_WARNING,
                                      width=100, height=45)
        self.reset_btn.pack(side=tk.LEFT, padx=5)
        self.reset_btn.set_enabled(False)

    def create_decision_panel(self, parent):
        """Panel de decisión principal"""
        panel = self.create_card(parent, "🎯 SEÑAL DE TRADING", height=450)
        panel.pack(fill=tk.X, pady=(0, 15))

        # Canvas para señal grande
        self.decision_canvas = Canvas(panel, width=700, height=200,
                                      bg=ModernStyle.BG_ELEVATED,
                                      highlightthickness=0)
        self.decision_canvas.grid(row=0, column=0, padx=20, pady=20)

        # Info frame
        info = tk.Frame(panel, bg=ModernStyle.BG_CARD)
        info.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 20))

        # Confianza
        conf_frame = tk.Frame(info, bg=ModernStyle.BG_CARD)
        conf_frame.pack(fill=tk.X, pady=10)

        tk.Label(conf_frame, text="Nivel de Confianza",
                font=('Segoe UI', 11, 'bold'),
                fg=ModernStyle.TEXT_SECONDARY,
                bg=ModernStyle.BG_CARD).pack(anchor='w')

        self.confidence_label = tk.Label(conf_frame, text="0%",
                                        font=('Segoe UI', 20, 'bold'),
                                        fg=ModernStyle.ACCENT_PRIMARY,
                                        bg=ModernStyle.BG_CARD)
        self.confidence_label.pack(anchor='w', pady=(5, 10))

        self.confidence_bar = AnimatedProgressBar(conf_frame, 660, 12,
                                                 color=ModernStyle.ACCENT_PRIMARY)
        self.confidence_bar.pack()

        # Recomendación
        rec_frame = tk.Frame(info, bg=ModernStyle.BG_CARD)
        rec_frame.pack(fill=tk.X, pady=10)

        tk.Label(rec_frame, text="Recomendación",
                font=('Segoe UI', 11, 'bold'),
                fg=ModernStyle.TEXT_SECONDARY,
                bg=ModernStyle.BG_CARD).pack(anchor='w')

        self.recommendation_label = tk.Label(rec_frame,
                                            text="Esperando análisis...",
                                            font=('Segoe UI', 10),
                                            fg=ModernStyle.TEXT_PRIMARY,
                                            bg=ModernStyle.BG_CARD,
                                            wraplength=650,
                                            justify='left')
        self.recommendation_label.pack(anchor='w', pady=(5, 0))

        # Condición de mercado
        cond_frame = tk.Frame(info, bg=ModernStyle.BG_CARD)
        cond_frame.pack(fill=tk.X, pady=10)

        tk.Label(cond_frame, text="Condición del Mercado",
                font=('Segoe UI', 11, 'bold'),
                fg=ModernStyle.TEXT_SECONDARY,
                bg=ModernStyle.BG_CARD).pack(anchor='w')

        self.market_condition_label = tk.Label(cond_frame, text="Neutra",
                                              font=('Segoe UI', 14, 'bold'),
                                              fg=ModernStyle.TEXT_SECONDARY,
                                              bg=ModernStyle.BG_CARD)
        self.market_condition_label.pack(anchor='w', pady=(5, 0))

    def create_market_analysis(self, parent):
        """Panel de análisis de mercado"""
        panel = self.create_card(parent, "Análisis Multi-Timeframe")
        panel.pack(fill=tk.BOTH, expand=True)

        # Métricas superiores
        metrics_top = tk.Frame(panel, bg=ModernStyle.BG_CARD)
        metrics_top.grid(row=0, column=0, sticky="ew", padx=20, pady=(10, 20))

        # Coherencia
        coh_box = self.create_metric_box(metrics_top, "Coherencia", "0%")
        coh_box.pack(side=tk.LEFT, padx=(0, 10))
        self.coherencia_label = coh_box.winfo_children()[1]

        # Probabilidad
        prob_box = self.create_metric_box(metrics_top, "Probabilidad", "50%")
        prob_box.pack(side=tk.LEFT, padx=10)
        self.prob_mtf_label = prob_box.winfo_children()[1]

        # Dirección
        dir_box = self.create_metric_box(metrics_top, "Dirección", "LATERAL")
        dir_box.pack(side=tk.LEFT, padx=10)
        self.direction_label = dir_box.winfo_children()[1]

        # Tabla MTF
        table_container = tk.Frame(panel, bg=ModernStyle.BG_ELEVATED)
        table_container.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        panel.grid_rowconfigure(1, weight=1)
        panel.grid_columnconfigure(0, weight=1)

        self.mtf_text = tk.Text(table_container,
                               height=12,
                               bg=ModernStyle.BG_ELEVATED,
                               fg=ModernStyle.TEXT_PRIMARY,
                               font=('Consolas', 9),
                               borderwidth=0,
                               highlightthickness=0,
                               wrap=tk.NONE)
        self.mtf_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def create_live_chart(self, parent):
        """Gráfico en vivo"""
        panel = self.create_card(parent, "📊 Visualización en Tiempo Real", height=500)
        panel.pack(fill=tk.X, pady=(0, 15))
        panel.pack_propagate(False)

        self.canvas = Canvas(panel, width=360, height=420,
                           bg=ModernStyle.BG_ELEVATED,
                           highlightthickness=0)
        self.canvas.grid(row=0, column=0, padx=20, pady=20)

    def create_metrics_panel(self, parent):
        """Panel de métricas"""
        panel = self.create_card(parent, "Métricas del Sistema")
        panel.pack(fill=tk.BOTH, expand=True)

        metrics_container = tk.Frame(panel, bg=ModernStyle.BG_CARD)
        metrics_container.grid(row=0, column=0, sticky="nsew", padx=20, pady=10)

        metrics = [
            ("Presión", "pressure_label"),
            ("Velocidad", "velocity_label"),
            ("Ángulo", "angle_label"),
            ("Potencia", "power_label"),
            ("ATR(14)", "atr_label"),
            ("Volatilidad σ", "sigma_label"),
            ("Spread %", "spread_pct_label"),
            ("Fuerza Tendencia", "trend_label"),
        ]

        for i, (name, var) in enumerate(metrics):
            metric_row = tk.Frame(metrics_container, bg=ModernStyle.BG_ELEVATED, height=50)
            metric_row.pack(fill=tk.X, pady=5)
            metric_row.pack_propagate(False)

            tk.Label(metric_row, text=name,
                    font=('Segoe UI', 9),
                    fg=ModernStyle.TEXT_SECONDARY,
                    bg=ModernStyle.BG_ELEVATED,
                    anchor='w').pack(side=tk.LEFT, padx=15, fill=tk.X, expand=True)

            label = tk.Label(metric_row, text="0.00000",
                           font=('Consolas', 10, 'bold'),
                           fg=ModernStyle.ACCENT_PRIMARY,
                           bg=ModernStyle.BG_ELEVATED,
                           anchor='e')
            label.pack(side=tk.RIGHT, padx=15)
            setattr(self, var, label)

    def create_card(self, parent, title, height=None):
        """Crear tarjeta moderna"""
        container = tk.Frame(parent, bg=ModernStyle.BG_PRIMARY)
        if height:
            container.pack_propagate(False)
            container.configure(height=height)

        # Card
        card = tk.Frame(container, bg=ModernStyle.BG_CARD)
        card.pack(fill=tk.BOTH, expand=True)

        # Header
        header = tk.Frame(card, bg=ModernStyle.BG_ELEVATED, height=50)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        tk.Label(header, text=title,
                font=('Segoe UI', 12, 'bold'),
                fg=ModernStyle.TEXT_PRIMARY,
                bg=ModernStyle.BG_ELEVATED).pack(side=tk.LEFT, padx=20, pady=15)

        # Content area
        content = tk.Frame(card, bg=ModernStyle.BG_CARD)
        content.pack(fill=tk.BOTH, expand=True)
        content.grid_columnconfigure(0, weight=1)

        return content

    def create_input_field(self, parent, label, row, show=None):
        """Crear campo de entrada moderno"""
        tk.Label(parent, text=label,
                font=('Segoe UI', 9),
                fg=ModernStyle.TEXT_SECONDARY,
                bg=ModernStyle.BG_CARD).grid(row=row, column=0, sticky="w", padx=20, pady=(10, 5))

        entry = tk.Entry(parent,
                        font=('Segoe UI', 10),
                        bg=ModernStyle.BG_ELEVATED,
                        fg=ModernStyle.TEXT_PRIMARY,
                        insertbackground=ModernStyle.TEXT_PRIMARY,
                        borderwidth=0,
                        highlightthickness=1,
                        highlightbackground=ModernStyle.BORDER_COLOR,
                        highlightcolor=ModernStyle.ACCENT_PRIMARY,
                        show=show if show else "")
        entry.grid(row=row, column=1, sticky="ew", padx=(10, 20), pady=(10, 5))

        parent.grid_columnconfigure(1, weight=1)

    def create_metric_box(self, parent, label, value):
        """Crear caja de métrica"""
        box = tk.Frame(parent, bg=ModernStyle.BG_ELEVATED, width=150, height=80)
        box.pack_propagate(False)

        tk.Label(box, text=label,
                font=('Segoe UI', 9),
                fg=ModernStyle.TEXT_SECONDARY,
                bg=ModernStyle.BG_ELEVATED).pack(pady=(10, 5))

        val_label = tk.Label(box, text=value,
                            font=('Segoe UI', 16, 'bold'),
                            fg=ModernStyle.TEXT_PRIMARY,
                            bg=ModernStyle.BG_ELEVATED)
        val_label.pack()

        return box

    def update_decision_display(self) -> None:
        """Actualizar panel de decisión"""
        if not hasattr(self, 'decision_canvas'):
            return

        self.decision_canvas.delete("all")
        width = 700
        height = 200

        # Colores según señal
        colors = {
            'BUY': {'bg': ModernStyle.ACCENT_SUCCESS, 'text': '🚀 SEÑAL DE COMPRA', 'icon': '▲'},
            'SELL': {'bg': ModernStyle.ACCENT_DANGER, 'text': '📉 SEÑAL DE VENTA', 'icon': '▼'},
            'WAIT': {'bg': ModernStyle.ACCENT_WARNING, 'text': '⏸ ESPERAR', 'icon': '●'}
        }

        color_info = colors.get(self.decision_signal, colors['WAIT'])

        # Fondo con gradiente simulado
        self.decision_canvas.create_rectangle(0, 0, width, height,
                                             fill=color_info['bg'], outline="")

        # Icono grande
        self.decision_canvas.create_text(150, height//2,
                                        text=color_info['icon'],
                                        font=('Arial', 80, 'bold'),
                                        fill="white")

        # Texto
        self.decision_canvas.create_text(450, height//2 - 20,
                                        text=color_info['text'],
                                        font=('Segoe UI', 28, 'bold'),
                                        fill="white")

        # Confianza
        conf_text = f"{self.decision_confidence:.0f}% Confianza"
        self.decision_canvas.create_text(450, height//2 + 30,
                                        text=conf_text,
                                        font=('Segoe UI', 16),
                                        fill="white")

        # Actualizar labels
        self.confidence_label.config(text=f"{self.decision_confidence:.0f}%")
        self.confidence_bar.set_value(self.decision_confidence)

        # Color de confianza
        if self.decision_confidence >= 70:
            conf_color = ModernStyle.ACCENT_SUCCESS
        elif self.decision_confidence >= 40:
            conf_color = ModernStyle.ACCENT_WARNING
        else:
            conf_color = ModernStyle.ACCENT_DANGER
        self.confidence_label.config(fg=conf_color)

        # Recomendación
        recommendation = self.generate_recommendation()
        self.recommendation_label.config(text=recommendation)

        # Condición
        condition = getattr(self, 'market_condition', 'Neutra')
        cond_colors = {
            'Favorable': ModernStyle.ACCENT_SUCCESS,
            'Neutra': ModernStyle.ACCENT_WARNING,
            'Inestable': ModernStyle.ACCENT_DANGER
        }
        self.market_condition_label.config(text=condition,
                                          fg=cond_colors.get(condition, ModernStyle.TEXT_SECONDARY))

    def generate_recommendation(self) -> str:
        """Generar recomendación"""
        if self.decision_signal == "BUY":
            if self.decision_confidence >= 70:
                return "✅ Señal ALCISTA FUERTE. Considera abrir posición LONG con gestión de riesgo apropiada."
            else:
                return "⚠️ Señal alcista moderada. Espera mayor confirmación antes de entrar."
        elif self.decision_signal == "SELL":
            if self.decision_confidence >= 70:
                return "✅ Señal BAJISTA FUERTE. Considera abrir posición SHORT con gestión de riesgo apropiada."
            else:
                return "⚠️ Señal bajista moderada. Espera mayor confirmación antes de entrar."
        else:
            return "⏸️ NO OPERAR. Condiciones del mercado no son óptimas. Mantente al margen."

    def draw_candles(self) -> None:
        """Dibujar velas modernas"""
        self.canvas.delete("all")
        width = 360
        height = 420

        if self.price_data is None or len(self.price_data) < 2:
            self.canvas.create_text(width//2, height//2,
                                   text="Esperando datos del mercado...",
                                   font=('Segoe UI', 12),
                                   fill=ModernStyle.TEXT_SECONDARY)
            return

        candle1 = self.price_data[-2]
        candle2 = self.price_data[-1]

        min_price = min(candle1['low'], candle2['low'])
        max_price = max(candle1['high'], candle2['high'])
        price_range = max_price - min_price if max_price != min_price else 1

        margin = 50

        def scale_price(price: float) -> float:
            return height - margin - ((price - min_price) / price_range) * (height - 2 * margin)

        # Posiciones
        c1_x = width // 3
        c2_x = 2 * width // 3
        cw = 50

        # Vela 1
        c1_open = scale_price(candle1['open'])
        c1_close = scale_price(candle1['close'])
        c1_high = scale_price(candle1['high'])
        c1_low = scale_price(candle1['low'])
        c1_color = ModernStyle.ACCENT_SUCCESS if candle1['close'] > candle1['open'] else ModernStyle.ACCENT_DANGER
        c1_top = min(c1_open, c1_close)
        c1_bottom = max(c1_open, c1_close)

        self.canvas.create_line(c1_x, c1_high, c1_x, c1_low, width=2, fill=c1_color)
        self.canvas.create_rectangle(c1_x - cw//2, c1_top, c1_x + cw//2, c1_bottom,
                                    fill=c1_color, outline=c1_color, width=2)

        # Vela 2
        c2_open = scale_price(candle2['open'])
        c2_close = scale_price(candle2['close'])
        c2_high = scale_price(candle2['high'])
        c2_low = scale_price(candle2['low'])
        c2_color = ModernStyle.ACCENT_SUCCESS if candle2['close'] > candle2['open'] else ModernStyle.ACCENT_DANGER
        c2_top = min(c2_open, c2_close)
        c2_bottom = max(c2_open, c2_close)

        self.canvas.create_line(c2_x, c2_high, c2_x, c2_low, width=2, fill=c2_color)
        self.canvas.create_rectangle(c2_x - cw//2, c2_top, c2_x + cw//2, c2_bottom,
                                    fill=c2_color, outline=c2_color, width=2)

        # Anotaciones modernas
        self.canvas.create_line(c2_x + cw//2 + 10, c2_high, c2_x + cw//2 + 10, c2_low,
                               arrow=tk.BOTH, fill=ModernStyle.ACCENT_INFO, width=2)
        self.canvas.create_text(c2_x + cw//2 + 35, (c2_high + c2_low)/2,
                               text="Alto", font=('Segoe UI', 9, 'bold'),
                               fill=ModernStyle.TEXT_SECONDARY)

    # ===== MÉTODOS DE CONEXIÓN Y ANÁLISIS =====

    def login_mt5(self) -> None:
        """Conectar a MT5"""
        user = self.user_entry.get()
        password = self.pass_entry.get()
        server = self.server_entry.get()

        if not all([user, password, server]):
            messagebox.showerror("Error", "Complete todos los campos")
            return

        try:
            if not mt5.initialize():
                messagebox.showerror("Error", "No se pudo inicializar MT5")
                return

            authorized = mt5.login(int(user), password, server)

            if authorized:
                self.connected = True
                self.status_label.config(text="Conectado", fg=ModernStyle.ACCENT_SUCCESS)
                self.status_indicator.delete("all")
                self.status_indicator.create_oval(2, 2, 14, 14, fill=ModernStyle.ACCENT_SUCCESS, outline="")

                self.login_btn.set_enabled(False)
                self.disconnect_btn.set_enabled(True)
                self.scan_btn.set_enabled(True)

                self.save_credentials()
                messagebox.showinfo("Éxito", "Conectado a MT5")
            else:
                messagebox.showerror("Error", "Credenciales incorrectas")
        except Exception as e:
            messagebox.showerror("Error", f"Error de conexión: {e}")

    def disconnect_mt5(self) -> None:
        """Desconectar"""
        if self.analyzing:
            self.stop_analysis()

        mt5.shutdown()
        self.connected = False
        self.status_label.config(text="Desconectado", fg=ModernStyle.TEXT_SECONDARY)
        self.status_indicator.delete("all")
        self.status_indicator.create_oval(2, 2, 14, 14, fill=ModernStyle.ACCENT_DANGER, outline="")

        self.login_btn.set_enabled(True)
        self.disconnect_btn.set_enabled(False)
        self.scan_btn.set_enabled(False)

    def scan_symbols(self) -> None:
        """Escanear símbolos"""
        if not self.connected:
            return

        try:
            symbols = mt5.symbols_get()
            self.symbols_listbox.delete(0, tk.END)

            if symbols:
                for symbol in symbols:
                    self.symbols_listbox.insert(tk.END, symbol.name)
        except Exception as e:
            messagebox.showerror("Error", f"Error escaneando: {e}")

    def on_symbol_select(self, event: tk.Event) -> None:
        """Seleccionar símbolo"""
        selection = self.symbols_listbox.curselection()
        if selection:
            symbol = str(self.symbols_listbox.get(selection[0]))
            self.selected_symbol = symbol
            self.selected_symbol_label.config(text=symbol)
            self.start_btn.set_enabled(True)
            self.reset_btn.set_enabled(True)

    def start_analysis(self) -> None:
        """Iniciar análisis"""
        if not self.selected_symbol:
            messagebox.showerror("Error", "Seleccione un símbolo")
            return

        self.analyzing = True
        self.stop_analysis_flag = False
        self.start_btn.set_enabled(False)
        self.stop_btn.set_enabled(True)

        self.analysis_thread = threading.Thread(target=self.analysis_loop, daemon=True)
        self.analysis_thread.start()

    def stop_analysis(self) -> None:
        """Detener análisis"""
        self.analyzing = False
        self.stop_analysis_flag = True
        self.start_btn.set_enabled(True)
        self.stop_btn.set_enabled(False)

    def reset_analysis(self) -> None:
        """Reset"""
        if self.analyzing:
            self.stop_analysis()

        self.price_data = None
        self.bid_ask_data = []
        self.gap_analysis = {k: 0.0 for k in self.gap_analysis.keys()}
        self.decision_signal = "WAIT"
        self.decision_confidence = 0.0

        self.update_decision_display()
        self.draw_candles()

    def analysis_loop(self) -> None:
        """Loop de análisis"""
        mtf_counter = 0

        while self.analyzing and not self.stop_analysis_flag:
            try:
                if self.selected_symbol is None:
                    time.sleep(1)
                    continue

                rates = mt5.copy_rates_from_pos(self.selected_symbol, mt5.TIMEFRAME_M1, 0, 100)
                if rates is None or len(rates) == 0:
                    time.sleep(1)
                    continue

                tick = mt5.symbol_info_tick(self.selected_symbol)
                if tick is None:
                    time.sleep(0.5)
                    continue

                self.price_data = rates
                self.bid_ask_data.append({
                    'time': int(tick.time),
                    'bid': float(tick.bid),
                    'ask': float(tick.ask),
                    'spread': float(tick.ask - tick.bid)
                })

                if len(self.bid_ask_data) > 1000:
                    self.bid_ask_data = self.bid_ask_data[-1000:]

                self.calculate_physical_analysis(rates, tick)

                mtf_counter += 1
                if mtf_counter >= 5:
                    mtf_counter = 0
                    threading.Thread(target=self.analyze_all_timeframes, daemon=True).start()
                    self.calculate_trading_decision()
                    self.root.after(0, self.update_mtf_display)
                    self.root.after(0, self.update_decision_display)

                self.root.after(0, self.update_metrics_display)
                self.root.after(0, self.draw_candles)

                time.sleep(0.5)

            except Exception as e:
                print(f"Error: {e}")
                time.sleep(1)

        self.analyzing = False

    def calculate_physical_analysis(self, rates: np.ndarray, tick: Any) -> None:
        """Análisis físico"""
        if len(rates) < 2:
            return

        recent_candles = rates[-20:]
        last_candle = recent_candles[-1]

        self.gap_analysis['high'] = float(last_candle['high'] - last_candle['low'])
        self.gap_analysis['low'] = float(last_candle['low'])

        if len(recent_candles) > 1:
            self.gap_analysis['width'] = float(recent_candles[-1]['time'] - recent_candles[-2]['time'])

        # Presión
        if len(self.bid_ask_data) >= 10:
            recent_bids = [d['bid'] for d in self.bid_ask_data[-10:]]
            recent_asks = [d['ask'] for d in self.bid_ask_data[-10:]]
            avg_spread = np.mean([d['spread'] for d in self.bid_ask_data[-10:]])

            bid_vol = np.std(recent_bids)
            ask_vol = np.std(recent_asks)

            if avg_spread != 0:
                self.gap_analysis['pressure'] = float((bid_vol - ask_vol) / avg_spread)

        # Ángulo
        if len(recent_candles) > 2:
            price_change = float(recent_candles[-1]['close'] - recent_candles[0]['close'])
            time_change = float(recent_candles[-1]['time'] - recent_candles[0]['time'])

            if time_change > 0:
                slope = price_change / time_change
                angle_rad = math.atan(slope * 100000.0)
                self.gap_analysis['angle'] = float(math.degrees(angle_rad))

        # Velocidad
        if len(recent_candles) > 2:
            highs = [float(c['high']) for c in recent_candles]
            lows = [float(c['low']) for c in recent_candles]
            times = [float(c['time']) for c in recent_candles]
            gap_heights = [h - l for h, l in zip(highs, lows)]

            if len(gap_heights) > 1 and times[-1] != times[0]:
                self.gap_analysis['velocity'] = float(-(gap_heights[-1] - gap_heights[0]) / (times[-1] - times[0]) * 1000.0)

        self.gap_analysis['power'] = abs(self.gap_analysis['pressure'] * self.gap_analysis['velocity'])

        # ATR
        if len(rates) >= 15:
            highs = np.array([float(r['high']) for r in rates[-15:]])
            lows = np.array([float(r['low']) for r in rates[-15:]])
            closes = np.array([float(r['close']) for r in rates[-15:]])
            prev_closes = np.roll(closes, 1)
            prev_closes[0] = closes[0]
            tr = np.maximum(highs - lows, np.maximum(np.abs(highs - prev_closes), np.abs(lows - prev_closes)))
            self.extra_metrics['atr14'] = float(np.mean(tr[1:]))

        # Volatilidad
        if len(rates) >= 20:
            closes = [float(c['close']) for c in rates[-20:]]
            self.extra_metrics['vol_sigma'] = float(np.std(closes))

        # Spread
        if self.bid_ask_data:
            last = self.bid_ask_data[-1]
            spread = float(last['spread'])
            mid = (float(last['bid']) + float(last['ask'])) / 2.0
            self.extra_metrics['spread'] = spread
            self.extra_metrics['spread_pct'] = float((spread / mid) * 100.0) if mid > 0 else 0.0

        # Fuerza de tendencia
        angle_score = min(abs(self.gap_analysis['angle']) / 45.0, 1.0)
        pressure_score = min(abs(self.gap_analysis['pressure']) * 100.0, 1.0)
        self.extra_metrics['trend_strength'] = float(100.0 * (angle_score * 0.5 + pressure_score * 0.5))

        # EMA
        alpha = self._ema_alpha
        self._angle_ema = alpha * self.gap_analysis['angle'] + (1 - alpha) * self._angle_ema
        self._pressure_ema = alpha * self.gap_analysis['pressure'] + (1 - alpha) * self._pressure_ema
        self._velocity_ema = alpha * self.gap_analysis['velocity'] + (1 - alpha) * self._velocity_ema
        self._power_ema = alpha * self.gap_analysis['power'] + (1 - alpha) * self._power_ema

    def analyze_all_timeframes(self) -> None:
        """Análisis MTF"""
        if self.selected_symbol is None or not self.connected:
            return

        with ThreadPoolExecutor(max_workers=len(self.timeframes)) as executor:
            futures = {
                executor.submit(self.analyze_single_timeframe, self.selected_symbol, tf_value, tf_name): tf_name
                for tf_name, tf_value in self.timeframes.items()
            }

            for future in as_completed(futures):
                tf_name = futures[future]
                try:
                    result = future.result()
                    self.mtf_analysis[tf_name] = result
                except:
                    self.mtf_analysis[tf_name] = self._empty_analysis()

        self.calculate_coherencia_temporal()
        self.calculate_probabilidad_mtf()

    def analyze_single_timeframe(self, symbol: str, timeframe: int, tf_name: str) -> dict[str, float]:
        """Analizar timeframe"""
        try:
            rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, 100)
            if rates is None or len(rates) < 2:
                return self._empty_analysis()

            recent = rates[-20:]

            # Ángulo
            angle = 0.0
            if len(recent) > 2:
                price_change = float(recent[-1]['close'] - recent[0]['close'])
                time_change = float(recent[-1]['time'] - recent[0]['time'])
                if time_change > 0:
                    slope = price_change / time_change
                    angle = float(math.degrees(math.atan(slope * 100000.0)))

            # Presión
            pressure = 0.0
            if len(recent) > 5:
                closes = [float(c['close']) for c in recent[-5:]]
                pressure = float((closes[-1] - closes[0]) / closes[0]) if closes[0] != 0 else 0.0

            return {
                'high': 0.0, 'low': 0.0, 'width': 0.0,
                'price_gap': 0.0, 'volume_gap': 0.0,
                'pressure': pressure, 'velocity': 0.0,
                'angle': angle, 'amplitude': 0.0, 'power': abs(pressure)
            }
        except:
            return self._empty_analysis()

    def _empty_analysis(self) -> dict[str, float]:
        """Análisis vacío"""
        return {k: 0.0 for k in ['high', 'low', 'width', 'price_gap', 'volume_gap',
                                 'pressure', 'velocity', 'angle', 'amplitude', 'power']}

    def calculate_coherencia_temporal(self) -> None:
        """Calcular coherencia"""
        if not self.mtf_analysis:
            self.coherencia_temporal = 0.0
            return

        angles = [self.mtf_analysis[tf]['angle'] for tf in self.timeframes.keys()
                 if tf in self.mtf_analysis]

        if angles:
            self.coherencia_temporal = float(np.mean([np.sign(a) for a in angles]))

    def calculate_probabilidad_mtf(self) -> None:
        """Calcular probabilidad MTF"""
        if not self.mtf_analysis:
            self.probabilidad_mtf = 50.0
            return

        weights = {
            'M1': 0.05, 'M5': 0.05, 'M15': 0.10, 'M30': 0.10,
            'H1': 0.15, 'H4': 0.20, 'D1': 0.20, 'W1': 0.10, 'MN1': 0.05
        }

        weighted = []
        total_w = 0.0

        for tf, w in weights.items():
            if tf in self.mtf_analysis:
                analysis = self.mtf_analysis[tf]
                angle_score = min(abs(analysis['angle']) / 45.0, 1.0) * 100.0
                pressure_score = min(abs(analysis['pressure']) * 100.0, 100.0)
                tf_prob = angle_score * 0.5 + pressure_score * 0.5
                weighted.append(tf_prob * w)
                total_w += w

        if total_w > 0:
            self.probabilidad_mtf = float(sum(weighted) / total_w)
        else:
            self.probabilidad_mtf = 50.0

    def calculate_trading_decision(self) -> None:
        """Calcular decisión de trading"""
        if not self.mtf_analysis or self.coherencia_temporal == 0.0:
            self.decision_signal = "WAIT"
            self.decision_confidence = 0.0
            return

        coherencia_abs = abs(self.coherencia_temporal)

        if self.coherencia_temporal > 0.6:
            base_signal = "BUY"
            coherencia_score = (self.coherencia_temporal - 0.6) / 0.4
        elif self.coherencia_temporal < -0.6:
            base_signal = "SELL"
            coherencia_score = (abs(self.coherencia_temporal) - 0.6) / 0.4
        else:
            base_signal = "WAIT"
            coherencia_score = 0.0

        angle = self.gap_analysis.get('angle', 0.0)
        pressure = self.gap_analysis.get('pressure', 0.0)
        power = self.gap_analysis.get('power', 0.0)

        angle_score = min(abs(angle) / 45.0, 1.0)
        pressure_score = min(abs(pressure) * 100.0, 1.0)
        power_score = min(power / 1.0, 1.0)

        if base_signal == "WAIT":
            self.decision_confidence = 10.0 + coherencia_abs * 20.0
        else:
            confidence = (
                coherencia_score * 35.0 +
                angle_score * 25.0 +
                pressure_score * 20.0 +
                power_score * 20.0
            )

            if self.probabilidad_mtf > 60:
                confidence *= 1.2
            elif self.probabilidad_mtf < 40:
                confidence *= 0.7

            if base_signal == "BUY" and (angle < -5 or pressure < -0.001):
                confidence *= 0.5
            elif base_signal == "SELL" and (angle > 5 or pressure > 0.001):
                confidence *= 0.5

            self.decision_confidence = min(confidence, 99.0)

        if self.decision_confidence < 40 and base_signal != "WAIT":
            self.decision_signal = "WAIT"
        else:
            self.decision_signal = base_signal

        self.decision_confidence = max(0.0, min(100.0, self.decision_confidence))

        # Condición de mercado
        score = self.extra_metrics.get('score', 0.5)
        if score > 0.7:
            self.market_condition = "Favorable"
        elif score > 0.4:
            self.market_condition = "Neutra"
        else:
            self.market_condition = "Inestable"

        self.signal_history.append(self.decision_signal)

    def update_mtf_display(self) -> None:
        """Actualizar display MTF"""
        if not hasattr(self, 'coherencia_label'):
            return

        coh_pct = int(self.coherencia_temporal * 100)
        self.coherencia_label.config(text=f"{coh_pct:+d}%")

        if self.coherencia_temporal > 0.6:
            self.coherencia_label.config(fg=ModernStyle.ACCENT_SUCCESS)
        elif self.coherencia_temporal < -0.6:
            self.coherencia_label.config(fg=ModernStyle.ACCENT_DANGER)
        else:
            self.coherencia_label.config(fg=ModernStyle.TEXT_SECONDARY)

        prob_int = int(self.probabilidad_mtf)
        self.prob_mtf_label.config(text=f"{prob_int}%")

        if prob_int > 70:
            self.prob_mtf_label.config(fg=ModernStyle.ACCENT_SUCCESS)
        elif prob_int < 30:
            self.prob_mtf_label.config(fg=ModernStyle.ACCENT_DANGER)
        else:
            self.prob_mtf_label.config(fg=ModernStyle.TEXT_SECONDARY)

        # Dirección
        angle = self._angle_ema
        if angle > 15:
            direction = "ALCISTA ↑"
            dir_color = ModernStyle.ACCENT_SUCCESS
        elif angle < -15:
            direction = "BAJISTA ↓"
            dir_color = ModernStyle.ACCENT_DANGER
        else:
            direction = "LATERAL →"
            dir_color = ModernStyle.TEXT_SECONDARY

        self.direction_label.config(text=direction, fg=dir_color)

        # Tabla MTF
        self.mtf_text.config(state=tk.NORMAL)
        self.mtf_text.delete('1.0', tk.END)

        header = f"{'TF':<6} {'Dir':<4} {'Ángulo':<10} {'Presión':<10}\n"
        sep = "─" * 50 + "\n"
        self.mtf_text.insert(tk.END, header)
        self.mtf_text.insert(tk.END, sep)

        for tf in ['M1', 'M5', 'M15', 'M30', 'H1', 'H4', 'D1', 'W1', 'MN1']:
            if tf in self.mtf_analysis:
                a = self.mtf_analysis[tf]
                angle = a['angle']
                pressure = a['pressure']

                direction = "↑" if angle > 5 else ("↓" if angle < -5 else "→")
                line = f"{tf:<6} {direction:<4} {angle:>7.2f}°  {pressure:>8.5f}\n"
                self.mtf_text.insert(tk.END, line)

        self.mtf_text.config(state=tk.DISABLED)

    def update_metrics_display(self) -> None:
        """Actualizar métricas"""
        if not hasattr(self, 'pressure_label'):
            return

        self.pressure_label.config(text=f"{self._pressure_ema:.6f}")
        self.velocity_label.config(text=f"{self._velocity_ema:.6f}")
        self.angle_label.config(text=f"{self._angle_ema:.2f}°")
        self.power_label.config(text=f"{self._power_ema:.6f}")

        self.atr_label.config(text=f"{self.extra_metrics['atr14']:.6f}")
        self.sigma_label.config(text=f"{self.extra_metrics['vol_sigma']:.6f}")
        self.spread_pct_label.config(text=f"{self.extra_metrics['spread_pct']:.2f}%")
        self.trend_label.config(text=f"{self.extra_metrics['trend_strength']:.0f}")

        # Colores dinámicos
        angle_color = (ModernStyle.ACCENT_SUCCESS if self._angle_ema > 10 else
                      ModernStyle.ACCENT_DANGER if self._angle_ema < -10 else
                      ModernStyle.TEXT_SECONDARY)
        self.angle_label.config(fg=angle_color)

        pressure_color = (ModernStyle.ACCENT_SUCCESS if self._pressure_ema > 0.001 else
                         ModernStyle.ACCENT_DANGER if self._pressure_ema < -0.001 else
                         ModernStyle.TEXT_SECONDARY)
        self.pressure_label.config(fg=pressure_color)

    def save_credentials(self) -> None:
        """Guardar credenciales"""
        if not self.save_creds_var.get():
            return
        try:
            creds = {
                'user': self.user_entry.get(),
                'password': self.pass_entry.get(),
                'server': self.server_entry.get()
            }
            encoded = base64.b64encode(json.dumps(creds).encode()).decode()
            with open(self.credentials_file, 'w') as f:
                f.write(encoded)
        except:
            pass

    def load_credentials(self) -> None:
        """Cargar credenciales"""
        try:
            if self.credentials_file.exists():
                with open(self.credentials_file, 'r') as f:
                    encoded = f.read()
                decoded = json.loads(base64.b64decode(encoded).decode())
                self.user_entry.insert(0, decoded.get('user', ''))
                self.pass_entry.insert(0, decoded.get('password', ''))
                self.server_entry.insert(0, decoded.get('server', ''))
                self.save_creds_var.set(True)
        except:
            pass


def main() -> None:
    """Función principal"""
    root = tk.Tk()
    app = MT5TradingAnalyzerModern(root)
    root.mainloop()


if __name__ == "__main__":
    main()
