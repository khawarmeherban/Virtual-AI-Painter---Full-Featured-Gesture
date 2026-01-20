"""
Virtual AI Painter - Full-Featured Gesture-based Painting Application
Advanced features: Multi-hand, Undo/Redo, Animation recording, Performance tracking
"""

import cv2
import numpy as np
import time
from typing import Optional, Tuple, List
from hand_tracker import HandTracker
from canvas_manager import CanvasManager, DrawingMode, BrushStyle
from state_machine import StateMachine
from ui_manager import UIManager
from performance_tracker import PerformanceTracker
from gesture_profiles import GestureProfile


class VirtualAIPainter:
    """Full-featured gesture-based painting application."""
    
    def __init__(self, camera_id: int = 0, frame_width: int = 1280, frame_height: int = 720,
                 multi_hand: bool = True):
        """Initialize Virtual AI Painter with all features."""
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.multi_hand = multi_hand
        
        self.cap = cv2.VideoCapture(camera_id)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, frame_width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, frame_height)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        max_hands = 2 if multi_hand else 1
        self.hand_tracker = HandTracker(max_hands=max_hands)
        self.canvas_manager = CanvasManager(frame_width, frame_height)
        self.state_machine = StateMachine()
        self.ui_manager = UIManager(frame_width, frame_height)
        self.performance_tracker = PerformanceTracker()
        self.gesture_profiles = GestureProfile()
        
        self.fps_counter = 0
        self.fps_time = time.time()
        self.current_fps = 0
        self.previous_position: Optional[Tuple[int, int]] = None
        self.is_running = True
        
        self.load_default_profile()
        
        print("✓ Virtual AI Painter initialized successfully")
        print(f"  Camera: {frame_width}x{frame_height}")
        print(f"  Multi-hand mode: {'ON' if multi_hand else 'OFF'}")
        print(f"\nKEYBOARD CONTROLS:")
        print(f"  Q - Quit")
        print(f"  C - Clear canvas")
        print(f"  U - Undo")
        print(f"  R - Redo")
        print(f"  A - Start/Stop animation recording")
        print(f"  S - Save screenshot")
        print(f"  L - Save painting")
        print(f"  1-4 - Change brush style")
        print(f"  +/- - Increase/Decrease brush size")
    
    def load_default_profile(self):
        """Load default gesture profile."""
        profile = self.gesture_profiles.load_profile("default")
        self.canvas_manager.set_brush_size(profile.get('brush_size', 5))
        self.canvas_manager.set_brush_opacity(profile.get('brush_opacity', 1.0))
    
    def process_hand_detection(self) -> Tuple[np.ndarray, List[Optional[dict]]]:
        """Process hand detection on current frame."""
        ret, frame = self.cap.read()
        if not ret:
            return None, []
        
        frame = cv2.flip(frame, 1)
        frame_rgb, hands_data = self.hand_tracker.detect(frame)
        
        # Log hand positions for performance tracking
        for hand in hands_data:
            if hand:
                pos = self.hand_tracker.get_drawing_position(
                    hand['landmarks'], self.frame_width, self.frame_height
                )
                self.performance_tracker.log_hand_position(pos)
        
        return frame, hands_data
    
    def update_drawing_state(self, hand_data: dict):
        """Update drawing state based on hand detection."""
        if not hand_data:
            return
        
        landmarks = hand_data['landmarks']
        hand_state = self.hand_tracker.detect_hand_state(landmarks)
        thumb_up = hand_state['thumb_up']
        
        gesture_state = self.state_machine.update_state(hand_state, thumb_up)
        self.performance_tracker.log_gesture(gesture_state.name)
        
        drawing_mode = self.state_machine.get_mode()
        self.canvas_manager.set_drawing_mode(drawing_mode)
        self.ui_manager.set_current_mode(drawing_mode)
        
        index_pos = self.hand_tracker.get_drawing_position(
            landmarks, self.frame_width, self.frame_height
        )
        
        if drawing_mode == DrawingMode.DRAW:
            self.performance_tracker.start_stroke()
        else:
            self.performance_tracker.end_stroke()
        
        self.canvas_manager.update_drawing(index_pos)
        
        if drawing_mode == DrawingMode.HOVER:
            clicked_color = self.ui_manager.get_color_at_position(index_pos)
            if clicked_color == 'eraser':
                self.canvas_manager.set_drawing_mode(DrawingMode.ERASER)
            elif clicked_color:
                self.canvas_manager.set_color(clicked_color)
                self.ui_manager.set_current_color(clicked_color)
    
    def render_frame(self, frame: np.ndarray, hands_data: List[Optional[dict]]) -> np.ndarray:
        """Render complete frame with all UI elements."""
        frame = self.canvas_manager.merge_with_frame(frame, alpha=0.8)
        frame = self.ui_manager.draw_header(frame)
        
        # Draw pointers for all hands
        if self.multi_hand and hands_data:
            frame = self.ui_manager.draw_multi_hand_pointers(
                frame, hands_data, self.canvas_manager.current_mode
            )
        elif hands_data and hands_data[0]:
            hand = hands_data[0]
            landmarks = hand['landmarks']
            index_pos = self.hand_tracker.get_drawing_position(
                landmarks, self.frame_width, self.frame_height
            )
            mode = self.canvas_manager.current_mode
            frame = self.ui_manager.draw_pointer(frame, index_pos, mode)
        
        gesture = (self.state_machine.get_gesture_description(
            self.hand_tracker.detect_hand_state(hands_data[0]['landmarks']) 
            if hands_data and hands_data[0] else {}
        ) if hands_data and hands_data[0] else "No Hand")
        
        stats = self.performance_tracker.get_stats_summary()
        frame = self.ui_manager.draw_status(
            frame, 
            self.canvas_manager.current_mode,
            gesture,
            self.current_fps,
            stats
        )
        
        # Draw animation recording indicator
        if self.canvas_manager.recording:
            cv2.putText(frame, "REC", (self.frame_width - 60, 40),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            cv2.circle(frame, (self.frame_width - 30, 25), 5, (0, 0, 255), -1)
        
        return frame
    
    def update_fps(self):
        """Update FPS counter."""
        self.fps_counter += 1
        current_time = time.time()
        elapsed = current_time - self.fps_time
        
        if elapsed >= 1.0:
            self.current_fps = self.fps_counter / elapsed
            self.fps_counter = 0
            self.fps_time = current_time
    
    def handle_keyboard_input(self, frame: np.ndarray) -> bool:
        """Handle keyboard input with extended controls."""
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('q'):
            print("✓ Exiting...")
            return False
        elif key == ord('c'):
            print("✓ Canvas cleared")
            self.canvas_manager.clear_canvas()
        elif key == ord('u'):
            if self.canvas_manager.undo():
                print("✓ Undo")
        elif key == ord('r'):
            if self.canvas_manager.redo():
                print("✓ Redo")
        elif key == ord('a'):
            if not self.canvas_manager.recording:
                self.canvas_manager.start_animation_recording()
                print("✓ Animation recording started")
            else:
                self.canvas_manager.stop_animation_recording()
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                filename = f"animation_{timestamp}.mp4"
                if self.canvas_manager.save_animation(filename):
                    print(f"✓ Animation saved to {filename}")
        elif key == ord('s'):
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.png"
            cv2.imwrite(filename, frame)
            print(f"✓ Screenshot saved to {filename}")
        elif key == ord('l'):
            filename = self.canvas_manager.save_painting()
            print(f"✓ Painting saved to {filename}")
        elif key == ord('1'):
            self.canvas_manager.set_brush_style(BrushStyle.SOLID)
            print("✓ Brush style: Solid")
        elif key == ord('2'):
            self.canvas_manager.set_brush_style(BrushStyle.SOFT)
            print("✓ Brush style: Soft")
        elif key == ord('3'):
            self.canvas_manager.set_brush_style(BrushStyle.CHALK)
            print("✓ Brush style: Chalk")
        elif key == ord('4'):
            self.canvas_manager.set_brush_style(BrushStyle.WATERCOLOR)
            print("✓ Brush style: Watercolor")
        elif key == ord('+') or key == ord('='):
            self.canvas_manager.set_brush_size(self.canvas_manager.brush_size + 2)
            print(f"✓ Brush size: {self.canvas_manager.brush_size}")
        elif key == ord('-') or key == ord('_'):
            self.canvas_manager.set_brush_size(self.canvas_manager.brush_size - 2)
            print(f"✓ Brush size: {self.canvas_manager.brush_size}")
        
        return True
    
    def run(self):
        """Main application loop."""
        print("\n🎨 Starting Virtual AI Painter...\n")
        
        try:
            while self.is_running:
                frame, hands_data = self.process_hand_detection()
                if frame is None:
                    break
                
                if hands_data:
                    for hand in hands_data:
                        if hand:
                            self.update_drawing_state(hand)
                
                frame = self.render_frame(frame, hands_data)
                
                # Record animation frame
                if self.canvas_manager.recording:
                    self.canvas_manager.add_animation_frame(frame)
                
                cv2.imshow('Virtual AI Painter', frame)
                self.update_fps()
                
                if not self.handle_keyboard_input(frame):
                    break
        
        except Exception as e:
            print(f"✗ Error: {e}")
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up resources."""
        print("\n✓ Cleaning up resources...")
        
        # Save performance log
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        log_file = f"performance_log_{timestamp}.json"
        self.performance_tracker.export_log(log_file)
        print(f"✓ Performance log saved to {log_file}")
        
        self.cap.release()
        self.hand_tracker.release()
        cv2.destroyAllWindows()
        print("✓ Virtual AI Painter closed")


def main():
    """Entry point for the application."""
    app = VirtualAIPainter(camera_id=0, frame_width=1280, frame_height=720, multi_hand=True)
    app.run()


if __name__ == "__main__":
    main()
