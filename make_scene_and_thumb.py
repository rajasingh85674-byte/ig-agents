from PIL import Image, ImageDraw
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE / "out"
OUT.mkdir(exist_ok=True)

W, H = 1280, 720  # YouTube thumbnail size (also cropped for 9:16 scene)
img = Image.new("RGBA", (W, H), (56, 189, 248, 255))  # sky
d = ImageDraw.Draw(img)

# Sun
d.ellipse([1060, 45, 1180, 165], fill=(250, 204, 21, 255))

# Houses (left & right)
d.rectangle([50, 220, 390, 470], fill=(254, 243, 199, 255), outline=(30, 41, 59, 255), width=5)
d.polygon([(30, 220), (220, 110), (410, 220)], fill=(185, 28, 28, 255), outline=(30, 41, 59, 255))
d.rectangle([120, 340, 195, 470], fill=(120, 53, 15, 255))
d.rectangle([255, 275, 335, 355], fill=(186, 230, 253, 255), outline=(30, 41, 59, 255), width=4)

d.rectangle([890, 240, 1230, 470], fill=(224, 242, 254, 255), outline=(30, 41, 59, 255), width=5)
d.polygon([(870, 240), (1060, 130), (1250, 240)], fill=(30, 64, 175, 255), outline=(30, 41, 59, 255))
d.rectangle([995, 350, 1070, 470], fill=(120, 53, 15, 255))

# Road & ground
d.rectangle([0, 450, W, H], fill=(75, 85, 99, 255))
d.rectangle([0, 450, W, 485], fill=(34, 197, 94, 255))
for x in range(40, W, 140):
    d.rectangle([x, 575, x + 75, 593], fill=(250, 204, 21, 255))

# Car (center-right on road)
car_x, car_y = 660, 485
d.rounded_rectangle([car_x, car_y + 45, car_x + 360, car_y + 145], radius=24, fill=(239, 68, 68, 255), outline=(15, 23, 42, 255), width=5)
d.polygon([(car_x + 65, car_y + 45), (car_x + 120, car_y - 15), (car_x + 255, car_y - 15), (car_x + 305, car_y + 45)], fill=(248, 113, 113, 255), outline=(15, 23, 42, 255))
d.rectangle([car_x + 130, car_y - 2, car_x + 245, car_y + 42], fill=(186, 230, 253, 255))
for wx in (car_x + 75, car_x + 285):
    d.ellipse([wx - 36, car_y + 115, wx + 36, car_y + 187], fill=(17, 24, 39, 255), outline=(203, 213, 225, 255), width=6)

# 6 characters standing together (Bittu + gang)
shirt_colors = [
    (37, 99, 235),   # Bittu
    (245, 158, 11),  # Friend 1
    (16, 185, 129),  # Friend 2
    (168, 85, 247),  # Friend 3
    (236, 72, 153),  # Friend 4
    (14, 165, 233),  # Friend 5
]
base_char = BASE / "character.png"
positions = [90, 215, 340, 465, 590, 715]
for i, (cx, col) in enumerate(zip(positions, shirt_colors)):
    # Body
    d.rounded_rectangle([cx, 535, cx + 105, 685], radius=28, fill=(*col, 255), outline=(15, 23, 42, 255), width=4)
    # Head (use character.png crop if present, else drawn head)
    if base_char.exists():
        ch = Image.open(base_char).convert("RGBA")
        cw, ch_h = ch.size
        head = ch.crop((int(cw * 0.25), int(ch_h * 0.10), int(cw * 0.75), int(ch_h * 0.56))).resize((112, 112))
        img.alpha_composite(head, (cx - 4, 432))
    else:
        d.ellipse([cx + 8, 442, cx + 98, 532], fill=(246, 194, 155, 255), outline=(15, 23, 42, 255), width=4)

# Thumbnail banner
d.rectangle([36, 30, 620, 110], fill=(15, 23, 42, 230))
d.rectangle([36, 30, 56, 110], fill=(250, 204, 21, 255))

scene_png = OUT / "scene_cast.png"
thumb_jpg = OUT / "thumbnail.jpg"
img.save(scene_png)
img.convert("RGB").save(thumb_jpg, quality=92)
print("SAVED:", scene_png, "AND", thumb_jpg)
