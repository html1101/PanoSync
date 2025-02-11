import cv2
import numpy as np
# import matplotlib.pyplot as plt
import threading
import random
import asyncio
import websockets
import json

EPSILON = 0.001

def direction_to_perspective(equirect_image, yaw, pitch, fovh=72.5, fovv=44.8, output_size=(300, 185)):
    """
    Extracts a perspective view from an equirectangular image based on a given direction.
    :param equirect_image: Loaded equirectangular image (OpenCV format, BGR)
    :param direction: (x, y, z) direction vector
    :param fov: Field of view in degrees
    :param output_size: Output image size (width, height)
    :return: Extracted perspective image
    """
    # Get image dimensions
    h, w, _ = equirect_image.shape
    # Convert FOV to radians
    fov_radh = np.radians(fovh)
    fov_radv = np.radians(fovv)
    
    # Generate grid for output image
    x_range = np.linspace(-np.tan(fov_radh / 2), np.tan(fov_radh / 2), output_size[0])
    y_range = np.linspace(-np.tan(fov_radv / 2), np.tan(fov_radv / 2), output_size[1])
    xv, yv = np.meshgrid(x_range, -y_range)
    
    # Compute direction vectors for each pixel
    zv = np.ones_like(xv)
    vecs = np.stack((xv, yv, zv), axis=-1)
    vecs /= np.linalg.norm(vecs, axis=-1, keepdims=True)
    

    # Convert yaw and pitch to radians
    yaw_rad = np.radians(yaw)
    pitch_rad = np.radians(pitch)
    
    # Compute rotation matrix for yaw and pitch
    Ry = np.array([
        [np.cos(yaw_rad), 0, np.sin(yaw_rad)],
        [0, 1, 0],
        [-np.sin(yaw_rad), 0, np.cos(yaw_rad)]
    ])
    Rp = np.array([
        [1, 0, 0],
        [0, np.cos(pitch_rad), -np.sin(pitch_rad)],
        [0, np.sin(pitch_rad), np.cos(pitch_rad)]
    ])
    R = Ry @ Rp
    vecs = vecs @ R.T
    
    # Convert to spherical coordinates
    lon = np.arctan2(vecs[..., 0], vecs[..., 2])
    lat = np.arcsin(vecs[..., 1])
    
    # Map to pixel coordinates
    px = ((lon / (2 * np.pi) + 0.5) * w).astype(np.float32)
    py = ((0.5 - lat / np.pi) * h).astype(np.float32)
    
    # Sample the equirectangular image
    perspective_image = cv2.remap(equirect_image, px, py, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    
    return perspective_image

def interactive_viewer(image_path):
    """Creates an interactive viewer to adjust direction dynamically."""
    equirect_image = cv2.imread(image_path)
    direction = np.array([1.0, 0.0, 0.0])
    
    def update_view(x):
        yaw = cv2.getTrackbarPos("Yaw", "Viewer") - 180
        pitch = cv2.getTrackbarPos("Pitch", "Viewer") - 90
        direction[0] = np.cos(np.radians(yaw)) * np.cos(np.radians(pitch))
        direction[1] = np.sin(np.radians(pitch))
        direction[2] = np.sin(np.radians(yaw)) * np.cos(np.radians(pitch))
        print("New direction:", direction)
        perspective = direction_to_perspective(equirect_image, direction)
        cv2.imshow("Viewer", perspective)
    
    cv2.namedWindow("Viewer")
    cv2.createTrackbar("Yaw", "Viewer", 180, 360, update_view)
    cv2.createTrackbar("Pitch", "Viewer", 90, 180, update_view)
    update_view(0)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


direction = np.array([1.0, 0.0, 0.0])
def stream_rtsp(image_path, rtsp_url):
    """Streams the perspective view over RTSP."""
    equirect_image = cv2.imread(image_path)
    
    cap = cv2.VideoCapture(0)
    fourcc = cv2.VideoWriter_fourcc(*'H264')
    dims = (600, 370)
    out = cv2.VideoWriter(rtsp_url, fourcc, 30.0, dims)
    
    async def update_stream():
        async with websockets.connect("ws://10.20.30.18:5173/wsapi") as websocket:
            while True:
                # Get the response + parse it
                message = await websocket.recv()
                parseMsg = json.loads(message)
                print(message)
                # Get the yaw and pitch from the websocket
                yaw = parseMsg['x']
                pitch = -parseMsg['y']

                fovh=72.5 / (1 + (parseMsg['z'] + EPSILON) / 5)
                fovv=44.8 / (1 + (parseMsg['z'] + EPSILON) / 5)
                # direction[0] = np.cos(np.radians(yaw)) * np.cos(np.radians(pitch))
                # direction[1] = np.sin(np.radians(pitch))
                # direction[2] = 1.0 np.sin(np.radians(yaw)) * np.cos(np.radians(pitch))
                perspective = direction_to_perspective(equirect_image, yaw, pitch, fovh, fovv, dims)
                out.write(perspective)
                cv2.imshow("RTSP Stream", perspective)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
        cap.release()
        out.release()
        cv2.destroyAllWindows()
    
    # stream_thread = threading.Thread(target=update_stream)
    # stream_thread.start()
    asyncio.run(update_stream())

# Example usage
image_path = "bigImage.jpg"  # Replace with your image path
rtsp_url = "rtsp://localhost:8554/"
stream_rtsp(image_path, rtsp_url)

# Example usage
# image_path = "sample1.jpg"  # Replace with your image path
# interactive_viewer(image_path)
