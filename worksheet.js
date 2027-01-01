"use strict";
const readerStyle = [
  "body{margin:auto;max-width:40em;padding:1em 5%;font:1.2rem/1.65 system-ui;color:#152e39;background:white;overflow-wrap:anywhere}",
  "h1,h2,h3{line-height:1.25}h1{font: bold 1.9em/1.2 Georgia,serif}",
  "h2{margin-top:1.6em;border-top:2px solid #abc7c3;padding-top:.8em}",
  "h3{font-size:1.1em;color:#00594f;margin-bottom:0}p{margin:.55em 0}",
  "summary{cursor:pointer;font-weight:600;padding:.4em 0}details{margin-bottom:.8em}",
  "mjx-container{font-size:118%}mjx-container:focus{outline:3px solid #a53b00;outline-offset:1px}",
  ".inline:focus-within{outline:3px solid #a53b00;outline-offset:2px}",
  "a{color:#00594f;display:inline-block;padding:.2em .45em}",
  "nav{background:#edf6f3;padding:.65em;border-radius:.4em}",
  ":focus,:target{outline:3px solid #a53b00;outline-offset:3px}",
  "math{font-size:1.18em} .display{overflow-x:auto;padding:.6em 0}",
  ".display math{min-width:max-content;margin:auto}",
  ".inline{display:inline-block;max-width:100%;overflow-x:auto;vertical-align:middle;padding:.12em}",
  "@media(prefers-color-scheme:dark){body{background:#12262c;color:white}a,h3{color:#90edda}nav{background:#203e46}:focus,:target{outline-color:#ffbe80}}"
].join("\n");

const escapeText = s => s.replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;");
const commands = new Set(("frac dfrac tfrac sqrt sum prod int iint infty lim to sin cos tan log ln exp " +
  "alpha beta gamma delta epsilon theta pi sigma omega Delta Sigma pm mp times div cdot le leq ge geq ne neq " +
  "approx equiv in notin subset cup cap forall exists partial nabla left right big Big quad qquad " +
  "mathrm mathbf text overline vec dots ldots cdots binom max min angle degree mathbb displaystyle det gcd").split(" "));

function convert(source,language="en") {
  const french=language==="fr";
  if(source.length > 50000) throw Error("Use at most 50,000 characters.");
  let title=french?"Fiche de mathématiques":"Maths worksheet", titled=false, body="", paragraph="", list="", item=false;
  let itemStart=-1, partStart=-1, choiceStart=-1;
  let parts=false, choices=false, part=0, choice=0, solutions=0, hidden=0;
  const warnings=new Set(), aliases=new Map();
  let problem="", sublist=false;
  let documentState="fragment", seenClass=false;
  const marks=n=>n===undefined?"":" ("+n+(n==="1"?" point)":" points)");
  const letter=i=>String.fromCharCode(96+i);
  function finishChoice(){
    flush();
    if(choice){
      if(choiceStart===body.length) fail("Add text to the empty choice.");
      body+="</li>";
    }
  }
  function finishPart(){
    flush();
    if(part && body.length===partStart) fail("Add content to the empty part.");
  }
  let questions=0, formulas=0, section=false, line=0, closing="", equation="", start=0;
  const fail = (message,n=line) => {throw Error("Line "+n+" — "+message);};
  function flush(){
    if(paragraph.trim()) body+="<p>"+paragraph.trim()+"</p>";
    paragraph="";
  }
  function finishItem(){
    flush();
    if(item && body.length===itemStart) fail("Add text or maths to the empty question.");
  }
  function render(){
    const display=closing==="\\]" || closing==="$$";
    if(!equation.trim() || equation.length>1000 || ++formulas>200)
      fail("Use nonempty maths up to 1,000 characters and at most 200 expressions.",start);
    equation=prepareMath(equation,aliases,message=>fail(message,start));
    let result;
    try{
      result=katex.renderToString(equation.trim(),{output:"mathml",displayMode:display,
        strict:"error",throwOnError:true,trust:false,maxExpand:200,maxSize:10});
    }catch(err){
      fail("Check the maths. "+err.message.slice(0,140),start);
    }
    const math=result.slice(result.indexOf("<math "),result.lastIndexOf("</math>")+7)
      // KaTeX emits spacing-only text for \, which SRE speaks as "empty".
      .replace(/<mtext>\u2009<\/mtext>/g,'<mspace width="0.167em"></mspace>')
      .replace(/<annotation\b[^>]*>[\s\S]*?<\/annotation>/g,"");
    if(!math.startsWith("<math ")) fail("Could not create MathML.",start);
    if(display){flush();body+='<div class="display" tabindex="0" role="group" aria-label="'+(french?"Équation":"Displayed equation")+'">'+math+'</div>';}
    else paragraph+='<span class="inline">'+math+'</span>';
    closing=equation="";
  }
  // Drop solutions before any body, title, math or navigation is generated.
  // Reject ambiguous boundaries instead of guessing where a solution ends.
  if(/[\x00-\x08\x0b\x0c\x0e-\x1f]|\^\^/.test(source))
    throw Error("Use plain UTF-8 LaTeX without control codes.");
  const lines=sourceLines(source,warnings);
  for(let i=0;i<lines.length;i++){
    const trimmed=lines[i].replace(/(?<!\\)%.*/,"").trim();
    const begin=/^\\begin\{solution\}(?:\[\d+(?:\.\d+)?(?:in|cm|mm|pt)\])?$/.test(trimmed);
    if(begin){
      if(hidden) fail("Nested solutions are unsupported.",i+1);
      hidden=i+1;
      solutions++;
    }else if(trimmed==="\\end{solution}"){
      if(!hidden) fail("Unmatched solution ending.",i+1);
      hidden=0;
      lines[i]="";
    }else if(/\\(?:begin|end)\s*\{\s*solution/i.test(trimmed)){
      fail("Use only solution, with each boundary on its own line.",i+1);
    }
    if(hidden) lines[i]="";
  }
  if(hidden) fail("Close the solution before exporting.",hidden);
  prepareTemplate(lines,warnings,aliases,fail);
  for(const raw of lines){
    line++;
    let s=raw.replace(/(?<!\\)%.*/,"").trim();
    if(!s){if(!closing && !raw.trim()) flush();continue;}
    if(!closing){
      if(documentState==="ended") fail("Remove text after the document.");
      if(/^\\documentclass(?:\[(?:addpoints|1[012]pt)(?:,(?:addpoints|1[012]pt))*\])?\{(?:article|exam)\}$/.test(s)){
        if(seenClass || body || paragraph || list || documentState!=="fragment") fail("Use one document class at the top.");
        seenClass=true;
        documentState="preamble";
        continue;
      }
      if(s==="\\begin{document}"){
        if(list || body || paragraph || documentState==="open") fail("Unexpected document start.");
        documentState="open";
        continue;
      }
      if(s==="\\end{document}"){
        if(list || documentState!=="open") fail("Close every list before ending the document.");
        documentState="ended";
        continue;
      }
      if(/^\\(?:noprintanswers|addpoints|maketitle|usepackage\{amsmath\})$/.test(s)) continue;
      if(/\\printanswers|\\documentclass.*answers/.test(s)) fail("Remove answer-key settings. Only student copies are supported.");
      if(documentState==="preamble" && !s.startsWith("\\title{")) fail("Unsupported preamble. Check supported packages and shortcuts in README.md. Remove custom logic.");
      const heading=s.match(/^\\(title|section|subsection)\*?\{([^{}\\$]+)\}$/);
      if(heading){
        flush();
        const [,kind,name]=heading;
        if(list || !name.trim()) fail("Use a nonempty heading outside the list.");
        if(kind==="title"){
          if(body || titled) fail("Place one title at the beginning.");
          title=name.trim();titled=true;
        }else{
          if(kind==="subsection" && !section) fail("Add a section before this subsection.");
          section=true;
          const tag=kind==="section"?"h2":"h3";
          body+="<"+tag+">"+escapeText(name)+"</"+tag+">";
        }
        continue;
      }
      const block=s.match(/^\\(begin|end)\{(problem|exercise|question)\}$/);
      if(block){
        if(block[1]==="begin"){
          if(list || problem) fail("Close the previous list or problem first.");
          problem=block[2];
          list="questions";
          s="\\question";
          warnings.add("Problems are numbered as questions. Check numbering and part labels.");
        }else{
          if(problem!==block[2] || sublist) fail("Check the problem name and close its part list first.");
          problem="";
          s="\\end{questions}";
        }
      }else if(problem){
        if(/^\\begin\{enumerate\}(?:\[label=\(\\alph\*\)\])?$/.test(s)){
          sublist=true;
          s="\\begin{parts}";
          warnings.add("Nested exercises use lettered parts. Check cross-references.");
        }else if(s==="\\end{enumerate}" && sublist){
          sublist=false;
          s="\\end{parts}";
        }else if(sublist && /^\\item(?:\s|$)/.test(s)){
          s="\\part"+s.slice(5);
        }else if(/^\\(?:question\b|(?:begin|end)\{(?:questions|parts|enumerate)\})/.test(s)){
          fail("Use one enumerate list of items within each problem.");
        }
      }
      const group=s.match(/^\\(begin|end)\{(enumerate|questions|parts|choices)\}$/);
      if(group){
        const [,action,name]=group;
        const opening=action==="begin";
        flush();
        if(name==="choices"){
          if(opening){
            if(!item || choices || (parts && !part)) fail("Put choices inside one question or part.");
            choices=true;
            choice=0;
            body+='<ol type="A" aria-label="'+(french?"Choix":"Choices")+'">';
          }else{
            if(!choices || choice<2) fail("Use at least two choices.");
            finishChoice();
            choices=false;
            body+="</ol>";
          }
        }else if(name==="parts"){
          if(choices || !item || list!=="questions") fail("Use parts inside a question, outside choices.");
          if(opening){
            if(parts || part) fail("Use one parts list per question.");
            parts=true;
          }else{
            if(!parts || !part) fail("Expected a part.");
            finishPart();
            parts=false;
          }
        }else if(opening){
          if(list) fail("Close the previous question list first.");
          list=name;
        }else{
          if(list!==name || !item || parts || choices) fail("Check list nesting and add a question.");
          finishItem();
          list="";
          item=false;
        }
        continue;
      }
    }
    let rest=s;
    const entry=!closing && s.match(/^\\(item|question|part|CorrectChoice|choice)(?:\[(0|[1-9]\d{0,3})\])?(?:\s+|$)/);
    if(entry){
      const [,kind,score]=entry;
      rest=s.slice(entry[0].length);
      if(rest.startsWith("[")) fail("Put a single whole-number mark directly after the question or part command.");
      if(kind==="choice" || kind==="CorrectChoice"){
        if(!choices || score!==undefined || choice===26) fail("Use unmarked choices A to Z in a choices list.");
        finishChoice();
        choice++;
        body+="<li>";
        choiceStart=body.length;
      }else if(kind==="part"){
        if(!parts || choices || part===26) fail("Use parts a to z inside parts.");
        finishPart();
        part++;
        const tag=section?"h4":"h3";
        body+="<"+tag+">"+(french?"Partie ":"Part ")+letter(part)+marks(score)+"</"+tag+">";
        partStart=body.length;
      }else{
        if(parts || choices || list!==(kind==="item"?"enumerate":"questions") || (kind==="item" && score!==undefined))
          fail("Use \\question in questions and \\item in enumerate. Close parts and choices first.");
        finishItem();
        item=true;
        part=0;
        questions++;
        const tag=section?"h3":"h2";
        body+="<"+tag+' tabindex="-1" id="q'+questions+'">Question '+questions+marks(score)+"</"+tag+">";
        itemStart=body.length;
      }
    }
    if((list && !item) || (parts && !part) || (choices && !choice)) fail("Start a question, part or choice first.");
    for(let i=0;i<rest.length;){
      if(closing){
        if(rest.startsWith(closing,i)){i+=closing.length;render();}
        else equation+=rest[i++];
      }else{
        const pair=rest.slice(i,i+2);
        if(pair==="\\%" || pair==="\\$"){paragraph+=pair[1];i+=2;continue;}
        if(pair==="\\(" || pair==="\\[" || rest[i]==="$"){
          closing=pair==="\\("?"\\)":pair==="\\["?"\\]":pair==="$$"?"$$":"$";
          start=line;i+=closing.length;
        }else{
          if(rest[i]==="\\") fail("Unsupported command "+(rest.slice(i).match(/^\\[A-Za-z]+/)?.[0] || "or delimiter")+". Check the supported LaTeX guide.");
          paragraph+=escapeText(rest[i++]);
        }
      }
    }
    if(closing) equation+=" "; else paragraph+=" ";
  }
  if(closing) fail("Missing "+closing+" to close the maths.",start);
  if(problem) fail("Close the open "+problem+" environment.");
  if(list) fail("Close the open "+list+" list.");
  if(["preamble","open"].includes(documentState)) fail("Add the missing document boundary.");
  flush();
  if(!body) fail("Add worksheet content.");
  const links=Array.from({length:questions},(_,i)=>'<a href="#q'+(i+1)+'" aria-label="Question '+(i+1)+'">'+(i+1)+'</a>').join(" ");
  const nav=links?'<nav aria-label="Questions"> '+(french?"Aller à la question ":"Jump to question ")+links+'</nav>':"";
  const heading=escapeText(title);
  const html='<!doctype html><html lang="'+(french?"fr":"en")+'"><head><meta charset="utf-8">'+
    '<meta name="viewport" content="width=device-width,initial-scale=1">'+
    '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'">'+
    '<title>'+heading+'</title><style>'+readerStyle+'</style></head><body><main>'+
    '<h1>'+heading+'</h1>'+nav+body+'</main></body></html>';
  return {html,questions,formulas,solutions,warnings:[...warnings]};
}
