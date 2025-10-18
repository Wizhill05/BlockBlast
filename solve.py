from PIL import Image, ImageDraw, ImageFont
import os

Key = {
    "vertical_line_2": [[1], [1]],
    "vertical_line_3": [
        [1],
        [1],
        [1],
    ],
    "vertical_line_4": [
        [1],
        [1],
        [1],
        [1],
    ],
    "vertical_line_5": [
        [1],
        [1],
        [1],
        [1],
        [1],
    ],
    "horizontal_line_2": [[1, 1]],
    "horizontal_line_3": [[1, 1, 1]],
    "horizontal_line_4": [[1, 1, 1, 1]],
    "horizontal_line_5": [[1, 1, 1, 1, 1]],
    "slash": [[0, 0, 1], [0, 1, 0], [1, 0, 0]],
    "backslash": [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
    "small_slash": [[0, 1], [1, 0]],
    "small_backslash": [[1, 0], [0, 1]],
    "cube_1": [[1]],
    "cube_2": [[1, 1], [1, 1]],
    "cube_3": [
        [1, 1, 1],
        [1, 1, 1],
        [1, 1, 1],
    ],
    "tall_L_1": [[1, 0], [1, 0], [1, 1]],
    "tall_L_2": [[1, 1, 1], [1, 0, 0]],
    "tall_L_3": [[1, 1], [0, 1], [0, 1]],
    "tall_L_4": [[0, 0, 1], [1, 1, 1]],
    "short_L_1": [[1, 0, 0], [1, 1, 1]],
    "short_L_2": [[1, 1], [1, 0], [1, 0]],
    "short_L_3": [[1, 1, 1], [0, 0, 1]],
    "short_L_4": [[0, 1], [0, 1], [1, 1]],
    "equal_L_1": [[1, 0, 0], [1, 0, 0], [1, 1, 1]],
    "equal_L_2": [[1, 1, 1], [1, 0, 0], [1, 0, 0]],
    "equal_L_3": [[1, 1, 1], [0, 0, 1], [0, 0, 1]],
    "equal_L_4": [[0, 0, 1], [0, 0, 1], [1, 1, 1]],
    "tiny_L_1": [[1, 0], [1, 1]],
    "tiny_L_2": [[1, 1], [1, 0]],
    "tiny_L_3": [[1, 1], [0, 1]],
    "tiny_L_4": [[0, 1], [1, 1]],
    "T_1": [[1, 1, 1], [0, 1, 0]],
    "T_2": [[0, 1], [1, 1], [0, 1]],
    "T_3": [[0, 1, 0], [1, 1, 1]],
    "T_4": [[1, 0], [1, 1], [1, 0]],
    "S_1": [[0, 1, 1], [1, 1, 0]],
    "S_2": [[1, 0], [1, 1], [0, 1]],
    "S_flipped_1": [[1, 1, 0], [0, 1, 1]],
    "S_flipped_2": [[0, 1], [1, 1], [1, 0]],
    "rect_1": [[1, 1, 1], [1, 1, 1]],
    "rect_2": [[1, 1], [1, 1], [1, 1]],
}


def show_key():
    img = Image.new("RGB", (1000, 1600), "black")
    draw = ImageDraw.Draw(img)

    # Set up font
    try:
        font = ImageFont.truetype("arial.ttf", 20)
    except Exception:
        font = ImageFont.load_default()

    # Calculate layout
    blocks_per_row = 6
    block_size = 16  # Size of each cell in the block
    spacing = 150  # Space between blocks
    margin = 20  # Margin from the edges

    current_x = margin
    current_y = margin
    max_height_in_row = 0

    # Convert dictionary items to list for indexed access
    key_items = list(Key.items())

    # Draw each block
    for i, (name, pattern) in enumerate(key_items):
        pattern_height = len(pattern)

        # Draw the block pattern
        for y, row in enumerate(pattern):
            for x, cell in enumerate(row):
                if cell == 1:
                    x1 = current_x + x * block_size
                    y1 = current_y + y * block_size
                    x2 = x1 + block_size
                    y2 = y1 + block_size
                    draw.rectangle([x1, y1, x2, y2], fill="white", outline="gray")

        # Draw the block name with index
        text_x = current_x
        text_y = current_y + pattern_height * block_size + 5
        label = f"[{i}] {name}"
        draw.text((text_x, text_y), label, fill="white", font=font)

        # Update max height in current row
        current_block_height = pattern_height * block_size + 30  # height + text space
        max_height_in_row = max(max_height_in_row, current_block_height)

        # Move to next position
        if (i + 1) % blocks_per_row == 0:
            current_x = margin
            current_y += max_height_in_row + spacing
            max_height_in_row = 0
        else:
            current_x += spacing

    img.show()
    img.save("key_reference.png")
    return key_items  # Return the items list for use in classify_images


def classify_images(folder_path):
    key_items = show_key()

    # Create necessary directories
    os.makedirs("Data", exist_ok=True)
    os.makedirs(os.path.join("screenshots", "done"), exist_ok=True)

    for key_name in Key.keys():
        os.makedirs(os.path.join("Data", key_name), exist_ok=True)

    valid_extensions = [".png"]
    image_files = [
        f
        for f in os.listdir(folder_path)
        if os.path.isfile(os.path.join(folder_path, f))
        and any(f.lower().endswith(ext) for ext in valid_extensions)
    ]

    print(f"Found {len(image_files)} images to classify.")
    print("Enter the index number shown in the key reference for each image.")
    print("Press Ctrl+C to stop classification at any time.")

    try:
        for img_file in image_files:
            img_path = os.path.join(folder_path, img_file)

            # Display the image
            img = Image.open(img_path)
            img.show()

            # Get user classification
            while True:
                try:
                    idx = int(input(f"\nClassify {img_file} (enter index number): "))
                    if 0 <= idx < len(key_items):
                        break
                    print(
                        f"Please enter a valid index between 0 and {len(key_items) - 1}"
                    )
                except ValueError:
                    print("Please enter a valid number")

            # Get the category name from the index
            category_name = key_items[idx][0]

            # Create destination path and copy the file
            dest_folder = os.path.join("Data", category_name)
            dest_path = os.path.join(dest_folder, img_file)

            # Copy the image to its category folder
            from shutil import copy2, move

            # First copy to the category folder
            copy2(img_path, dest_path)

            # Then move the original file to the done folder
            done_folder = os.path.join("screenshots", "done")
            done_path = os.path.join(done_folder, img_file)
            move(img_path, done_path)

            print(f"Classified as {category_name} and copied to {dest_path}")
            print(f"Original file moved to {done_path}")

            # Close the image to prevent too many open windows
            img.close()

    except KeyboardInterrupt:
        print("\nClassification stopped by user.")

    print("\nClassification complete!")


# show_key()
classify_images("screenshots/single")
