#!/usr/bin/env python3
"""Generate nametags by overlaying names onto a template image using a TTF font.

Usage example:
  python generate_nametags.py --font ./MyFont.ttf --template ./template.jpg --names ./names.txt

Outputs files to the `output` directory by default with names like
`<sanitized_name>.nametag.jpg`.
"""
import argparse
import os
import re
from PIL import Image, ImageDraw, ImageFont


def sanitize_filename(name: str) -> str:
    name = name.lower()
    name = name.strip()
    name = name.replace(' ', '_')
    return re.sub(r'[^A-Za-z0-9._-]', '', name)


def fit_font(draw: ImageDraw.Draw, text: str, font_path: str, default_size: int, max_width: int, min_size: int = 10) -> ImageFont.FreeTypeFont:
    size = default_size
    while size >= min_size:
        font = ImageFont.truetype(font_path, size, layout_engine=ImageFont.Layout.RAQM)
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        if text_width <= max_width:
            return font
        size -= 1
    return ImageFont.truetype(font_path, min_size, layout_engine=ImageFont.Layout.RAQM)


def generate_nametag(base_image: Image.Image, name: str, font_path: str, default_size: int, y_offset: float, padding_ratio: float, fill: str) -> Image.Image:
    img = base_image.copy().convert('RGB')
    draw = ImageDraw.Draw(img)

    usable_width = int(img.width * (1.0 - padding_ratio))

    font = fit_font(draw, name, font_path, default_size, usable_width)
    bbox = draw.textbbox((0, 0), name, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    x = (img.width - text_width) / 2 - bbox[0]
    top = (y_offset * img.height) - (text_height / 2)
    y = top - bbox[1]

    draw.text((x, y), name, font=font, fill=fill)
    return img


def main() -> None:
    parser = argparse.ArgumentParser(description='Generate nametags from a template image.')
    parser.add_argument('--font', '-f', required=True, help='Path to .ttf font file')
    parser.add_argument('--template', '-t', required=True, help='Path to template image')
    parser.add_argument('--names', '-n', required=True, help='Path to txt file with one name per line')
    parser.add_argument('--output', '-o', default='nametags', help='Output directory (will be created)')
    parser.add_argument('--size', '-s', type=int, default=315, help='Default font size (will shrink if needed)')
    parser.add_argument('--y-offset', type=float, default=0.736, help='Vertical offset as ratio of height; default=0.736')
    parser.add_argument('--padding', type=float, default=0.10, help='Total horizontal padding ratio (default 0.10 => 10%%)')
    parser.add_argument('--fill', type=str, default='#000000', help='Text fill color (default black)')
    args = parser.parse_args()

    # Validate input files
    if not os.path.isfile(args.font):
        raise FileNotFoundError(f"Font file not found: {args.font}")
    if not os.path.isfile(args.template):
        raise FileNotFoundError(f"Template image not found: {args.template}")
    if not os.path.isfile(args.names):
        raise FileNotFoundError(f"Names file not found: {args.names}")

    # Create output directory if it doesn't exist
    os.makedirs(args.output, exist_ok=True)

    # Read names from file
    with open(args.names, 'r', encoding='utf-8') as fh:
        lines = [l.strip().upper() for l in fh.readlines() if l.strip().upper()]

    # Load template
    base = Image.open(args.template)
    
    # Generate nametags
    for raw_name in lines:
        # Create nametag
        name = raw_name
        img = generate_nametag(
            base,
            name,
            args.font,
            args.size,
            args.y_offset,
            args.padding,
            args.fill
        )

        # Save nametag
        output_fn = sanitize_filename(name)
        out_path = os.path.join(args.output, f"{output_fn}.nametag.jpg")
        img.save(out_path, quality=100)
        print(f"Wrote: {out_path}")


if __name__ == '__main__':
    main()