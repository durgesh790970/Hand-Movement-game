import cv2
import numpy as np
import random
import time
import mediapipe as mp
from mediapipe.tasks.python import vision
from mediapipe.tasks import python as mp_python

# ================== MediaPipe Hand Detection Setup ==================
def setup_hand_detector():
    """Initialize MediaPipe hand detector"""
    try:
        base_options = mp_python.BaseOptions(
            model_asset_path='hand_landmarker.task'
        )
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.IMAGE,
            num_hands=2
        )
        detector = vision.HandLandmarker.create_from_options(options)
        return detector
    except Exception as e:
        print(f"Error loading MediaPipe model: {e}")
        print("Downloading hand_landmarker.task model...")
        # Download the model if not present
        import urllib.request
        url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task"
        try:
            urllib.request.urlretrieve(url, 'hand_landmarker.task')
            print("Model downloaded! Restarting...")
            return setup_hand_detector()
        except:
            print("Could not download model. Please download hand_landmarker.task manually.")
            return None

# Hand skeleton connections
HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (0, 9), (9, 10), (10, 11), (11, 12),
    (0, 13), (13, 14), (14, 15), (15, 16),
    (0, 17), (17, 18), (18, 19), (19, 20),
    (5, 9), (9, 13), (13, 17)
]

# ================== Ball Class ==================
class Ball:
    def __init__(self, ball_type, w, h, speed_multiplier=1.0):
        self.type = ball_type
        self.x = random.randint(150, w - 150)
        self.y = random.randint(180, h - 150)
        base_speed = random.choice([-4, -3, 3, 4])
        self.dx = base_speed * speed_multiplier
        self.dy = base_speed * speed_multiplier
        self.radius = 30
        self.w = w
        self.h = h
        self.hit_flash = 0
        self.speed_multiplier = speed_multiplier
        
    def update(self, speed_multiplier=1.0):
        # Update speed based on level
        if self.speed_multiplier != speed_multiplier:
            self.speed_multiplier = speed_multiplier
            # Recalculate speed
            base_dx = self.dx / self.speed_multiplier if self.speed_multiplier != 0 else self.dx
            base_dy = self.dy / self.speed_multiplier if self.speed_multiplier != 0 else self.dy
            self.dx = base_dx * speed_multiplier
            self.dy = base_dy * speed_multiplier
        
        self.x += self.dx
        self.y += self.dy
        
        # Bounce off walls
        if self.x <= self.radius or self.x >= self.w - self.radius:
            self.dx *= -1
        if self.y <= 120 or self.y >= self.h - self.radius:
            self.dy *= -1
            
        # Decrement flash effect
        self.hit_flash = max(0, self.hit_flash - 1)
        
    def draw(self, frame):
        color = (0, 0, 255) if self.type == "red" else (50, 50, 50)
        
        # Add flash effect when hit
        if self.hit_flash > 0:
            color = (0, 255, 255)
        
        # Ensure coordinates are integers
        x, y = int(self.x), int(self.y)
        cv2.circle(frame, (x, y), self.radius, color, -1)
        cv2.circle(frame, (x, y), self.radius, (255, 255, 255), 2)
        
        # Draw type indicator
        if self.type == "red":
            cv2.putText(frame, "+1", (x - 15, y + 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        else:
            cv2.putText(frame, "-1", (x - 15, y + 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    def check_collision(self, hand_pos):
        """Check if hand collides with ball"""
        dist = np.linalg.norm(
            np.array(hand_pos) - np.array([self.x, self.y]))
        return dist < (self.radius + 35)
    
    def respawn(self):
        """Respawn ball at new position"""
        self.x = random.randint(150, self.w - 150)
        self.y = random.randint(180, self.h - 150)
        self.hit_flash = 10

# ================== Game Class ==================
class HandBallGame:
    def __init__(self):
        self.hand_detector = setup_hand_detector()
        if self.hand_detector is None:
            print("Failed to initialize hand detector!")
            exit()
            
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            print("Error: Camera not detected!")
            exit()
            
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
        
        ret, frame = self.cap.read()
        self.h, self.w = frame.shape[:2]
        
        # Create fullscreen window
        cv2.namedWindow("Hand Detection Ball Game", cv2.WINDOW_FULLSCREEN)
        cv2.setWindowProperty("Hand Detection Ball Game", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
        
        self.score = 0
        self.level_start_time = time.time()
        self.level_time = 60  # 60 seconds per level
        self.last_hit_time = 0
        self.hit_cooldown = 0.3
        
        # Level system
        self.level = 1
        self.level_score_threshold = 15
        self.speed_multiplier = 2.0
        
        # Create more balls
        self.balls = [Ball("red", self.w, self.h, self.speed_multiplier) for _ in range(6)] + \
                     [Ball("black", self.w, self.h, self.speed_multiplier) for _ in range(4)]
        
        self.hand_detected = False
        self.hand_detection_frames = 0
        self.level_up_time = 0
        
    def draw_hand_skeleton(self, frame, hand_landmarks, w, h):
        """Draw hand skeleton with joints and connections"""
        # Convert landmarks to image coordinates
        landmarks_xy = []
        for landmark in hand_landmarks:
            x = int(landmark.x * w)
            y = int(landmark.y * h)
            landmarks_xy.append((x, y))
        
        # Draw connections (skeleton)
        for start_idx, end_idx in HAND_CONNECTIONS:
            start = landmarks_xy[start_idx]
            end = landmarks_xy[end_idx]
            cv2.line(frame, start, end, (255, 100, 100), 2)
        
        # Draw joints (landmarks)
        for i, (x, y) in enumerate(landmarks_xy):
            if i == 8 or i == 12:  # Index and middle finger tips (primary points)
                cv2.circle(frame, (x, y), 8, (0, 255, 255), -1)
            else:
                cv2.circle(frame, (x, y), 5, (255, 100, 100), -1)
        
        return landmarks_xy
    
    def get_hand_center(self, landmarks_xy):
        """Get hand center from landmarks"""
        if not landmarks_xy:
            return None
        landmarks_array = np.array(landmarks_xy)
        center = tuple(np.mean(landmarks_array, axis=0).astype(int))
        return center
    
    def draw_ui(self, frame):
        """Draw game UI"""
        # Draw panel
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (self.w, 100), (30, 30, 30), -1)
        cv2.addWeighted(overlay, 0.85, frame, 0.15, 0, frame)
        
        # Score
        cv2.putText(frame, "SCORE", (20, 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        cv2.putText(frame, str(self.score), (20, 70),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
        
        # Level
        cv2.putText(frame, "LEVEL", (250, 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 100, 0), 2)
        cv2.putText(frame, str(self.level), (250, 70),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 100, 0), 3)
        
        # Progress to next level
        progress = self.score % self.level_score_threshold
        cv2.putText(frame, f"Progress: {progress}/{self.level_score_threshold}", (450, 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 200, 255), 2)
        
        # Time
        elapsed = int(time.time() - self.level_start_time)
        remaining = max(0, self.level_time - elapsed)
        cv2.putText(frame, "TIME", (700, 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
        cv2.putText(frame, str(remaining), (700, 70),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 255), 3)
        
        # Speed indicator
        cv2.putText(frame, f"Speed: {self.speed_multiplier:.1f}x", (950, 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 150, 0), 2)
        
        # Legend
        cv2.circle(frame, (1350, 35), 12, (0, 0, 255), -1)
        cv2.putText(frame, "+1", (1370, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        cv2.circle(frame, (1350, 70), 12, (50, 50, 50), -1)
        cv2.putText(frame, "-1", (1370, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Hand detection status
        status_color = (0, 255, 0) if self.hand_detected else (0, 0, 255)
        status_text = "HAND DETECTED ✓" if self.hand_detected else "NO HAND DETECTED ✗"
        cv2.putText(frame, status_text, (1500, 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2)
        
    def game_over_screen(self, frame):
        """Display game over screen"""
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (self.w, self.h), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        cv2.putText(frame, "GAME OVER", (self.w//2 - 200, self.h//2 - 50),
                   cv2.FONT_HERSHEY_SIMPLEX, 2.5, (0, 0, 255), 5)
        cv2.putText(frame, f"FINAL SCORE: {self.score}", (self.w//2 - 200, self.h//2 + 50),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
        cv2.putText(frame, f"FINAL LEVEL: {self.level}", (self.w//2 - 200, self.h//2 + 120),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 100, 0), 3)
        cv2.putText(frame, "Game ends in 5 seconds...", (self.w//2 - 180, self.h//2 + 200),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    
    def level_up_screen(self, frame):
        """Display level up notification"""
        if time.time() - self.level_up_time < 2:  # Show for 2 seconds
            overlay = frame.copy()
            cv2.rectangle(overlay, (self.w//2 - 300, self.h//2 - 100), 
                         (self.w//2 + 300, self.h//2 + 100), (0, 150, 0), -1)
            cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
            
            cv2.putText(frame, "LEVEL UP!", (self.w//2 - 150, self.h//2 - 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 5)
            cv2.putText(frame, f"Level {self.level} | Speed: {self.speed_multiplier:.1f}x", 
                       (self.w//2 - 200, self.h//2 + 50),
                       cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)
        
    def run(self):
        """Main game loop"""
        print("=" * 60)
        print("🎮 HAND DETECTION BALL GAME - LEVEL SYSTEM 🎮")
        print("=" * 60)
        print("📋 Instructions:")
        print("   • Move your HAND in front of camera")
        print("   • Touch RED balls: +1 point")
        print("   • Touch BLACK balls: -1 point")
        print("   • Reach 15 points to advance to next LEVEL")
        print("   • Each LEVEL gets 60 seconds!")
        print("   • Ball speed increases with each level")
        print("   • Press 'q' to quit")
        print("=" * 60 + "\n")
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            frame = cv2.flip(frame, 1)
            h, w = frame.shape[:2]
            
            # Convert to RGB for MediaPipe
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
            
            # Detect hands
            try:
                results = self.hand_detector.detect(mp_image)
                
                self.hand_detected = False
                
                if results.hand_landmarks:
                    self.hand_detected = True
                    
                    # Process each detected hand
                    for hand_landmarks in results.hand_landmarks:
                        # Draw hand skeleton
                        landmarks_xy = self.draw_hand_skeleton(frame, hand_landmarks, w, h)
                        
                        # Get hand center
                        hand_center = self.get_hand_center(landmarks_xy)
                        
                        if hand_center:
                            # Check collisions with balls
                            current_time = time.time()
                            for ball in self.balls:
                                if ball.check_collision(hand_center):
                                    if current_time - self.last_hit_time > self.hit_cooldown:
                                        self.last_hit_time = current_time
                                        
                                        if ball.type == "red":
                                            self.score += 1
                                        else:
                                            self.score = max(0, self.score - 1)
                                        
                                        # Check for level up
                                        if self.score > 0 and self.score % self.level_score_threshold == 0:
                                            self.level += 1
                                            self.speed_multiplier += 0.5
                                            self.level_up_time = time.time()
                                            self.level_start_time = time.time()  # Reset timer for new level
                                            print(f"🎉 LEVEL UP! Level {self.level} | Speed: {self.speed_multiplier:.1f}x | New 60s Timer!")
                                        
                                        ball.respawn()
                                        print(f"✨ Hit! Score: {self.score} | Level: {self.level}")
                                        break
            except Exception as e:
                print(f"Detection error: {e}")
            
            # Update and draw balls with current speed multiplier
            for ball in self.balls:
                ball.update(self.speed_multiplier)
                ball.draw(frame)
            
            # Show message if no hand detected
            if not self.hand_detected:
                cv2.putText(frame, "SHOW YOUR HAND TO PLAY!", (w//2 - 250, h//2),
                           cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 3)
            
            # Draw UI
            self.draw_ui(frame)
            
            # Draw level up notification
            self.level_up_screen(frame)
            
            # Check game time
            elapsed = int(time.time() - self.level_start_time)
            remaining = max(0, self.level_time - elapsed)
            
            if remaining == 0:
                self.game_over_screen(frame)
                cv2.imshow("Hand Detection Ball Game", frame)
                cv2.waitKey(5000)
                break
            
            cv2.imshow("Hand Detection Ball Game", frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("\n👋 Game ended by user")
                break
        
        self.cap.release()
        cv2.destroyAllWindows()
        print(f"\n{'=' * 60}")
        print(f"Game Closed - Final Score: {self.score} | Final Level: {self.level}")
        print(f"{'=' * 60}")

# ================== Main ==================
if __name__ == "__main__":
    game = HandBallGame()
    game.run()
