"use strict";

// Only the files the user picked are available. No filesystem or URL lookup.
async function readProject(files){
  if(files.length>20 || files.reduce((sum,f)=>sum+f.size,0)>200000)
    throw Error("Select up to 20 files totalling at most 200 KB.");
  const sources=new Map();
  for(const file of files){
    if(!/\.(tex|txt)$/i.test(file.name) || sources.has(file.name))
      throw Error("Choose uniquely named .tex or .txt files.");
    try{
      const decoder=new TextDecoder("utf-8",{fatal:true});
      sources.set(file.name,decoder.decode(await file.arrayBuffer()));
    }catch{
      throw Error("Could not read the file. Use plain UTF-8 text.");
    }
  }
  if(sources.size===1) return sources.values().next().value;
  if(!sources.has("main.tex")) throw Error("For multiple files, include main.tex.");
  const used=new Set();
  function expand(name){
    if(!sources.has(name)) throw Error("Select the missing file "+name+" with main.tex.");
    if(used.has(name)) throw Error("Repeated or circular input. Include each file only once.");
    used.add(name);
    return sources.get(name).split(/\r\n?|\n/).map(line=>{
      const include=line.trim().match(/^\\input\{([A-Za-z0-9_-]+)(?:\.tex)?\}(?:\s*%.*)?$/);
      return include ? expand(include[1]+".tex") : line;
    }).join("\n");
  }
  const combined=expand("main.tex");
  if(used.size!==sources.size) throw Error("Unused file. Select only main.tex and its direct or nested inputs.");
  return combined;
}
