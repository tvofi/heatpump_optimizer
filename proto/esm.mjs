// esm.mjs SRC: load the modules as the ES modules they are, unjoined, with a bare page around them
import { pathToFileURL } from "node:url"; const reg = [];
Object.assign(globalThis, { window: globalThis, HTMLElement: class {}, customElements: { define: (n) => reg.push(n), get: () => undefined }, document: { addEventListener() {}, createElement: () => ({ style: {} }) } });
await import(pathToFileURL(process.argv[2] + "/register.js")); console.log("elements defined:", reg.join(" "));
