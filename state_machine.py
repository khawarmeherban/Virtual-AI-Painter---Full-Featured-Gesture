"""
State Machine - Hand Gesture Recognition and Mode Management
Implements three distinct modes: Hover, Draw, and Eraser
"""

from typing import Dict
from enum import Enum
from canvas_manager import DrawingMode


class GestureState(Enum):
    """Hand gesture states."""
    HOVER = DrawingMode.HOVER
    DRAW = DrawingMode.DRAW
    ERASER = DrawingMode.ERASER


class StateMachine:
    """Gesture-based state machine for drawing modes."""
    
    def __init__(self):
        """Initialize state machine."""
        self.current_state = GestureState.HOVER
        self.frame_count = 0
    
    def detect_gesture(self, hand_state: Dict[str, bool], thumb_up: bool) -> GestureState:
        """
        Detect hand gesture and return appropriate state.
        - HOVER: Index and Middle fingers up
        - DRAW: Only Index finger up
        - ERASER: Full fist or Thumb down
        """
        index_up = hand_state.get('index_up', False)
        middle_up = hand_state.get('middle_up', False)
        ring_up = hand_state.get('ring_up', False)
        pinky_up = hand_state.get('pinky_up', False)
        
        all_fingers_down = not (index_up or middle_up or ring_up or pinky_up)
        
        if all_fingers_down or not thumb_up:
            return GestureState.ERASER
        elif index_up and middle_up:
            return GestureState.HOVER
        elif index_up and not middle_up:
            return GestureState.DRAW
        
        return GestureState.HOVER
    
    def update_state(self, hand_state: Dict[str, bool], thumb_up: bool) -> GestureState:
        """Update current state based on gesture detection."""
        new_state = self.detect_gesture(hand_state, thumb_up)
        if new_state != self.current_state:
            self.current_state = new_state
        self.frame_count += 1
        return self.current_state
    
    def get_mode(self) -> DrawingMode:
        """Get drawing mode corresponding to current state."""
        return self.current_state.value
    
    def get_state_name(self) -> str:
        """Get human-readable state name."""
        return self.current_state.name
    
    def get_gesture_description(self, hand_state: Dict[str, bool]) -> str:
        """Get description of current hand gesture."""
        index = hand_state.get('index_up', False)
        middle = hand_state.get('middle_up', False)
        ring = hand_state.get('ring_up', False)
        pinky = hand_state.get('pinky_up', False)
        
        if not (index or middle or ring or pinky):
            return "Fist (Eraser)"
        elif index and middle and not ring and not pinky:
            return "Peace Sign (Hover)"
        elif index and not middle and not ring and not pinky:
            return "Pointing (Draw)"
        
        return "Unknown"
    
    def reset(self):
        """Reset state machine."""
        self.current_state = GestureState.HOVER
        self.frame_count = 0
