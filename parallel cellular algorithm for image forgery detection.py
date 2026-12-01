
import random
import tkinter as tk
from PIL import Image, ImageDraw, ImageTk
from concurrent.futures import ThreadPoolExecutor

# =====================================
# 1. CREATE SAMPLE IMAGE
# =====================================

def create_sample_image():

    random.seed(10)

    image = Image.new("RGB", (384, 256))
    pixels = image.load()

    # Create random background
    for y in range(256):
        for x in range(384):
            pixels[x, y] = (
                random.randint(30, 180),
                random.randint(30, 180),
                random.randint(30, 180)
            )

    # Create patterned object
    patch = Image.new("RGB", (64, 64))
    p = patch.load()

    for i in range(64):
        for j in range(64):
            p[j, i] = (
                (i * 4 + j * 2) % 255,
                (i * 3 + j * 5) % 255,
                (i * 7 + j * 3) % 255
            )

    draw = ImageDraw.Draw(patch)
    draw.ellipse(
        (12, 12, 52, 52),
        outline="white",
        width=3
    )

    # Original object
    image.paste(patch, (64, 64))

    # Copy-paste forged object
    image.paste(patch.copy(), (288, 160))

    image.save("sample_input.png")

    return image


# =====================================
# 2. DIVIDE IMAGE INTO CELLS
# =====================================

def divide_into_cells(gray, cell_size=32):

    cells = []

    width, height = gray.size

    for y in range(0, height, cell_size):
        for x in range(0, width, cell_size):

            block = gray.crop((
                x, y,
                min(x + cell_size, width),
                min(y + cell_size, height)
            ))

            feature = block.resize((16, 16)).getdata()

            cells.append({
                "x": x,
                "y": y,
                "feature": list(feature)
            })

    return cells


# =====================================
# 3. CELLULAR COMPARISON
# =====================================

def process_cell(index, cells):

    matches = []

    current = cells[index]

    for j in range(index + 1, len(cells)):

        other = cells[j]

        distance = (
            (current["x"] - other["x"]) ** 2 +
            (current["y"] - other["y"]) ** 2
        ) ** 0.5

        # Ignore nearby cells
        if distance < 64:
            continue

        difference = sum(
            abs(a - b)
            for a, b in zip(
                current["feature"],
                other["feature"]
            )
        ) / len(current["feature"])

        # Find similar distant cells
        if difference < 4:
            matches.append((index, j))

    return matches


# =====================================
# 4. PARALLEL CELLULAR ALGORITHM
# =====================================

def parallel_cellular_algorithm(image):

    gray = image.convert("L")

    cells = divide_into_cells(gray, 32)

    print("Total cells:", len(cells))
    print("Processing cells in parallel...")

    with ThreadPoolExecutor(max_workers=4) as executor:

        results = list(
            executor.map(
                lambda i: process_cell(i, cells),
                range(len(cells))
            )
        )

    matches = [
        match
        for result in results
        for match in result
    ]

    print("Matching pairs:", len(matches))

    # =================================
    # 5. GENERATE SUSPICIOUS MASK
    # =================================

    mask = Image.new("L", image.size, 0)

    draw = ImageDraw.Draw(mask)

    for i, j in matches:

        for index in (i, j):

            x = cells[index]["x"]
            y = cells[index]["y"]

            draw.rectangle(
                (x, y, x + 31, y + 31),
                fill=255
            )

    # =================================
    # 6. HIGHLIGHT SUSPICIOUS REGIONS
    # =================================

    red_overlay = Image.new("RGB", image.size, "red")

    blended = Image.blend(
        image,
        red_overlay,
        0.5
    )

    output = Image.composite(
        blended,
        image,
        mask
    )

    return output, mask, matches


# =====================================
# 7. MAIN PROGRAM
# =====================================

if __name__ == "__main__":

    print("\nIMAGE FORGERY DETECTION")
    print("======================")

    image = create_sample_image()

    print("Input image created successfully")

    output, mask, matches = (
        parallel_cellular_algorithm(image)
    )

    # Save results
    output.save("detected_output.png")
    mask.save("suspicious_mask.png")

    if matches:
        print("\nPossible copy-move forgery detected!")
    else:
        print("\nNo matching regions found.")

    print("\nOutput files saved successfully!")

    # =================================
    # 8. DISPLAY RESULTS
    # =================================

    root = tk.Tk()

    root.title("Image Forgery Detection")

    images = [
        (image, "Original Input Image"),
        (mask, "Suspicious Region Mask"),
        (output, "Forgery Detection Result")
    ]

    for img, title in images:

        frame = tk.Frame(root, padx=10, pady=10)
        frame.pack(side=tk.LEFT)

        label = tk.Label(
            frame,
            text=title,
            font=("Arial", 11, "bold")
        )
        label.pack()

        display_img = img.resize((384, 256))

        photo = ImageTk.PhotoImage(display_img)

        image_label = tk.Label(
            frame,
            image=photo
        )
        image_label.image = photo
        image_label.pack()

    root.mainloop()
