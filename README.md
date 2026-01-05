# Hand-Movement-game
A real-time hand gesture based shooting game developed using Python, OpenCV, and MediaPipe Tasks API. The game uses webcam-based hand tracking to detect pinch gestures for shooting moving targets. It showcases computer vision, gesture recognition, real-time processing, and interactive gameplay mechanics.


# 🎮 Hand Detection Ball Game - Project Documentation

## 📋 Project Overview
A real-time hand detection game using **MediaPipe** and **OpenCV**. The game involves detecting user hand gestures via webcam and using them to interact with moving balls on the screen. The game features a progressive level system with increasing difficulty.

---

## 📁 File Structure & Description

### 🎮 **Main Game Files**

#### 1. **hand_detection_game.py** ⭐ (MAIN GAME - RECOMMENDED)
- **Purpose:** The primary game file with complete hand detection and level system
- **Features:**
  - Real-time MediaPipe hand detection with skeleton visualization
  - 10 moving balls (6 red, 4 black)
  - Full-screen gameplay (1920x1080)
  - Progressive level system (60 seconds per level)
  - Speed increases: Level 1 = 2.0x, Level 2 = 2.5x, Level 3 = 3.0x, etc. (+0.5x per level)
  - Score tracking and level progression
  - Hand skeleton drawing with joint visualization
- **Usage:** `python hand_detection_game.py`
- **Dependencies:** MediaPipe, OpenCV, NumPy
- **Status:** ✅ FULLY FUNCTIONAL

#### 2. **hand_ball_game.py**
- **Purpose:** Alternative hand detection game using color-based detection
- **Features:**
  - HSV color-based hand detection (fallback method)
  - Hand position smoothing with deque
  - Smooth hand position tracking
  - Ball collision detection
  - Score system
- **Usage:** `python hand_ball_game.py`
- **Status:** ⚠️ ALTERNATIVE (Less accurate than hand_detection_game.py)

#### 3. **face.py**
- **Purpose:** Original face/hand detection implementation
- **Features:**
  - Face detection using MediaPipe
  - Hand detection options (color-based and MediaPipe)
  - Basic game mechanics
  - Score and time tracking
- **Usage:** `python face.py`
- **Status:** ⚠️ LEGACY (Original version, replaced by hand_detection_game.py)

---

### 🔧 **Utility & Testing Files**

#### 4. **check_mediapipe.py**
- **Purpose:** Verify MediaPipe installation and availability
- **Usage:** `python check_mediapipe.py`
- **What it does:** Checks if MediaPipe is properly installed and accessible

#### 5. **inspect_mediapipe.py**
- **Purpose:** Inspect MediaPipe models and capabilities
- **Usage:** `python inspect_mediapipe.py`
- **What it does:** Displays information about available MediaPipe models

#### 6. **try_imports.py**
- **Purpose:** Test if all required libraries can be imported
- **Usage:** `python try_imports.py`
- **What it does:** Validates installation of OpenCV, NumPy, MediaPipe

#### 7. **try_tasks.py**
- **Purpose:** Test MediaPipe Tasks API
- **Usage:** `python try_tasks.py`
- **What it does:** Attempts to initialize and test MediaPipe hand detection

#### 8. **try_hand_tasks.py**
- **Purpose:** Specifically test hand detection tasks
- **Usage:** `python try_hand_tasks.py`
- **What it does:** Tests hand landmark detection functionality

---

### 📦 **Model Files**

#### 9. **hand_landmarker.task**
- **Purpose:** Pre-trained MediaPipe hand detection model
- **Size:** ~45MB (approximately)
- **Auto-downloaded:** Yes (automatically downloaded on first run)
- **Used by:** hand_detection_game.py

---

### 🛠️ **Configuration**

#### 10. **.vscode/** (Directory)
- **Purpose:** VS Code workspace settings
- **Contains:** Extension configurations, launch settings

#### 11. **venv/** (Directory)
- **Purpose:** Python virtual environment
- **Contains:** Isolated Python packages for this project

---

## 🎯 File Relationships & Dependencies

```
hand_detection_game.py (MAIN GAME)
    ├── Imports: cv2, numpy, mediapipe, time, random
    ├── Uses Model: hand_landmarker.task
    ├── Requires: GPU/CPU for real-time detection
    └── Outputs: Hand skeleton visualization + Ball physics

hand_ball_game.py (ALTERNATIVE)
    ├── Similar structure to hand_detection_game.py
    ├── Uses: HSV color-based detection (instead of MediaPipe)
    └── Less accurate but doesn't require model file

face.py (LEGACY)
    ├── Original implementation
    ├── Similar to hand_detection_game.py but older version
    └── Replaced by hand_detection_game.py

Testing Files: try_*.py, check_*.py, inspect_*.py
    ├── Used for: Environment validation
    ├── Independent: No interdependencies
    └── Purpose: Troubleshooting and setup verification
```

---

## 🎮 Game Mechanics

### Scoring System
- **Red Balls:** +1 point
- **Black Balls:** -1 point (minimum score = 0)

### Level Progression
- **Level Up:** Every 15 points
- **Timer per Level:** 60 seconds (resets on level up)
- **Speed Multiplier:**
  - Level 1: 2.0x
  - Level 2: 2.5x
  - Level 3: 3.0x
  - Level 4: 3.5x
  - ... (continues +0.5x per level)

### Hand Detection
- **Detection Method:** MediaPipe Hand Landmarker
- **Visual Elements:**
  - Hand skeleton with 21 joint points
  - Finger connections
  - Yellow circles for finger tips
  - Green hand detection status indicator

---

## 📊 Game UI Elements

| Element | Location | Information |
|---------|----------|-------------|
| SCORE | Top-left | Current game score |
| LEVEL | Center-left | Current level (1, 2, 3, ...) |
| Progress | Center | Score progress to next level (X/15) |
| TIME | Center | Seconds remaining in current level |
| Speed | Center-right | Ball movement multiplier (2.0x, 2.5x, etc.) |
| Legend | Right | +1 for red balls, -1 for black balls |
| Hand Status | Far-right | GREEN = Hand detected, RED = No hand |

---

## ⚙️ Technical Specifications

### System Requirements
- **OS:** Windows, macOS, Linux
- **Python:** 3.7+
- **Camera:** Webcam required
- **RAM:** 4GB minimum
- **GPU:** Optional (faster processing)

### Libraries Used
```
opencv-python      - Computer vision & video capture
numpy               - Numerical operations
mediapipe           - Hand detection & pose estimation
tensorflow          - Deep learning backend (for MediaPipe)
```

### Resolution
- **Game Window:** 1920x1080 (Full Screen)
- **Camera Input:** Automatically matched to display

---

## 🚀 Quick Start Guide

### 1. Setup
```bash
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies (if needed)
pip install opencv-python numpy mediapipe
```

### 2. Run Main Game
```bash
python hand_detection_game.py
```

### 3. Verify Setup
```bash
python try_imports.py
python check_mediapipe.py
```

---

## 🎮 How to Play

1. **Show Your Hand**
   - Position hand in front of webcam
   - Wait for skeleton to appear
   
2. **Touch the Balls**
   - Move hand toward red balls (+1 point)
   - Avoid black balls (-1 point)
   
3. **Level Up**
   - Reach 15 points to advance level
   - New 60-second timer starts
   - Ball speed increases by 0.5x
   
4. **Game Over**
   - Time runs out → Game ends
   - Final score and level displayed
   - Press 'q' to quit anytime

---

## 📈 Game Difficulty Progression

| Level | Speed | Points Needed | Difficulty |
|-------|-------|---------------|------------|
| 1 | 2.0x | 0-15 | Easy |
| 2 | 2.5x | 15-30 | Normal |
| 3 | 3.0x | 30-45 | Hard |
| 4 | 3.5x | 45-60 | Very Hard |
| 5+ | 4.0x+ | 60+ | Extreme |

---

## 🔄 File Relationship Diagram

```
PROJECT ROOT (d:\All_Project\Face)
│
├── 🎮 GAME FILES
│   ├── hand_detection_game.py ⭐ (MAIN)
│   ├── hand_ball_game.py (Alternative)
│   └── face.py (Legacy)
│
├── 📦 MODEL FILES
│   └── hand_landmarker.task (Auto-download)
│
├── 🧪 TESTING FILES
│   ├── try_imports.py
│   ├── try_tasks.py
│   ├── try_hand_tasks.py
│   ├── check_mediapipe.py
│   └── inspect_mediapipe.py
│
├── 🛠️ ENVIRONMENT
│   └── venv/ (Python virtual environment)
│
├── ⚙️ CONFIG
│   └── .vscode/ (VS Code settings)
│
└── 📄 DOCUMENTATION
    └── PROJECT_DOCUMENTATION.md (This file)
```

---

## 🐛 Troubleshooting

### Issue: "No hand detected"
- **Solution:** Ensure good lighting, position hand in center of frame

### Issue: "Model not found"
- **Solution:** Game auto-downloads model on first run, wait for completion

### Issue: Camera not working
- **Solution:** Check camera permissions, try `check_mediapipe.py`

### Issue: Slow performance
- **Solution:** Lower camera resolution, reduce number of balls in code

---

## 📝 Version History

- **v1.0** - Initial release with basic hand detection
- **v1.1** - Added level system with progressive difficulty
- **v1.2** - Updated speed progression (2.0x start, +0.5x per level)
- **v1.3** - Full-screen support (1920x1080)
- **v1.4** - Enhanced UI with progress tracking
- **Current** - Stable game with all features

---

## 👨‍💻 Development Notes

### Key Classes
- **Ball:** Represents moving balls with physics
- **HandBallGame:** Main game controller

### Main Functions
- `detect_hands()` - MediaPipe hand detection
- `draw_hand_skeleton()` - Visualize hand joints
- `check_collision()` - Ball-hand interaction
- `level_up_screen()` - Level transition animation

---

## 📄 License & Credits
- **MediaPipe:** Google AI Framework
- **OpenCV:** Real-time Computer Vision
- **NumPy:** Numerical Computing

---

**Last Updated:** January 6, 2026
**Status:** ✅ Fully Functional & Ready to Play
