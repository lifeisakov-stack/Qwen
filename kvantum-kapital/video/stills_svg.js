const fs=require('fs');
const [,,html,out,...fr]=process.argv;
const src=fs.readFileSync(html,'utf8');
const js=src.split('<script>')[1].split('</script>')[0].replace(/\nrender\(0\);\s*$/,'\n');
let last='';
global.document={getElementById:()=>({set innerHTML(v){last=v}})};
const fn=new Function(js+'\nreturn {render,D,LINES};');
const api=fn();
const res=[];
for(const f of fr.map(Number)){api.render(f);res.push({f,svg:last});}
fs.writeFileSync(out,JSON.stringify(res));
