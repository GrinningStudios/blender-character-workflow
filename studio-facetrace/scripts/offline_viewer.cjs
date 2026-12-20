// Bundle a trusted FaceTrace viewer and its matching model. Never starts a server.
const fs = require('node:fs'), path = require('node:path'), z = require('node:zlib')
const [page, model, output, modules] = process.argv.slice(2)
if (!modules || !output.endsWith('.html')) throw Error('Expected page.html head.bin.gz new.html node_modules')
const deps = path.resolve(modules)
const esbuild = require(path.join(deps,'esbuild'))
const license = fs.readFileSync(path.join(deps,'three','LICENSE'),'utf8')
const dir = path.dirname(path.resolve(page))
const html = fs.readFileSync(page,'utf8')
const block = /<script type=module>([\s\S]*?)<\/script>/g
const parts = [...html.matchAll(block)]
if (parts.length!==1) throw Error('Expected one local viewer module')
const fetchCode = /try\{const res=await fetch\('\.\/head\.bin'\);[^\n]*?throw e\}/
if (!fetchCode.test(parts[0][1])) throw Error('Unknown model loader')
const bytes = z.gunzipSync(fs.readFileSync(model)).toString('base64')
const src = parts[0][1].replace(fetchCode,()=>"data=Uint8Array.from(atob('"+bytes+"'),ch=>ch.charCodeAt(0)).buffer;")
if (/\bfetch\s*\(/.test(src)) throw Error('Unexpected second fetch')
const built = esbuild.buildSync({stdin:{contents:src,resolveDir:dir},write:false,bundle:true,format:'esm',platform:'browser',minify:true,legalComments:'inline',metafile:true})
for(const name of Object.keys(built.metafile.inputs)) {
 if(name!=='<stdin>' && path.dirname(path.resolve(name))!==dir) throw Error('Unexpected module '+name)
}
const js = built.outputFiles[0].text.replace(/<\/script/gi,'<\\/script')
const result = html.replace(block,()=>'<script type=module>\n/*\n'+license+'\n*/\n'+js+'\n</script>').replace('Refresh in Safari.','Open in a browser with WebGL enabled.')
if (/tailscale|\.ts\.net|<script[^>]+src=/i.test(result)) throw Error('Review HTML for remote dependencies')
fs.writeFileSync(output,result,{flag:'wx'})
console.log('Created',output,fs.statSync(output).size)

