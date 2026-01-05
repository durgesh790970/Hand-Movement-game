import cv2
import numpy as np
import random
import time
from collections import deque

# ================== Hand Detection (Color-Based with Better Tracking) ==================
def detect_hand(frame):
    """
    Detect hand using HSV color space
    Returns hand position (center) and hand mask
    """
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    # Skin color detection - multiple ranges for better detection
    lower_skin = np.array([0, 20, 70], dtype=np.uint8)
    upper_skin = np.array([20, 255, 255], dtype=np.uint8)
    mask = cv2.inRange(hsv, lower_skin, upper_skin)
    
    lower_skin2 = np.array([170, 20, 70], dtype=np.uint8)
    upper_skin2 = np.array([180, 255, 255], dtype=np.uint8)
    mask2 = cv2.inRange(hsv, lower_skin2, upper_skin2)
    mask = cv2.bitwise_or(mask, mask2)
    
    # Morphological operations for noise removal
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    
    # Find contours
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    hand_positions = []
    
    for contour in contours:
        area = cv2.contourArea(contour)
        if area > 800:  # Filter small noise
            M = cv2.moments(contour)
            if M["m00"] != 0:
                cx = int(M["m10"] / M["m00"])
                cy = int(M["m01"] / M["m00"])
                hand_positions.append((cx, cy))
    
    return hand_positions, mask

# ================== Ball Class ==================
class Ball:
    def __init__(self, ball_type, w, h):
        self.type = ball_type
        self.x = random.randint(150, w - 150)
        self.y = random.randint(180, h - 150)
        self.dx = random.choice([-4, -3, 3, 4])
        self.dy = random.choice([-4, -3, 3, 4])
        self.radius = 30
        self.w = w
        self.h = h
        self.hit_flash = 0
        
    def update(self):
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
            
        cv2.circle(frame, (self.x, self.y), self.radius, color, -1)
        cv2.circle(frame, (self.x, self.y), self.radius, (255, 255, 255), 2)
        
        # Draw type indicator
        if self.type == "red":
            cv2.putText(frame, "+1", (self.x - 15, self.y + 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        else:
            cv2.putText(frame, "-1", (self.x - 15, self.y + 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    def check_collision(self, hand_pos):
        """Check if hand collides with ball"""
        dist = np.linalg.norm(
            np.array(hand_pos) - np.array([self.x, self.y]))
        return dist < (self.radius + 40)
    
    def respawn(self):
        """Respawn ball at new position"""
        self.x = random.randint(150, self.w - 150)
        self.y = random.randint(180, self.h - 150)
        self.hit_flash = 10

# ================== Game Class ==================
class BallGame:
    def __init__(self):
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            print("Error: Camera not detected!")
            exit()
            
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 800)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 600)
        
        ret, frame = self.cap.read()
        self.h, self.w = frame.shape[:2]
        
        self.score = 0
        self.start_time = time.time()
        self.game_time = 60
        self.last_hit_time = 0
        self.hit_cooldown = 0.3
        
        # Create balls
        self.balls = [Ball("red", self.w, self.h) for _ in range(3)] + \
                     [Ball("black", self.w, self.h) for _ in range(2)]
        
        # Hand position history for smoothing
        self.hand_history = deque(maxlen=5)
        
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
        
        # Time
        elapsed = int(time.time() - self.start_time)
        remaining = max(0, self.game_time - elapsed)
        cv2.putText(frame, "TIME", (150, 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
        cv2.putText(frame, str(remaining), (150, 70),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 255), 3)
        
        # Legend
        cv2.circle(frame, (500, 35), 12, (0, 0, 255), -1)
        cv2.putText(frame, "+1", (520, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        cv2.circle(frame, (500, 70), 12, (50, 50, 50), -1)
        cv2.putText(frame, "-1", (520, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Instructions
        cv2.putText(frame, "Move hand to touch balls | Q to quit", (650, 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        
    def draw_hand(self, frame, hand_pos):
        """Draw hand detection circle"""
        cv2.circle(frame, hand_pos, 45, (0, 255, 255), 2)
        cv2.circle(frame, hand_pos, 8, (0, 255, 255), -1)
        cv2.putText(frame, "HAND", (hand_pos[0] - 30, hand_pos[1] - 50),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
        
    def game_over_screen(self, frame):
        """Display game over screen"""
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (self.w, self.h), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        cv2.putText(frame, "GAME OVER", (self.w//2 - 200, self.h//2 - 50),
                   cv2.FONT_HERSHEY_SIMPLEX, 2.5, (0, 0, 255), 5)
        cv2.putText(frame, f"FINAL SCORE: {self.score}", (self.w//2 - 200, self.h//2 + 50),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
        cv2.putText(frame, "Game ends in 5 seconds...", (self.w//2 - 180, self.h//2 + 120),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
    def run(self):
        """Main game loop"""
        print("🎮 Hand Ball Game Started!")
        print("Move your hand to touch the balls")
        print("Red balls: +1 point | Black balls: -1 point")
        print("Press 'q' to quit\n")
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            frame = cv2.flip(frame, 1)
            
            # Detect hand
            hand_positions, mask = detect_hand(frame)
            
            # Use smoothed hand position if available
            if hand_positions:
                hand_pos = hand_positions[0]
                self.hand_history.append(hand_pos)
                
                # Calculate smoothed position
                if self.hand_history:
                    smooth_hand = tuple(int(np.mean([p[i] for p in self.hand_history])) 
                                       for i in range(2))
                    
                    # Draw hand
                    self.draw_hand(frame, smooth_hand)
                    
                    # Check collisions with all balls
                    current_time = time.time()
                    for ball in self.balls:
                        if ball.check_collision(smooth_hand):
                            if current_time - self.last_hit_time > self.hit_cooldown:
                                self.last_hit_time = current_time
                                
                                if ball.type == "red":
                                    self.score += 1
                                else:
                                    self.score = max(0, self.score - 1)
                                
                                ball.respawn()
                                print(f"✨ Hit! Score: {self.score}")
            
            # Update and draw balls
            for ball in self.balls:
                ball.update()
                ball.draw(frame)
            
            # Draw UI
            self.draw_ui(frame)
            
            # Check game time
            elapsed = int(time.time() - self.start_time)
            remaining = max(0, self.game_time - elapsed)
            
            if remaining == 0:
                self.game_over_screen(frame)
                cv2.imshow("Hand Ball Game", frame)
                cv2.waitKey(5000)
                break
            
            cv2.imshow("Hand Ball Game", frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("\n👋 Game ended by user")
                break
        
        self.cap.release()
        cv2.destroyAllWindows()
        print(f"Game Closed - Final Score: {self.score}")

# ================== Main ==================
if __name__ == "__main__":
    game = BallGame()
    game.run()
