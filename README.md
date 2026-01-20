# Virtual AI Painter 🎨

A professional-grade gesture-based painting application using hand landmark detection with MediaPipe and OpenCV. Control drawing in real-time using hand gestures captured through your webcam.

## Features

✨ **Gesture Recognition**
- **Hover Mode**: Index and Middle fingers up → Shows pointer, allows color selection
- **Draw Mode**: Only Index finger up → Draws on canvas
- **Eraser Mode**: Full fist or thumb down → Erases content

🎨 **Advanced Drawing**
- Smooth line interpolation (prevents dotted lines during fast movements)
- Persistent canvas across frames using NumPy arrays
- Real-time canvas blending with webcam feed using alpha blending
- Multiple color selection (Red, Blue, Green)

🖥️ **Professional UI**
- Interactive header with clickable color boxes
- Real-time mode and gesture display
- FPS counter for performance monitoring
- Visual cursor that adapts to current mode

🏗️ **Architecture**
- **HandTracker**: MediaPipe-based hand pose estimation and landmark detection
- **CanvasManager**: Drawing operations with persistent state management
- **StateMachine**: Gesture-to-mode conversion logic
- **UIManager**: Complete UI overlay system with interactive elements

## Installation

### Prerequisites
- Python 3.8 or higher
- Webcam

### Setup

1. Clone or download the project:
```bash
cd AI_painter
```

2. Create a virtual environment:
```bash
python -m venv .venv
```

3. Activate the virtual environment:
```bash
# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the application:
```bash
python virtual_ai_painter.py
```

### Keyboard Controls
- **Q**: Quit application
- **C**: Clear canvas
- **S**: Save current drawing

### Hand Gestures
| Gesture | Action |
|---------|--------|
| ✌️ Peace Sign (Index + Middle up) | Hover Mode - Move pointer, select colors |
| ☝️ Point (Index only) | Draw Mode - Paint on canvas |
| ✊ Fist (All fingers down) | Eraser Mode - Erase content |

### Color Selection
Point your index finger at the color boxes in the header:
- **RED**: Red drawing color
- **GREEN**: Green drawing color
- **BLUE**: Blue drawing color
- **ERASER**: Switch to eraser mode

## Project Structure

```
AI_painter/
├── virtual_ai_painter.py      # Main application entry point
├── hand_tracker.py             # Hand landmark detection
├── canvas_manager.py           # Canvas and drawing operations
├── state_machine.py            # Gesture recognition state machine
├── ui_manager.py               # UI overlay and rendering
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Technical Details

### HandTracker
- Uses MediaPipe Hands for robust landmark detection
- Detects 21 hand landmarks across 5 fingers
- Provides finger state detection (up/down)
- Configurable detection and tracking confidence

### CanvasManager
- Maintains persistent canvas as NumPy zeros array
- Implements smooth line drawing using cv2.line with linear interpolation
- Alpha blending for canvas-to-frame integration
- Separate brush and eraser sizes

### StateMachine
- Implements finite state machine with three states
- Converts finger poses to drawing modes
- Includes gesture description for debugging

### UIManager
- Interactive color selection boxes with visual feedback
- Mode and gesture status display
- FPS monitoring
- Adaptive cursor visualization

## Performance

Expected performance on modern hardware:
- **FPS**: 25-30 FPS at 1280x720 resolution
- **Latency**: < 100ms from hand detection to canvas update
- **Detection Range**: ~1-2 meters from camera

## Dependencies

- OpenCV (cv2): Image processing and video capture
- MediaPipe: Hand landmark detection
- NumPy: Array operations

## Technical Specifications

### Drawing Algorithm
```
For each frame:
1. Detect hand landmarks using MediaPipe
2. Extract finger states (up/down)
3. Classify gesture into mode (Hover/Draw/Eraser)
4. Get index finger position
5. If Drawing Mode: 
   - Use cv2.line() for smooth interpolation between positions
   - Update persistent canvas (NumPy array)
6. Blend canvas with frame using alpha blending
7. Render UI overlay and cursor
8. Display frame
```

### State Transitions
```
HOVER ←→ DRAW ←→ ERASER
  ↑                ↓
  └────────────────┘
```

## Troubleshooting

**Hand not detected?**
- Ensure adequate lighting
- Keep hand fully visible in frame
- Check MediaPipe confidence threshold settings

**Canvas flickering?**
- Reduce alpha blend value in `canvas_manager.merge_with_frame()`
- Check frame rate consistency

**Jerky drawing?**
- Increase smoothing by reducing hand detection sensitivity
- Check system CPU usage

## Future Enhancements

- [ ] Undo/Redo functionality
- [ ] Brush size adjustment
- [ ] Custom color picker
- [ ] Multi-hand support
- [ ] Drawing filters and effects
- [ ] Voice commands for mode switching
- [ ] Save/Load drawing history

## License

This project is provided as-is for educational and research purposes.

## Author

Developed by: Senior Computer Vision Engineer

---

**Last Updated**: January 20, 2026
**Version**: 1.0
