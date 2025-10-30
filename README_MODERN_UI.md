# 🚀 MT5 Trading Analyzer - Modern Edition

## Interfaz Moderna y Profesional

Esta es la versión completamente renovada del MT5 Trading Analyzer con una interfaz visual moderna, elegante y profesional.

## ✨ Características de la Nueva Interfaz

### 🎨 Diseño Visual
- **Tema Oscuro Profesional**: Colores modernos inspirados en terminales de trading profesionales
- **Gradientes Suaves**: Efectos visuales elegantes en paneles y botones
- **Tarjetas con Estilo**: Cards modernas con sombras y separación clara
- **Tipografía Premium**: Fuentes Segoe UI y Consolas para máxima legibilidad
- **Iconos Modernos**: Emojis y símbolos que mejoran la experiencia visual

### 📊 Componentes Principales

#### 1. **Header Moderno**
- Logo y título prominente
- Status de conexión en tiempo real
- Símbolo activo visible

#### 2. **Panel de Conexión (Izquierda)**
- Formulario de login elegante
- Campos con diseño flat moderno
- Botones con colores vibrantes
- Lista de símbolos con scroll suave

#### 3. **Panel Central de Decisión**
- **Canvas grande y visual** para señales (COMPRAR/VENDER/ESPERAR)
- Colores dinámicos según la señal
- Nivel de confianza con barra animada
- Recomendaciones claras y accionables
- Condición del mercado con indicadores de color

#### 4. **Análisis Multi-Timeframe**
- Métricas principales en tarjetas
- Coherencia temporal visual
- Probabilidad MTF destacada
- Tabla completa de todos los timeframes

#### 5. **Métricas del Sistema**
- Grid moderno con 6 métricas clave
- Colores específicos por métrica
- Actualización en tiempo real

#### 6. **Visualización en Vivo (Derecha)**
- Canvas de velas japonesas modernizado
- Anotaciones con colores vibrantes
- Panel de diagnóstico con scroll
- Log en tiempo real con timestamps

## 🎨 Paleta de Colores

```python
Fondo Principal:      #0f0f1e (Azul oscuro profundo)
Fondo Secundario:     #1e1e2e (Azul grisáceo)
Tarjetas:             #2d2d44 (Púrpura oscuro)

Verde (Compra):       #50fa7b
Rojo (Venta):         #ff5555
Azul (Info):          #8be9fd
Púrpura (Accento):    #bd93f9
Amarillo (Warning):   #f1fa8c
Naranja (Alert):      #ffb86c

Texto Principal:      #f8f8f2
Texto Secundario:     #6272a4
```

## 🚀 Instalación

```bash
# Instalar dependencias
pip install MetaTrader5 numpy pillow

# Ejecutar la aplicación
python mt5_modern_analyzer.py
```

## 📖 Cómo Usar

### 1. Conectar a MT5
1. Ingresa tus credenciales en el panel izquierdo
2. Marca "Guardar credenciales" para uso futuro
3. Haz clic en **🔌 CONECTAR**

### 2. Seleccionar Símbolo
1. Haz clic en **🔍 ESCANEAR SÍMBOLOS**
2. Selecciona un símbolo de la lista (ej: EURUSD)
3. El símbolo aparecerá en el header

### 3. Iniciar Análisis
1. Haz clic en **▶ INICIAR ANÁLISIS**
2. Observa las métricas actualizándose en tiempo real
3. El panel central mostrará señales de trading

### 4. Interpretar Señales

#### 🟢 COMPRAR (Verde)
- Tendencia alcista fuerte detectada
- Múltiples timeframes alineados
- Alta confianza (>70%) = Señal fuerte

#### 🔴 VENDER (Rojo)
- Tendencia bajista fuerte detectada
- Resonancia bajista en MTF
- Alta confianza (>70%) = Señal fuerte

#### 🟡 ESPERAR (Amarillo)
- Mercado lateral o sin claridad
- Baja coherencia temporal
- Esperar mejores condiciones

## 🎯 Panel de Decisión

El panel central grande es el corazón del sistema:

- **Señal Visual**: Color de fondo indica la acción recomendada
- **Icono Grande**: ▲ (compra), ▼ (venta), ⏸ (espera)
- **Nivel de Confianza**: 0-100% con barra animada
  - Verde (>70%): Alta confianza
  - Naranja (40-70%): Moderada
  - Rojo (<40%): Baja
- **Recomendación**: Texto explicativo de la acción
- **Condición del Mercado**:
  - 🟢 Favorable: Buenas condiciones para operar
  - 🟡 Neutra: Condiciones moderadas
  - 🔴 Inestable: Evitar operaciones

## 📊 Métricas Principales

### Análisis Físico del Mercado
- **Presión**: Relación entre volatilidad bid/ask
- **Velocidad**: Tasa de cambio de los gaps
- **Ángulo**: Dirección y pendiente de la tendencia
- **Potencia**: Combinación de presión × velocidad

### Indicadores Técnicos
- **ATR(14)**: Average True Range de 14 períodos
- **Vol. σ**: Volatilidad (desviación estándar)
- **Spread**: Diferencia bid-ask
- **Spread %**: Spread como porcentaje del precio
- **Ticks/s**: Frecuencia de actualizaciones
- **Fuerza Tend.**: Score compuesto de tendencia (0-100)

### Multi-Timeframe
- **Coherencia Temporal**: Alineación entre timeframes (-100% a +100%)
- **Probabilidad MTF**: Score ponderado de todos los TFs
- **Dirección**: ALCISTA ↑ / BAJISTA ↓ / LATERAL →

## 🎨 Mejoras Visuales

### Comparación con Versión Anterior

| Aspecto | Versión Anterior | Nueva Versión |
|---------|------------------|---------------|
| Tema | Claro estándar | Oscuro profesional |
| Colores | Básicos de tkinter | Paleta moderna vibrante |
| Botones | Estándar 3D | Flat moderno |
| Tarjetas | Frames simples | Cards con sombras |
| Tipografía | Sistema | Segoe UI / Consolas |
| Canvas | Básico | Gradientes + animaciones |
| Espaciado | Compacto | Aire y respiración |
| Header | Sin header | Header prominente |

## 🔧 Personalización

### Cambiar Colores

Edita el diccionario `COLORS` en la clase `MT5ModernAnalyzer`:

```python
COLORS = {
    'bg_primary': '#0f0f1e',      # Fondo principal
    'bg_secondary': '#1e1e2e',    # Fondo secundario
    'bg_card': '#2d2d44',         # Tarjetas
    'accent_green': '#50fa7b',    # Verde (compra)
    'accent_red': '#ff5555',      # Rojo (venta)
    # ... más colores
}
```

### Ajustar Tamaños

Modifica los parámetros en `create_modern_ui()`:

```python
self.root.geometry("1800x1000")  # Tamaño de ventana
Canvas(width=700, height=280)    # Tamaño de canvas
```

## 🐛 Solución de Problemas

### La ventana se ve muy grande/pequeña
- Ajusta `self.root.geometry("1800x1000")` en `__init__`
- Valores recomendados: 1600x900 (mínimo) a 1920x1080 (óptimo)

### Los colores no se ven bien
- Verifica que tu monitor soporte colores RGB completos
- Ajusta brillo/contraste del monitor
- Prueba con tema claro (edita `COLORS`)

### MT5 no conecta
- Verifica que MT5 esté instalado y ejecutándose
- Comprueba credenciales y servidor
- Asegúrate de tener permisos de trading automático

## 📝 Notas Técnicas

### Optimizaciones
- Threading para análisis paralelo de timeframes
- EMA para suavizado de métricas
- Buffer limitado para gestión de memoria
- Actualización asíncrona de UI

### Compatibilidad
- Windows 10/11 (recomendado)
- Python 3.8+
- MT5 Terminal 5 build 3000+

## 🎉 Características Futuras

- [ ] Tema claro/oscuro conmutable
- [ ] Alertas sonoras en señales
- [ ] Exportar análisis a PDF
- [ ] Historial de señales
- [ ] Gráficos interactivos con matplotlib
- [ ] Multi-monitor support

## 📄 Licencia

Código proporcionado para uso educativo y de trading personal.

---

**Desarrollado con ❤️ para traders profesionales**

🚀 **¡Disfruta de la nueva experiencia visual!** 🚀
