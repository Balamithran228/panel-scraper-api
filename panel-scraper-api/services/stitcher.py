from PIL import Image
from io import BytesIO


def stitch_images(image_bytes_list):

    images = []
    for i, img_bytes in enumerate(image_bytes_list):
        try:
            img = Image.open(BytesIO(img_bytes)).convert("RGB")
            # Only skip tiny images (icons/thumbnails), keep ALL content panels
            if img.width >= 100 and img.height >= 100:
                images.append(img)
                print(f"  [stitch] Included image {i+1}: {img.width}x{img.height}")
            else:
                print(f"  [stitch] Skipped tiny image {i+1}: {img.width}x{img.height}")
        except Exception as e:
            print(f"  [stitch] Failed to open image {i+1}: {e}")

    if not images:
        raise ValueError("No valid panel images found")

    # Use the most common width (mode) to normalize all images
    target_width = max(set(img.width for img in images), key=lambda w: sum(1 for img in images if img.width == w))

    # Resize all images to the same width, preserving aspect ratio
    resized = []
    for img in images:
        if img.width != target_width:
            ratio = target_width / img.width
            new_height = int(img.height * ratio)
            img = img.resize((target_width, new_height), Image.LANCZOS)
        resized.append(img)

    total_height = sum(img.height for img in resized)

    combined = Image.new("RGB", (target_width, total_height))

    y_offset = 0

    for img in resized:
        combined.paste(img, (0, y_offset))
        y_offset += img.height

    output_path = "output.png"

    combined.save(output_path)

    return output_path
