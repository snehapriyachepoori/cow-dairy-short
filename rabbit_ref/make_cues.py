"""Writes stickers.json, sfx.json and style.json from timing.py (run once after the voice changes)."""
import json
from timing import E, END, rewind_windows

S = []
def st(a, b, kind, **kw): S.append({'t': [round(a, 2), round(b, 2)], 'kind': kind, **kw})

(p1, r1, e1), (p2, r2, e2) = rewind_windows()
# hook + hutch too small
st(E['bonk'], E['bonk'] + 0.6, 'sparkle', x=0.45, y=0.42, r=0.08)
st(E['jump'], E['jump'] + 0.9, 'cross', x=0.5, y=0.24)
st(E['tag3'], E['run_name'], 'tag', text='3 m', sub='long', x=0.30, y=0.24)
st(E['tag2'], E['run_name'], 'tag', text='2 m', sub='wide', x=0.70, y=0.24)
st(E['tag1'], E['run_name'], 'tag', text='1 m', sub='high', x=0.50, y=0.34)
st(E['run_build'] + 1.0, E['run_build'] + 1.8, 'sparkle', x=0.5, y=0.45, r=0.2)
# chicken wire + rewind 1
st(E['chicken'], E['bite'], 'label', text='chicken wire', x=0.5, y=0.22)
st(E['cross1'], p1 + 0.35, 'cross', x=0.5, y=0.3)
st(p1, r1, 'pause', x=0.1, y=0.07)
st(r1, e1, 'rewind', x=0.1, y=0.07)
st(E['thick'], E['mesh_name'] + 0.6, 'tag', text='12-16', sub='gauge welded', x=0.5, y=0.24)
st(E['quits'], E['quits'] + 0.9, 'check', x=0.5, y=0.28)
# rain / morning / teeth / muesli + rewind 2 / hay
st(E['morning'], E['morning'] + 1.6, 'ff', text='next morning', x=0.07, y=0.07)
st(E['month'], E['buy'], 'tag', text='1 cm', sub='every month', x=0.5, y=0.24)
st(E['muesli'], E['doesnt'], 'label', text='muesli', x=0.5, y=0.22)
st(E['cross2'], p2 + 0.35, 'cross', x=0.5, y=0.3)
st(p2, r2, 'pause', x=0.1, y=0.07)
st(r2, e2, 'rewind', x=0.1, y=0.07)
st(E['pct'], E['rack_name'], 'bar', text='hay 85%', k=[0.0, 0.85], x=0.5, y=0.24)
# lonely / pair / hawk / hideout
st(E['groups'], E['bored'], 'label', text='rabbits live in groups', x=0.5, y=0.22)
st(E['bored'], E['second'], 'danger', text='bored + stressed', x=0.5, y=0.3)
st(E['second'] + 0.2, E['second'] + 1.0, 'sparkle', x=0.55, y=0.45, r=0.1)
st(E['nowhere'], E['house'], 'danger', text='nowhere to hide', x=0.5, y=0.25)
st(E['house'] + 0.1, E['house'] + 0.9, 'sparkle', x=0.5, y=0.45, r=0.12)
# digging / dig box
st(E['naughty'], E['built'] + 0.6, 'check', x=0.5, y=0.26)
st(E['soil'] + 0.2, E['soil'] + 1.0, 'sparkle', x=0.55, y=0.5, r=0.12)
# summer
st(E['summer'], E['summer'] + 1.6, 'ff', text='summer', x=0.07, y=0.07)
st(E['degrees'] - 0.3, E['flat'] + 0.5, 'tag', text='25 °C', sub='77 °F', x=0.5, y=0.24)
st(E['sail'] + 0.5, E['sail'] + 1.3, 'sparkle', x=0.5, y=0.35, r=0.2)
st(E['check'], E['flies'], 'tag', text='2x', sub='a day', x=0.5, y=0.24)
st(E['flies'], E['sail_name'], 'cross', x=0.5, y=0.26)
# payoff
st(E['isnt'], E['bedroom'], 'cross', x=0.5, y=0.26)
st(E['dawn'], E['dusk'], 'ff', text='dawn', x=0.07, y=0.07)
st(E['dusk'], E['asleep'] + 0.8, 'ff', text='dusk', x=0.07, y=0.07)
st(E['asleep'], E['open'], 'label', text='z z z', x=0.5, y=0.22)
st(E['open2'], E['tip'], 'check', x=0.5, y=0.26)
st(E['grow'] + 0.3, E['grow'] + 1.8, 'sparkle', x=0.72, y=0.45, r=0.15)
# parts counter: from the first part to the end
names = ['run_name', 'mesh_name', 'guard_name', 'shelter_name', 'rack_name', 'pair_name', 'hide_name', 'dig_name', 'sail_name']
for i, n in enumerate(names):
    b = E[names[i + 1]] if i + 1 < len(names) else END
    st(E[n], b, 'count', n=i + 1, of=len(names), x=0.84, y=0.06)
json.dump(S, open('stickers.json', 'w'), indent=0)

# sound effects (quiet, literal)
F = []
def sfx(t, k): F.append({'t': round(t, 2), 'kind': k})
sfx(E['hutch_grow'], 'pop'); sfx(E['bun_drop'] + 0.14, 'thud'); sfx(E['roof_fly'], 'whoosh'); sfx(E['roof_fly'] + 0.33, 'click')
sfx(E['hop1'] + 0.3, 'tick'); sfx(E['hop1'] + 0.75, 'tick'); sfx(E['bonk'], 'clack'); sfx(E['run_ghost'], 'pop')
for i in range(6): sfx(E['run_build'] + i * 0.1 + 0.25, 'click')
for i in range(3): sfx(E['run_build'] + 0.6 + i * 0.12, 'whoosh')
for n in names[::2]: sfx(E[n], 'ding')
sfx(E['bite'] + 0.25, 'clack'); sfx(r1, 'whoosh'); sfx(r2, 'whoosh')
for i in range(4): sfx(max(E['weld'], e1) + i * 0.13, 'whoosh')
sfx(E['bounce'], 'clack'); sfx(E['hits'], 'clack'); sfx(E['skirt'], 'pop')
sfx(E['rain'], 'splash'); sfx(E['wet'], 'splash'); sfx(E['roof2'] + 0.6, 'whoosh'); sfx(E['roof2'] + 0.93, 'click')
for i in range(6): sfx(E['chewing'] + i * 0.25, 'tick')
sfx(E['muesli'] + 0.14, 'thud'); sfx(max(E['rack'], e2), 'whoosh'); sfx(E['pile'] + 0.14, 'thud')
sfx(E['bored'] + 0.5, 'thud'); sfx(E['second'] + 0.14, 'thud'); sfx(E['house'], 'pop')
for i in range(10): sfx(E['digup'] + 0.3 + i * 0.22, 'tick')
sfx(E['box'] + 0.14, 'thud'); sfx(E['soil'], 'pop'); sfx(E['sail'], 'whoosh'); sfx(E['bottle'] + 0.14, 'thud')
sfx(E['flies'], 'buzz'); sfx(E['grow'], 'pop')
json.dump(sorted(F, key=lambda x: x['t']), open('sfx.json', 'w'), indent=0)

# colour grades (eased 0.4 s in post.py)
G = [{'t': [E['night'], E['day1']], 'mul': [0.55, 0.64, 0.98]},
     {'t': [E['rain'], E['morning']], 'mul': [0.78, 0.82, 0.90]},
     {'t': [E['summer'], E['look']], 'mul': [1.08, 1.0, 0.86]},
     {'t': [E['dawn'], E['dusk']], 'mul': [1.06, 0.86, 0.92]},
     {'t': [E['dusk'], E['open'] - 0.3], 'mul': [1.05, 0.78, 0.62]}]
# music: like bru3D, it comes in after the hook (on the first "But") and stays very quiet to the end
json.dump({'mode': 'build', 'grades': G, 'music_in': round(E['watch'] - 0.3, 2), 'music_gain': 0.45},
          open('style.json', 'w'), indent=1)
print(len(S), 'stickers,', len(F), 'sfx,', len(G), 'grades')
