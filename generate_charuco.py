import cv2
import cv2.aruco as aruco
import numpy as np
import argparse
import os
import json
import math

def generate_charuco_board(
    dictionary_name: str,
    squares_x: int,
    squares_y: int,
    square_length_mm: float,
    marker_length_mm: float,
    px_per_mm: float,
    output_path: str,
    output_json_path: str,
):
    """Generates and saves a ChArUco board image."""
    if marker_length_mm >= square_length_mm:
        raise ValueError(
            f"marker_length_mm ({marker_length_mm}) must be smaller than "
            f"square_length_mm ({square_length_mm})"
        )
    dictionary = aruco.getPredefinedDictionary(getattr(aruco, dictionary_name))
    board = aruco.CharucoBoard(
        size=(squares_x, squares_y),
        squareLength=square_length_mm,
        markerLength=marker_length_mm,
        dictionary=dictionary,
    )

    # The generated image should have no padding and be the exact pixel dimensions
    image_width_px = int(squares_x * square_length_mm * px_per_mm)
    image_height_px = int(squares_y * square_length_mm * px_per_mm)

    img = board.generateImage(outSize=(image_width_px, image_height_px), marginSize=0)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    cv2.imwrite(output_path, img)
    print(f"[*] ChArUco board saved to {output_path}")

    board_params = {
        "dictionary": dictionary_name,
        "squaresX": squares_x,
        "squaresY": squares_y,
        "squareLength": square_length_mm,
        "markerLength": marker_length_mm,
        "px_per_mm": px_per_mm,
    }
    os.makedirs(os.path.dirname(output_json_path), exist_ok=True)
    with open(output_json_path, "w") as f:
        json.dump(board_params, f, indent=4)
    print(f"[*] ChArUco board parameters saved to {output_json_path}")

    # --- Generate additional calico configuration files ---
    # Calculate pixel dimensions for calico's network_specification_file.yaml
    square_length_px = int(square_length_mm * px_per_mm)
    marker_length_px = int(marker_length_mm * px_per_mm)

    # Map dictionary name to arcCode
    arc_codes = {
        'DICT_4X4_50': 0, 'DICT_4X4_100': 1, 'DICT_4X4_250': 2, 'DICT_4X4_1000': 3,
        'DICT_5X5_50': 4, 'DICT_5X5_100': 5, 'DICT_5X5_250': 6, 'DICT_5X5_1000': 7,
        'DICT_6X6_50': 8, 'DICT_6X6_100': 9, 'DICT_6X6_250': 10, 'DICT_6X6_1000': 11
    }
    arc_code = arc_codes.get(dictionary_name, -1) # -1 if not found, though it should be

    # Generate network_specification_file.json
    network_spec_json_content = {
        "type": "charuco",
        "squaresX": squares_x,
        "squaresY": squares_y,
        "squareLength": square_length_px,
        "markerLength": marker_length_px,
        "numberBoards": 1,
        "arcCode": arc_code,
        "margins": 0
    }
    output_network_spec_json_path = os.path.join(os.path.dirname(output_json_path), "network_specification_file.json")
    with open(output_network_spec_json_path, "w") as f:
        json.dump(network_spec_json_content, f, indent=4)
    print(f"[*] Calico network specification saved to {output_network_spec_json_path}")

    # Generate pattern_square_mm0.txt
    pattern_square_mm_content = f"squareLength_mm {square_length_mm}\n"
    output_pattern_square_mm_path = os.path.join(os.path.dirname(output_json_path), "pattern_square_mm0.txt")
    with open(output_pattern_square_mm_path, "w") as f:
        f.write(pattern_square_mm_content)
    print(f"[*] Calico pattern square (mm) saved to {output_pattern_square_mm_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate a ChArUco board to perfectly match a screen's active display area.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )

    # Required arguments
    parser.add_argument("--active_width_mm", type=float, required=True, help="Measured width of the screen's active display area in millimeters.")
    parser.add_argument("--active_height_mm", type=float, required=True, help="Measured height of the screen's active display area in millimeters.")
    parser.add_argument("--resolution_width_px", type=int, required=True, help="Width of the display resolution in pixels (e.g., 1920).")
    parser.add_argument("--resolution_height_px", type=int, required=True, help="Height of the display resolution in pixels (e.g., 1200).")

    # Optional arguments
    parser.add_argument("--dictionary", type=str, default="DICT_4X4_50", help="Name of the ArUco dictionary.")
    parser.add_argument("--marker_ratio", type=float, default=0.7, help="Ratio of marker length to square length.")
    parser.add_argument("--output_path", type=str, default="/app/out/charuco_board.png", help="Output image path.")
    parser.add_argument("--output_json_path", type=str, default="/app/out/charuco_board.json", help="Output JSON parameters path.")

    args = parser.parse_args()

    # --- 1. Calculate board parameters ---
    print("[*] Calculating board parameters based on direct physical measurements...")
    
    # Find the simplest integer ratio for the squares layout
    common_divisor = math.gcd(args.resolution_width_px, args.resolution_height_px)
    squares_x = args.resolution_width_px // common_divisor
    squares_y = args.resolution_height_px // common_divisor

    # Calculate the physical size of one square in mm
    # We use the width measurement as the reference
    square_length_mm = args.active_width_mm / squares_x
    marker_length_mm = square_length_mm * args.marker_ratio
    
    # Calculate the pixels per mm (PPI / 25.4)
    px_per_mm = args.resolution_width_px / args.active_width_mm

    print("\n[*] Generating board with the following final parameters:")
    params = {
        "squares_x": squares_x,
        "squares_y": squares_y,
        "square_length_mm": square_length_mm,
        "marker_length_mm": marker_length_mm,
        "px_per_mm": px_per_mm
    }
    print(json.dumps(params, indent=2))

    # --- 2. Generate the board ---
    generate_charuco_board(
        dictionary_name=args.dictionary,
        squares_x=params['squares_x'],
        squares_y=params['squares_y'],
        square_length_mm=params['square_length_mm'],
        marker_length_mm=params['marker_length_mm'],
        px_per_mm=params['px_per_mm'],
        output_path=args.output_path,
        output_json_path=args.output_json_path,
    )