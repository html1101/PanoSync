import threading
import time
import numpy as np
import cv2 as cv2
from cubeToPhoto import direction_to_perspective
import asyncio
import websockets
import json

# c = threading.Condition()
frame = None
val = 20

EPSILON = 0.001
CAMERA_IP = "192.168.15.115"

# Thread 1: Listen to the RTSP video coming from the camera
class ListenToRTSP(threading.Thread):
    def __init__(self, name):
        threading.Thread.__init__(self)
        self.name = name

    def run(self):
        global frame
        global val
        cap = cv2.VideoCapture("rtsp://192.168.15.115:554/stream1")
        if not cap.isOpened():
            print("Cannot open camera")
            exit()
        while True:
            # Capture frame-by-frame
            ret, fram = cap.read()
        
            # if frame is read correctly ret is True
            if not ret:
                continue
            # If frame is valid update
            print("Updating frame")
            frame = fram
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        cap.release()
        # cv2.destroyAllWindows()

a = ListenToRTSP("listenToRTSP")
# b = Thread_B("myThread_name_B")

# b.start()
a.start()

image_path = "bigImage.jpg"  # Replace with your image path
rtsp_url = "rtsp://localhost:8554/"

direction = np.array([1.0, 0.0, 0.0])
print("STREAMING OVER RTSP")
equirect_image = cv2.imread(image_path)

cap = cv2.VideoCapture(0)
dims = (600, 370)

def stream_rtsp(image_path, rtsp_url):
    """Streams the perspective view over RTSP."""
    equirect_image = cv2.imread(image_path)
    
    cap = cv2.VideoCapture(0)
    fourcc = cv2.VideoWriter_fourcc(*'H264')
    dims = (600, 370)
    out = cv2.VideoWriter(rtsp_url, fourcc, 30.0, dims)

    async def update_stream():
        async with websockets.connect(f"ws://{CAMERA_IP}:5173/wsapi") as websocket:
            while True:
                print("Awaiting response from websocket")
                message = await websocket.recv()
                parseMsg = json.loads(message)
                print("Got message: ", parseMsg)

                yaw = parseMsg['x']
                pitch = -parseMsg['y']

                fovh = 72.5 / (1 + (parseMsg['z'] + EPSILON) / 5)
                fovv = 44.8 / (1 + (parseMsg['z'] + EPSILON) / 5)

                perspective = direction_to_perspective(equirect_image, yaw, pitch, fovh, fovv, dims)

                # if frame is not None:
                    # overlayFrame = cv2.resize(frame.copy(), (perspective.shape[1], perspective.shape[0]))
                print("Overlaying RTSP:", perspective.shape)
                cv2.imshow("RTSP Stream", perspective)

                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

            cap.release()
            cv2.destroyAllWindows()
        
        asyncio.run(update_stream())

# Fix: Create a new event loop inside the thread
# loop = asyncio.new_event_loop()
# asyncio.set_event_loop(loop)
# loop.run_until_complete(update_stream())

image_path = "bigImage.jpg"  # Replace with your image path
rtsp_url = "rtsp://localhost:8554/"
stream_rtsp(image_path, rtsp_url)

# a.join()
# b.join()
