"""Contact sheets of the missing-card crops for reading by eye: 4 per sheet, each labelled with the seat, the card's owner and sheet slot.
    python3 tools/htv_sheets_2026.py   -> raw/htv/manual_reads_20261205/sheets/sheet_NN.png + sheets.json (slot -> cid/owner)"""
import json, os
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m = json.load(open(os.path.join(R, os.environ.get('HTV_LIST', 'raw/htv/missing_2026.json'))))
L = json.load(open(os.path.join(R, 'site/data/live/latest.json')))['contests']
C = os.path.join(R, 'raw/htv/manual_reads_20261205/crops'); S = os.path.join(R, os.environ.get('HTV_SHEETS', 'raw/htv/manual_reads_20261205/sheets')); os.makedirs(S, exist_ok=True)
CLOSE = ['vic-eureka', 'vic-broadmeadows', 'vic-melton', 'vic-ripon', 'vic-prahran', 'vic-murray-plains', 'vic-benambra', 'vic-essendon', 'vic-ivanhoe']
todo = [x for x in m if x.get('crop')]
todo.sort(key=lambda x: (CLOSE.index(x['cid']) if x['cid'] in CLOSE else 99, -x['fp']))
try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
except Exception: font = ImageFont.load_default()
CW, CH = 760, 900; idx = []
for s in range(0, len(todo), 4):
    sheet = Image.new('RGB', (CW * 2, CH * 2), 'white'); d = ImageDraw.Draw(sheet)
    for j, x in enumerate(todo[s:s + 4]):
        im = Image.open(os.path.join(C, x['crop']['file'])).convert('RGB'); im.thumbnail((CW - 10, CH - 40))
        ox, oy = (j % 2) * CW, (j // 2) * CH
        own = next(k for k in L[x['cid']]['candidates'] if k['candidate_id'] == x['owner'])
        d.rectangle([ox, oy, ox + CW - 1, oy + CH - 1], outline='red', width=3)
        d.text((ox + 8, oy + 6), f"{'ABCD'[j]}: {x['cid'][4:]} — card of {own['surname']} ({own['party']})", fill='red', font=font)
        sheet.paste(im, (ox + 5, oy + 34)); idx.append({'sheet': s // 4, 'slot': 'ABCD'[j], 'cid': x['cid'], 'owner': x['owner']})
    sheet.save(os.path.join(S, f'sheet_{s // 4:02d}.png'))
json.dump(idx, open(os.path.join(S, 'sheets.json'), 'w'), indent=0)
print(len(todo), 'crops on', (len(todo) + 3) // 4, 'sheets')
