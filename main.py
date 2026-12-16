import argparse
import math
import random

import noise
import numpy as np
from PIL import Image, ImageDraw


def generate(seed, width, height, open):

    random.seed(seed)
    np.random.seed(seed)

    width = 1920
    height = 1080

    left_x = -width // 2
    right_x = width + width // 2
    top_y = -height // 2
    bottom_y = height + height // 2

    resolution = 10
    spacing = 34
    step_length = 3
    num_steps = 280

    jitter = 10

    object_x = random.randint(width // 4, 3 * width // 4)
    object_y = random.randint(height // 4, 3 * height // 4)
    object_radius = random.randint(60, 150)

    influence_radius = 240

    colors = [
        (245, 224, 220),
        (242, 205, 205),
        (245, 194, 231),
        (203, 166, 247),
        (243, 139, 168),
        (235, 160, 172),
        (250, 179, 135),
        (249, 226, 175),
        (166, 227, 161),
        (148, 226, 213),
        (137, 220, 235),
        (116, 199, 236),
        (137, 180, 250),
        (180, 190, 254),
    ]
    background = (30, 30, 46)

    large_scale = random.uniform(0.012, 0.035)
    detail_scale = random.uniform(0.035, 0.085)

    large_weight = random.uniform(0.55, 0.85)

    noise_offset_x = random.uniform(0, 1000)
    noise_offset_y = random.uniform(0, 1000)

    rotation = random.uniform(-math.pi, math.pi)

    num_col = (right_x - left_x) // resolution
    num_rows = (bottom_y - top_y) // resolution

    grid = np.zeros((num_rows, num_col))

    def distort_grid(grid, amount):
        for row in range(len(grid)):
            for col in range(len(grid[row])):
                grid[row][col] += random.uniform(-amount, amount)

    # generate grid of angles
    for row in range(num_rows):
        for col in range(num_col):

            # World coordinates of this grid cell
            world_x = left_x + col * resolution
            world_y = top_y + row * resolution

            large_noise = noise.pnoise2(
                col * large_scale + noise_offset_x, row * large_scale + noise_offset_y
            )

            detail_noise = noise.pnoise2(
                col * detail_scale + noise_offset_x, row * detail_scale + noise_offset_y
            )

            noise_val = large_noise * large_weight + detail_noise * (1 - large_weight)

            angle = (noise_val + 0.5) * math.tau + rotation

            # Distance from the obstacle
            dx = world_x - object_x
            dy = world_y - object_y

            distance = math.sqrt(dx**2 + dy**2)

            # Distort vectors around the obstacle
            if object_radius < distance < influence_radius:

                t = (influence_radius - distance) / (influence_radius - object_radius)

                strength = t * t * (3 - 2 * t)

                original_x = math.cos(angle)
                original_y = math.sin(angle)

                tangent_x = -dy / distance
                tangent_y = dx / distance

                # Choose the tangent direction closest to the original direction
                if original_x * tangent_x + original_y * tangent_y < 0:
                    tangent_x *= -1
                    tangent_y *= -1

                new_x = (1 - strength) * original_x + strength * tangent_x
                new_y = (1 - strength) * original_y + strength * tangent_y

                angle = math.atan2(new_y, new_x)

            grid[row][col] = angle

    image = Image.new("RGB", (width, height), background)
    draw = ImageDraw.Draw(image)

    starting_points = []

    for start_y in range(20, height, spacing):
        for start_x in range(20, width, spacing):
            x = start_x + random.uniform(-jitter, jitter)
            y = start_y + random.uniform(-jitter, jitter)

            starting_points.append((x, y))

    random.shuffle(starting_points)

    existing_points = []

    for start_x, start_y in starting_points:
        x = start_x
        y = start_y

        points = []

        for n in range(num_steps):
            # Stop at the circular obstacle
            distance_squared = (x - object_x) ** 2 + (y - object_y) ** 2

            if distance_squared < (object_radius + 3) ** 2:
                break

            # Convert image coordinates to grid coordinates
            col_index = int((x - left_x) / resolution)
            row_index = int((y - top_y) / resolution)

            if not (0 <= col_index < num_col and 0 <= row_index < num_rows):
                break

            points.append((x, y))

            angle = grid[row_index][col_index]

            x += step_length * math.cos(angle)
            y += step_length * math.sin(angle)

            # Stop if the curve leaves the image
            if not (0 <= x < width and 0 <= y < height):
                break

        if len(points) > 2:

            color = random.choice(colors)

            line_width = random.choices([1, 2, 3], weights=[75, 20, 5])[0]

            draw.line(points, fill=color, width=line_width)

            existing_points.extend(points)

    draw.ellipse(
        (
            object_x - object_radius,
            object_y - object_radius,
            object_x + object_radius,
            object_y + object_radius,
        ),
        outline=background,
        width=5,
    )

    return image


def main():
    parser = argparse.ArgumentParser(
        description="Flow-field wallpaper generator script"
    )

    parser.add_argument("-s", "--seed", type=int, default=None, help="Random seed")
    parser.add_argument("--width", type=int, default=1920, help="Width of image")
    parser.add_argument("--height", type=int, default=1080, help="Height of image")
    parser.add_argument(
        "-o",
        "--open",
        action="store_true",
        help="To open the image after generation",
    )

    args = parser.parse_args()

    image = generate(
        seed=args.seed, width=args.width, height=args.height, open=args.open
    )

    image.save(f"flowfield-{args.seed}.png")
    print(f"Imaged saved as 'flowfield-{args.seed}.png'")

    if args.open:
        image.show()

    pass


if __name__ == "__main__":
    main()
