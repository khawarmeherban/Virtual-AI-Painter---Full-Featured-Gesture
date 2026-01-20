"""
Canvas Manager - Drawing Operations and Canvas State Management
Handles persistent canvas with smooth drawing, eraser, undo/redo, and animation recording
"""

import numpy as np
import cv2
from typing import Tuple, Optional, List
from enum import Enum
import time
import json
import os


class DrawingMode(Enum):
    """Drawing modes."""
    HOVER = 0
    DRAW = 1
    ERASER = 2


class BrushStyle(Enum):
    """Brush styles with different effects."""
    SOLID = "solid"
    SOFT = "soft"
    CHALK = "chalk"
    WATERCOLOR = "watercolor"


class CanvasManager:
    """Manages persistent drawing canvas with undo/redo and animation recording."""
    
    def __init__(self, frame_width: int, frame_height: int):
        """Initialize canvas manager."""
        self.width = frame_width
        self.height = frame_height
        self.canvas = np.zeros((frame_height, frame_width, 3), dtype=np.uint8)
        self.brush_size = 5
        self.eraser_size = 30
        self.brush_opacity = 1.0
        self.brush_style = BrushStyle.SOLID
        
        # Undo/Redo system
        self.history_stack: List[np.ndarray] = [self.canvas.copy()]
        self.redo_stack: List[np.ndarray] = []
        self.max_history = 50
        
        # Animation recording
        self.recording = False
        self.animation_frames: List[np.ndarray] = []
        self.recording_start_time = None
        
        self.colors = {
            'red': (0, 0, 255),
            'green': (0, 255, 0),
            'blue': (255, 0, 0),
            'black': (0, 0, 0),
            'white': (255, 255, 255),
            'yellow': (0, 255, 255),
            'cyan': (255, 255, 0),
            'magenta': (255, 0, 255),
            'orange': (0, 165, 255),
            'purple': (128, 0, 128),
        }
        
        self.current_color = self.colors['red']
        self.current_mode = DrawingMode.HOVER
        self.previous_position: Optional[Tuple[int, int]] = None
    
    def set_drawing_mode(self, mode: DrawingMode):
        """Set the current drawing mode."""
        self.current_mode = mode
    
    def set_color(self, color_name: str):
        """Set drawing color by name."""
        if color_name in self.colors:
            self.current_color = self.colors[color_name]
    
    def set_color_rgb(self, b: int, g: int, r: int):
        """Set drawing color using BGR values."""
        self.current_color = (max(0, min(255, b)), max(0, min(255, g)), max(0, min(255, r)))
    
    def set_brush_size(self, size: int):
        """Set brush size for drawing."""
        self.brush_size = max(1, min(size, 50))
    
    def set_brush_opacity(self, opacity: float):
        """Set brush opacity (0.0 to 1.0)."""
        self.brush_opacity = max(0.0, min(1.0, opacity))
    
    def set_brush_style(self, style: BrushStyle):
        """Set brush style."""
        self.brush_style = style
    
    def set_eraser_size(self, size: int):
        """Set eraser size."""
        self.eraser_size = max(10, min(size, 100))
    
    def _apply_brush_effect(self, canvas: np.ndarray, center: Tuple[int, int], 
                           color: Tuple[int, int, int], size: int):
        """Apply brush style effect to canvas."""
        x, y = center
        
        if self.brush_style == BrushStyle.SOLID:
            cv2.circle(canvas, center, size // 2, color, -1, cv2.LINE_AA)
        
        elif self.brush_style == BrushStyle.SOFT:
            # Soft brush - gradient effect
            for i in range(size // 2, 0, -2):
                alpha = (size // 2 - i) / (size // 2)
                col = tuple(int(c * alpha) for c in color)
                cv2.circle(canvas, center, i, col, 1)
        
        elif self.brush_style == BrushStyle.CHALK:
            # Chalk - textured effect
            cv2.circle(canvas, center, size // 2, color, -1)
            for _ in range(5):
                offset_x = np.random.randint(-size//4, size//4)
                offset_y = np.random.randint(-size//4, size//4)
                cv2.circle(canvas, (x + offset_x, y + offset_y), size // 4, color, 1)
        
        elif self.brush_style == BrushStyle.WATERCOLOR:
            # Watercolor - diffused effect
            cv2.circle(canvas, center, size // 2, color, -1)
            for _ in range(3):
                offset = np.random.randint(size // 4, size)
                angle = np.random.rand() * 2 * np.pi
                offset_x = int(offset * np.cos(angle))
                offset_y = int(offset * np.sin(angle))
                cv2.circle(canvas, (x + offset_x, y + offset_y), size // 4, color, 1)
    
    def draw_smooth_line(self, start_pos: Tuple[int, int], end_pos: Tuple[int, int]):
        """Draw smooth line using linear interpolation."""
        if self.current_mode == DrawingMode.DRAW:
            # Apply opacity
            overlay = self.canvas.copy()
            cv2.line(overlay, start_pos, end_pos, self.current_color, self.brush_size, cv2.LINE_AA)
            self.canvas = cv2.addWeighted(self.canvas, 1 - self.brush_opacity, 
                                         overlay, self.brush_opacity, 0)
        
        elif self.current_mode == DrawingMode.ERASER:
            cv2.line(self.canvas, start_pos, end_pos, self.colors['black'], 
                    self.eraser_size, cv2.LINE_AA)
    
    def draw_point(self, position: Tuple[int, int]):
        """Draw a single point on canvas."""
        if self.current_mode == DrawingMode.DRAW:
            overlay = self.canvas.copy()
            self._apply_brush_effect(overlay, position, self.current_color, self.brush_size)
            self.canvas = cv2.addWeighted(self.canvas, 1 - self.brush_opacity, 
                                         overlay, self.brush_opacity, 0)
        
        elif self.current_mode == DrawingMode.ERASER:
            cv2.circle(self.canvas, position, self.eraser_size // 2, 
                      self.colors['black'], -1, cv2.LINE_AA)
    
    def update_drawing(self, current_position: Tuple[int, int]):
        """Update drawing with smooth interpolation from previous position."""
        if self.current_mode in [DrawingMode.DRAW, DrawingMode.ERASER]:
            if self.previous_position is not None:
                self.draw_smooth_line(self.previous_position, current_position)
            else:
                self.draw_point(current_position)
            self.previous_position = current_position
        else:
            self.previous_position = None
    
    def get_canvas_overlay(self) -> np.ndarray:
        """Get current canvas state."""
        return self.canvas.copy()
    
    def merge_with_frame(self, frame: np.ndarray, alpha: float = 0.7) -> np.ndarray:
        """Merge canvas with webcam frame using alpha blending."""
        canvas_mask = cv2.cvtColor(self.canvas, cv2.COLOR_BGR2GRAY)
        _, mask = cv2.threshold(canvas_mask, 1, 255, cv2.THRESH_BINARY)
        mask_3ch = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR).astype(float) / 255.0
        
        canvas_float = self.canvas.astype(float)
        frame_float = frame.astype(float)
        blended = frame_float * (1 - mask_3ch * alpha) + canvas_float * (mask_3ch * alpha)
        
        return np.uint8(blended)
    
    def clear_canvas(self):
        """Clear the entire canvas."""
        self.canvas = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        self.previous_position = None
        self._save_to_history()
    
    def undo(self) -> bool:
        """Undo last action."""
        if len(self.history_stack) > 1:
            self.redo_stack.append(self.history_stack.pop())
            self.canvas = self.history_stack[-1].copy()
            return True
        return False
    
    def redo(self) -> bool:
        """Redo last undone action."""
        if self.redo_stack:
            self.history_stack.append(self.redo_stack.pop())
            self.canvas = self.history_stack[-1].copy()
            return True
        return False
    
    def _save_to_history(self):
        """Save current canvas state to history."""
        self.history_stack.append(self.canvas.copy())
        self.redo_stack.clear()
        
        if len(self.history_stack) > self.max_history:
            self.history_stack.pop(0)
    
    def start_animation_recording(self):
        """Start recording animation."""
        self.recording = True
        self.animation_frames = []
        self.recording_start_time = time.time()
    
    def stop_animation_recording(self):
        """Stop recording animation."""
        self.recording = False
    
    def add_animation_frame(self, frame: np.ndarray):
        """Add frame to animation recording."""
        if self.recording:
            self.animation_frames.append(frame.copy())
    
    def save_animation(self, filename: str, fps: int = 30) -> bool:
        """Save recorded animation as video."""
        if not self.animation_frames:
            return False
        
        h, w = self.animation_frames[0].shape[:2]
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(filename, fourcc, fps, (w, h))
        
        for frame in self.animation_frames:
            out.write(frame)
        
        out.release()
        return True
    
    def save_painting(self, filename: str = None) -> str:
        """Save painting as image file."""
        if filename is None:
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            filename = f"painting_{timestamp}.png"
        
        cv2.imwrite(filename, self.canvas)
        return filename
    
    def get_history_size(self) -> Tuple[int, int]:
        """Get history stack sizes (undo, redo)."""
        return len(self.history_stack), len(self.redo_stack)
