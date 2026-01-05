import cv2
import numpy as np
import random
import time
import os
import sys

# Try to use MediaPipe with fallback options
try:
    from mediapipe.tasks.python import vision
    from mediapipe.tasks import python as mp_python
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except Exception as e:
    print(f"MediaPipe Tasks API not available: {e}")
    MEDIAPIPE_AVAILABLE = False

# ================== Hand Detection (Simplified Approach) ==================
def detect_hands_color_based(frame):
    """
    Detect hands using skin color and return hand positions
    Returns list of hand positions (or empty list if no hands detected)
    """
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    # Skin color ranges
    lower_skin = np.array([0, 20, 70], dtype=np.uint8)
    upper_skin = np.array([20, 255, 255], dtype=np.uint8)
    mask = cv2.inRange(hsv, lower_skin, upper_skin)
    
    lower_skin2 = np.array([170, 20, 70], dtype=np.uint8)
    upper_skin2 = np.array([180, 255, 255], dtype=np.uint8)
    mask2 = cv2.inRange(hsv, lower_skin2, upper_skin2)
    mask = cv2.bitwise_or(mask, mask2)
    
    # Clean up
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    hand_positions = []
    for contour in contours:
        area = cv2.contourArea(contour)
        if area > 1000:  # Filter small noise
            M = cv2.moments(contour)
            if M["m00"] != 0:
                cx = int(M["m10"] / M["m00"])
                cy = int(M["m01"] / M["m00"])
                hand_positions.append((cx, cy))
                
                # Draw hand detection circle
                cv2.circle(frame, (cx, cy), 30, (100, 200, 255), 2)
    
    return hand_positions

hand_detector = None
use_color_detection = True

# Try to initialize MediaPipe hand detector
if MEDIAPIPE_AVAILABLE:
    try:
        # Try to use built-in model if available
        base_options = mp_python.BaseOptions()
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.IMAGE,
            num_hands=2
        )
        hand_detector = vision.HandLandmarker.create_from_options(options)
        use_color_detection = False
        print("MediaPipe Hand Landmarker initialized with built-in model!")
    except Exception as e:
        print(f"Could not initialize MediaPipe Hand Landmarker: {e}")
        print("Using color-based hand detection fallback...")
        use_color_detection = True

# ================== Camera ==================
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Error: Camera not detected!")
    exit()

# ================== Game Settings ==================
BALL_RADIUS = 30
NUM_RED = 3
NUM_BLACK = 2
GAME_TIME = 60
SHOOT_COOLDOWN = 0.4

# ================== Create Ball ==================
def create_ball(ball_type):
    return {
        "x": random.randint(150, 600),
        "y": random.randint(180, 450),
        "dx": random.choice([-4, -3, 3, 4]),
        "dy": random.choice([-4, -3, 3, 4]),
        "type": ball_type
    }

balls = [create_ball("red") for _ in range(NUM_RED)] + \
        [create_ball("black") for _ in range(NUM_BLACK)]

# ================== Score & Time ==================
score = 0
start_time = time.time()
last_shot_time = 0

# ================== UI Helpers ==================
def draw_panel(frame):
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0),
                  (frame.shape[1], 110), (30, 30, 30), -1)
    cv2.addWeighted(overlay, 0.8, frame, 0.2, 0, frame)

def draw_box(frame, x, y, w, h, label, value, color):
    cv2.rectangle(frame, (x, y), (x + w, y + h), color, -1)
    cv2.putText(frame, label, (x + 10, y + 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    cv2.putText(frame, str(value), (x + 10, y + 65),
                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)

print("Gesture Shooting Game Started")

# ================== Game Loop ==================
while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape

    draw_panel(frame)

    elapsed = int(time.time() - start_time)
    remaining = max(0, GAME_TIME - elapsed)

    draw_box(frame, 20, 20, 160, 80, "SCORE", score, (0, 120, 0))
    draw_box(frame, 200, 20, 160, 80, "TIME", remaining, (0, 120, 120))
    
    # Draw ball type legend
    cv2.circle(frame, (450, 45), 12, (0, 0, 255), -1)  # Red ball
    cv2.putText(frame, "+1", (470, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    cv2.circle(frame, (450, 85), 12, (0, 0, 0), -1)    # Black ball
    cv2.putText(frame, "-1", (470, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    # ===== Hand Detection & Ball Collision =====
    if use_color_detection:
        # Use color-based hand detection
        hand_positions = detect_hands_color_based(frame)
        
        for hand_pos in hand_positions:
            # Check collision with balls
            for ball in balls:
                dist = np.linalg.norm(
                    np.array(hand_pos) - np.array([ball["x"], ball["y"]]))
                
                if dist < BALL_RADIUS + 30:  # Collision threshold
                    current_time = time.time()
                    if current_time - last_shot_time > SHOOT_COOLDOWN:
                        last_shot_time = current_time
                        
                        # Award points
                        if ball["type"] == "red":
                            score += 1
                        else:
                            score -= 1
                        
                        # Respawn ball
                        ball.update(create_ball(ball["type"]))
                        break
    else:
        # Use MediaPipe Hand Landmarker
        try:
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
            results = hand_detector.detect(mp_image)
            
            if results.hand_landmarks:
                # Hand skeleton connections
                HAND_CONNECTIONS = [
                    (0, 1), (1, 2), (2, 3), (3, 4),
                    (0, 5), (5, 6), (6, 7), (7, 8),
                    (0, 9), (9, 10), (10, 11), (11, 12),
                    (0, 13), (13, 14), (14, 15), (15, 16),
                    (0, 17), (17, 18), (18, 19), (19, 20),
                    (5, 9), (9, 13), (13, 17)
                ]
                
                for hand_landmarks in results.hand_landmarks:
                    # Draw skeleton
                    for start_idx, end_idx in HAND_CONNECTIONS:
                        start = hand_landmarks[start_idx]
                        end = hand_landmarks[end_idx]
                        x1, y1 = int(start.x * w), int(start.y * h)
                        x2, y2 = int(end.x * w), int(end.y * h)
                        cv2.line(frame, (x1, y1), (x2, y2), (200, 100, 0), 2)
                    
                    # Draw landmarks
                    for landmark in hand_landmarks:
                        x = int(landmark.x * w)
                        y = int(landmark.y * h)
                        cv2.circle(frame, (x, y), 4, (0, 255, 0), -1)
                    
                    # Get hand center position (average of all landmarks)
                    hand_x = int(np.mean([lm.x for lm in hand_landmarks]) * w)
                    hand_y = int(np.mean([lm.y for lm in hand_landmarks]) * h)
                    
                    # Draw hand detection circle
                    cv2.circle(frame, (hand_x, hand_y), 40, (0, 255, 255), 2)
                    cv2.circle(frame, (hand_x, hand_y), 5, (0, 255, 255), -1)
                    
                    # Check collision with balls using hand center
                    for ball in balls:
                        dist = np.linalg.norm(
                            np.array([hand_x, hand_y]) - np.array([ball["x"], ball["y"]]))
                        
                        if dist < BALL_RADIUS + 40:  # Larger collision area for better detection
                            current_time = time.time()
                            if current_time - last_shot_time > SHOOT_COOLDOWN:
                                last_shot_time = current_time
                                
                                if ball["type"] == "red":
                                    score += 1
                                else:
                                    score -= 1
                                
                                ball.update(create_ball(ball["type"]))
                                break
        except Exception as e:
            cv2.putText(frame, f"Error: {str(e)[:25]}", (10, 150),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 1)

    # ===== Move Balls =====
    for ball in balls:
        ball["x"] += ball["dx"]
        ball["y"] += ball["dy"]

        if ball["x"] <= BALL_RADIUS or ball["x"] >= w - BALL_RADIUS:
            ball["dx"] *= -1
        if ball["y"] <= 120 or ball["y"] >= h - BALL_RADIUS:
            ball["dy"] *= -1

    # ===== Draw Balls =====
    for ball in balls:
        color = (0, 0, 255) if ball["type"] == "red" else (0, 0, 0)
        cv2.circle(frame, (ball["x"], ball["y"]),
                   BALL_RADIUS, color, -1)
        cv2.circle(frame, (ball["x"], ball["y"]),
                   BALL_RADIUS, (255, 255, 255), 2)

    # ===== Game Over =====
    if remaining == 0:
        cv2.rectangle(frame, (0, 0), (w, h), (0, 0, 0), -1)
        cv2.putText(frame, "GAME OVER",
                    (w//2 - 220, h//2 - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 2,
                    (0, 0, 255), 5)
        cv2.putText(frame, f"FINAL SCORE : {score}",
                    (w//2 - 220, h//2 + 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2,
                    (255, 255, 255), 3)
        cv2.imshow("Gesture Shooting Game", frame)
        cv2.waitKey(5000)
        break

    cv2.imshow("Gesture Shooting Game", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print("Game Closed")

