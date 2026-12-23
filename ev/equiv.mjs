const a=(await import(process.argv[2])).attributionClasses,b=(await import(process.argv[3])).attributionClasses
const T=[" ","\t","  ","\n","\r","\u2028","Claude","Cursor","Devin","Amp","AI","[bot]","GPT-4","Alice","<",">","@","noreply@anthropic.com","cursoragent@cursor.com","1+claude[bot]@users.noreply.github.com","a@b.com","x@devin.ai","_",".","%","[","]","x%y@devin.ai","[x]@cline.bot","+","-","Co-Authored-"+"By:"]
const r=x=>x[Math.floor(Math.random()*x.length)];let N=0,h=0,d=0;const t=Date.now()
while(Date.now()-t<20000){let s="Co-Authored-"+"By:";for(let k=Math.floor(Math.random()*8);k--;)s+=r(T);const x=a(s).join(),y=b(s).join();N++;h+=!!x;d+=x!==y}
console.log(`RESULT equiv-js N=${N} hits=${h} differ=${d}`)
