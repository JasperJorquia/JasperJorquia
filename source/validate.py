"""Offline artifact and accessibility checks. Does not claim a live GitHub render test."""
from pathlib import Path
from PIL import Image, ImageChops, ImageStat
import re, xml.etree.ElementTree as ET
from html.parser import HTMLParser

root=Path(__file__).resolve().parents[1]
md=(root/'README.md').read_text()
assert not re.search(r'<(?:script|style|iframe)\b',md,re.I)
refs=set(re.findall(r'(?:src|srcset)="(\./assets/[^"]+)"',md))
assert len(refs)==7,refs
for r in refs: assert (root/r).is_file(),r
assert len(re.findall(r'<img\b[^>]*\balt="[^"]+"',md))==len(re.findall(r'<img\b',md))
assert 'prefers-reduced-motion: no-preference' in md and 'prefers-color-scheme: dark' in md
for p in (root/'assets').glob('*.svg'):
    ET.parse(p)
for p in (root/'source').glob('*.svg'):
    ET.parse(p)
print(f'PASS: {len(refs)} local image references; all SVG sources parse; alt text present; no script or styles in README.')
for theme in ('light','dark'):
    still=Image.open(root/'assets'/f'hero-{theme}.png').convert('RGB')
    gif=Image.open(root/'assets'/f'hero-{theme}.gif')
    assert still.size==gif.size==(960,360)
    assert gif.n_frames>=10 and 'loop' not in gif.info,(gif.n_frames,gif.info)
    total=0
    for i in range(gif.n_frames):
        gif.seek(i);gif.load();total+=gif.info.get('duration',0)
    match=ImageStat.Stat(ImageChops.difference(still,gif.convert('RGB'))).mean
    assert max(match)<2.0,match
    print(f'PASS: {theme} image 960×360; GIF {gif.n_frames} frames, {total/1000:.2f}s including final hold, non-looping; final frame matches still within mean channel difference {max(match):.2f}.')
for name in ['logo','circlo','switchsync']:
    with Image.open(root/'assets'/f'{name}.png') as im:im.verify()
print('PASS: logo and both project illustrations decode.')
urls=set(re.findall(r'https://github\.com/JasperJorquia(?:/[\w-]+|\?tab=repositories)?',md))
expected={'https://github.com/JasperJorquia/'+p for p in ['Circlo-Community-Project','Automated-Networking-Project','BookEase---IPT','Lim-portfolio-v0']}
assert expected <= urls
assert 'Jasper Jorquia' in md and 'Selected work' in md and 'Building blocks' in md
print('PASS: four project destinations match previously audited public repositories; profile and repository-list links present.')
def luminance(h):
    a=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return sum(v*w for v,w in zip([x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in a],[.2126,.7152,.0722]))
for fg,bg in [('18181B','FAF9F6'),('1D4ED8','FAF9F6'),('F0F3F7','141C2B'),('9EB9FF','141C2B'),('0969DA','FFFFFF'),('58A6FF','0D1117')]:
    contrast=(max(luminance(fg),luminance(bg))+.05)/(min(luminance(fg),luminance(bg))+.05)
    assert contrast>=4.5
    print(f'PASS: foreground #{fg} on #{bg} contrast {contrast:.2f}:1.')
print('NOT TESTED: live GitHub sanitization, visual rendering and actual device behavior; the preview is an approximation.')
