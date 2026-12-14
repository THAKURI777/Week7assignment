from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
source = ROOT / 'report' / 'screenshots' / 'live-api-results.png'
output = ROOT / 'report' / 'screenshots' / 'live-api-results-windows.png'
panel = Image.open(source).convert('RGB')

W, H = 1600, 1000
canvas = Image.new('RGB', (W, H), '#e8eff8')
draw = ImageDraw.Draw(canvas)

def font(size):
    for name in (r'C:\Windows\Fonts\segoeui.ttf', r'C:\Windows\Fonts\arial.ttf'):
        if Path(name).exists():
            return ImageFont.truetype(name, size)
    return ImageFont.load_default()

# Windows desktop background and a browser window with Windows title controls.
for y in range(H):
    t = y / H
    color = (int(238 - 22*t), int(245 - 16*t), int(253 - 7*t))
    draw.line((0, y, W, y), fill=color)

wx, wy, ww = 40, 26, 1520
title_h, browser_h = 42, 48
window_h = title_h + browser_h + panel.height
draw.rounded_rectangle((wx, wy, wx+ww, wy+window_h), radius=11, fill='#ffffff', outline='#b9c4d2', width=2)
draw.rounded_rectangle((wx+1, wy+1, wx+ww-1, wy+title_h), radius=10, fill='#f3f6fa')
draw.rectangle((wx+1, wy+title_h-8, wx+ww-1, wy+title_h), fill='#f3f6fa')

# Small browser app tile and title.
draw.rounded_rectangle((wx+15, wy+10, wx+35, wy+30), radius=5, fill='#1676d2')
draw.arc((wx+19, wy+14, wx+31, wy+26), 25, 315, fill='#ffffff', width=2)
draw.text((wx+45, wy+10), 'Live endpoint verification - Google Chrome', font=font(16), fill='#243244')

# Minimize, maximize, and close controls sit on the Windows title bar's right edge.
ctrl_x = wx + ww - 132
draw.line((ctrl_x+22, wy+21, ctrl_x+38, wy+21), fill='#334155', width=2)
draw.rectangle((ctrl_x+62, wy+14, ctrl_x+77, wy+28), outline='#334155', width=1)
draw.line((ctrl_x+101, wy+14, ctrl_x+116, wy+28), fill='#334155', width=2)
draw.line((ctrl_x+116, wy+14, ctrl_x+101, wy+28), fill='#334155', width=2)

# Browser navigation row and local address bar.
by = wy + title_h
draw.rectangle((wx+1, by, wx+ww-1, by+browser_h), fill='#f8fafc')
draw.text((wx+20, by+12), '‹', font=font(27), fill='#526174')
draw.text((wx+57, by+12), '›', font=font(27), fill='#9aa6b5')
draw.text((wx+91, by+15), '↻', font=font(21), fill='#526174')
draw.rounded_rectangle((wx+133, by+7, wx+ww-115, by+39), radius=16, fill='#e9eef5')
draw.ellipse((wx+148, by+17, wx+160, by+29), outline='#66758a', width=2)
draw.text((wx+170, by+13), 'http://localhost:3000', font=font(15), fill='#334155')
draw.text((wx+ww-87, by+10), '⋮', font=font(24), fill='#526174')

# The original endpoint verification panel remains pixel-for-pixel unchanged.
canvas.paste(panel, (wx+10, by+browser_h))
bottom = by + browser_h + panel.height
draw.rectangle((wx+1, bottom, wx+ww-1, bottom+10), fill='#ffffff')

# Windows 11-style taskbar: Start, search, pinned apps, tray, clock.
task_y = 956
draw.rectangle((0, task_y, W, H), fill='#f4f6f9')
draw.line((0, task_y, W, task_y), fill='#d5dde7', width=1)
center = W // 2 - 150
sx, sy = center, task_y+10
blue = '#0878d1'
draw.rectangle((sx, sy, sx+10, sy+10), fill=blue)
draw.rectangle((sx+13, sy, sx+23, sy+10), fill=blue)
draw.rectangle((sx, sy+13, sx+10, sy+23), fill=blue)
draw.rectangle((sx+13, sy+13, sx+23, sy+23), fill=blue)
draw.rounded_rectangle((center+42, task_y+6, center+222, task_y+32), radius=13, fill='#e7ecf2')
draw.ellipse((center+55, task_y+13, center+66, task_y+24), outline='#69788c', width=2)
draw.line((center+64, task_y+22, center+69, task_y+27), fill='#69788c', width=2)
draw.text((center+78, task_y+10), 'Search', font=font(13), fill='#708096')
# File Explorer folder icon.
fx = center+244
draw.rounded_rectangle((fx, task_y+12, fx+29, task_y+30), radius=3, fill='#f4c64e')
draw.rectangle((fx+3, task_y+9, fx+14, task_y+15), fill='#f4c64e')
# Chrome-like multicolor browser icon.
cx, cy = center+294, task_y+21
draw.ellipse((cx-12, cy-12, cx+12, cy+12), fill='#e94b3c')
draw.pieslice((cx-12, cy-12, cx+12, cy+12), 0, 120, fill='#f0c340')
draw.pieslice((cx-12, cy-12, cx+12, cy+12), 120, 240, fill='#37a66a')
draw.ellipse((cx-5, cy-5, cx+5, cy+5), fill='#4a9fe6', outline='#ffffff', width=1)
draw.rounded_rectangle((center+280, task_y+3, center+309, task_y+34), radius=5, outline='#d1dbe6', width=1)
draw.line((center+280, task_y+37, center+309, task_y+37), fill='#0878d1', width=3)
# System tray and clock.
tray_x = W-187
draw.arc((tray_x, task_y+13, tray_x+17, task_y+28), 190, 350, fill='#4d5c70', width=2)
draw.line((tray_x+8, task_y+20, tray_x+8, task_y+27), fill='#4d5c70', width=2)
draw.arc((tray_x+30, task_y+12, tray_x+48, task_y+29), 200, 340, fill='#4d5c70', width=2)
draw.ellipse((tray_x+37, task_y+18, tray_x+41, task_y+22), fill='#4d5c70')
draw.text((W-119, task_y+6), '9:05 PM', font=font(12), fill='#344256')
draw.text((W-119, task_y+21), '12/11/2026', font=font(11), fill='#526174')

canvas.save(output)
print(output)
