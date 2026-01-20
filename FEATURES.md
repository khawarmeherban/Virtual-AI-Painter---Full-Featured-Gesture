# 🎨 Virtual AI Painter - Full Features Documentation

## Overview
Advanced gesture-based painting application with multi-hand support, undo/redo, animation recording, and performance tracking.

---

## 🎯 Core Features

### 1. **Multi-Hand Support**
- Detect and track up to 2 hands simultaneously
- Independent drawing from each hand
- Perfect for collaborative art or presentation mode
- Toggle with `multi_hand` parameter

### 2. **Undo/Redo System**
- Full undo/redo history (max 50 states)
- Keyboard shortcuts:
  - `U` - Undo last action
  - `R` - Redo last undone action
- Automatic history management

### 3. **Animation Recording**
- Record painting process as video
- Save as MP4 format
- Playback smooth painting progression
- **Controls:**
  - `A` - Start/Stop recording
  - Automatic save on stop

### 4. **Advanced Brush System**

#### Brush Styles (Press 1-4):
1. **Solid** - Standard smooth brush
2. **Soft** - Gradient-based soft brush
3. **Chalk** - Textured chalk effect
4. **Watercolor** - Diffused watercolor effect

#### Brush Controls:
- `+` - Increase brush size
- `-` - Decrease brush size
- Opacity control (0.0-1.0)

### 5. **Extended Color Palette**
- 10 predefined colors:
  - Red, Green, Blue, Yellow
  - Cyan, Magenta, Orange, Purple
  - Black, White
- Custom RGB color support
- Click color boxes in header to select

### 6. **Export & Save**
- **Keyboard Controls:**
  - `L` - Save painting as PNG
  - `S` - Save screenshot of current frame
  - `A` - Save animation as MP4
- Auto-generated filenames with timestamps

### 7. **Performance Tracking**
- Real-time gesture frequency logging
- Hand velocity calculation
- Stroke counting
- Session duration tracking
- Automatic performance log export (JSON)

### 8. **Gesture Profiles**
- Save/load custom gesture configurations
- Persistent brush settings
- Detection confidence adjustments
- Gesture sensitivity tuning

---

## ⌨️ Complete Keyboard Controls

| Key | Function |
|-----|----------|
| `Q` | Quit application |
| `C` | Clear entire canvas |
| `U` | Undo last action |
| `R` | Redo last undone action |
| `A` | Start/Stop animation recording |
| `S` | Save screenshot |
| `L` | Save painting |
| `1` | Solid brush style |
| `2` | Soft brush style |
| `3` | Chalk brush style |
| `4` | Watercolor brush style |
| `+` | Increase brush size |
| `-` | Decrease brush size |

---

## 🖱️ Gesture Controls

### Hand Gestures:
- **Peace Sign** (Index + Middle up) → **Hover Mode** (select colors)
- **Pointing** (Index only) → **Draw Mode** (draw on canvas)
- **Fist** (All fingers down) → **Eraser Mode** (erase content)

### Color Selection:
In **Hover Mode**, point at color boxes in header to select colors

---

## 📊 Performance Metrics

### Real-time Display:
- **FPS** - Frames per second
- **Mode** - Current drawing mode
- **Gesture** - Detected hand gesture
- **Strokes** - Total drawing strokes
- **Velocity** - Hand movement speed

### Automatic Logging:
Performance data saved to `performance_log_[timestamp].json`:
```json
{
  "session_duration": 300.5,
  "drawing_duration": 150.3,
  "total_strokes": 45,
  "gesture_frequency": {
    "DRAW": 150,
    "HOVER": 300,
    "ERASER": 50
  },
  "hand_velocity": 125.4,
  "fps_estimate": 30.2
}
```

---

## 📁 File Outputs

### Generated Files:
- `painting_[timestamp].png` - Saved paintings
- `screenshot_[timestamp].png` - Frame screenshots
- `animation_[timestamp].mp4` - Recorded animations
- `performance_log_[timestamp].json` - Performance statistics
- `gesture_profiles/` - Custom gesture configurations

---

## 🎯 Use Cases

### Art Studio Mode
- Draw with multiple brush styles
- Export high-quality paintings
- Undo/Redo for experimentation
- Animation recording for timelapse

### Rehabilitation Tool
- Performance tracking for therapy
- Gesture logging for analysis
- Consistent session documentation
- Hand velocity monitoring

### Presentation Tool
- Multi-hand collaboration
- Real-time demonstration
- Screenshot captures
- Performance analytics

---

## ⚙️ Configuration

### Gesture Profile (Default):
```python
{
    "name": "default",
    "brush_size": 5,
    "eraser_size": 30,
    "brush_opacity": 1.0,
    "brush_style": "solid",
    "detection_confidence": 0.7,
    "gesture_sensitivity": 1.0
}
```

### Custom Profile Creation:
```python
from gesture_profiles import GestureProfile

profiles = GestureProfile()
profiles.create_profile(
    "my_profile",
    description="My custom settings",
    brush_size=10,
    brush_opacity=0.8
)
```

---

## 🔧 Advanced Features

### Multi-Hand Drawing:
```python
app = VirtualAIPainter(multi_hand=True)  # Enable 2-hand support
```

### Manual Performance Analysis:
```python
stats = performance_tracker.get_stats_summary()
print(stats)
```

### Profile Management:
```python
profiles.list_profiles()           # List all profiles
profiles.load_profile("custom")    # Load specific profile
profiles.delete_profile("old")     # Delete profile
```

---

## 📋 Requirements

- Python 3.8+
- opencv-python >= 4.8.0
- mediapipe >= 0.10.30
- numpy >= 1.24.0, < 2.0.0

---

## 🚀 Quick Start

1. **Run application:**
   ```bash
   python virtual_ai_painter.py
   ```

2. **Use hand gestures to draw**
3. **Press Q to exit**
4. **Check outputs folder for saved files**

---

## 💡 Tips & Tricks

1. **Best Performance:**
   - Good lighting conditions
   - Clear hand visibility
   - Steady hand movements
   - 30+ FPS for smooth drawing

2. **Animation Recording:**
   - Press `A` to start recording
   - Draw your artwork
   - Press `A` again to save
   - Creates MP4 video of process

3. **Brush Styles:**
   - Experiment with different styles (1-4)
   - Adjust size with +/- keys
   - Combine styles for unique effects

4. **Rehabilitation:**
   - Enable performance tracking
   - Save logs for progress analysis
   - Use gesture profiles for consistency
   - Monitor hand velocity improvements

---

## 🎓 Educational Value

- Learn hand pose estimation
- Understand gesture recognition
- Study state machine design
- Explore video processing
- Practice performance optimization
- UI/UX implementation

---

**Version:** 2.0 (Full Featured)
**Status:** Active Development
**License:** MIT

