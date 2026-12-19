# Sentences over 40 words in D5 comment units: paragraphs and bullet items split first, then text_ledger.sentences.
import sys, re, json, os
sys.path.insert(0, os.path.join(os.getcwd(), 'tools/audit'))
import text_ledger as tl
def long_sentences(text):
    t = re.sub(r'(?m)^\s*#:?\s?', '', text)
    out = []
    for para in re.split(r'\n\s*\n|\n\s*(?=[*\-•]\s|\d+[.)]\s)', t):
        para = re.sub(r'^\s*[*\-•]\s', '', para)
        for s in tl.sentences(para):
            if len(s.split()) > 40: out.append(s)
    return out
if __name__ == '__main__':
    SP = sys.argv[1]
    units = json.load(open(f'{SP}/c1work/units.json'))
    with open(f'{SP}/c1work/c5.tsv', 'w') as f:
        for uid, line, kind, text in units:
            for s in long_sentences(text):
                f.write(f'{uid}\t{line}\t{len(s.split())}\t{s}\n')
