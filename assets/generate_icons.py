import os
from PIL import Image, ImageDraw, ImageFont

def create_app_icon():
    os.makedirs(os.path.dirname(__file__), exist_ok=True)
    
    size = 512
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    
    # Outer circular badge with dark gradient-like solid back
    badge_margin = 16
    draw.ellipse(
        [badge_margin, badge_margin, size - badge_margin, size - badge_margin],
        fill=(15, 23, 42, 255),
        outline=(59, 130, 246, 255),
        width=12
    )
    
    # Draw Tiffin Container stacked boxes
    # Top handle
    draw.arc([196, 70, 316, 170], start=180, end=0, fill=(245, 158, 11, 255), width=16)
    draw.rectangle([244, 70, 268, 110], fill=(245, 158, 11, 255))
    
    # Tier 1 (Top Container)
    draw.rounded_rectangle([136, 140, 376, 220], radius=16, fill=(37, 99, 235, 255), outline=(96, 165, 250, 255), width=4)
    # Tier 2 (Middle Container)
    draw.rounded_rectangle([126, 230, 386, 310], radius=16, fill=(16, 185, 129, 255), outline=(52, 211, 153, 255), width=4)
    # Tier 3 (Bottom Container)
    draw.rounded_rectangle([116, 320, 396, 400], radius=16, fill=(245, 158, 11, 255), outline=(251, 191, 36, 255), width=4)
    
    # Side Locking Clips
    draw.rectangle([112, 160, 124, 380], fill=(148, 163, 184, 255))
    draw.rectangle([388, 160, 400, 380], fill=(148, 163, 184, 255))
    
    # Bottom Rupee / Hisab Symbol Badge
    draw.ellipse([216, 390, 296, 470], fill=(6, 182, 212, 255), outline=(255, 255, 255, 255), width=4)
    
    # Try loading font or draw 'TH' text manually
    try:
        font = ImageFont.truetype("arial.ttf", 44)
        draw.text((234, 406), "₹", fill=(255, 255, 255, 255), font=font)
    except Exception:
        # Fallback manual Rupee symbol lines
        draw.line([236, 412, 276, 412], fill=(255, 255, 255, 255), width=5)
        draw.line([236, 424, 276, 424], fill=(255, 255, 255, 255), width=5)
        draw.line([236, 412, 236, 448], fill=(255, 255, 255, 255), width=5)
        draw.arc([220, 424, 260, 448], start=270, end=90, fill=(255, 255, 255, 255), width=5)

    png_path = os.path.join(os.path.dirname(__file__), "app_icon.png")
    ico_path = os.path.join(os.path.dirname(__file__), "app_icon.ico")
    
    image.save(png_path, format="PNG")
    
    # Create ICO file with multiple dimensions
    icon_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    image.save(ico_path, format="ICO", sizes=icon_sizes)
    print(f"Generated icons: {png_path}, {ico_path}")

if __name__ == "__main__":
    create_app_icon()
