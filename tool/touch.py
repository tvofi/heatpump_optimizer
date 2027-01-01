import json,os,collections
D=json.load(open(os.path.expanduser("~/r200.json")))
for a in("user","dev"):
    for g in "FSN": print(a,g,"distinct parts reached in 200 merges",len({(x["doc"],x["text"]) for d in D for x in d["fired"] if x["aud"]==a and g in x["grain"]}))
