import cv2
import mediapipe as mp
import numpy as np
import time
import random

# Constants
WIDTH, HEIGHT = 1280, 720
SPACESHIP_SPEED = 10
ASTEROID_SPEED = 5
BULLET_SPEED = 15

# Load images
SPACESHIP_IMG = cv2.imread("images/spaceship.png", cv2.IMREAD_UNCHANGED)
ASTEROID_IMG = cv2.imread("images/asteroid.png", cv2.IMREAD_UNCHANGED)
BULLET_IMG = cv2.imread("images/bullet.png", cv2.IMREAD_UNCHANGED)

SPACESHIP_IMG = cv2.resize(SPACESHIP_IMG, (80, 80))
ASTEROID_IMG = cv2.resize(ASTEROID_IMG, (50, 50))
BULLET_IMG = cv2.resize(BULLET_IMG, (20, 20))

# Initialize camera
cap = cv2.VideoCapture(0)
cap.set(3, WIDTH)
cap.set(4, HEIGHT)

# Mediapipe hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=2, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

# Game variables
spaceship_pos = [WIDTH//2, HEIGHT-100]
asteroids = [[random.randint(WIDTH, WIDTH+400), random.randint(50, HEIGHT-100)] for _ in range(5)]
bullets = []

# Utility functions
def overlay_image(bg, fg, x, y):
    h_f, w_f = fg.shape[:2]
    if y+h_f > HEIGHT or x+w_f > WIDTH:
        return
    alpha_fg = fg[:,:,3]/255.0 if fg.shape[2]==4 else 1
    for c in range(3):
        bg[y:y+h_f, x:x+w_f, c] = alpha_fg*fg[:,:,c] + (1-alpha_fg)*bg[y:y+h_f, x:x+w_f, c]

def index_up(hand):
    # Index finger tip above PIP joint
    return hand.landmark[8].y < hand.landmark[6].y

def is_fist(hand):
    # All fingertips below PIP joints
    fingers = [8,12,16,20]
    pips = [6,10,14,18]
    return all(hand.landmark[f].y > hand.landmark[p].y for f,p in zip(fingers,pips))

def open_hand(hand):
    # All fingertips above PIP joints
    fingers = [8,12,16,20]
    pips = [6,10,14,18]
    return all(hand.landmark[f].y < hand.landmark[p].y for f,p in zip(fingers,pips))

# Main loop
prev_time = 0
while True:
    ret, frame = cap.read()
    if not ret:
        break
    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    # Default actions
    left_hand_action = None
    right_hand_action = None

    # Hand detection
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            wrist_x = hand_landmarks.landmark[0].x * WIDTH
            if wrist_x < WIDTH/2:
                # Left hand controls spaceship
                if open_hand(hand_landmarks):
                    left_hand_action = "up"
                elif is_fist(hand_landmarks):
                    left_hand_action = "down"
            else:
                # Right hand controls shooting/boost
                if index_up(hand_landmarks):
                    right_hand_action = "shoot"
                elif is_fist(hand_landmarks):
                    right_hand_action = "boost"

    # Spaceship movement
    if left_hand_action == "up":
        spaceship_pos[1] -= SPACESHIP_SPEED
    elif left_hand_action == "down":
        spaceship_pos[1] += SPACESHIP_SPEED

    # Keep spaceship inside window
    spaceship_pos[1] = max(0, min(HEIGHT-80, spaceship_pos[1]))
    spaceship_pos[0] = max(0, min(WIDTH-80, spaceship_pos[0]))

    # Shooting
    if right_hand_action == "shoot":
        if len(bullets)==0 or time.time()-prev_time > 0.3:  # Delay to prevent spam
            bullets.append([spaceship_pos[0]+30, spaceship_pos[1]])
            prev_time = time.time()

    # Move bullets
    bullets = [[b[0]+BULLET_SPEED, b[1]] for b in bullets if b[0]+BULLET_SPEED < WIDTH]

    # Move asteroids
    for a in asteroids:
        a[0] -= ASTEROID_SPEED
        if a[0]<0:
            a[0] = random.randint(WIDTH, WIDTH+400)
            a[1] = random.randint(50, HEIGHT-100)

    # Check collisions
    new_bullets = []
    for b in bullets:
        hit = False
        for a in asteroids:
            if a[0]<b[0]<a[0]+50 and a[1]<b[1]<a[1]+50:
                # Reset asteroid
                a[0] = random.randint(WIDTH, WIDTH+400)
                a[1] = random.randint(50, HEIGHT-100)
                hit = True
                break
        if not hit:
            new_bullets.append(b)
    bullets = new_bullets

    # Draw everything
    overlay_image(frame, SPACESHIP_IMG, spaceship_pos[0], spaceship_pos[1])
    for a in asteroids:
        overlay_image(frame, ASTEROID_IMG, int(a[0]), int(a[1]))
    for b in bullets:
        overlay_image(frame, BULLET_IMG, int(b[0]), int(b[1]))

    cv2.imshow("Space Fly Game", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
