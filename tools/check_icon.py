from PIL import Image
import sys
path = r'd:\Pet\release\app.ico'
try:
    im = Image.open(path)
    print('Format:', im.format)
    print('Size:', im.size)
    print('Modes:', im.mode)
    print('Frames (if any):')
    try:
        i = 0
        while True:
            im.seek(i)
            print(' frame', i, 'size', im.size)
            i += 1
    except EOFError:
        pass
    im.close()
except Exception as e:
    print('ERROR:', e)
    sys.exit(1)
