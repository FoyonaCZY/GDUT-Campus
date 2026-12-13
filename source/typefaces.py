"""Use locally installed Chinese typefaces. No font files are redistributed."""
from functools import lru_cache
import os
from pathlib import Path

@lru_cache
def choose(kai=False):
    custom=os.getenv('GDUT_FONT')
    paths=[
        (custom, int(os.getenv('GDUT_FONT_INDEX','0'))),
        ('C:/Windows/Fonts/simkai.ttf' if kai else 'C:/Windows/Fonts/msyhbd.ttc',0),
        ('C:/Windows/Fonts/msyh.ttc',0),
        ('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',2),
        ('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',2),
        ('/System/Library/Fonts/PingFang.ttc',2),
    ]
    for path,index in paths:
        if path and Path(path).is_file():
            return path,index
    raise FileNotFoundError('Install fonts-noto-cjk or set GDUT_FONT to a Chinese TTF/OTF/TTC file.')
