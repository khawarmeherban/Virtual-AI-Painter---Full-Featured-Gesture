"""
Gesture Profiles - Save and load gesture configurations
Allows customization and persistence of gesture settings
"""

import json
import os
from typing import Dict, Any
from pathlib import Path


class GestureProfile:
    """Manages gesture configuration profiles."""
    
    PROFILES_DIR = "gesture_profiles"
    DEFAULT_PROFILE = {
        "name": "default",
        "description": "Default gesture configuration",
        "brush_size": 5,
        "eraser_size": 30,
        "brush_opacity": 1.0,
        "brush_style": "solid",
        "detection_confidence": 0.7,
        "gesture_sensitivity": 1.0,
    }
    
    def __init__(self):
        """Initialize gesture profiles manager."""
        self._create_profiles_dir()
        self.current_profile = self.DEFAULT_PROFILE.copy()
    
    @staticmethod
    def _create_profiles_dir():
        """Create profiles directory if it doesn't exist."""
        Path(GestureProfile.PROFILES_DIR).mkdir(exist_ok=True)
    
    @staticmethod
    def _get_profile_path(name: str) -> str:
        """Get full path for a profile file."""
        return os.path.join(GestureProfile.PROFILES_DIR, f"{name}.json")
    
    def save_profile(self, name: str, profile: Dict[str, Any]) -> bool:
        """Save a gesture profile to file."""
        try:
            path = self._get_profile_path(name)
            with open(path, 'w') as f:
                json.dump(profile, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving profile: {e}")
            return False
    
    def load_profile(self, name: str) -> Dict[str, Any]:
        """Load a gesture profile from file."""
        try:
            path = self._get_profile_path(name)
            if not os.path.exists(path):
                return self.DEFAULT_PROFILE.copy()
            
            with open(path, 'r') as f:
                profile = json.load(f)
            self.current_profile = profile
            return profile
        except Exception as e:
            print(f"Error loading profile: {e}")
            return self.DEFAULT_PROFILE.copy()
    
    def create_profile(self, name: str, description: str = "", **settings) -> Dict[str, Any]:
        """Create a new profile with custom settings."""
        profile = self.DEFAULT_PROFILE.copy()
        profile["name"] = name
        profile["description"] = description
        profile.update(settings)
        
        self.save_profile(name, profile)
        self.current_profile = profile
        return profile
    
    def list_profiles(self) -> list:
        """List all available profiles."""
        try:
            profiles = []
            for file in os.listdir(self.PROFILES_DIR):
                if file.endswith(".json"):
                    profiles.append(file.replace(".json", ""))
            return profiles
        except Exception:
            return []
    
    def delete_profile(self, name: str) -> bool:
        """Delete a profile."""
        try:
            path = self._get_profile_path(name)
            if os.path.exists(path):
                os.remove(path)
                return True
            return False
        except Exception as e:
            print(f"Error deleting profile: {e}")
            return False
    
    def get_current_profile(self) -> Dict[str, Any]:
        """Get current active profile."""
        return self.current_profile.copy()
    
    def update_current_profile(self, **settings):
        """Update settings in current profile."""
        self.current_profile.update(settings)
        return self.current_profile
