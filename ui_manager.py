"""
UI Manager - Enhanced UI with color sliders, brush controls, and performance display
Full-featured UI overlay with interactive controls
"""

import cv2
import numpy as np
from typing import Tuple, Optional
from canvas_manager import DrawingMode


class UIManager:
    """Enhanced UI manager with sliders, brush controls, and performance tracking."""
    
    HEADER_HEIGHT = 120
    COLOR_BOX_WIDTH = 60
    COLOR_BOX_HEIGHT = 60
    PADDING = 10
    
    def __init__(self, frame_width: int, frame_height: int):
        """Initialize enhanced UI manager."""
        self.frame_width = frame_width
        self.frame_height = frame_height
        
        self.color_boxes = {
            'red': {
                'color': (0, 0, 255),
                'rect': (self.PADDING, self.PADDING, 
                        self.PADDING + self.COLOR_BOX_WIDTH, 
                        self.PADDING + self.COLOR_BOX_HEIGHT)
            },
            'green': {
                'color': (0, 255, 0),
                'rect': (self.PADDING * 2 + self.COLOR_BOX_WIDTH, self.PADDING,
                        self.PADDING * 2 + self.COLOR_BOX_WIDTH * 2,
                        self.PADDING + self.COLOR_BOX_HEIGHT)
            },
            'blue': {
                'color': (255, 0, 0),
                'rect': (self.PADDING * 3 + self.COLOR_BOX_WIDTH * 2, self.PADDING,
                        self.PADDING * 3 + self.COLOR_BOX_WIDTH * 3,
                        self.PADDING + self.COLOR_BOX_HEIGHT)
            },
            'yellow': {
                'color': (0, 255, 255),
                'rect': (self.PADDING * 4 + self.COLOR_BOX_WIDTH * 3, self.PADDING,
                        self.PADDING * 4 + self.COLOR_BOX_WIDTH * 4,
                        self.PADDING + self.COLOR_BOX_HEIGHT)
            },
            'cyan': {
                'color': (255, 255, 0),
                'rect': (self.PADDING * 5 + self.COLOR_BOX_WIDTH * 4, self.PADDING,
                        self.PADDING * 5 + self.COLOR_BOX_WIDTH * 5,
                        self.PADDING + self.COLOR_BOX_HEIGHT)
            },
            'magenta': {
                'color': (255, 0, 255),
                'rect': (self.PADDING * 6 + self.COLOR_BOX_WIDTH * 5, self.PADDING,
                        self.PADDING * 6 + self.COLOR_BOX_WIDTH * 6,
                        self.PADDING + self.COLOR_BOX_HEIGHT)
            },
            'eraser': {
                'color': (200, 200, 200),
                'rect': (self.PADDING * 7 + self.COLOR_BOX_WIDTH * 6, self.PADDING,
                        self.PADDING * 7 + self.COLOR_BOX_WIDTH * 7,
                        self.PADDING + self.COLOR_BOX_HEIGHT)
            }
        }
        
        self.font = cv2.FONT_HERSHEY_SIMPLEX
        self.font_scale = 0.5
        self.font_color = (255, 255, 255)
        self.font_thickness = 1
        self.current_color = 'red'
        self.current_mode = DrawingMode.HOVER
        
        # RGB color values for display
        self.current_rgb = (0, 0, 255)  # BGR
    
    def is_point_in_color_box(self, point: Tuple[int, int], color_name: str) -> bool:
        """Check if a point is within a color box region."""
        if color_name not in self.color_boxes:
            return False
        x1, y1, x2, y2 = self.color_boxes[color_name]['rect']
        px, py = point
        return x1 <= px <= x2 and y1 <= py <= y2
    
    def get_color_at_position(self, point: Tuple[int, int]) -> Optional[str]:
        """Determine which color box (if any) the point is in."""
        for color_name in self.color_boxes.keys():
            if self.is_point_in_color_box(point, color_name):
                return color_name
        return None
    
    def set_current_color(self, color_name: str):
        """Set the currently selected color."""
        if color_name in self.color_boxes:
            self.current_color = color_name
            self.current_rgb = self.color_boxes[color_name]['color']
    
    def set_current_mode(self, mode: DrawingMode):
        """Set the current drawing mode."""
        self.current_mode = mode
    
    def set_rgb_color(self, r: int, g: int, b: int):
        """Set custom RGB color."""
        self.current_rgb = (b, g, r)
        self.current_color = 'custom'
    
    def draw_header(self, frame: np.ndarray) -> np.ndarray:
        """Draw enhanced UI header with color boxes and controls."""
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (self.frame_width, self.HEADER_HEIGHT),
                     (40, 40, 40), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
        
        # Draw color boxes
        for color_name, box_info in self.color_boxes.items():
            x1, y1, x2, y2 = box_info['rect']
            color_bgr = box_info['color']
            
            cv2.rectangle(frame, (x1, y1), (x2, y2), color_bgr, -1)
            
            border_thickness = 4 if color_name == self.current_color else 2
            border_color = (255, 255, 255) if color_name == self.current_color else (200, 200, 200)
            cv2.rectangle(frame, (x1, y1), (x2, y2), border_color, border_thickness)
            
            label = color_name.upper()[:3]
            text_size = cv2.getTextSize(label, self.font, self.font_scale * 0.6, self.font_thickness)[0]
            text_x = x1 + (self.COLOR_BOX_WIDTH - text_size[0]) // 2
            text_y = y2 - (self.COLOR_BOX_HEIGHT - text_size[1]) // 2
            cv2.putText(frame, label, (text_x, text_y), self.font, 
                       self.font_scale * 0.6, (0, 0, 0), self.font_thickness)
        
        # Draw keyboard shortcuts info
        shortcuts = "SHORTCUTS: U=Undo  R=Redo  A=Animation  S=Screenshot  L=Save  Q=Quit"
        cv2.putText(frame, shortcuts, (20, self.HEADER_HEIGHT - 5), self.font, 
                   0.4, (200, 200, 200), 1)
        
        return frame
    
    def draw_status(self, frame: np.ndarray, mode: DrawingMode, 
                   gesture: str, fps: float = 0, stats: dict = None) -> np.ndarray:
        """Draw enhanced status information on frame."""
        # Mode indicator
        mode_text = f"Mode: {mode.name}"
        cv2.putText(frame, mode_text, (20, self.frame_height - 120),
                   self.font, 0.7, (0, 255, 0), 2)
        
        # Gesture display
        gesture_text = f"Gesture: {gesture}"
        cv2.putText(frame, gesture_text, (20, self.frame_height - 90),
                   self.font, 0.7, (255, 255, 0), 2)
        
        # FPS display
        if fps > 0:
            fps_text = f"FPS: {fps:.1f}"
            cv2.putText(frame, fps_text, (self.frame_width - 150, self.frame_height - 120),
                       self.font, 0.7, (255, 0, 255), 2)
        
        # Performance stats
        if stats:
            strokes_text = f"Strokes: {stats.get('total_strokes', 0)}"
            velocity_text = f"Velocity: {stats.get('hand_velocity', 0):.1f}"
            cv2.putText(frame, strokes_text, (20, self.frame_height - 60),
                       self.font, 0.6, (0, 255, 255), 1)
            cv2.putText(frame, velocity_text, (self.frame_width - 200, self.frame_height - 60),
                       self.font, 0.6, (0, 255, 255), 1)
        
        return frame
    
    def draw_pointer(self, frame: np.ndarray, position: Tuple[int, int], 
                    mode: DrawingMode) -> np.ndarray:
        """Draw cursor pointer at current position with mode indicator."""
        x, y = position
        
        if mode == DrawingMode.HOVER:
            cv2.circle(frame, (x, y), 15, (0, 255, 255), 2)
            cv2.circle(frame, (x, y), 3, (0, 255, 255), -1)
        elif mode == DrawingMode.DRAW:
            cv2.circle(frame, (x, y), 5, (0, 0, 255), -1)
            cv2.circle(frame, (x, y), 8, (0, 0, 255), 2)
        elif mode == DrawingMode.ERASER:
            size = 15
            cv2.rectangle(frame, (x - size, y - size), (x + size, y + size),
                         (0, 165, 255), 2)
            cv2.rectangle(frame, (x - 3, y - 3), (x + 3, y + 3), (0, 165, 255), -1)
        
        return frame
    
    def draw_multi_hand_pointers(self, frame: np.ndarray, hands_data: list, 
                                mode: DrawingMode) -> np.ndarray:
        """Draw pointers for multiple hands."""
        for idx, hand_data in enumerate(hands_data):
            if hand_data:
                landmarks = hand_data['landmarks']
                x, y = int(landmarks.landmark[8].x * self.frame_width), \
                       int(landmarks.landmark[8].y * self.frame_height)
                
                # Different colors for different hands
                color = (255, 100, 0) if hand_data.get('is_right') else (0, 100, 255)
                
                if mode == DrawingMode.DRAW:
                    cv2.circle(frame, (x, y), 5, color, -1)
                    cv2.putText(frame, str(idx+1), (x+10, y-10), self.font, 0.5, color, 1)
        
        return frame
