from PIL import Image, ImageEnhance

# Load emblem
logo = Image.open("clismart_university_logo.png").convert("RGBA")

def save_variant(img, name):
    img.save(f"{name}.png", "PNG")

# 1. Light watermark (20% opacity)
light = logo.copy()
alpha = light.split()[3]
alpha = ImageEnhance.Brightness(alpha).enhance(0.2)
light.putalpha(alpha)
save_variant(light, "watermark_light")

# 2. Dark watermark (black overlay + 20% opacity)
dark = logo.copy()
r, g, b, a = dark.split()
black_overlay = Image.new("RGBA", dark.size, (0, 0, 0, 50))  # semi-transparent black
dark = Image.alpha_composite(dark, black_overlay)
save_variant(dark, "watermark_dark")

# 3. Diagonal watermark (rotated 45°)
diagonal = logo.copy().rotate(45, expand=True)
alpha = diagonal.split()[3]
alpha = ImageEnhance.Brightness(alpha).enhance(0.2)
diagonal.putalpha(alpha)
save_variant(diagonal, "watermark_diagonal")

# 4. Corner watermark (bottom-right placement)
background = Image.new("RGBA", (1200, 800), (255, 255, 255, 0))  # transparent canvas
corner = logo.copy()
alpha = corner.split()[3]
alpha = ImageEnhance.Brightness(alpha).enhance(0.2)
corner.putalpha(alpha)
# paste in bottom-right
pos = (background.width - corner.width - 20, background.height - corner.height - 20)
background.paste(corner, pos, corner)
save_variant(background, "watermark_corner")
