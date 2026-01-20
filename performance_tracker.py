"""
Performance Tracker - Hand movement and gesture analysis
Tracks performance metrics for rehabilitation and analysis
"""

import time
from typing import Dict, List, Tuple
import numpy as np


class PerformanceTracker:
    """Tracks hand movements, gesture frequency, and performance metrics."""
    
    def __init__(self):
        """Initialize performance tracker."""
        self.session_start_time = time.time()
        self.gesture_log: List[Dict] = []
        self.hand_positions: List[Tuple[float, Tuple[int, int]]] = []
        self.current_gesture = None
        self.gesture_counts = {}
        self.total_strokes = 0
        self.total_drawing_time = 0
        self.drawing_start_time = None
    
    def log_gesture(self, gesture_name: str):
        """Log a gesture occurrence."""
        if gesture_name != self.current_gesture:
            self.gesture_log.append({
                'gesture': gesture_name,
                'timestamp': time.time() - self.session_start_time,
                'duration': 0
            })
            self.gesture_counts[gesture_name] = self.gesture_counts.get(gesture_name, 0) + 1
            self.current_gesture = gesture_name
    
    def log_hand_position(self, position: Tuple[int, int]):
        """Log hand position."""
        timestamp = time.time() - self.session_start_time
        self.hand_positions.append((timestamp, position))
    
    def start_stroke(self):
        """Mark start of drawing stroke."""
        if self.drawing_start_time is None:
            self.drawing_start_time = time.time()
    
    def end_stroke(self):
        """Mark end of drawing stroke."""
        if self.drawing_start_time is not None:
            self.total_drawing_time += time.time() - self.drawing_start_time
            self.total_strokes += 1
            self.drawing_start_time = None
    
    def get_gesture_frequency(self) -> Dict[str, int]:
        """Get frequency of each gesture."""
        return self.gesture_counts.copy()
    
    def get_session_duration(self) -> float:
        """Get total session duration in seconds."""
        return time.time() - self.session_start_time
    
    def get_drawing_duration(self) -> float:
        """Get total time spent drawing."""
        return self.total_drawing_time
    
    def get_hand_velocity(self) -> float:
        """Calculate average hand velocity."""
        if len(self.hand_positions) < 2:
            return 0.0
        
        total_distance = 0
        for i in range(1, len(self.hand_positions)):
            pos1 = self.hand_positions[i-1][1]
            pos2 = self.hand_positions[i][1]
            distance = np.sqrt((pos2[0] - pos1[0])**2 + (pos2[1] - pos1[1])**2)
            total_distance += distance
        
        time_elapsed = self.hand_positions[-1][0] - self.hand_positions[0][0]
        if time_elapsed > 0:
            return total_distance / time_elapsed
        return 0.0
    
    def get_stats_summary(self) -> Dict:
        """Get comprehensive performance statistics."""
        return {
            'session_duration': self.get_session_duration(),
            'drawing_duration': self.get_drawing_duration(),
            'total_strokes': self.total_strokes,
            'gesture_frequency': self.get_gesture_frequency(),
            'hand_velocity': self.get_hand_velocity(),
            'fps_estimate': len(self.hand_positions) / self.get_session_duration() if self.get_session_duration() > 0 else 0
        }
    
    def export_log(self, filename: str):
        """Export performance log to JSON."""
        import json
        
        stats = self.get_stats_summary()
        stats['gesture_log'] = self.gesture_log
        
        with open(filename, 'w') as f:
            json.dump(stats, f, indent=2)
