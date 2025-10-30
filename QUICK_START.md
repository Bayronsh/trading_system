# 🚀 Guía Rápida - MT5 Modern Analyzer

## ⚡ Inicio Rápido en 3 Pasos

### 1️⃣ Instalar Dependencias
```bash
pip install MetaTrader5 numpy pillow
```

### 2️⃣ Ejecutar la Aplicación
```bash
python mt5_modern_analyzer.py
```

### 3️⃣ Conectar y Analizar
1. **Conectar a MT5**: Ingresa credenciales y haz clic en "🔌 CONECTAR"
2. **Escanear**: Clic en "🔍 ESCANEAR SÍMBOLOS"
3. **Seleccionar**: Elige un símbolo (ej: EURUSD)
4. **Analizar**: Clic en "▶ INICIAR ANÁLISIS"

## 🎨 Vista Previa de la Interfaz

### Layout Principal
```
┌─────────────────────────────────────────────────────────────────┐
│  🚀 MT5 TRADING ANALYZER      PROFESSIONAL EDITION  ● Conectado │
├────────────┬──────────────────────────────────────┬─────────────┤
│            │                                      │             │
│  🔐 Login  │    🎯 PANEL DE DECISIÓN             │  📊 Velas   │
│            │    ┌──────────────────────────────┐  │             │
│  Usuario   │    │                              │  │   en Vivo  │
│  Password  │    │     ▲  COMPRAR               │  │             │
│  Servidor  │    │                              │  │             │
│            │    └──────────────────────────────┘  │             │
│ 🔌 CONECTAR│                                      │             │
│            │    Confianza: 85%                    │             │
│            │    ████████████░░░░░                 │             │
├────────────┤                                      ├─────────────┤
│            │    📈 Análisis Multi-Timeframe       │             │
│ 📊 Símbolos│    ┌──────┬──────┬──────┐           │ 📝 Diag-    │
│            │    │ Coh. │ Prob.│ Dir. │           │    nóstico  │
│  EURUSD    │    │ +75% │ 82%  │  ↑   │           │             │
│  GBPUSD    │    └──────┴──────┴──────┘           │   [Log en   │
│  USDJPY    │                                      │    tiempo   │
│  ...       │    TF    Dir  Ángulo   Presión       │    real]    │
│            │    M1    ↑   +15.2°   +0.0045       │             │
├────────────┤    M5    ↑   +18.5°   +0.0052       │             │
│            │    H1    ↑   +22.1°   +0.0061       │             │
│ ⚙️ Controles│                                      │             │
│            │    📊 Métricas del Sistema           │             │
│ Símbolo:   │    ┌──────┬──────┬──────┐           │             │
│  EURUSD    │    │Press.│Veloc.│Ángulo│           │             │
│            │    │0.0052│0.0015│+18.2°│           │             │
│ ▶ INICIAR  │    └──────┴──────┴──────┘           │             │
│ ⏸ DETENER  │    ┌──────┬──────┬──────┐           │             │
│ 🔄 RESET   │    │ATR(14│Spread│Fuerza│           │             │
│            │    │0.0008│0.05% │  78  │           │             │
│            │    └──────┴──────┴──────┘           │             │
└────────────┴──────────────────────────────────────┴─────────────┘
```

## 🎨 Características Visuales

### Colores de Señales
- 🟢 **Verde (#50fa7b)**: COMPRAR - Tendencia alcista fuerte
- 🔴 **Rojo (#ff5555)**: VENDER - Tendencia bajista fuerte
- 🟡 **Amarillo (#f1fa8c)**: ESPERAR - Sin claridad, mercado lateral

### Niveles de Confianza
- **85-100%** 🟢 = MUY ALTA (operar sin dudas)
- **70-84%** 🟢 = ALTA (buena oportunidad)
- **50-69%** 🟠 = MODERADA (precaución)
- **30-49%** 🟠 = BAJA (mejor esperar)
- **0-29%** 🔴 = MUY BAJA (no operar)

### Condición del Mercado
- 🟢 **Favorable**: Entorno perfecto para trading
- 🟡 **Neutra**: Condiciones aceptables
- 🔴 **Inestable**: Evitar operaciones

## 📊 Interpretación de Métricas

### Presión (Pressure)
- **Positivo (+)**: Dominio compradores → Alcista
- **Negativo (-)**: Dominio vendedores → Bajista
- **Cerca de 0**: Equilibrio → Lateral

### Ángulo (Angle)
- **> +15°**: Tendencia alcista fuerte ↗
- **-15° a +15°**: Lateral →
- **< -15°**: Tendencia bajista fuerte ↘

### Potencia (Power)
- **> 0.001**: Movimiento fuerte con momentum
- **0.0001 - 0.001**: Movimiento moderado
- **< 0.0001**: Movimiento débil

### Coherencia Temporal
- **> +60%**: Todos los TFs alineados alcistas ✅
- **-60% a +60%**: TFs desalineados, sin consenso ⚠️
- **< -60%**: Todos los TFs alineados bajistas ✅

## 🔔 Casos de Uso

### Ejemplo 1: Señal de Compra Clara
```
🟢 COMPRAR
Confianza: 87%
Coherencia: +78%
Probabilidad MTF: 85%
Dirección: ALCISTA ↑
Ángulo: +22.5°
Presión: +0.0065

✅ ACCIÓN: Abrir posición LONG
```

### Ejemplo 2: Señal de Espera
```
🟡 ESPERAR
Confianza: 35%
Coherencia: -12%
Probabilidad MTF: 48%
Dirección: LATERAL →
Ángulo: +3.2°
Presión: -0.0008

⏸️ ACCIÓN: No operar, esperar claridad
```

### Ejemplo 3: Señal de Venta
```
🔴 VENDER
Confianza: 82%
Coherencia: -72%
Probabilidad MTF: 79%
Dirección: BAJISTA ↓
Ángulo: -19.8°
Presión: -0.0058

✅ ACCIÓN: Abrir posición SHORT
```

## ⚙️ Configuración Recomendada

### Para Scalping (M1-M5)
- Monitorear coherencia M1, M5, M15
- Confianza mínima: 75%
- Reaccionar rápido a cambios

### Para Day Trading (M15-H1)
- Monitorear coherencia M15, M30, H1, H4
- Confianza mínima: 70%
- Esperar confirmación en H1

### Para Swing Trading (H4-D1)
- Monitorear coherencia H4, D1, W1
- Confianza mínima: 65%
- Buscar tendencias de varios días

## 🛠️ Solución Rápida de Problemas

| Problema | Solución |
|----------|----------|
| No conecta a MT5 | Verificar que MT5 esté abierto y ejecutándose |
| Credenciales incorrectas | Revisar login, password y servidor |
| No aparecen símbolos | Hacer clic en "Escanear Símbolos" |
| Ventana muy grande | Ajustar en línea 47: `geometry("1600x900")` |
| Colores no se ven | Verificar monitor con soporte RGB completo |

## 📝 Atajos y Tips

### Atajos de Teclado (futuros)
- `Ctrl+C`: Conectar
- `Ctrl+S`: Escanear símbolos
- `Space`: Iniciar/Detener análisis
- `Ctrl+R`: Reset

### Tips Pro
1. **Múltiples ventanas**: Abre varias instancias para monitorear varios pares
2. **Grabador de pantalla**: Graba sesiones para análisis posterior
3. **Segunda pantalla**: Usa el analyzer en pantalla secundaria
4. **Alertas**: Observa el log de diagnóstico para eventos importantes

## 🎓 Recursos Adicionales

- **Manual Completo**: Ver `README_MODERN_UI.md`
- **Código Original**: Ver documentación en el código fuente
- **Soporte MT5**: [https://www.metatrader5.com](https://www.metatrader5.com)

## 🚀 ¡Listo para Operar!

Tu nuevo MT5 Trading Analyzer está listo. Disfruta de:
- ✅ Interfaz hermosa y profesional
- ✅ Señales visuales claras
- ✅ Análisis multi-timeframe potente
- ✅ Métricas en tiempo real
- ✅ Experiencia de usuario premium

---

**Happy Trading! 📈💰**

*Recuerda: Este es un sistema de análisis. Siempre gestiona tu riesgo y usa stops apropiados.*
