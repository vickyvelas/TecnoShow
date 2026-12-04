import json,sys
f='/home/claude/tecnoshow/scripts/marketplace/publicados.json';p=json.load(open(f))
k=sys.argv[1]
for s in sys.argv[2:]:
    if s not in p[k]: p[k].append(s)
json.dump(p,open(f,'w'),ensure_ascii=False,indent=1);print(len(p['publicados']))
