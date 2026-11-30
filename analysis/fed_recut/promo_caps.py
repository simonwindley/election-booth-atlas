import base64, json
MARK='data:image/png;base64,'+base64.b64encode(open('/tmp/claude-0/sp/tour/mark.png','rb').read()).decode()
CSS="""*{margin:0;box-sizing:border-box}html,body{background:transparent}body{width:1080px;height:1350px;font-family:Inter,sans-serif;position:relative;overflow:hidden}
.band{position:absolute;left:0;right:0;top:0;height:250px;background:rgba(27,43,75,.94);color:#fff;padding:40px 56px 0 56px}
.band h1{font-weight:800;font-size:52px;line-height:1.08;letter-spacing:-.01em;max-width:860px}.band p{font-weight:500;font-size:28px;line-height:1.3;color:#C9D4E6;margin-top:12px;max-width:860px}
.band img{position:absolute;right:44px;top:40px;height:84px}
.big{position:absolute;inset:0;background:rgba(250,247,240,.9);display:flex;flex-direction:column;justify-content:center;padding:0 80px;color:#1B2B4B}
.big h1{font-weight:800;font-size:96px;line-height:1.02;letter-spacing:-.015em}.big p{font-size:38px;line-height:1.3;color:#4F4B44;margin-top:28px;font-weight:500}
.big .top{position:absolute;left:64px;top:56px;display:flex;align-items:center;gap:16px;font-weight:700;font-size:32px}.big .top img{height:64px}
.dots{display:flex;gap:14px;margin-bottom:30px}.dots i{width:22px;height:22px;border-radius:50%}
.end{position:absolute;inset:0;background:#FAF7F0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;color:#1B2B4B;padding:0 80px}
.end img{height:150px;margin-bottom:30px}.end h2{font-weight:800;font-size:64px;line-height:1.08}.end p{font-size:32px;color:#4F4B44;margin-top:22px;line-height:1.35}.end .url{font-weight:800;color:#2B7574;font-size:48px;margin-top:44px}.end .fine{position:absolute;bottom:56px;left:80px;right:80px;font-size:24px;color:#6E695F}"""
dots='<div class="dots"><i style="background:#E0453A"></i><i style="background:#2A62C9"></i><i style="background:#2E9E4F"></i><i style="background:#E8740C"></i></div>'
pages={
 'c_open':f'<div class="big"><div class="top"><img src="{MARK}">Election Booth Atlas</div>{dots}<h1>Still following the count?</h1><p>Our map and our dashboard have you covered.</p></div>',
 'c_booth':f'<div class="band"><img src="{MARK}"><h1>Zoom in, booth by booth</h1><p>Narre Warren South. Each booth coloured by who\'s ahead after preferences.</p></div>',
 'c_seat':f'<div class="band"><img src="{MARK}"><h1>Then the whole electorate</h1><p>Every vote counted so far, plus our projection of the votes still to come.</p></div>',
 'c_watch':f'<div class="band"><img src="{MARK}"><h1>Add the seats you\'re watching</h1><p>Any seat page: tap Add to my atlas.</p></div>',
 'c_dash':f'<div class="band"><img src="{MARK}"><h1>Track your favourite counts</h1><p>On the Dashboard, My atlas keeps them together.</p></div>',
 'c_replay':f'<div class="band"><img src="{MARK}"><h1>Then replay the count, preference by preference</h1><p>Modelled from the votes counted so far. The official distribution comes later.</p></div>',
 'c_end':f'<div class="end"><img src="{MARK}"><h2>Every booth.<br>Every count.</h2><p>Map, seat pages and dashboard, updated as the VEC counts.</p><div class="url">electionboothatlas.org</div><div class="fine">Projections are the Election Booth Atlas model, not official results.</div></div>',
}
for k,v in pages.items(): open(f'cap/{k}.html','w').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{v}</body></html>')
json.dump(list(pages),open('cap/list.json','w'))
