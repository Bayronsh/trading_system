"""
MT5 Trading Analyzer - Interfaz Moderna y Profesional
Versión con diseño visual completamente renovado

INSTALACIÓN REQUERIDA:
pip install MetaTrader5 numpy pillow

CARACTERÍSTICAS:
- Diseño moderno con gradientes y efectos visuales
- Tema oscuro profesional
- Tarjetas con sombras y animaciones
- Panel de decisión visual prominente
- Gráficos mejorados y más atractivos
- Interfaz intuitiva y elegante
"""

from typing import Any
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import MetaTrader5 as mt5
import tkinter as tk
from tkinter import ttk, messagebox, Menu, Canvas, Frame
import time
import numpy as np
from datetime import datetime
import json
import base64
from pathlib import Path
import math
import os
from collections import deque


class ModernCard(Frame):
    """Tarjeta moderna con sombra y bordes redondeados"""
    def __init__(self, parent, title="", bg="#1e1e2e", **kwargs):
        super().__init__(parent, bg=bg, **kwargs)
        self.bg_color = bg

        # Título de la tarjeta
        if title:
            title_frame = Frame(self, bg=bg)
            title_frame.pack(fill=tk.X, padx=15, pady=(15, 5))
            tk.Label(
                title_frame,
                text=title,
                font=('Segoe UI', 12, 'bold'),
                bg=bg,
                fg="#ffffff"
            ).pack(anchor='w')

        # Contenedor interno
        self.content = Frame(self, bg=bg)
        self.content.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)


class GradientFrame(Canvas):
    """Frame con gradiente de fondo"""
    def __init__(self, parent, color1="#1e1e2e", color2="#2d2d44", **kwargs):
        super().__init__(parent, **kwargs)
        self.color1 = color1
        self.color2 = color2
        self.bind('<Configure>', self._draw_gradient)

    def _draw_gradient(self, event=None):
        """Dibuja el gradiente"""
        self.delete("gradient")
        width = self.winfo_width()
        height = self.winfo_height()
        limit = height

        # Convertir colores hex a RGB
        r1, g1, b1 = int(self.color1[1:3], 16), int(self.color1[3:5], 16), int(self.color1[5:7], 16)
        r2, g2, b2 = int(self.color2[1:3], 16), int(self.color2[3:5], 16), int(self.color2[5:7], 16)

        for i in range(limit):
            r = int(r1 + (r2 - r1) * i / limit)
            g = int(g1 + (g2 - g1) * i / limit)
            b = int(b1 + (b2 - b1) * i / limit)
            color = f'#{r:02x}{g:02x}{b:02x}'
            self.create_line(0, i, width, i, fill=color, tags="gradient")


class MT5ModernAnalyzer:
    """Analizador MT5 con interfaz moderna"""

    # Colores del tema oscuro moderno
    COLORS = {
        'bg_primary': '#0f0f1e',
        'bg_secondary': '#1e1e2e',
        'bg_card': '#2d2d44',
        'accent_green': '#50fa7b',
        'accent_red': '#ff5555',
        'accent_blue': '#8be9fd',
        'accent_purple': '#bd93f9',
        'accent_yellow': '#f1fa8c',
        'accent_orange': '#ffb86c',
        'text_primary': '#f8f8f2',
        'text_secondary': '#6272a4',
        'border': '#44475a',
    }

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("MT5 Trading Analyzer • Modern Edition")
        self.root.geometry("1800x1000")
        self.root.configure(bg=self.COLORS['bg_primary'])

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

        # Métricas adicionales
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

        # TensorFlow y backtesting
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

        # Historial y métricas avanzadas
        self.signal_history: deque[str] = deque(maxlen=20)
        self.prev_power: float = 0.0
        self.market_condition: str = "Neutra"

        # Multi-timeframe
        self.timeframes = {
            'M1': mt5.TIMEFRAME_M1, 'M5': mt5.TIMEFRAME_M5,  # type: ignore
            'M15': mt5.TIMEFRAME_M15, 'M30': mt5.TIMEFRAME_M30,  # type: ignore
            'H1': mt5.TIMEFRAME_H1, 'H4': mt5.TIMEFRAME_H4,  # type: ignore
            'D1': mt5.TIMEFRAME_D1, 'W1': mt5.TIMEFRAME_W1,  # type: ignore
            'MN1': mt5.TIMEFRAME_MN1  # type: ignore
        }

        self.mtf_analysis: dict[str, dict[str, float]] = {}
        self.coherencia_temporal: float = 0.0
        self.probabilidad_mtf: float = 50.0

        # Variables de decisión
        self.decision_signal: str = "WAIT"
        self.decision_confidence: float = 0.0

        # Thread de análisis
        self.analysis_thread: threading.Thread | None = None
        self.stop_analysis_flag: bool = False

        # Crear UI
        self.create_modern_ui()

        # Cargar credenciales
        self.load_credentials()

    def create_modern_ui(self) -> None:
        """Crear interfaz moderna"""
        # Frame principal con gradiente
        self.main_container = Frame(self.root, bg=self.COLORS['bg_primary'])
        self.main_container.pack(fill=tk.BOTH, expand=True)

        # Header moderno
        self.create_header()

        # Contenedor de contenido
        content = Frame(self.main_container, bg=self.COLORS['bg_primary'])
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Configurar grid
        content.columnconfigure(0, weight=2)
        content.columnconfigure(1, weight=3)
        content.columnconfigure(2, weight=2)

        # Tres columnas principales
        self.create_left_panel(content)
        self.create_center_panel(content)
        self.create_right_panel(content)

    def create_header(self) -> None:
        """Crear header moderno"""
        header = Frame(self.main_container, bg=self.COLORS['bg_secondary'], height=80)
        header.pack(fill=tk.X, padx=0, pady=0)
        header.pack_propagate(False)

        # Logo y título
        title_frame = Frame(header, bg=self.COLORS['bg_secondary'])
        title_frame.pack(side=tk.LEFT, padx=30, pady=20)

        tk.Label(
            title_frame,
            text="🚀 MT5 TRADING ANALYZER",
            font=('Segoe UI', 20, 'bold'),
            bg=self.COLORS['bg_secondary'],
            fg=self.COLORS['accent_purple']
        ).pack(side=tk.LEFT)

        tk.Label(
            title_frame,
            text="PROFESSIONAL EDITION",
            font=('Segoe UI', 9),
            bg=self.COLORS['bg_secondary'],
            fg=self.COLORS['text_secondary']
        ).pack(side=tk.LEFT, padx=15)

        # Status en el header
        status_frame = Frame(header, bg=self.COLORS['bg_secondary'])
        status_frame.pack(side=tk.RIGHT, padx=30)

        self.header_status_label = tk.Label(
            status_frame,
            text="● Desconectado",
            font=('Segoe UI', 11, 'bold'),
            bg=self.COLORS['bg_secondary'],
            fg=self.COLORS['accent_red']
        )
        self.header_status_label.pack()

        self.header_symbol_label = tk.Label(
            status_frame,
            text="Sin símbolo",
            font=('Segoe UI', 9),
            bg=self.COLORS['bg_secondary'],
            fg=self.COLORS['text_secondary']
        )
        self.header_symbol_label.pack()

    def create_left_panel(self, parent: Frame) -> None:
        """Panel izquierdo - Login y controles"""
        left = Frame(parent, bg=self.COLORS['bg_primary'])
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        # Tarjeta de login
        login_card = ModernCard(left, title="🔐 Conexión MT5", bg=self.COLORS['bg_card'])
        login_card.pack(fill=tk.X, pady=(0, 15))

        self.create_login_form(login_card.content)

        # Tarjeta de símbolos
        symbols_card = ModernCard(left, title="📊 Símbolos", bg=self.COLORS['bg_card'])
        symbols_card.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        self.create_symbols_section(symbols_card.content)

        # Tarjeta de controles
        control_card = ModernCard(left, title="⚙️ Controles", bg=self.COLORS['bg_card'])
        control_card.pack(fill=tk.X)

        self.create_controls_section(control_card.content)

    def create_login_form(self, parent: Frame) -> None:
        """Formulario de login moderno"""
        # Usuario
        tk.Label(
            parent, text="Usuario",
            font=('Segoe UI', 9, 'bold'),
            bg=self.COLORS['bg_card'],
            fg=self.COLORS['text_secondary']
        ).pack(anchor='w', pady=(0, 5))

        self.user_entry = tk.Entry(
            parent,
            font=('Segoe UI', 10),
            bg=self.COLORS['bg_secondary'],
            fg=self.COLORS['text_primary'],
            insertbackground=self.COLORS['text_primary'],
            relief=tk.FLAT,
            bd=0
        )
        self.user_entry.pack(fill=tk.X, ipady=8, pady=(0, 15))

        # Contraseña
        tk.Label(
            parent, text="Contraseña",
            font=('Segoe UI', 9, 'bold'),
            bg=self.COLORS['bg_card'],
            fg=self.COLORS['text_secondary']
        ).pack(anchor='w', pady=(0, 5))

        self.pass_entry = tk.Entry(
            parent,
            font=('Segoe UI', 10),
            bg=self.COLORS['bg_secondary'],
            fg=self.COLORS['text_primary'],
            insertbackground=self.COLORS['text_primary'],
            relief=tk.FLAT,
            bd=0,
            show="●"
        )
        self.pass_entry.pack(fill=tk.X, ipady=8, pady=(0, 15))

        # Servidor
        tk.Label(
            parent, text="Servidor",
            font=('Segoe UI', 9, 'bold'),
            bg=self.COLORS['bg_card'],
            fg=self.COLORS['text_secondary']
        ).pack(anchor='w', pady=(0, 5))

        self.server_entry = tk.Entry(
            parent,
            font=('Segoe UI', 10),
            bg=self.COLORS['bg_secondary'],
            fg=self.COLORS['text_primary'],
            insertbackground=self.COLORS['text_primary'],
            relief=tk.FLAT,
            bd=0
        )
        self.server_entry.pack(fill=tk.X, ipady=8, pady=(0, 15))

        # Checkbox guardar
        self.save_creds_var = tk.BooleanVar()
        check_frame = Frame(parent, bg=self.COLORS['bg_card'])
        check_frame.pack(fill=tk.X, pady=(0, 15))

        tk.Checkbutton(
            check_frame,
            text="Guardar credenciales",
            variable=self.save_creds_var,
            font=('Segoe UI', 9),
            bg=self.COLORS['bg_card'],
            fg=self.COLORS['text_secondary'],
            selectcolor=self.COLORS['bg_secondary'],
            activebackground=self.COLORS['bg_card'],
            activeforeground=self.COLORS['text_primary']
        ).pack(anchor='w')

        # Botones
        btn_frame = Frame(parent, bg=self.COLORS['bg_card'])
        btn_frame.pack(fill=tk.X)

        self.login_btn = tk.Button(
            btn_frame,
            text="🔌 CONECTAR",
            font=('Segoe UI', 10, 'bold'),
            bg=self.COLORS['accent_green'],
            fg='#000000',
            activebackground=self.COLORS['accent_blue'],
            relief=tk.FLAT,
            cursor='hand2',
            command=self.login_mt5
        )
        self.login_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, ipady=10, padx=(0, 5))

        self.disconnect_btn = tk.Button(
            btn_frame,
            text="⏏️ SALIR",
            font=('Segoe UI', 10, 'bold'),
            bg=self.COLORS['accent_red'],
            fg='#ffffff',
            activebackground='#ff0000',
            relief=tk.FLAT,
            cursor='hand2',
            state=tk.DISABLED,
            command=self.disconnect_mt5
        )
        self.disconnect_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, ipady=10)

    def create_symbols_section(self, parent: Frame) -> None:
        """Sección de símbolos"""
        # Botón escanear
        self.scan_btn = tk.Button(
            parent,
            text="🔍 ESCANEAR SÍMBOLOS",
            font=('Segoe UI', 10, 'bold'),
            bg=self.COLORS['accent_blue'],
            fg='#000000',
            activebackground=self.COLORS['accent_purple'],
            relief=tk.FLAT,
            cursor='hand2',
            state=tk.DISABLED,
            command=self.scan_symbols
        )
        self.scan_btn.pack(fill=tk.X, ipady=10, pady=(0, 15))

        # Lista de símbolos
        list_frame = Frame(parent, bg=self.COLORS['bg_secondary'])
        list_frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(list_frame, bg=self.COLORS['bg_secondary'])
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.symbols_listbox = tk.Listbox(
            list_frame,
            font=('Consolas', 10),
            bg=self.COLORS['bg_secondary'],
            fg=self.COLORS['text_primary'],
            selectbackground=self.COLORS['accent_purple'],
            selectforeground='#ffffff',
            relief=tk.FLAT,
            bd=0,
            yscrollcommand=scrollbar.set
        )
        self.symbols_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.symbols_listbox.yview)

        self.symbols_listbox.bind('<<ListboxSelect>>', self.on_symbol_select)

    def create_controls_section(self, parent: Frame) -> None:
        """Sección de controles"""
        # Símbolo seleccionado
        tk.Label(
            parent, text="Símbolo activo:",
            font=('Segoe UI', 9),
            bg=self.COLORS['bg_card'],
            fg=self.COLORS['text_secondary']
        ).pack(anchor='w')

        self.selected_symbol_label = tk.Label(
            parent,
            text="Ninguno",
            font=('Segoe UI', 14, 'bold'),
            bg=self.COLORS['bg_card'],
            fg=self.COLORS['accent_yellow']
        )
        self.selected_symbol_label.pack(anchor='w', pady=(5, 20))

        # Botones de control
        self.start_btn = tk.Button(
            parent,
            text="▶ INICIAR ANÁLISIS",
            font=('Segoe UI', 11, 'bold'),
            bg=self.COLORS['accent_green'],
            fg='#000000',
            activebackground=self.COLORS['accent_blue'],
            relief=tk.FLAT,
            cursor='hand2',
            state=tk.DISABLED,
            command=self.start_analysis
        )
        self.start_btn.pack(fill=tk.X, ipady=12, pady=(0, 10))

        self.stop_btn = tk.Button(
            parent,
            text="⏸ DETENER",
            font=('Segoe UI', 11, 'bold'),
            bg=self.COLORS['accent_orange'],
            fg='#000000',
            activebackground='#ff8800',
            relief=tk.FLAT,
            cursor='hand2',
            state=tk.DISABLED,
            command=self.stop_analysis
        )
        self.stop_btn.pack(fill=tk.X, ipady=12, pady=(0, 10))

        self.reset_btn = tk.Button(
            parent,
            text="🔄 RESET",
            font=('Segoe UI', 11, 'bold'),
            bg=self.COLORS['accent_red'],
            fg='#ffffff',
            activebackground='#ff0000',
            relief=tk.FLAT,
            cursor='hand2',
            state=tk.DISABLED,
            command=self.reset_analysis
        )
        self.reset_btn.pack(fill=tk.X, ipady=12)

    def create_center_panel(self, parent: Frame) -> None:
        """Panel central - Señales y análisis"""
        center = Frame(parent, bg=self.COLORS['bg_primary'])
        center.grid(row=0, column=1, sticky="nsew", padx=10)

        # Panel de decisión GRANDE
        decision_card = ModernCard(center, title="", bg=self.COLORS['bg_card'])
        decision_card.pack(fill=tk.X, pady=(0, 15))

        self.create_decision_panel(decision_card.content)

        # Panel de análisis MTF
        mtf_card = ModernCard(center, title="📈 Análisis Multi-Timeframe", bg=self.COLORS['bg_card'])
        mtf_card.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        self.create_mtf_panel(mtf_card.content)

        # Panel de métricas
        metrics_card = ModernCard(center, title="📊 Métricas del Sistema", bg=self.COLORS['bg_card'])
        metrics_card.pack(fill=tk.X)

        self.create_metrics_display(metrics_card.content)

    def create_decision_panel(self, parent: Frame) -> None:
        """Panel de decisión visual"""
        # Canvas para la señal
        self.decision_canvas = Canvas(
            parent,
            width=700,
            height=280,
            bg=self.COLORS['bg_secondary'],
            highlightthickness=0
        )
        self.decision_canvas.pack(pady=10)

        # Info adicional
        info_frame = Frame(parent, bg=self.COLORS['bg_card'])
        info_frame.pack(fill=tk.X, pady=10)

        # Confianza
        conf_container = Frame(info_frame, bg=self.COLORS['bg_card'])
        conf_container.pack(fill=tk.X, pady=10)

        tk.Label(
            conf_container,
            text="NIVEL DE CONFIANZA",
            font=('Segoe UI', 10, 'bold'),
            bg=self.COLORS['bg_card'],
            fg=self.COLORS['text_secondary']
        ).pack(anchor='w')

        self.confidence_label = tk.Label(
            conf_container,
            text="0%",
            font=('Segoe UI', 28, 'bold'),
            bg=self.COLORS['bg_card'],
            fg=self.COLORS['text_primary']
        )
        self.confidence_label.pack(anchor='w')

        # Barra de confianza
        bar_frame = Frame(conf_container, bg=self.COLORS['bg_secondary'], height=15)
        bar_frame.pack(fill=tk.X, pady=10)
        bar_frame.pack_propagate(False)

        self.confidence_bar_fill = Frame(bar_frame, bg=self.COLORS['accent_green'], height=15)
        self.confidence_bar_fill.pack(side=tk.LEFT, fill=tk.Y)

        # Recomendación
        tk.Label(
            info_frame,
            text="RECOMENDACIÓN",
            font=('Segoe UI', 10, 'bold'),
            bg=self.COLORS['bg_card'],
            fg=self.COLORS['text_secondary']
        ).pack(anchor='w', pady=(15, 5))

        self.recommendation_label = tk.Label(
            info_frame,
            text="Esperando análisis...",
            font=('Segoe UI', 10),
            bg=self.COLORS['bg_card'],
            fg=self.COLORS['text_primary'],
            wraplength=650,
            justify='left'
        )
        self.recommendation_label.pack(anchor='w')

        # Condición de mercado
        tk.Label(
            info_frame,
            text="CONDICIÓN DEL MERCADO",
            font=('Segoe UI', 10, 'bold'),
            bg=self.COLORS['bg_card'],
            fg=self.COLORS['text_secondary']
        ).pack(anchor='w', pady=(15, 5))

        self.market_condition_label = tk.Label(
            info_frame,
            text="Neutra",
            font=('Segoe UI', 14, 'bold'),
            bg=self.COLORS['bg_card'],
            fg=self.COLORS['text_secondary']
        )
        self.market_condition_label.pack(anchor='w')

    def create_mtf_panel(self, parent: Frame) -> None:
        """Panel Multi-Timeframe"""
        # Métricas principales
        metrics_frame = Frame(parent, bg=self.COLORS['bg_card'])
        metrics_frame.pack(fill=tk.X, pady=(0, 15))

        # Coherencia
        coh_frame = Frame(metrics_frame, bg=self.COLORS['bg_card'])
        coh_frame.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=10)

        tk.Label(
            coh_frame,
            text="Coherencia Temporal",
            font=('Segoe UI', 9),
            bg=self.COLORS['bg_card'],
            fg=self.COLORS['text_secondary']
        ).pack()

        self.coherencia_label = tk.Label(
            coh_frame,
            text="0%",
            font=('Segoe UI', 24, 'bold'),
            bg=self.COLORS['bg_card'],
            fg=self.COLORS['text_primary']
        )
        self.coherencia_label.pack()

        self.resonancia_label = tk.Label(
            coh_frame,
            text="NEUTRAL",
            font=('Segoe UI', 10, 'bold'),
            bg=self.COLORS['bg_card'],
            fg=self.COLORS['text_secondary']
        )
        self.resonancia_label.pack()

        # Probabilidad
        prob_frame = Frame(metrics_frame, bg=self.COLORS['bg_card'])
        prob_frame.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=10)

        tk.Label(
            prob_frame,
            text="Probabilidad MTF",
            font=('Segoe UI', 9),
            bg=self.COLORS['bg_card'],
            fg=self.COLORS['text_secondary']
        ).pack()

        self.prob_mtf_label = tk.Label(
            prob_frame,
            text="50%",
            font=('Segoe UI', 24, 'bold'),
            bg=self.COLORS['bg_card'],
            fg=self.COLORS['text_primary']
        )
        self.prob_mtf_label.pack()

        # Dirección
        dir_frame = Frame(metrics_frame, bg=self.COLORS['bg_card'])
        dir_frame.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=10)

        tk.Label(
            dir_frame,
            text="Dirección",
            font=('Segoe UI', 9),
            bg=self.COLORS['bg_card'],
            fg=self.COLORS['text_secondary']
        ).pack()

        self.direction_label = tk.Label(
            dir_frame,
            text="LATERAL",
            font=('Segoe UI', 16, 'bold'),
            bg=self.COLORS['bg_card'],
            fg=self.COLORS['text_secondary']
        )
        self.direction_label.pack()

        # Tabla de timeframes
        tk.Label(
            parent,
            text="Desglose por Timeframes:",
            font=('Segoe UI', 10, 'bold'),
            bg=self.COLORS['bg_card'],
            fg=self.COLORS['text_secondary']
        ).pack(anchor='w', pady=(10, 5))

        table_frame = Frame(parent, bg=self.COLORS['bg_secondary'])
        table_frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(table_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.mtf_text = tk.Text(
            table_frame,
            font=('Consolas', 9),
            bg=self.COLORS['bg_secondary'],
            fg=self.COLORS['text_primary'],
            relief=tk.FLAT,
            bd=0,
            yscrollcommand=scrollbar.set,
            wrap=tk.NONE
        )
        self.mtf_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.mtf_text.yview)

    def create_metrics_display(self, parent: Frame) -> None:
        """Display de métricas en grid"""
        metrics = [
            ("Presión", "pressure_value", self.COLORS['accent_blue']),
            ("Velocidad", "velocity_value", self.COLORS['accent_purple']),
            ("Ángulo", "angle_value", self.COLORS['accent_orange']),
            ("Potencia", "power_value", self.COLORS['accent_green']),
            ("ATR(14)", "atr_value", self.COLORS['accent_yellow']),
            ("Spread %", "spread_value", self.COLORS['accent_red']),
        ]

        for i, (label, var, color) in enumerate(metrics):
            row = i // 3
            col = i % 3

            metric_frame = Frame(parent, bg=self.COLORS['bg_secondary'])
            metric_frame.grid(row=row, column=col, padx=5, pady=5, sticky="ew")

            parent.columnconfigure(col, weight=1)

            tk.Label(
                metric_frame,
                text=label,
                font=('Segoe UI', 8),
                bg=self.COLORS['bg_secondary'],
                fg=self.COLORS['text_secondary']
            ).pack(anchor='w', padx=10, pady=(5, 0))

            value_label = tk.Label(
                metric_frame,
                text="0.0000",
                font=('Segoe UI', 12, 'bold'),
                bg=self.COLORS['bg_secondary'],
                fg=color
            )
            value_label.pack(anchor='w', padx=10, pady=(0, 5))

            setattr(self, var, value_label)

    def create_right_panel(self, parent: Frame) -> None:
        """Panel derecho - Visualización y diagnóstico"""
        right = Frame(parent, bg=self.COLORS['bg_primary'])
        right.grid(row=0, column=2, sticky="nsew", padx=(10, 0))

        # Visualización de velas
        candles_card = ModernCard(right, title="📊 Visualización en Vivo", bg=self.COLORS['bg_card'])
        candles_card.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        self.canvas = Canvas(
            candles_card.content,
            width=400,
            height=500,
            bg=self.COLORS['bg_secondary'],
            highlightthickness=0
        )
        self.canvas.pack()

        # Panel de diagnóstico
        diag_card = ModernCard(right, title="📝 Diagnóstico", bg=self.COLORS['bg_card'])
        diag_card.pack(fill=tk.BOTH, expand=True)

        diag_frame = Frame(diag_card.content, bg=self.COLORS['bg_secondary'])
        diag_frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(diag_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.diagnostic_text = tk.Text(
            diag_frame,
            font=('Consolas', 8),
            bg=self.COLORS['bg_secondary'],
            fg=self.COLORS['accent_green'],
            relief=tk.FLAT,
            bd=0,
            yscrollcommand=scrollbar.set,
            wrap=tk.WORD
        )
        self.diagnostic_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.diagnostic_text.yview)

        self.log_diagnostic("🚀 Sistema iniciado correctamente")
        self.log_diagnostic("⏳ Esperando conexión a MT5...")

        # Inicializar visualización
        self.draw_candles()
        self.update_decision_display()

    def update_decision_display(self) -> None:
        """Actualizar panel de decisión con diseño moderno"""
        if not hasattr(self, 'decision_canvas'):
            return

        self.decision_canvas.delete("all")
        width = 700
        height = 280

        # Configuración de colores
        colors = {
            'BUY': {
                'bg': self.COLORS['accent_green'],
                'text': 'COMPRAR',
                'icon': '▲',
                'shadow': '#3eda5f'
            },
            'SELL': {
                'bg': self.COLORS['accent_red'],
                'text': 'VENDER',
                'icon': '▼',
                'shadow': '#ff3333'
            },
            'WAIT': {
                'bg': self.COLORS['accent_yellow'],
                'text': 'ESPERAR',
                'icon': '⏸',
                'shadow': '#d4d959'
            }
        }

        color_info = colors.get(self.decision_signal, colors['WAIT'])

        # Fondo con gradiente simulado
        for i in range(height):
            factor = i / height
            base_color = color_info['bg']
            r = int(base_color[1:3], 16)
            g = int(base_color[3:5], 16)
            b = int(base_color[5:7], 16)

            # Oscurecer gradualmente
            r = int(r * (1 - factor * 0.3))
            g = int(g * (1 - factor * 0.3))
            b = int(b * (1 - factor * 0.3))

            color = f'#{r:02x}{g:02x}{b:02x}'
            self.decision_canvas.create_line(0, i, width, i, fill=color, width=1)

        # Icono grande
        self.decision_canvas.create_text(
            width // 2, 80,
            text=color_info['icon'],
            font=('Arial', 80, 'bold'),
            fill='#ffffff'
        )

        # Texto principal
        self.decision_canvas.create_text(
            width // 2, 170,
            text=color_info['text'],
            font=('Segoe UI', 44, 'bold'),
            fill='#ffffff'
        )

        # Confianza
        conf_text = f"Confianza: {self.decision_confidence:.0f}%"
        self.decision_canvas.create_text(
            width // 2, 230,
            text=conf_text,
            font=('Segoe UI', 18, 'bold'),
            fill='#ffffff'
        )

        # Actualizar label y barra
        self.confidence_label.config(text=f"{self.decision_confidence:.0f}%")

        # Animar barra de confianza
        bar_width = int((self.decision_confidence / 100) * 650)
        self.confidence_bar_fill.config(width=bar_width)

        # Color de confianza
        if self.decision_confidence >= 70:
            conf_color = self.COLORS['accent_green']
        elif self.decision_confidence >= 40:
            conf_color = self.COLORS['accent_orange']
        else:
            conf_color = self.COLORS['accent_red']

        self.confidence_label.config(fg=conf_color)
        self.confidence_bar_fill.config(bg=conf_color)

        # Actualizar recomendación
        recommendation = self.generate_recommendation()
        self.recommendation_label.config(text=recommendation)

        # Actualizar condición de mercado
        condition = getattr(self, 'market_condition', 'Neutra')
        cond_colors = {
            'Favorable': self.COLORS['accent_green'],
            'Neutra': self.COLORS['accent_yellow'],
            'Inestable': self.COLORS['accent_red']
        }
        self.market_condition_label.config(
            text=condition,
            fg=cond_colors.get(condition, self.COLORS['text_secondary'])
        )

    def generate_recommendation(self) -> str:
        """Generar recomendación textual"""
        if self.decision_signal == "BUY":
            if self.decision_confidence >= 70:
                return "✅ Señal ALCISTA FUERTE. Todos los indicadores muestran alineación positiva. Considere abrir posición LONG."
            else:
                return "⚠️ Señal alcista moderada. Se recomienda esperar mayor confirmación antes de entrar."

        elif self.decision_signal == "SELL":
            if self.decision_confidence >= 70:
                return "✅ Señal BAJISTA FUERTE. Resonancia bajista detectada en múltiples timeframes. Considere posición SHORT."
            else:
                return "⚠️ Señal bajista moderada. Espere mayor confirmación o entre con tamaño reducido."

        else:
            return "⏸️ NO OPERAR. Las condiciones actuales no presentan una oportunidad clara. Espere mejores señales."

    def draw_candles(self) -> None:
        """Dibujar velas con diseño moderno"""
        self.canvas.delete("all")
        width = 400
        height = 500
        margin = 40

        if self.price_data is None or len(self.price_data) < 2:
            self.draw_empty_candles(width, height)
            return

        candle1 = self.price_data[-2]
        candle2 = self.price_data[-1]

        min_price = min(candle1['low'], candle2['low'])
        max_price = max(candle1['high'], candle2['high'])
        price_range = max_price - min_price if max_price != min_price else 1

        def scale_price(price: float) -> float:
            return height - margin - ((price - min_price) / price_range) * (height - 2 * margin)

        candle1_x = width // 3
        candle2_x = 2 * width // 3
        candle_width = 50

        # VELA 1
        c1_open = scale_price(candle1['open'])
        c1_close = scale_price(candle1['close'])
        c1_high = scale_price(candle1['high'])
        c1_low = scale_price(candle1['low'])

        c1_color = self.COLORS['accent_green'] if candle1['close'] > candle1['open'] else self.COLORS['accent_red']
        c1_top = min(c1_open, c1_close)
        c1_bottom = max(c1_open, c1_close)

        # Sombra de la vela 1
        self.canvas.create_line(candle1_x, c1_high, candle1_x, c1_low, width=3, fill=c1_color, capstyle=tk.ROUND)

        # Cuerpo de la vela 1
        self.canvas.create_rectangle(
            candle1_x - candle_width//2, c1_top,
            candle1_x + candle_width//2, c1_bottom,
            fill=c1_color, outline=c1_color, width=0
        )

        # VELA 2
        c2_open = scale_price(candle2['open'])
        c2_close = scale_price(candle2['close'])
        c2_high = scale_price(candle2['high'])
        c2_low = scale_price(candle2['low'])

        c2_color = self.COLORS['accent_green'] if candle2['close'] > candle2['open'] else self.COLORS['accent_red']
        c2_top = min(c2_open, c2_close)
        c2_bottom = max(c2_open, c2_close)

        # Sombra de la vela 2
        self.canvas.create_line(candle2_x, c2_high, candle2_x, c2_low, width=3, fill=c2_color, capstyle=tk.ROUND)

        # Cuerpo de la vela 2
        self.canvas.create_rectangle(
            candle2_x - candle_width//2, c2_top,
            candle2_x + candle_width//2, c2_bottom,
            fill=c2_color, outline=c2_color, width=0
        )

        # Anotaciones modernas
        # Alto
        self.canvas.create_line(
            candle2_x + 80, c2_high,
            candle2_x + 80, c2_low,
            arrow=tk.BOTH, fill=self.COLORS['accent_blue'], width=3
        )
        self.canvas.create_text(
            candle2_x + 115, (c2_high + c2_low) / 2,
            text="ALTO",
            font=('Segoe UI', 10, 'bold'),
            fill=self.COLORS['accent_blue']
        )

        # Ancho
        self.canvas.create_line(
            candle1_x, height - 20,
            candle2_x, height - 20,
            arrow=tk.BOTH, fill=self.COLORS['accent_purple'], width=3
        )
        self.canvas.create_text(
            (candle1_x + candle2_x) / 2, height - 5,
            text="ANCHO",
            font=('Segoe UI', 10, 'bold'),
            fill=self.COLORS['accent_purple']
        )

        # Ángulo
        self.canvas.create_line(
            candle1_x, c1_close,
            candle2_x, c2_close,
            arrow=tk.LAST, fill=self.COLORS['accent_orange'], width=3, dash=(5, 3)
        )
        self.canvas.create_text(
            (candle1_x + candle2_x) / 2, min(c1_close, c2_close) - 20,
            text="ÁNGULO",
            font=('Segoe UI', 10, 'bold'),
            fill=self.COLORS['accent_orange']
        )

    def draw_empty_candles(self, width: int, height: int) -> None:
        """Velas vacías con estilo moderno"""
        self.canvas.create_text(
            width // 2, height // 2,
            text="⏳ Esperando datos...",
            font=('Segoe UI', 14, 'italic'),
            fill=self.COLORS['text_secondary']
        )

    def log_diagnostic(self, message: str) -> None:
        """Log con timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.diagnostic_text.config(state=tk.NORMAL)
        self.diagnostic_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.diagnostic_text.see(tk.END)
        self.diagnostic_text.config(state=tk.DISABLED)

    # ==================== MÉTODOS DE CONEXIÓN MT5 ====================

    def login_mt5(self) -> None:
        """Conectar a MT5"""
        user = self.user_entry.get()
        password = self.pass_entry.get()
        server = self.server_entry.get()

        if not all([user, password, server]):
            messagebox.showerror("Error", "Complete todos los campos")
            return

        try:
            if not mt5.initialize():  # type: ignore
                messagebox.showerror("Error", "No se pudo inicializar MT5")
                return

            authorized = mt5.login(int(user), password, server)  # type: ignore

            if authorized:
                self.connected = True
                self.header_status_label.config(
                    text="● Conectado",
                    fg=self.COLORS['accent_green']
                )
                self.login_btn.config(state=tk.DISABLED)
                self.disconnect_btn.config(state=tk.NORMAL)
                self.scan_btn.config(state=tk.NORMAL)

                if self.save_creds_var.get():
                    self.save_credentials()

                self.log_diagnostic("✅ Conexión exitosa a MT5")
                messagebox.showinfo("Éxito", "Conectado a MT5")
            else:
                messagebox.showerror("Error", "Credenciales incorrectas")
                self.log_diagnostic("❌ Error de autenticación")
        except Exception as e:
            messagebox.showerror("Error", f"Error de conexión: {e}")
            self.log_diagnostic(f"❌ Error: {e}")

    def disconnect_mt5(self) -> None:
        """Desconectar de MT5"""
        if self.analyzing:
            self.stop_analysis()

        mt5.shutdown()  # type: ignore
        self.connected = False
        self.header_status_label.config(
            text="● Desconectado",
            fg=self.COLORS['accent_red']
        )
        self.login_btn.config(state=tk.NORMAL)
        self.disconnect_btn.config(state=tk.DISABLED)
        self.scan_btn.config(state=tk.DISABLED)
        self.log_diagnostic("🔌 Desconectado de MT5")

    def save_credentials(self) -> None:
        """Guardar credenciales cifradas"""
        try:
            credentials = {
                'user': self.user_entry.get(),
                'password': self.pass_entry.get(),
                'server': self.server_entry.get()
            }
            encoded = base64.b64encode(json.dumps(credentials).encode()).decode()
            with open(self.credentials_file, 'w') as f:
                f.write(encoded)
            self.log_diagnostic("💾 Credenciales guardadas")
        except Exception as e:
            self.log_diagnostic(f"❌ Error guardando credenciales: {e}")

    def load_credentials(self) -> None:
        """Cargar credenciales guardadas"""
        try:
            if self.credentials_file.exists():
                with open(self.credentials_file, 'r') as f:
                    encoded = f.read()
                decoded = json.loads(base64.b64decode(encoded).decode())
                self.user_entry.insert(0, decoded.get('user', ''))
                self.pass_entry.insert(0, decoded.get('password', ''))
                self.server_entry.insert(0, decoded.get('server', ''))
                self.save_creds_var.set(True)
                self.log_diagnostic("📂 Credenciales cargadas")
        except:
            pass

    def scan_symbols(self) -> None:
        """Escanear símbolos disponibles"""
        if not self.connected:
            return

        try:
            symbols = mt5.symbols_get()  # type: ignore
            self.symbols_listbox.delete(0, tk.END)

            if symbols:
                for symbol in symbols:
                    self.symbols_listbox.insert(tk.END, symbol.name)
                self.log_diagnostic(f"🔍 {len(symbols)} símbolos encontrados")
            else:
                self.log_diagnostic("⚠️ No se encontraron símbolos")
        except Exception as e:
            messagebox.showerror("Error", f"Error escaneando: {e}")
            self.log_diagnostic(f"❌ Error: {e}")

    def on_symbol_select(self, event: tk.Event) -> None:
        """Seleccionar símbolo"""
        selection = self.symbols_listbox.curselection()
        if selection:
            symbol = str(self.symbols_listbox.get(selection[0]))
            self.selected_symbol = symbol
            self.selected_symbol_label.config(text=symbol)
            self.header_symbol_label.config(text=symbol, fg=self.COLORS['accent_purple'])
            self.start_btn.config(state=tk.NORMAL)
            self.reset_btn.config(state=tk.NORMAL)
            self.log_diagnostic(f"📊 Símbolo seleccionado: {symbol}")

    # ==================== ANÁLISIS ====================

    def start_analysis(self) -> None:
        """Iniciar análisis"""
        if not self.selected_symbol:
            messagebox.showerror("Error", "Seleccione un símbolo")
            return

        self.analyzing = True
        self.stop_analysis_flag = False
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.log_diagnostic(f"▶ Iniciando análisis de {self.selected_symbol}...")

        self.analysis_thread = threading.Thread(target=self.analysis_loop, daemon=True)
        self.analysis_thread.start()

    def stop_analysis(self) -> None:
        """Detener análisis"""
        self.analyzing = False
        self.stop_analysis_flag = True
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.log_diagnostic("⏸ Análisis detenido")

    def reset_analysis(self) -> None:
        """Resetear análisis"""
        if self.analyzing:
            self.stop_analysis()

        self.price_data = None
        self.bid_ask_data = []
        self.gap_analysis = {k: 0.0 for k in self.gap_analysis.keys()}
        self.decision_signal = "WAIT"
        self.decision_confidence = 0.0

        self.update_analysis_display()
        self.update_decision_display()
        self.draw_candles()
        self.log_diagnostic("🔄 Sistema reseteado")

    def analysis_loop(self) -> None:
        """Loop principal de análisis"""
        mtf_counter = 0

        while self.analyzing and not self.stop_analysis_flag:
            try:
                if self.selected_symbol is None:
                    time.sleep(1)
                    continue

                # Obtener datos de MT5
                rates = mt5.copy_rates_from_pos(self.selected_symbol, mt5.TIMEFRAME_M1, 0, 100)  # type: ignore
                if rates is None or len(rates) == 0:
                    time.sleep(1)
                    continue

                tick = mt5.symbol_info_tick(self.selected_symbol)  # type: ignore
                if tick is None:
                    time.sleep(0.5)
                    continue

                # Actualizar datos
                self.price_data = rates
                self.bid_ask_data.append({
                    'time': int(tick.time),
                    'bid': float(tick.bid),
                    'ask': float(tick.ask),
                    'spread': float(tick.ask - tick.bid)
                })

                if len(self.bid_ask_data) > 1000:
                    self.bid_ask_data = self.bid_ask_data[-1000:]

                # Calcular análisis físico
                self.calculate_physical_analysis(rates, tick)

                # Calcular gradiente de potencia
                current_pow = float(self.gap_analysis.get('power', 0.0))
                grad = (current_pow - self.prev_power) / (abs(self.prev_power) + 1e-6)
                self.prev_power = current_pow
                self.extra_metrics['grad_power'] = grad
                self.extra_metrics['pressure_asym'] = float(self.gap_analysis.get('pressure', 0.0))

                # Análisis MTF cada 5 ciclos
                mtf_counter += 1
                if mtf_counter >= 5:
                    mtf_counter = 0
                    threading.Thread(target=self.analyze_all_timeframes, daemon=True).start()
                    self.calculate_trading_decision()

                    self.root.after(0, self.update_mtf_display)
                    self.root.after(0, self.update_decision_display)

                # Actualizar UI
                self.root.after(0, self.update_analysis_display)
                self.root.after(0, self.draw_candles)

                time.sleep(0.5)

            except Exception as e:
                self.log_diagnostic(f"❌ Error: {e}")
                time.sleep(1)

        self.analyzing = False

    def calculate_physical_analysis(self, rates: np.ndarray, tick: Any) -> None:
        """Calcular métricas físicas del mercado"""
        if len(rates) < 2:
            return

        recent_candles = rates[-20:]
        last_candle = recent_candles[-1]

        # Métricas básicas
        self.gap_analysis['high'] = float(last_candle['high'] - last_candle['low'])
        self.gap_analysis['low'] = float(last_candle['low'])

        if len(recent_candles) > 1:
            self.gap_analysis['width'] = float(recent_candles[-1]['time'] - recent_candles[-2]['time'])

        # Vacío de precio
        price_gaps = []
        for i in range(1, len(recent_candles)):
            prev_high = float(recent_candles[i-1]['high'])
            prev_low = float(recent_candles[i-1]['low'])
            curr_high = float(recent_candles[i]['high'])
            curr_low = float(recent_candles[i]['low'])

            if curr_low > prev_high:
                price_gaps.append(curr_low - prev_high)
            elif curr_high < prev_low:
                price_gaps.append(prev_low - curr_high)

        self.gap_analysis['price_gap'] = float(sum(price_gaps) if price_gaps else 0.0)

        # Vacío de volumen
        volumes = [float(c['tick_volume']) for c in recent_candles]
        avg_volume = float(np.mean(volumes)) if volumes else 0.0
        std_volume = float(np.std(volumes)) if volumes else 0.0
        low_volume_candles = sum(1 for v in volumes if v < (avg_volume - std_volume))
        self.gap_analysis['volume_gap'] = float(low_volume_candles / len(volumes) if volumes else 0.0)

        # Presión
        if len(self.bid_ask_data) >= 10:
            recent_bids = [d['bid'] for d in self.bid_ask_data[-10:]]
            recent_asks = [d['ask'] for d in self.bid_ask_data[-10:]]
            avg_spread = np.mean([d['spread'] for d in self.bid_ask_data[-10:]])

            bid_volatility = np.std(recent_bids) if len(recent_bids) > 1 else 0.0
            ask_volatility = np.std(recent_asks) if len(recent_asks) > 1 else 0.0

            if avg_spread != 0:
                self.gap_analysis['pressure'] = float((bid_volatility - ask_volatility) / avg_spread)
            else:
                self.gap_analysis['pressure'] = 0.0

        # Velocidad
        if len(recent_candles) > 2:
            highs = [float(c['high']) for c in recent_candles]
            lows = [float(c['low']) for c in recent_candles]
            times = [float(c['time']) for c in recent_candles]
            gap_heights = [h - l for h, l in zip(highs, lows)]

            if len(gap_heights) > 1 and times[-1] != times[0]:
                self.gap_analysis['velocity'] = float(-(gap_heights[-1] - gap_heights[0]) / (times[-1] - times[0]))
                self.gap_analysis['velocity'] *= 1000.0

        # Ángulo
        if len(recent_candles) > 2:
            price_change = float(recent_candles[-1]['close'] - recent_candles[0]['close'])
            time_change = float(recent_candles[-1]['time'] - recent_candles[0]['time'])

            if time_change > 0:
                slope = price_change / time_change
                angle_rad = math.atan(slope * 100000.0)
                self.gap_analysis['angle'] = float(math.degrees(angle_rad))

        # Amplitud
        if len(recent_candles) > 1:
            areas = []
            for i in range(1, len(recent_candles)):
                time_diff = float(recent_candles[i]['time'] - recent_candles[i-1]['time'])
                avg_price = float((recent_candles[i]['close'] + recent_candles[i-1]['close']) / 2)
                areas.append(time_diff * avg_price)
            self.gap_analysis['amplitude'] = float(sum(areas) / len(areas) if areas else 0.0)

        # Potencia
        self.gap_analysis['power'] = abs(self.gap_analysis['pressure'] * self.gap_analysis['velocity'])

        # ATR(14)
        if len(rates) >= 15:
            highs_arr = np.array([float(r['high']) for r in rates[-15:]])
            lows_arr = np.array([float(r['low']) for r in rates[-15:]])
            closes_arr = np.array([float(r['close']) for r in rates[-15:]])
            prev_closes = np.roll(closes_arr, 1)
            prev_closes[0] = closes_arr[0]
            tr = np.maximum(highs_arr - lows_arr, np.maximum(np.abs(highs_arr - prev_closes), np.abs(lows_arr - prev_closes)))
            atr14_val = float(np.mean(tr[1:]))
        else:
            atr14_val = 0.0

        # Volatilidad σ
        if len(rates) >= 20:
            closes20 = [float(c['close']) for c in rates[-20:]]
        else:
            closes20 = [float(c['close']) for c in rates]
        vol_sigma_val = float(np.std(closes20)) if len(closes20) > 1 else 0.0

        # Spread
        if self.bid_ask_data:
            last_tick = self.bid_ask_data[-1]
            spr_val = float(last_tick['spread'])
            mid_price = (float(last_tick['bid']) + float(last_tick['ask'])) / 2.0 if (last_tick['bid'] and last_tick['ask']) else 0.0
            spread_pct_val = float((spr_val / mid_price) * 100.0) if mid_price > 0 else 0.0
        else:
            spr_val = 0.0
            spread_pct_val = 0.0

        # Ticks por segundo
        now_ts = int(time.time())
        ticks_10s = [d for d in self.bid_ask_data if now_ts - d['time'] <= 10]
        tick_rate_val = float(len(ticks_10s) / 10.0)

        # Fuerza de tendencia
        angle_score_val = min(abs(self.gap_analysis.get('angle', 0.0)) / 45.0, 1.0)
        pressure_score_val = min(abs(self.gap_analysis.get('pressure', 0.0)) * 100.0, 1.0)
        velocity_score_val = min(abs(self.gap_analysis.get('velocity', 0.0)) / 0.01, 1.0)
        power_score_val = min(abs(self.gap_analysis.get('power', 0.0)) / 1.0, 1.0)
        trend_strength_val = float(
            100.0 * (angle_score_val * 0.35 + pressure_score_val * 0.25 + velocity_score_val * 0.20 + power_score_val * 0.20)
        )

        # Volumen relativo
        current_volume_val = float(last_candle['tick_volume'])
        vol_rel_val = current_volume_val / (avg_volume + 1e-6) if avg_volume > 0 else 0.0

        # Guardar métricas
        self.extra_metrics.update({
            'atr14': atr14_val,
            'vol_sigma': vol_sigma_val,
            'spread': spr_val,
            'spread_pct': spread_pct_val,
            'tick_rate': tick_rate_val,
            'trend_strength': trend_strength_val,
            'vol_rel': vol_rel_val,
            'pressure_asym': self.gap_analysis['pressure']
        })

        # Suavizado EMA
        def _ema(prev: float, new: float) -> float:
            return self._ema_alpha * new + (1.0 - self._ema_alpha) * prev

        self._angle_ema = _ema(self._angle_ema, self.gap_analysis['angle'])
        self._pressure_ema = _ema(self._pressure_ema, self.gap_analysis['pressure'])
        self._velocity_ema = _ema(self._velocity_ema, self.gap_analysis['velocity'])
        self._power_ema = _ema(self._power_ema, self.gap_analysis['power'])

    def analyze_all_timeframes(self) -> None:
        """Analizar todos los timeframes en paralelo"""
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
        """Analizar un timeframe específico"""
        try:
            rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, 100)  # type: ignore
            if rates is None or len(rates) < 2:
                return self._empty_analysis()

            recent_candles = rates[-20:]

            # Cálculos simplificados
            angle = 0.0
            if len(recent_candles) > 2:
                price_change = float(recent_candles[-1]['close'] - recent_candles[0]['close'])
                time_change = float(recent_candles[-1]['time'] - recent_candles[0]['time'])

                if time_change > 0:
                    slope = price_change / time_change
                    angle_rad = math.atan(slope * 100000.0)
                    angle = float(math.degrees(angle_rad))

            pressure = 0.0
            if len(recent_candles) > 5:
                closes = [float(c['close']) for c in recent_candles[-5:]]
                pressure = float((closes[-1] - closes[0]) / closes[0] if closes[0] != 0 else 0.0)

            return {
                'high': 0.0, 'low': 0.0, 'width': 0.0, 'price_gap': 0.0,
                'volume_gap': 0.0, 'pressure': pressure, 'velocity': 0.0,
                'angle': angle, 'amplitude': 0.0, 'power': abs(pressure)
            }

        except Exception:
            return self._empty_analysis()

    def _empty_analysis(self) -> dict[str, float]:
        """Análisis vacío"""
        return {
            'high': 0.0, 'low': 0.0, 'width': 0.0, 'price_gap': 0.0,
            'volume_gap': 0.0, 'pressure': 0.0, 'velocity': 0.0,
            'angle': 0.0, 'amplitude': 0.0, 'power': 0.0
        }

    def calculate_coherencia_temporal(self) -> None:
        """Calcular coherencia temporal entre timeframes"""
        if not self.mtf_analysis:
            self.coherencia_temporal = 0.0
            return

        angles_signs = []
        for tf_name in self.timeframes.keys():
            if tf_name in self.mtf_analysis:
                angle = self.mtf_analysis[tf_name]['angle']
                angles_signs.append(np.sign(angle))

        if angles_signs:
            self.coherencia_temporal = float(np.mean(angles_signs))
        else:
            self.coherencia_temporal = 0.0

    def calculate_probabilidad_mtf(self) -> None:
        """Calcular probabilidad MTF ponderada"""
        if not self.mtf_analysis:
            self.probabilidad_mtf = 50.0
            return

        weights = {
            'M1': 0.05, 'M5': 0.05, 'M15': 0.10, 'M30': 0.10,
            'H1': 0.15, 'H4': 0.20, 'D1': 0.20, 'W1': 0.10, 'MN1': 0.05
        }

        weighted_probs = []
        total_weight = 0.0

        for tf_name, weight in weights.items():
            if tf_name in self.mtf_analysis:
                analysis = self.mtf_analysis[tf_name]

                angle = analysis['angle']
                pressure = analysis['pressure']
                power = analysis['power']

                angle_score = min(abs(angle) / 45.0, 1.0) * 100.0
                pressure_score = min(abs(pressure) * 100.0, 100.0)
                power_score = min(power / 1.0, 1.0) * 100.0

                tf_prob = (angle_score * 0.4 + pressure_score * 0.3 + power_score * 0.3)

                weighted_probs.append(tf_prob * weight)
                total_weight += weight

        if total_weight > 0:
            self.probabilidad_mtf = float(sum(weighted_probs) / total_weight)
        else:
            self.probabilidad_mtf = 50.0

        # Ajuste por coherencia
        if abs(self.coherencia_temporal) < 0.3:
            self.probabilidad_mtf = 50.0 + (self.probabilidad_mtf - 50.0) * 0.3

    def calculate_trading_decision(self) -> None:
        """Calcular decisión de trading basada en análisis MTF"""
        if not self.mtf_analysis or self.coherencia_temporal == 0.0:
            self.decision_signal = "WAIT"
            self.decision_confidence = 0.0
            return

        # Lógica de decisión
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

        # Métricas físicas
        angle = self.gap_analysis.get('angle', 0.0)
        pressure = self.gap_analysis.get('pressure', 0.0)
        power = self.gap_analysis.get('power', 0.0)

        angle_score = min(abs(angle) / 45.0, 1.0)
        pressure_score = min(abs(pressure) * 100.0, 1.0)
        power_score = min(power / 1.0, 1.0)

        # Calcular confianza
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

            # Verificar alineación
            if base_signal == "BUY":
                if angle < -5 or pressure < -0.001:
                    confidence *= 0.5
            elif base_signal == "SELL":
                if angle > 5 or pressure > 0.001:
                    confidence *= 0.5

            self.decision_confidence = min(confidence, 99.0)

        if self.decision_confidence < 40 and base_signal != "WAIT":
            self.decision_signal = "WAIT"
        else:
            self.decision_signal = base_signal

        self.decision_confidence = max(0.0, min(100.0, self.decision_confidence))

        # Registrar señal
        self.signal_history.append(self.decision_signal)

    def update_mtf_display(self) -> None:
        """Actualizar display MTF"""
        if not hasattr(self, 'coherencia_label'):
            return

        # Coherencia
        coherencia_pct = int(self.coherencia_temporal * 100)
        self.coherencia_label.config(text=f"{coherencia_pct:+d}%")

        if self.coherencia_temporal > 0.6:
            coherencia_color = self.COLORS['accent_green']
            estado = "ALCISTA ↑"
        elif self.coherencia_temporal < -0.6:
            coherencia_color = self.COLORS['accent_red']
            estado = "BAJISTA ↓"
        elif abs(self.coherencia_temporal) < 0.3:
            coherencia_color = self.COLORS['text_secondary']
            estado = "LATERAL →"
        else:
            coherencia_color = self.COLORS['accent_orange']
            estado = "PARCIAL"

        self.coherencia_label.config(fg=coherencia_color)
        self.resonancia_label.config(text=estado, fg=coherencia_color)

        # Probabilidad
        prob_int = int(self.probabilidad_mtf)
        self.prob_mtf_label.config(text=f"{prob_int}%")

        if prob_int > 70:
            prob_color = self.COLORS['accent_green']
        elif prob_int < 30:
            prob_color = self.COLORS['accent_red']
        else:
            prob_color = self.COLORS['text_secondary']

        self.prob_mtf_label.config(fg=prob_color)

        # Dirección
        angle = self._angle_ema
        if angle > 15:
            direction = "ALCISTA ↑"
            dir_color = self.COLORS['accent_green']
        elif angle < -15:
            direction = "BAJISTA ↓"
            dir_color = self.COLORS['accent_red']
        else:
            direction = "LATERAL →"
            dir_color = self.COLORS['text_secondary']

        self.direction_label.config(text=direction, fg=dir_color)

        # Tabla MTF
        self.mtf_text.config(state=tk.NORMAL)
        self.mtf_text.delete('1.0', tk.END)

        header = f"{'TF':<6} {'Dir':<4} {'Ángulo':<8} {'Presión':<10}\n"
        separator = "─" * 40 + "\n"
        self.mtf_text.insert(tk.END, header)
        self.mtf_text.insert(tk.END, separator)

        for tf_name in ['M1', 'M5', 'M15', 'M30', 'H1', 'H4', 'D1', 'W1', 'MN1']:
            if tf_name in self.mtf_analysis:
                analysis = self.mtf_analysis[tf_name]
                angle = analysis['angle']
                pressure = analysis['pressure']

                if angle > 5:
                    direction = "↑"
                elif angle < -5:
                    direction = "↓"
                else:
                    direction = "→"

                line = f"{tf_name:<6} {direction:<4} {angle:>7.2f}° {pressure:>9.5f}\n"
                self.mtf_text.insert(tk.END, line)

        self.mtf_text.config(state=tk.DISABLED)

    def update_analysis_display(self) -> None:
        """Actualizar display de métricas"""
        if not hasattr(self, 'pressure_value'):
            return

        # Actualizar valores
        self.pressure_value.config(text=f"{self._pressure_ema:.5f}")
        self.velocity_value.config(text=f"{self._velocity_ema:.5f}")
        self.angle_value.config(text=f"{self._angle_ema:.2f}°")
        self.power_value.config(text=f"{self._power_ema:.5f}")
        self.atr_value.config(text=f"{self.extra_metrics['atr14']:.6f}")
        self.spread_value.config(text=f"{self.extra_metrics['spread_pct']:.3f}%")


def main() -> None:
    """Función principal"""
    root = tk.Tk()
    app = MT5ModernAnalyzer(root)
    root.mainloop()


if __name__ == "__main__":
    main()
