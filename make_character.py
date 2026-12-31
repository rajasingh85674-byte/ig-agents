from PIL import Image, ImageDraw, ImageFont

W, H = 900, 1100
img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(img)

# Hair & cap
d.ellipse([240, 110, 660, 340], fill=(30, 41, 59, 255))
d.rectangle([250, 210, 650, 275], fill=(245, 158, 11, 255))

# Face
d.ellipse([275, 220, 625, 620], fill=(246, 194, 155, 255), outline=(30, 41, 59, 255), width=8)

# Glasses
d.rectangle([315, 345, 435, 435], outline=(17, 24, 39, 255), width=10)
d.rectangle([465, 345, 585, 435], outline=(17, 24, 39, 255), width=10)
d.line([435, 390, 465, 390], fill=(17, 24, 39, 255), width=10)

# Eyes & big comedy grin
d.ellipse([358, 375, 392, 409], fill=(17, 24, 39, 255))
d.ellipse([508, 375, 542, 409], fill=(17, 24, 39, 255))
d.arc([365, 445, 535, 565], start=15, end=165, fill=(153, 27, 27, 255), width=12)

# Hoodie / torso
d.rounded_rectangle([180, 610, 720, 1070], radius=90, fill=(37, 99, 235, 255), outline=(15, 23, 42, 255), width=8)
d.polygon([(450, 610), (350, 790), (550, 790)], fill=(250, 204, 21, 255))

img.save("character.png")
print("SAVED character.png")
