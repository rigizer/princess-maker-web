// node svg2png.mjs in.svg out.png w h
import {createRequire} from 'module';import fs from 'fs';const {chromium}=createRequire(import.meta.url)('playwright-core');
const [,,i,o,w,h]=process.argv;const b=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium'});const p=await b.newPage({viewport:{width:+w,height:+h}});
await p.setContent('<style>*{margin:0}html,body{background:transparent}svg{display:block;width:'+w+'px;height:'+h+'px}</style>'+fs.readFileSync(i,'utf8'));await p.screenshot({path:o,omitBackground:true});await b.close()
