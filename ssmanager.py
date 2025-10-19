from PIL import Image
import numpy as np
import subprocess
import cv2
import random
import string


def generate_name(length=10):
    characters = string.ascii_letters
    random_string = "".join(random.choices(characters, k=length))
    return random_string


def distance(p1, p2):
    x1, y1, z1 = p1
    x2, y2, z2 = p2

    distance = ((x2 - x1) ** 2 + (y2 - y1) ** 2 + (z2 - z1) ** 2) ** 0.5
    return distance


def board(fullss):
    ss = fullss.crop((63, 582, 1017, 1536))
    ss.save("screenshots/currentgrab.png")
    ss.save(f"screenshots/region_grab/{generate_name()}.png")

    image = ss.resize((8, 8), resample=4)
    image.save("screenshots/currentresized.png")
    image.save(f"screenshots/region_grab_resized/{generate_name()}.png")

    arr = np.array([[1] * 8] * 8)

    for i in range(8):
        for j in range(8):
            if distance(image.getpixel((i, j)), (29, 36, 69)) < 20:
                arr[i][j] = 0
            else:
                arr[i][j] = 1

    scaled_array = arr.T * 255
    scaled_array = scaled_array.astype(np.uint8)
    img = Image.fromarray(scaled_array, mode="L")
    img.save("screenshots/currentbw.png")
    img.save(f"screenshots/bw/{generate_name()}.png")

    return arr.T


def shapes(fullss):
    bounding_box = (63, 582, 1017, 1536)
    middleofboxes = 1820
    width = bounding_box[2] - bounding_box[0]

    bounding_box = (
        bounding_box[0],
        middleofboxes - width / 6,
        bounding_box[2],
        middleofboxes + width / 6,
    )
    fullss.save(f"screenshots/fullss/{generate_name()}.png")

    ss = fullss.crop(bounding_box)
    ss = ss.resize((150, 50), resample=4)

    # ss = ss.filter(ImageFilter.EDGE_ENHANCE_MORE)
    # ss = ss.filter(ImageFilter.EDGE_ENHANCE)
    # ss = enhancer.enhance(4)

    pixels = ss.load()
    for x in range(ss.width):
        for y in range(ss.height):
            if distance(ss.getpixel((x, y)), (62, 83, 149)) < 20:
                pixels[x, y] = (0, 0, 0)

    pixels = ss.load()
    for x in range(ss.width):
        for y in range(ss.height):
            if distance(ss.getpixel((x, y)), (45, 65, 131)) < 12:
                pixels[x, y] = (0, 0, 0)

    ss = ss.convert("L")
    ss = ss.point(lambda x: 0 if x < 1 else 255)
    ss = ss.convert("1")
    b1 = ss.crop((0, 0, 50, 50))
    b2 = ss.crop((50, 0, 100, 50))
    b3 = ss.crop((100, 0, 150, 50))

    b1.save(f"screenshots/single/{generate_name()}.png")
    b2.save(f"screenshots/single/{generate_name()}.png")
    b3.save(f"screenshots/single/{generate_name()}.png")

    b1.save("screenshots/currentb1.png")
    b2.save("screenshots/currentb2.png")
    b3.save("screenshots/currentb3.png")

    return (b1, b2, b3)


def get_adb_screenshot(adb_path="adb"):
    command = [adb_path, "exec-out", "screencap", "-p"]
    try:
        process = subprocess.run(command, capture_output=True, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error executing ADB command: {e}")
        print(f"Stderr: {e.stderr.decode()}")
        return None
    except FileNotFoundError:
        print(
            f"Error: ADB not found at path '{adb_path}'. Ensure it's installed and in your system PATH."
        )
        return None

    image_bytes = process.stdout
    image_bytes = image_bytes.replace(b"\r\r\n", b"\n")

    np_array = np.frombuffer(image_bytes, dtype=np.uint8)
    image_bgr = cv2.imdecode(np_array, cv2.IMREAD_COLOR)

    if image_bgr is None:
        print(
            "Error: Could not decode image data. Check if the device is connected and image data is valid."
        )
        return None
    image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)

    return Image.fromarray(image_rgb)


if __name__ == "__main__":
    pass
    # board()
    # shapes()
