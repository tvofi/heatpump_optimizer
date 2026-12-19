import json,sys
for u in json.load(open(sys.argv[1])):
    if u['id'].startswith(sys.argv[2]): print(u['line'], u['id'].split('#')[1], '|', ' '.join(u['text'].split())[:int(sys.argv[3]) if len(sys.argv)>3 else 700]); print()
