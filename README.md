# Nametag Generator

Simple script to generate nametags by overlaying names onto an image template using a TrueType font.


## Prerequisites
- Python 3.8+
- Install dependencies:

For newer MacOS versions you can install libraqm with homebrew
as long as you have up to date Xcode Tools

```bash
brew install libraqm
pip install -r requirements.txt
```

For older MacOS version you can use ports to install libraqm
https://www.macports.org/install.php

```bash
sudo port install libraqm
```

## Usage

### Extract style from larger font package

```bash
python3 extract_style.py --font path/to/font.ttf --style StyleNameNoSpace
```


### Run generator script

```bash
python3 generate_nametags.py --font path/to/font.ttf --template path/to/template.jpg --names path/to/names.txt
```

**Options**
- `--output` (default `output`) — output directory
- `--size` (default `72`) — starting font size (reduced if needed to fit)
- `--y-offset` — vertical offset in pixels from top (default: center)
- `--padding` — horizontal padding ratio (default `0.10` for 10%)
- `--fill` — text color (default `#000000`)

**Output**
- Files are written as `<sanitized_name>.nametag.jpg` in the output directory.