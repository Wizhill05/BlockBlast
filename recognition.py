from PIL import Image, ImageDraw, ImageFont, ImageTk
import os
import tkinter as tk
from tkinter import ttk, messagebox
from functools import partial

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


class ImageClassifierGUI:
    def __init__(self, root, folder_path):
        self.root = root
        self.root.title("Image Classifier")
        self.folder_path = folder_path
        self.current_image_index = 0
        self.last_classification = None
        self.last_classified_photo = None
        self.last_classified_name = None

        # Create necessary directories
        os.makedirs("Data", exist_ok=True)
        os.makedirs(os.path.join("screenshots", "done"), exist_ok=True)
        for key_name in Key.keys():
            os.makedirs(os.path.join("Data", key_name), exist_ok=True)

        # Get list of images
        self.image_files = [
            f
            for f in os.listdir(folder_path)
            if os.path.isfile(os.path.join(folder_path, f))
            and f.lower().endswith(".png")
        ]

        if not self.image_files:
            messagebox.showerror(
                "Error", "No PNG images found in the specified folder!"
            )
            self.root.quit()
            return

        # Set window size and make it resizable
        self.root.geometry("1200x800")
        self.root.minsize(1000, 600)

        # Configure root grid
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=0)

        # Create main layout
        self.create_layout()

        # Load first image
        self.load_next_image()

    def create_layout(self):
        # Create main frames
        self.left_frame = ttk.Frame(self.root, padding="10")
        self.left_frame.grid(row=0, column=0, sticky="nsew")

        # Configure left frame grid
        self.left_frame.grid_rowconfigure(0, weight=1)
        self.left_frame.grid_columnconfigure(0, weight=1)

        # Create last classification frame
        self.info_frame = ttk.Frame(self.left_frame)
        self.info_frame.grid(row=1, column=0, padx=5, pady=5, sticky="ew")

        # Configure info frame columns
        self.info_frame.grid_columnconfigure(0, weight=1)
        self.info_frame.grid_columnconfigure(1, weight=0)

        self.right_frame = ttk.Frame(self.root, padding="10")
        self.right_frame.grid(row=0, column=1, sticky="nsew")

        # Image display
        self.image_label = ttk.Label(self.left_frame, background="black")
        self.image_label.grid(row=0, column=0, padx=5, pady=5)

        # Info panel layout
        info_left = ttk.Frame(self.info_frame)
        info_left.grid(row=0, column=0, sticky="w")

        # Last classification label
        self.last_class_label = ttk.Label(info_left, text="Last classification: None")
        self.last_class_label.grid(row=0, column=0, sticky="w")

        # Last image name label
        self.last_image_name = ttk.Label(info_left, text="Last image: None")
        self.last_image_name.grid(row=1, column=0, sticky="w")

        # Last image thumbnail
        self.last_image_label = ttk.Label(self.info_frame)
        self.last_image_label.grid(row=0, column=1, rowspan=2, padx=(10, 0))

        # Create buttons for each key type
        self.create_classification_buttons()

    def create_pattern_image(self, pattern, square_size=15):  # Fixed square size
        # Calculate dimensions
        pattern_height = len(pattern)
        pattern_width = len(pattern[0])

        # Fixed square size and padding
        padding = 4

        # Calculate image dimensions based on fixed square size
        img_width = pattern_width * square_size
        img_height = pattern_height * square_size

        # Create image with padding
        total_width = img_width + (2 * padding)
        total_height = img_height + (2 * padding)
        img = Image.new("RGB", (total_width, total_height), "black")
        draw = ImageDraw.Draw(img)

        # Draw the pattern with fixed square size
        for y, row in enumerate(pattern):
            for x, cell in enumerate(row):
                if cell == 1:
                    x1 = padding + (x * square_size)
                    y1 = padding + (y * square_size)
                    x2 = x1 + square_size - 1
                    y2 = y1 + square_size - 1
                    # Draw filled square with outline
                    draw.rectangle([x1, y1, x2, y2], fill="white", outline="#444444")

        return ImageTk.PhotoImage(img)

    def create_classification_buttons(self):
        # Create a canvas with scrollbar for buttons
        canvas = tk.Canvas(
            self.right_frame, width=350
        )  # Increased width for better layout
        scrollbar = ttk.Scrollbar(
            self.right_frame, orient="vertical", command=canvas.yview
        )
        buttons_frame = ttk.Frame(canvas)

        canvas.configure(yscrollcommand=scrollbar.set)

        # Bind mouse wheel events to the canvas
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind_all("<MouseWheel>", _on_mousewheel)

        # Also bind mouse wheel to the buttons frame
        buttons_frame.bind(
            "<MouseWheel>",
            lambda e: canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"),
        )

        # Grid layout for scrollable frame
        canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        # Create a window in the canvas for the buttons
        canvas.create_window((0, 0), window=buttons_frame, anchor="nw")

        # Store PhotoImage references to prevent garbage collection
        self.pattern_images = []

        # Create a button and label for each key type
        for i, (key_name, pattern) in enumerate(Key.items()):
            # Create container frame for each button row
            frame = ttk.Frame(buttons_frame)
            frame.grid(row=i, column=0, padx=5, pady=2, sticky="ew")

            # Create pattern image
            pattern_img = self.create_pattern_image(pattern)
            self.pattern_images.append(pattern_img)  # Keep reference

            # Create image label
            img_label = ttk.Label(frame, image=pattern_img, background="white")
            img_label.grid(row=0, column=0, padx=(0, 5))

            # Create button with text
            btn = ttk.Button(
                frame,
                text=f"[{i}] {key_name}",
                command=partial(self.classify_image, key_name),
            )
            btn.grid(row=0, column=1, sticky="ew")

            # Make button expand to fill space
            frame.grid_columnconfigure(1, weight=1)

        # Update scroll region
        buttons_frame.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox("all"))

        # Make the canvas expand with the window
        self.right_frame.grid_columnconfigure(0, weight=1)
        self.right_frame.grid_rowconfigure(0, weight=1)

    def load_next_image(self):
        if self.current_image_index >= len(self.image_files):
            messagebox.showinfo("Complete", "All images have been classified!")
            self.root.quit()
            return

        # Load and display the image
        img_path = os.path.join(
            self.folder_path, self.image_files[self.current_image_index]
        )
        img = Image.open(img_path)
        img = img.resize((500, 500))

        # Resize image to fit the window (max 1000x800)
        display_size = (1000, 800)
        img.thumbnail(display_size, Image.LANCZOS)

        # Convert to PhotoImage for display
        self.current_photo = ImageTk.PhotoImage(img)
        self.image_label.configure(image=self.current_photo)

        # Update window title with current progress
        self.root.title(
            f"Image Classifier - {self.current_image_index + 1}/{len(self.image_files)}"
        )

    def create_thumbnail(self, img_path, size=(150, 150)):
        img = Image.open(img_path)
        img.thumbnail(size, Image.LANCZOS)
        return ImageTk.PhotoImage(img)

    def classify_image(self, category_name):
        if self.current_image_index >= len(self.image_files):
            return

        img_file = self.image_files[self.current_image_index]
        img_path = os.path.join(self.folder_path, img_file)

        # Create destination paths
        dest_folder = os.path.join("Data", category_name)
        dest_path = os.path.join(dest_folder, img_file)
        done_folder = os.path.join("screenshots", "done")
        done_path = os.path.join(done_folder, img_file)

        # Create thumbnail before moving the file
        self.last_classified_photo = self.create_thumbnail(img_path)

        # Copy and move files
        from shutil import copy2, move

        copy2(img_path, dest_path)
        move(img_path, done_path)

        # Update last classification and image information
        self.last_classification = category_name
        self.last_class_label.configure(text=f"Last classification: {category_name}")
        self.last_image_name.configure(text=f"Last image: {img_file}")
        self.last_image_label.configure(image=self.last_classified_photo)

        # Move to next image
        self.current_image_index += 1
        self.load_next_image()


def classify_images(folder_path):
    root = tk.Tk()
    ImageClassifierGUI(root, folder_path)  # Create GUI instance
    root.mainloop()


if __name__ == "__main__":
    pass
    # show_key()
    # classify_images("screenshots/single")
