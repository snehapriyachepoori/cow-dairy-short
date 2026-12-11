"""All event times for the rabbit Short, taken from words.json (no Blender needed, so stickers/sfx and
checks can import it). Every action is keyed to the word that names it."""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, 'words.json')))
END = round(WORDS[-1]['e'] + 0.5, 2)


def _n(s): return re.sub(r'[^a-z0-9]', '', s.lower())


def w(word, after=0.0, end=False):
    """start (or end) time of the first spoken `word` at or after `after` seconds"""
    t = _n(word)
    for x in WORDS:
        if x['s'] >= after - 0.05 and _n(x['w']) == t:
            return x['e'] if end else x['s']
    raise KeyError(f'{word!r} after {after}')


E = {}
# hook
E['bun_drop'] = w('rabbit', 0)            # drops onto the lawn on "rabbit"; the hutch then grows up under him
E['hutch_grow'] = w('wooden', 0) - 0.1
E['roof_fly'] = w('lawn', 0)
E['home_sign'] = w('home', 2)
# hutch too small
E['watch'] = w('watch', 3); E['hop1'] = w('two', 4); E['bonk'] = w('nose', 5) + 0.15
E['jump'] = w('jump', 6); E['stand'] = w('stand', 7)
# the run
E['run_ghost'] = w('join', 9); E['tag3'] = w('three', 10); E['tag2'] = w('two', 12); E['tag1'] = w('one', 13)
E['run_build'] = E['tag2']
E['run_name'] = w('thats', 15)
E['zoom'] = w('zooms', 15); E['binky'] = w('twists', 16)
# fox, chicken wire, rewind 1
E['night'] = w('night', 18) - 0.2
E['fox_in'] = w('fox', 18)
E['chicken'] = w('chicken', 20)
E['shop'] = w('shop', 20)
E['bite'] = w('bites', 22)
E['cross1'] = E['bite'] + 0.6
E['pause1'] = w('so', E['bite'])
REWINDS = [(E['pause1'], 0.35, E['chicken'] - 0.35, 3.0)]
# welded mesh
E['weld'] = w('welded', E['pause1'])
E['thick'] = w('thick', E['weld'])
E['mesh_name'] = w('thats', E['thick'])
E['bounce'] = E['mesh_name'] + 0.6
E['dig1'] = w('digging', E['mesh_name'])
E['skirt'] = w('skirt', E['dig1'])
E['outside'] = w('outside', E['skirt'])
E['fox_digs'] = w('digs', E['outside']); E['hits'] = w('hits', E['fox_digs']); E['quits'] = w('quits', E['hits'])
E['guard_name'] = w('thats', E['quits'])
E['day1'] = E['guard_name'] + 0.4
# rain
E['rain'] = w('rain', E['guard_name']); E['mud'] = w('mud', E['rain']); E['wet'] = w('wet', E['mud'])
E['roof2'] = w('roof', E['wet']); E['raise'] = w('raise', E['roof2'])
E['shelter_name'] = w('thats', E['raise'])
# chewing, muesli, rewind 2, hay
E['morning'] = w('morning', E['shelter_name']); E['chewing'] = w('chewing', E['morning'])
E['gnaw'] = w('gnawing', E['chewing']); E['teeth'] = w('teeth', E['gnaw']); E['month'] = w('centimeter', E['teeth'])
E['buy'] = w('buy', E['month']); E['muesli'] = w('muesli', E['buy'])
E['doesnt'] = w('doesnt', E['muesli']); E['cross2'] = w('down', E['doesnt'], end=True)
E['hay_does'] = w('hay', E['cross2'])
E['pause2'] = w('what', E['hay_does'])
REWINDS.append((E['pause2'], 0.35, E['buy'] - 0.3, 3.0))
E['rack'] = w('rack', E['pause2']); E['pile'] = w('pile', E['rack']); E['big'] = w('big', E['pile'])
E['pct'] = w('85', E['big']) if any(_n(x['w']) == '85' for x in WORDS) else w('eighty', E['big'])
E['rack_name'] = w('thats', E['pct'])
# lonely, pair
E['corner'] = w('corner', E['rack_name']); E['groups'] = w('groups', E['corner']); E['bored'] = w('bored', E['groups'])
E['second'] = w('second', E['bored']); E['groom'] = w('groom', E['second'])
E['pair_name'] = w('thats', E['groom'])
# hawk, hideout
E['hawk'] = w('hawk', E['pair_name']); E['freeze'] = w('freeze', E['hawk']); E['nowhere'] = w('nowhere', E['freeze'])
E['house'] = w('house', E['nowhere']); E['doors'] = w('doors', E['house']); E['trapped'] = w('trapped', E['doors'])
E['hide_name'] = w('thats', E['trapped'])
# digging, dig box
E['digup'] = w('digging', E['hide_name']); E['naughty'] = w('naughty', E['digup']); E['built'] = w('built', E['naughty'])
E['box'] = w('box', E['built']); E['soil'] = w('soil', E['box']); E['love'] = w('love', E['soil'])
E['dig_name'] = w('thats', E['love'])
# summer
E['everything'] = w('everything', E['dig_name']); E['summer'] = w('summer', E['everything'])
E['degrees'] = w('degrees', E['summer']); E['flat'] = w('flat', E['degrees'])
E['sail'] = w('shade', E['flat']); E['bottle'] = w('frozen', E['sail'])
E['check'] = w('check', E['bottle']); E['flies'] = w('flies', E['check'])
E['sail_name'] = w('thats', E['flies'])
# payoff
E['look'] = w('look', E['sail_name']); E['running'] = w('running', E['look']); E['digging2'] = w('digging', E['running'])
E['eating'] = w('eating', E['digging2']); E['flopping'] = w('flopping', E['eating'])
E['most'] = w('most', E['flopping']); E['isnt'] = w('isnt', E['most'])
E['bedroom'] = w('bedroom', E['isnt']); E['bedroom_h'] = w('hutch', E['isnt'])
E['dawn'] = w('dawn', E['bedroom']); E['dusk'] = w('dusk', E['dawn']); E['asleep'] = w('asleep', E['dusk'])
E['open'] = w('fixed', E['asleep']); E['open2'] = w('open', E['open'])
E['tip'] = w('add', E['open2']); E['grow'] = w('grow', E['tip'])
E['loop'] = w('wooden', E['grow'])


def rewind_windows():
    return [(tp, tp + h, tp + h + (tp - back) / sp) for tp, h, back, sp in REWINDS]


R1_END = rewind_windows()[0][2]
R2_END = rewind_windows()[1][2]

if __name__ == '__main__':
    for k, v in E.items(): print(f'{k:14s} {v:7.2f}')
    print('rewinds', [tuple(round(x, 2) for x in r) for r in rewind_windows()], 'END', END)
