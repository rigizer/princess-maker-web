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
const sharp=rq('sharp');await doc.transform(F.textureCompress({encoder:sharp,targetFormat:'webp',pattern:/swatch/,lossless:true}),F.textureCompress({encoder:sharp,targetFormat:'webp',pattern:/^(?!.*swatch)/,quality:90,effort:6}));
// zero or broken normals make the outline shader throw points to infinity: point them outwards instead
for(const m of R.listMeshes())for(const p of m.listPrimitives()){const N=p.getAttribute('NORMAL');if(!N)continue;let k=0;const e=[];for(let i=0;i<N.getCount();i++){N.getElement(i,e);const l=Math.hypot(...e);if(!(l>.5&&l<1.5)){N.setElement(i,l>1e-6?e.map(x=>x/l):[0,1,0]);k++}}if(k)console.log('WARN',m.getName(),k,'broken normals repaired of',N.getCount())}
// node order: triangles first for cache; quantise + meshopt
if(!process.argv.includes('--no-compress')){await doc.transform(F.reorder({encoder:MeshoptEncoder}),F.quantize({quantizationVolume:'scene',quantizePosition:14,quantizeNormal:10,quantizeTexcoord:12,quantizeColor:8,quantizeWeight:8}));
 doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({method:EXTMeshoptCompression.EncoderMethod.FILTER})}
await io.write(out,doc);
const tris=R.listMeshes().reduce((s,m)=>s+m.listPrimitives().reduce((a,p)=>a+p.getIndices().getCount()/3,0),0);
c.cfg.stats={tris,drawCalls:R.listMeshes().reduce((s,m)=>s+m.listPrimitives().length,0),skins:R.listSkins().length,joints:R.listSkins().map(s=>s.listJoints().length),textures:R.listTextures().map(t=>[t.getName(),t.getSize(),t.getImage().length]),bytes:fs.statSync(out).size,rawBytes:fs.statSync(raw).size};c.cfg.warnings=c.warn;
fs.writeFileSync(json,JSON.stringify(c.cfg,null,1));console.log(JSON.stringify(c.cfg.stats));
const ex=Object.values(c.expect.meshes).reduce((s,m)=>s+m.tris,0);if(ex!==tris)console.log('NOTE tris expected',ex,'got',tris);
