from PIL import Image
import os

src = 'icon.ico'
out = 'icon_fixed.ico'

# Load source with Pillow; it can handle ICO or PNG
img = Image.open(src)

# If source has multiple frames (ICO with sizes), pick largest
frames = []
try:
    i = 0
    while True:
        img.seek(i)
        frames.append(img.copy())
        i += 1
except EOFError:
    pass

# Determine base image (largest)
base = max(frames, key=lambda im: im.size) if frames else img
# Create standard icon sizes
sizes = [(256,256),(128,128),(64,64),(48,48),(32,32),(16,16)]
icons = [base.resize(s, Image.LANCZOS) for s in sizes]

# Save as multi-size ICO
icons[0].save(out, format='ICO', sizes=sizes)
print('Wrote', out, os.path.getsize(out), 'bytes')
