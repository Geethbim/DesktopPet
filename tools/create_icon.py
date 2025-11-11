from PIL import Image, ImageDraw
import sys
import os

def make_ico_from_png(png_path, out_ico_path):
    sizes = [(256,256),(128,128),(64,64),(48,48),(32,32),(16,16)]
    img = Image.open(png_path).convert('RGBA')
    icons = [img.resize(s, Image.LANCZOS) for s in sizes]
    icons[0].save(out_ico_path, format='ICO', sizes=sizes)

def make_placeholder(out_ico_path, color=(30,144,255)):
    sizes = [(256,256),(128,128),(64,64),(48,48),(32,32),(16,16)]
    imgs = []
    for s in sizes:
        im = Image.new('RGBA', s, (255,255,255,0))
        draw = ImageDraw.Draw(im)
        # draw a simple circle
        cx, cy = s[0]//2, s[1]//2
        r = int(min(s)*0.4)
        draw.ellipse((cx-r, cy-r, cx+r, cy+r), fill=color+(255,))
        imgs.append(im)
    imgs[0].save(out_ico_path, format='ICO', sizes=sizes)

if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'release', 'app.ico')
    if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]):
        make_ico_from_png(sys.argv[1], out)
        print('Wrote', out)
    else:
        make_placeholder(out)
        print('Wrote placeholder', out)
