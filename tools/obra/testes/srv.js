/* Serve docs/ da cópia de trabalho por http, com pedidos parciais (o vídeo precisa) e a mesma validade em cache do alojamento, dez minutos.
   PAGINA=ficheiro.html serve outra página no lugar da apresentação (para ensaios). vistos conta quantas vezes cada ficheiro saiu daqui */
const http=require('http'),fs=require('fs'),path=require('path');const R=path.join(__dirname,'../../../docs');
const T={'.html':'text/html; charset=utf-8','.webp':'image/webp','.mp4':'video/mp4','.woff2':'font/woff2','.js':'text/javascript','.css':'text/css','.pdf':'application/pdf'};
module.exports=port=>new Promise(ok=>{const vistos={},K='max-age=600';const s=http.createServer((q,r)=>{let u=decodeURIComponent(q.url.split('?')[0]);if(u.endsWith('/'))u+='index.html';let f=path.join(R,u);if(process.env.PAGINA&&u==='/obra-pombal-7f3k/index.html')f=process.env.PAGINA;const t=T[path.extname(f)]||'application/octet-stream';
 if(!fs.existsSync(f)){r.writeHead(404);return r.end('404')}
 vistos[u]=(vistos[u]||0)+1;const n=fs.statSync(f).size,g=/bytes=(\d+)-(\d*)/.exec(q.headers.range||'');
 if(g){const a=+g[1],b=g[2]?+g[2]:n-1;r.writeHead(206,{'Cache-Control':K,'Content-Type':t,'Content-Range':`bytes ${a}-${b}/${n}`,'Accept-Ranges':'bytes','Content-Length':b-a+1});fs.createReadStream(f,{start:a,end:b}).pipe(r)}
 else{r.writeHead(200,{'Cache-Control':K,'Content-Type':t,'Content-Length':n,'Accept-Ranges':'bytes'});fs.createReadStream(f).pipe(r)}});
 s.listen(port||0,()=>ok({url:'http://localhost:'+s.address().port,vistos,fecha:()=>s.close()}))});
