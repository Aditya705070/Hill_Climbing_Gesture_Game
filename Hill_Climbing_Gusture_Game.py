import cv2
from cvzone.HandTrackingModule import HandDetector
from pynput import keyboard as kb
from pynput.keyboard import Key, Controller

# Initialize camera and hand detector
cap = cv2.VideoCapture(0)
cap.set(3, 720)  # Set width
cap.set(4, 420)  # Set height
detector = HandDetector(detectionCon=0.7, maxHands=1)
keyboard = Controller()

exit_flag = False  # Flag to signal exit

# Keyboard listener callback to set exit flag on pressing 'q'
def on_press(key):
    global exit_flag
    try:
        if key.char.lower() == 'q':
            print("Q pressed, exiting game...")
            exit_flag = True
            return False  # Stop the listener
    except AttributeError:
        pass

listener = kb.Listener(on_press=on_press)
listener.start()  # Run listener in background

while True:
    success, img = cap.read()
    if not success or exit_flag:
        break

    # Detect hands and draw landmarks
    hands, img = detector.findHands(img)

    if hands:
        fingers = detector.fingersUp(hands[0])

        # Display text on screen based on finger gesture
        if fingers == [1, 1, 1, 1, 1]:
            cv2.putText(img, "GAS", (50, 100), cv2.FONT_HERSHEY_SIMPLEX,
                        2, (0, 255, 0), 5)
        elif fingers == [0, 0, 0, 0, 0]:
            cv2.putText(img, "BRAKE", (50, 100), cv2.FONT_HERSHEY_SIMPLEX,
                        2, (0, 0, 255), 5)

        # Control logic based on finger gestures
        if fingers == [0, 0, 0, 0, 0]:  # Closed hand (brake)
            keyboard.press(Key.left)
            keyboard.release(Key.right)
        elif fingers == [1, 1, 1, 1, 1]:  # Open hand (accelerate)
            keyboard.press(Key.right)
            keyboard.release(Key.left)
        else:  # Any other gesture (release both keys)
            keyboard.release(Key.left)
            keyboard.release(Key.right)

    cv2.imshow("Gesture-Controlled Hill Climb Racing", img)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# Release resources
cap.release()
cv2.destroyAllWindows()
listener.stop()  # Stop listener if still running

