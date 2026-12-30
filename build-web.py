#!/usr/bin/env python3
"""Build the standalone web version (bumper-balls-web.html + docs/index.html).

Bakes the current desktop theme (omarchy-theme-color) into the file as the
fallback palette, so the web version looks like the Game Vibes desktop version
even without the #palette= URL hash (e.g. on phones). Re-run after changing
the desktop theme. three.min.js is inlined so the file is fully self-contained.
"""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# Current desktop theme colours (same source Game Vibes hands the game).
raw = subprocess.run(
    ['omarchy-theme-color', '--all'], capture_output=True, text=True, check=True
).stdout
theme = {}
for line in raw.splitlines():
    if '\t' in line:
        key, value = line.split('\t', 1)
        theme[key] = value

palette = {
    'mode': theme.get('theme_type', 'dark'),
    'background': theme['background'],
    'foreground': theme['foreground'],
    'accent': theme['accent'],
    'muted': theme['muted'],
    'red': theme['red'],
    'green': theme['green'],
    'yellow': theme['yellow'],
    'blue': theme['blue'],
    'magenta': theme['magenta'],
    'cyan': theme['cyan'],
    'orange': theme['orange'],
}
for key, value in palette.items():
    if key != 'mode':
        assert re.fullmatch(r'#[0-9a-fA-F]{6}', value), f'bad {key}: {value}'

lines = ', '.join(f"{k}: '{v}'" for k, v in palette.items() if k != 'mode')
block = (
    'const PALETTE = themed({\n'
    f"  mode: '{palette['mode']}',\n"
    f'  {lines},\n'
    '});'
)

game = (ROOT / 'index.html').read_text(encoding='utf-8')
game, n = re.subn(r'const PALETTE = themed\(\{.*?\}\);', block, game, count=1, flags=re.S)
assert n == 1, 'PALETTE fallback block not found'

three = (ROOT / '../three.min.js').read_text(encoding='utf-8')
assert '</script>' not in three, 'three.min.js unexpectedly contains </script>'
out = game.replace('<script src="../three.min.js"></script>', '<script>\n' + three + '\n</script>')

(ROOT / 'bumper-balls-web.html').write_text(out, encoding='utf-8')
(ROOT / 'docs' / 'index.html').write_text(out, encoding='utf-8')
print(f'baked palette: {palette["mode"]} bg={palette["background"]} accent={palette["accent"]}')
print(f'wrote bumper-balls-web.html and docs/index.html ({len(out)} bytes)')
