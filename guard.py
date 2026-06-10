"""
AI Privacy Guard (Final + Image Capture)

- Stranger only → Lock + Save image
- Owner + Stranger → Minimize ALL windows
- Owner only → Do nothing
"""

import cv2
import torch
from facenet_pytorch import MTCNN, InceptionResnetV1
from PIL import Image
import time
import ctypes
import pyautogui
import os
import datetime

# -----------------------------
# 0. Wait for Screen Unlock (NEW)
# -----------------------------
def wait_for_unlock():
    print("Screen locked. Waiting for unlock...")
    lock_time = time.time()
    while True:
        time.sleep(2)
        try:
            if cap.read()[0]:  # If we can read frame, screen is unlocked
                elapsed = time.time() - lock_time
                print(f" Screen unlocked after {int(elapsed)}s. Resuming...")
                return True
        except:
            continue

# -----------------------------
# 1. Device
# -----------------------------
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print(f"[INFO] Running on: {device}")

# -----------------------------
# 2. Models
# -----------------------------
mtcnn = MTCNN(keep_all=True, device=device)
resnet = InceptionResnetV1(pretrained='vggface2').eval().to(device)

THRESHOLD = 0.7

# -----------------------------
# 3. Owner Encoding
# -----------------------------
def get_owner_embedding(path):
    img = Image.open(path).convert('RGB')
    face = mtcnn(img)

    if face is not None:
        face = face[0].unsqueeze(0).to(device)
        return resnet(face).detach()
    return None

print("[INFO] Encoding owner face...")
owner_emb = get_owner_embedding("owner.jpeg")

if owner_emb is None:
    print("No face found in owner.jpg")
    exit()

# -----------------------------
# 4. Create logs folder
# -----------------------------
os.makedirs("logs", exist_ok=True)

# -----------------------------
# 5. Webcam
# -----------------------------
cap = cv2.VideoCapture(0)

# -----------------------------
# 6. Control Variables
# -----------------------------
last_action_time = 0
ACTION_COOLDOWN = 3   # seconds
SYSTEM_LOCKED = False # NEW: Track if system is locked

# -----------------------------
# 7. Main Loop
# -----------------------------
print("\n AI Privacy Guard started. Press 'Q' to exit.")
print("=" * 50)

while True:
    # NEW: Check if system is locked
    if SYSTEM_LOCKED:
        print("Monitoring PAUSED (system locked)")
        wait_for_unlock()
        SYSTEM_LOCKED = False
        last_action_time = time.time()
        continue

    start_time = time.time()

    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    img_pil = Image.fromarray(rgb)

    boxes, _ = mtcnn.detect(img_pil) #bounding boxes
    faces = mtcnn(img_pil)

    owner_present = False
    stranger_present = False

    if faces is not None:
        faces = faces.to(device)

        with torch.no_grad():
            embeddings = resnet(faces)

        for i, emb in enumerate(embeddings):
            dist = torch.dist(owner_emb, emb).item()

            if boxes is not None:
                x1, y1, x2, y2 = map(int, boxes[i])
                color = (0, 255, 0) if dist < THRESHOLD else (0, 0, 255)

                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

                label = "OWNER" if dist < THRESHOLD else "STRANGER"
                cv2.putText(frame, label, (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

            if dist < THRESHOLD:
                owner_present = True
            else:
                stranger_present = True

    current_time = time.time()

    # -----------------------------
    # 8. DECISION LOGIC
    # -----------------------------
    if current_time - last_action_time > ACTION_COOLDOWN:

        if stranger_present and not owner_present:
            print("Stranger → Lock + Capture")

            # 📸 Save image
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"logs/stranger_{timestamp}.jpg"
            cv2.imwrite(filename, frame)
            print(f"📸 Saved: {filename}")

            #  Lock system
            ctypes.windll.user32.LockWorkStation()
            
            # NEW: Set flag to pause monitoring
            SYSTEM_LOCKED = True

            last_action_time = current_time

        elif stranger_present and owner_present:
            print("👥 Owner + Stranger → Minimize ALL windows")
            try:
                pyautogui.FAILSAFE = False
                pyautogui.hotkey("win", "m")
                pyautogui.FAILSAFE = True
            except Exception as e:
                print(f"⚠️  Could not minimize: {e}")

            last_action_time = current_time

        # owner only → do nothing

    # -----------------------------
    # 9. UI
    # -----------------------------
    if stranger_present and not owner_present:
        status = "INTRUDER"
        color = (0, 0, 255)
    elif stranger_present and owner_present:
        status = "MIXED"
        color = (0, 255, 255)
    else:
        status = "SAFE"
        color = (0, 255, 0)

    cv2.putText(frame, f"Status: {status}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

    fps = 1 / (time.time() - start_time)
    cv2.putText(frame, f"FPS: {int(fps)}", (10, 70),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

    # NEW: Show lock status
    if SYSTEM_LOCKED:
        cv2.putText(frame, "SYSTEM LOCKED", (10, 110),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

    cv2.imshow("AI Privacy Guard", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("\nExiting...")
        break

# -----------------------------
# Cleanup
# -----------------------------
cap.release()
cv2.destroyAllWindows()
print("✅ AI Privacy Guard stopped.")