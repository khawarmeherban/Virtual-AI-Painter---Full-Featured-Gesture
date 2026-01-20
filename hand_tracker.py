"""
Hand Tracker - Landmark Detection and Hand Pose Analysis
Uses MediaPipe for hand pose estimation with multi-hand support
"""

import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import numpy as np
import cv2
from typing import Dict, Tuple, Optional, List
import os


class HandTracker:
    """Hand landmark detection using MediaPipe Hand Landmarker with multi-hand support."""
    
    # Finger tip and joint landmarks
    FINGER_TIPS = {'thumb': 4, 'index': 8, 'middle': 12, 'ring': 16, 'pinky': 20}
    FINGER_PIPS = {'thumb': 3, 'index': 6, 'middle': 10, 'ring': 14, 'pinky': 18}
    
    def __init__(self, max_hands: int = 2, min_detection_confidence: float = 0.7):
        """Initialize hand landmarker with multi-hand support."""
        model_path = os.path.join(os.path.dirname(__file__), 'hand_landmarker.task')
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=max_hands,
            min_hand_detection_confidence=min_detection_confidence,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.hand_landmarker = vision.HandLandmarker.create_from_options(options)
        self.max_hands = max_hands
    
    def detect(self, frame: np.ndarray) -> Tuple[np.ndarray, List[Optional[Dict]]]:
        """Detect multiple hands in frame."""
        frame_rgb = np.flip(frame, axis=2)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
        result = self.hand_landmarker.detect(mp_image)
        
        hands_data = []
        
        if result.hand_landmarks:
            for idx, landmarks in enumerate(result.hand_landmarks):
                handedness_name = result.handedness[idx][0].category_name if idx < len(result.handedness) else "Unknown"
                
                class _LandmarksWrapper:
                    def __init__(self, lms):
                        self.landmark = lms
                
                hand_data = {
                    'landmarks': _LandmarksWrapper(landmarks),
                    'handedness': handedness_name,
                    'is_right': handedness_name == 'Right',
                    'hand_id': idx
                }
                hands_data.append(hand_data)
        
        return frame_rgb, hands_data
    
    def detect_single_hand(self, frame: np.ndarray) -> Tuple[np.ndarray, Optional[Dict]]:
        """Detect first (primary) hand in frame for backward compatibility."""
        frame_rgb, hands = self.detect(frame)
        return frame_rgb, hands[0] if hands else None
    
    def get_landmark_position(self, landmarks, landmark_idx: int, 
                            frame_width: int, frame_height: int) -> Tuple[int, int]:
        """Convert normalized landmark coordinates to pixel coordinates."""
        lm = landmarks.landmark[landmark_idx]
        return int(lm.x * frame_width), int(lm.y * frame_height)
    
    def is_finger_up(self, landmarks, finger: str) -> bool:
        """Check if finger is extended (tip higher than PIP joint)."""
        tip_y = landmarks.landmark[self.FINGER_TIPS[finger]].y
        pip_y = landmarks.landmark[self.FINGER_PIPS[finger]].y
        return tip_y < pip_y
    
    def detect_hand_state(self, landmarks) -> Dict[str, bool]:
        """Get state of all fingers."""
        return {
            'index_up': self.is_finger_up(landmarks, 'index'),
            'middle_up': self.is_finger_up(landmarks, 'middle'),
            'ring_up': self.is_finger_up(landmarks, 'ring'),
            'pinky_up': self.is_finger_up(landmarks, 'pinky'),
            'thumb_up': self.is_finger_up(landmarks, 'thumb'),
        }
    
    def get_drawing_position(self, landmarks, frame_width: int, 
                            frame_height: int) -> Tuple[int, int]:
        """Get index finger tip position for drawing."""
        return self.get_landmark_position(landmarks, self.FINGER_TIPS['index'], 
                                         frame_width, frame_height)
    
    def get_hand_center(self, landmarks, frame_width: int, frame_height: int) -> Tuple[int, int]:
        """Get center of hand (average of all landmarks)."""
        x_coords = [lm.x * frame_width for lm in landmarks.landmark]
        y_coords = [lm.y * frame_height for lm in landmarks.landmark]
        return int(np.mean(x_coords)), int(np.mean(y_coords))
    
    def draw_landmarks(self, frame: np.ndarray, hand_data: Dict) -> np.ndarray:
        """Draw hand landmarks on frame."""
        if hand_data:
            h, w = frame.shape[:2]
            landmarks = hand_data['landmarks'].landmark
            
            # Draw landmarks
            for lm in landmarks:
                x, y = int(lm.x * w), int(lm.y * h)
                cv2.circle(frame, (x, y), 3, (0, 255, 0), -1)
            
            # Draw connections
            connections = [
                (0, 1), (1, 2), (2, 3), (3, 4),  # Thumb
                (0, 5), (5, 6), (6, 7), (7, 8),  # Index
                (0, 9), (9, 10), (10, 11), (11, 12),  # Middle
                (0, 13), (13, 14), (14, 15), (15, 16),  # Ring
                (0, 17), (17, 18), (18, 19), (19, 20),  # Pinky
            ]
            
            for start, end in connections:
                x1, y1 = int(landmarks[start].x * w), int(landmarks[start].y * h)
                x2, y2 = int(landmarks[end].x * w), int(landmarks[end].y * h)
                cv2.line(frame, (x1, y1), (x2, y2), (0, 255, 0), 1)
        
        return frame
    
    def release(self):
        """Clean up resources."""
        if hasattr(self, 'hand_landmarker'):
            self.hand_landmarker.close()
