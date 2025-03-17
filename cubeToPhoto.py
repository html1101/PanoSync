import cv2
import numpy as np
# import matplotlib.pyplot as plt
import threading
import asyncio
import websockets
import json

EPSILON = 0.001
CAMERA_IP = "192.168.15.115"
yaw = 0
pitch = 0
fovh = 72.5
fovv = 44.8
perspective = None
image_path = "sample-panoramas/wind-tan.jpg"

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


dims = (600, 370)

async def listen_to_movement():
    global yaw
    global pitch
    global fovh
    global fovv
    global perspective
    equirect_image = cv2.imread(image_path)
    async with websockets.connect(F"ws://{CAMERA_IP}:5173/wsapi") as websocket:
        while True:
            # Get the response + parse it
            message = await websocket.recv()
            parseMsg = json.loads(message)
            # Get the yaw and pitch from the websocket
            yaw = parseMsg['x']
            pitch = -parseMsg['y']

            fovh=72.5 / (1 + (parseMsg['z'] + EPSILON) / 5)
            fovv=44.8 / (1 + (parseMsg['z'] + EPSILON) / 5)
            perspective = direction_to_perspective(equirect_image, yaw, pitch, fovh, fovv, dims)

stream_thread = threading.Thread(target=asyncio.run, args=(listen_to_movement(),))
stream_thread.start()
# asyncio.run(listen_to_movement())

direction = np.array([1.0, 0.0, 0.0])
def stream_rtsp(image_path, rtsp_url, threshold = False):
    """Streams the perspective view over RTSP."""
    
    cap = cv2.VideoCapture(F"rtsp://{CAMERA_IP}:554/stream1")
    fourcc = cv2.VideoWriter_fourcc(*'H264')
    out = cv2.VideoWriter(rtsp_url, fourcc, 30.0, dims)
    
    def update_stream():
        while True:
            ret, frame = cap.read()
    
            # if frame is read correctly ret is True
            if not ret or perspective is None:
                continue

            # direction[0] = np.cos(np.radians(yaw)) * np.cos(np.radians(pitch))
            # direction[1] = np.sin(np.radians(pitch))
            # direction[2] = 1.0 np.sin(np.radians(yaw)) * np.cos(np.radians(pitch))
            # print("Got pos: ", yaw, pitch, fovh, fovv)
            # perspective = direction_to_perspective(equirect_image, yaw, pitch, fovh, fovv, dims)
            perspective_img = perspective
            # frame = cv2.resize(frame, dims)
            un_threshold = None
            if threshold:
                # Mask parts of frame and put them over perspective
                # _, mask1 = cv2.threshold(frame, thresh=230, maxval=255, type=cv2.THRESH_BINARY)
                # _, mask2 = cv2.threshold(frame, thresh=230, maxval=255, type=cv2.THRESH_BINARY_INV)
                # im_thresh_gray = cv2.bitwise_and(perspective, mask1)
                # un_threshold = cv2.bitwise_and(frame, mask2)
                # un_threshold = cv2.bitwise_or(un_threshold, im_thresh_gray)
                # Convert to grayscale and find edges
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                edges = cv2.Canny(gray, 50, 150)

                # Find contours
                contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

                # Create a blank mask
                mask = np.zeros_like(frame)

                # Draw contours on the mask
                cv2.drawContours(mask, contours, -1, (255, 255, 255), thickness=cv2.FILLED)

                # Get the largest contour
                contour = max(contours, key=cv2.contourArea)

                # Approximate contour to get four corners (assuming a quadrilateral)
                epsilon = 0.02 * cv2.arcLength(contour, True)
                approx = cv2.approxPolyDP(contour, epsilon, True)

                if len(approx) == 4:
                    # Define source and destination points for perspective transform
                    src_pts = np.array([[0, 0], [perspective_img.shape[1], 0], 
                                        [perspective_img.shape[1], perspective_img.shape[0]], 
                                        [0, perspective_img.shape[0]]], dtype="float32")
                    
                    dst_pts = approx.reshape(4, 2).astype("float32")
                    
                    # Compute perspective transform matrix
                    M = cv2.getPerspectiveTransform(src_pts, dst_pts)
                    
                    # Warp the overlay image
                    warped_perspective = cv2.warpPerspective(perspective_img, M, (frame.shape[1], frame.shape[0]))
                    
                    # Create a mask for blending
                    mask_warped = cv2.warpPerspective(mask, M, (frame.shape[1], frame.shape[0]))
                    
                    # Blend the overlay using the mask
                    result = cv2.bitwise_and(frame, cv2.bitwise_not(mask_warped))
                    print("Result: ", result)
                    un_threshold = cv2.add(result, warped_perspective)
            else:
                un_threshold = cv2.bitwise_or(frame, perspective)
            out.write(un_threshold)
            cv2.imshow("RTSP Stream", un_threshold)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        cap.release()
        out.release()
        cv2.destroyAllWindows()
    update_stream()

rtsp_url = "rtsp://localhost:8554/"
stream_rtsp(image_path, rtsp_url, True)

# Example usage
# image_path = "sample1.jpg"  # Replace with your image path
# interactive_viewer(image_path)
stream_thread.join()