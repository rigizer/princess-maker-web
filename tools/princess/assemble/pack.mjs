// raw glb -> meshopt-compressed glb + princess.json (with absolute local pose quaternions)
import {createRequire} from 'module';import fs from 'fs';
const rq=createRequire(import.meta.url);
const {NodeIO}=await import(rq.resolve('@gltf-transform/core'));const {ALL_EXTENSIONS,EXTMeshoptCompression}=await import(rq.resolve('@gltf-transform/extensions'));
const F=await import(rq.resolve('@gltf-transform/functions'));const {MeshoptEncoder,MeshoptDecoder}=await import(rq.resolve('meshoptimizer'));
await MeshoptEncoder.ready;await MeshoptDecoder.ready;
const [raw,out,cfgf,json]=process.argv.slice(2);const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder});
const doc=await io.read(raw);const c=JSON.parse(fs.readFileSync(cfgf));const R=doc.getRoot();
// shared skin: every skinned mesh must use the same one
const nodes=new Map(R.listNodes().map(n=>[n.getName(),n]));
const q=(a,b)=>[a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]];
for(const [p,d] of Object.entries(c.delta)){const o={};for(const [b,dq] of Object.entries(d)){const n=nodes.get(b);if(!n)continue;const par=n.getParentNode();const pr=par?par.getWorldRotation():[0,0,0,1],w=n.getWorldRotation();
 o[b]=q([-pr[0],-pr[1],-pr[2],pr[3]],q(dq,w)).map(x=>+x.toFixed(6))}c.cfg.poses[p]=o}
{const sk=R.listSkins();const k=s=>s.listJoints().map(j=>j.getName()).join()+Array.from(s.getInverseBindMatrices().getArray()).map(x=>x.toFixed(4)).join();
 for(const n of R.listNodes()){const s=n.getSkin();if(s&&s!==sk[0]&&k(s)===k(sk[0]))n.setSkin(sk[0])}}
await doc.transform(F.dedup(),F.prune({keepLeaves:true,keepAttributes:false}),F.weld());
const lin=h=>[1,3,5].map(i=>{const c=parseInt(h.slice(i,i+2),16)/255;return c<=.04045?c/12.92:((c+.055)/1.055)**2.4});
for(const m of R.listMaterials()){const h=c.cfg.colours?.[m.getName()];if(h)m.setBaseColorFactor([...lin(h),1])}   // default colours, also listed in princess.json
const sharp=rq('sharp');await doc.transform(F.textureCompress({encoder:sharp,targetFormat:'webp',pattern:/swatch/,lossless:true}));
// alpha is data here (hair tip mask, ramp bias): keep the colour of fully transparent pixels, which WebP throws away unless told otherwise
for(const t of R.listTextures())if(!/swatch/.test(t.getName())&&t.getMimeType()!='image/webp'){const i=sharp(Buffer.from(t.getImage())),k=await i.metadata();t.setImage(new Uint8Array(await i.webp({quality:95,alphaQuality:100,effort:6,exact:true,smartSubsample:true}).toBuffer())).setMimeType('image/webp');if(t.getURI())t.setURI(t.getURI().replace(/\.\w+$/,'.webp'))}
if(R.listTextures().some(t=>t.getMimeType()=='image/webp')){const {EXTTextureWebP}=await import(rq.resolve('@gltf-transform/extensions'));doc.createExtension(EXTTextureWebP).setRequired(true)}
// zero or broken normals make the outline shader throw points to infinity: point them outwards instead
for(const m of R.listMeshes())for(const p of m.listPrimitives()){const N=p.getAttribute('NORMAL');if(!N)continue;let k=0;const e=[];for(let i=0;i<N.getCount();i++){N.getElement(i,e);const l=Math.hypot(...e);if(!(l>.5&&l<1.5)){N.setElement(i,l>1e-6?e.map(x=>x/l):[0,1,0]);k++}}if(k)console.log('WARN',m.getName(),k,'broken normals repaired of',N.getCount())}
// node order: triangles first for cache; quantise + meshopt
if(!process.argv.includes('--no-compress')){
 // triangles and vertices in cache order, except on the blended face layers: their triangle order is their drawing order
 for(const m of R.listMeshes())for(const p of m.listPrimitives()){if(p.getMaterial()?.getName()==='face')continue;const I=Uint32Array.from(p.getIndices().getArray()),[map,n]=MeshoptEncoder.reorderMesh(I,true,true);
  const move=a=>{const k=a.getElementSize(),s=a.getArray(),d=new s.constructor(n*k);for(let i=0;i<map.length;i++)if(map[i]!==0xffffffff)for(let c=0;c<k;c++)d[map[i]*k+c]=s[i*k+c];return a.clone().setArray(d)};
  p.setIndices(p.getIndices().clone().setArray(n>65535?I:Uint16Array.from(I)));for(const t of[p,...p.listTargets()])for(const q of t.listSemantics())t.setAttribute(q,move(t.getAttribute(q)))}
 await doc.transform(F.prune({keepLeaves:true}),F.quantize({quantizationVolume:'scene',quantizePosition:14,quantizeNormal:10,quantizeTexcoord:12,quantizeColor:8,quantizeWeight:8}));
 doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({method:EXTMeshoptCompression.EncoderMethod.FILTER})}
await io.write(out,doc);
const tris=R.listMeshes().reduce((s,m)=>s+m.listPrimitives().reduce((a,p)=>a+p.getIndices().getCount()/3,0),0);
c.cfg.stats={tris,drawCalls:R.listMeshes().reduce((s,m)=>s+m.listPrimitives().length,0),skins:R.listSkins().length,joints:R.listSkins().map(s=>s.listJoints().length),textures:R.listTextures().map(t=>[t.getName(),t.getSize(),t.getImage().length]),bytes:fs.statSync(out).size,rawBytes:fs.statSync(raw).size};c.cfg.warnings=c.warn;
fs.writeFileSync(json,JSON.stringify(c.cfg,null,1));console.log(JSON.stringify(c.cfg.stats));
// budgets
const S=c.cfg.stats,lines=R.listMaterials().filter(m=>['skin','hair','gown_main','gown_trim'].includes(m.getName())).length,draws=S.drawCalls+lines+(R.listMaterials().some(m=>m.getName()=='hair')?1:0)+(R.listMaterials().some(m=>m.getName()=='face')?1:0);
console.log(`BUDGET ${S.tris} / 50000 triangles, ${draws} / 14 draws (${S.drawCalls} materials, ${lines} outlines, fringe shadow, brows), ${(S.bytes/1e6).toFixed(2)} / 5 MB`);if(S.tris>50000||draws>14||S.bytes>5e6){console.error('over budget');process.exitCode=2}
const ex=Object.values(c.expect.meshes).reduce((s,m)=>s+m.tris,0);if(ex!==tris)console.log('NOTE tris expected',ex,'got',tris);
