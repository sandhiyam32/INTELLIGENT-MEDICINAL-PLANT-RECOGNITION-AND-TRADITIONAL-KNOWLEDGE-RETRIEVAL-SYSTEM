import numpy as np
from PIL import Image, ImageOps


IMAGE_SIZE = (224, 224)


def preprocess_image(image_file, image_size=IMAGE_SIZE):
    """Convert an uploaded image to the float32 tensor MobileNetV2 expects."""
    with Image.open(image_file) as image:
        image = ImageOps.exif_transpose(image).convert("RGB")
        pixels = np.asarray(image, dtype=np.uint8)
        max_channel = pixels.max(axis=2)
        height, width = max_channel.shape

        top = 0
        while top < height and np.mean(max_channel[top] < 25) > 0.98:
            top += 1
        bottom = height
        while bottom > top and np.mean(max_channel[bottom - 1] < 25) > 0.98:
            bottom -= 1
        left = 0
        while left < width and np.mean(max_channel[:, left] < 25) > 0.98:
            left += 1
        right = width
        while right > left and np.mean(max_channel[:, right - 1] < 25) > 0.98:
            right -= 1

        if bottom - top >= 32 and right - left >= 32:
            image = image.crop((left, top, right, bottom))
        image = ImageOps.pad(
            image,
            image_size,
            method=Image.Resampling.LANCZOS,
            color=(0, 0, 0),
            centering=(0.5, 0.5),
        )
        pixels = np.asarray(image, dtype=np.float32)
    return np.expand_dims(pixels, axis=0)
