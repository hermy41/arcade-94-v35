import os, re, glob
from PIL import Image, ImageDraw

ROOT = os.getcwd()
RES = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res')
MANIFEST = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml')
BUILD_GRADLE = os.path.join(ROOT, 'android', 'app', 'build.gradle')
PROGUARD = os.path.join(ROOT, 'android', 'app', 'proguard-rules.pro')
GRADLE_PROPS = os.path.join(ROOT, 'android', 'gradle.properties')
ICON_SRC = os.path.join(ROOT, 'assets', 'icon.png')

if not os.path.exists(ICON_SRC):
    for alt in ['assets/icon.jpg', 'assets/icon.jpeg', 'assets/icon.webp']:
        if os.path.exists(os.path.join(ROOT, alt)):
            ICON_SRC = os.path.join(ROOT, alt)
            break

src_img = Image.open(ICON_SRC).convert('RGBA')
w, h = src_img.size
if w != h:
    m = min(w, h)
    src_img = src_img.crop(((w - m) // 2, (h - m) // 2, (w + m) // 2, (h + m) // 2))

os.makedirs(os.path.join(ROOT, 'www', 'icons'), exist_ok=True)
src_img.resize((192, 192), Image.LANCZOS).save(os.path.join(ROOT, 'www', 'icons', 'icon-192.png'), 'PNG', optimize=True)
src_img.resize((512, 512), Image.LANCZOS).save(os.path.join(ROOT, 'www', 'icons', 'icon-512.png'), 'PNG', optimize=True)

MIPMAPS = {
    'mipmap-mdpi':    (48,  108),
    'mipmap-hdpi':    (72,  162),
    'mipmap-xhdpi':   (96,  216),
    'mipmap-xxhdpi':  (144, 324),
    'mipmap-xxxhdpi': (192, 432),
}

def make_round(im):
    sz = im.size[0]
    mask = Image.new('L', (sz, sz), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, sz - 1, sz - 1), fill=255)
    out = Image.new('RGBA', (sz, sz), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    return out

def make_adaptive_fg(im, fg_sz):
    inner = int(round(fg_sz * 0.68))
    fg = Image.new('RGBA', (fg_sz, fg_sz), (0, 0, 0, 0))
    scaled = im.resize((inner, inner), Image.LANCZOS)
    off = (fg_sz - inner) // 2
    fg.paste(scaled, (off, off), scaled)
    return fg

for folder, (leg_sz, fg_sz) in MIPMAPS.items():
    out_dir = os.path.join(RES, folder)
    os.makedirs(out_dir, exist_ok=True)
    leg = src_img.resize((leg_sz, leg_sz), Image.LANCZOS)
    leg.save(os.path.join(out_dir, 'ic_launcher.png'), 'PNG', optimize=True)
    make_round(leg).save(os.path.join(out_dir, 'ic_launcher_round.png'), 'PNG', optimize=True)
    make_adaptive_fg(src_img, fg_sz).save(os.path.join(out_dir, 'ic_launcher_foreground.png'), 'PNG', optimize=True)

bg_xml = os.path.join(RES, 'values', 'ic_launcher_background.xml')
os.makedirs(os.path.dirname(bg_xml), exist_ok=True)
with open(bg_xml, 'w', encoding='utf-8') as f:
    f.write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#0b0d16</color>\n</resources>\n')

for sp in glob.glob(os.path.join(RES, 'drawable*', 'splash.png')):
    with Image.open(sp) as old_sp:
        sw, sh = old_sp.size
    canvas = Image.new('RGBA', (sw, sh), (11, 13, 22, 255))
    logo_sz = int(min(sw, sh) * 0.44)
    logo = src_img.resize((logo_sz, logo_sz), Image.LANCZOS)
    canvas.paste(logo, ((sw - logo_sz) // 2, (sh - logo_sz) // 2), logo)
    canvas.convert('RGB').save(sp, 'PNG', optimize=True)

net_sec = os.path.join(RES, 'xml', 'network_security_config.xml')
os.makedirs(os.path.dirname(net_sec), exist_ok=True)
with open(net_sec, 'w', encoding='utf-8') as f:
    f.write('<?xml version="1.0" encoding="utf-8"?>\n<network-security-config>\n    <base-config cleartextTrafficPermitted="false" />\n</network-security-config>\n')

with open(MANIFEST, 'r', encoding='utf-8') as f:
    mf = f.read()

app_attrs = []
if 'android:hardwareAccelerated=' not in mf:
    app_attrs.append('android:hardwareAccelerated="true"')
if 'android:isGame=' not in mf:
    app_attrs.append('android:isGame="true"')
if 'android:appCategory=' not in mf:
    app_attrs.append('android:appCategory="game"')
if 'android:networkSecurityConfig=' not in mf:
    app_attrs.append('android:networkSecurityConfig="@xml/network_security_config"')
if app_attrs:
    mf = mf.replace('<application', '<application ' + ' '.join(app_attrs), 1)

