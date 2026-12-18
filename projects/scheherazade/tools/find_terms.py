# -*- coding: utf-8 -*-
import io, json

D = r"__WORKSPACE__\scheherazade_cn\data\cn_dump\dump.json"
d = json.load(io.open(D, encoding='utf-8'))
terms = [u'Blissfully Unafraid', u'Seven Obstacles', u'Library-Trained',
         u'Wits Type', u'Animal Handling', u'Fangs', u'Obstacles']
for t in terms:
    hits = [s for s in d['strings'] if t in s['s']]
    print(t.encode('utf-8'), len(hits))
    for h in hits[:5]:
        print('   ', h['file'].encode('utf-8'), h['line'], h['s'][:80].encode('utf-8'))
