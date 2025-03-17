import cv2
import numpy as np

def warp_text_to_panorama_transparent(equirect_image, text, yaw, pitch, font_scale=1, color=(0, 255, 0, 255), thickness=2):
    """
    Warps text onto an equirectangular image in 3D space with proper transparency handling.

    :param equirect_image: Loaded equirectangular image (OpenCV format, BGR or BGRA)
    :param text: The text to overlay.
    :param yaw: Yaw angle in degrees (-180 to 180).
    :param pitch: Pitch angle in degrees (-30 to 90).
    :param font_scale: Font size for the text.
    :param color: Text color (default: green with full opacity).
    :param thickness: Thickness of the text.
    :return: Equirectangular image with correctly warped text overlay.
    """
    h, w, c = equirect_image.shape

    # Ensure image is in BGRA format
    if c == 3:
        equirect_image = cv2.cvtColor(equirect_image, cv2.COLOR_BGR2BGRA)

    # Convert yaw (-180 to 180) to longitude (-π to π)
    lon = np.radians(yaw)

    # Convert pitch (-30 to 90) to latitude (-π/2 to π/2)
    lat = np.radians(pitch)

    # Calculate text size
    text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)[0]
    text_w, text_h = text_size

    # Create a transparent text canvas (RGBA)
    text_canvas = np.zeros((h, w, 4), dtype=np.uint8)

    # Draw the text
    cv2.putText(text_canvas, text, (5, text_h + 5), cv2.FONT_HERSHEY_SIMPLEX, font_scale, color, thickness, cv2.LINE_AA)
    cv2.rectangle(text_canvas, (30, 50), (50, 100), (255, 0, 255))

    # Generate grid for warping
    # text_h, text_w = text_canvas.shape[:2]
    x_range = np.linspace(-1, 1, w)
    y_range = np.linspace(-1, 1, h)
    xv, yv = np.meshgrid(x_range, y_range)

    # Convert grid to spherical coordinates
    zv = np.ones_like(xv)
    vecs = np.stack((xv, yv, zv), axis=-1)
    vecs /= np.linalg.norm(vecs, axis=-1, keepdims=True)

    # Apply rotation based on yaw and pitch
    Ry = np.array([
        [np.cos(lon), 0, np.sin(lon)],
        [0, 1, 0],
        [-np.sin(lon), 0, np.cos(lon)]
    ])
    
    Rp = np.array([
        [1, 0, 0],
        [0, np.cos(lat), -np.sin(lat)],
        [0, np.sin(lat), np.cos(lat)]
    ])

    R = Ry @ Rp
    vecs = vecs @ R.T

    # Convert back to equirectangular coordinates
    lon_new = np.arctan2(vecs[..., 0], vecs[..., 2])
    lat_new = np.arcsin(vecs[..., 1])

    # Map to pixel coordinates in the equirectangular image
    px = ((lon_new / (2 * np.pi) + 0.5) * w).astype(np.uint8)
    py = ((lat_new / np.pi - 0.5) * h).astype(np.uint8)

    # Create an overlay for blending
    # overlay = np.zeros_like(equirect_image, dtype=np.uint8)

    # Warp the text onto the overlay
    # print(px, py)
    warped_text = text_canvas[py, px]
    print("Warped", warped_text, np.max(warped_text))

    # Overlay directly onto equirectangular image
    # overlay = cv2.addWeighted(equirect_image, 1, warped_text, 1, 0)

    return warped_text

# Load equirectangular panorama
equirect_image = cv2.imread("./sample-panoramas/output2.png", cv2.IMREAD_UNCHANGED)

# Define text parameters
# text = "HELLO WORLD!"
# yaw = -2    # Horizontal angle (-180 to 180)
# pitch = 5  # Vertical angle (-30 to 90)

# Apply the warping and overlay
# result = warp_text_to_panorama_transparent(equirect_image, text, yaw, pitch)

# Show the result
cv2.imshow("Warped Text Overlay", equirect_image)
cv2.waitKey(0)
cv2.imwrite("sample-panoramas/warped_text.jpg", result)
cv2.destroyAllWindows()
