"use strict";

// Preserve line numbers. Only undo chat escaping for a whole wrapped document.
function sourceLines(source, warnings){
  let rows=source.split(/\r\n?|\n/);
  const nonempty=rows.filter(s=>s.trim());
  if(/^\\documentclass.*\}\\$/.test(nonempty[0]?.trim()) &&
     nonempty.at(-1)?.trim()==="\\end{document}" &&
     nonempty.slice(0,-1).every(s=>s.trimEnd().endsWith("\\"))){
    rows=rows.map(s=>s.trimEnd().replace(/\\$/,"").replace(/^&#x20;/," ")
      .replace(/^(\s*)\\\\([\[\]])\s*$/, "$1\\$2")
      .replace(/\\sum\\_/g,"\\sum_").replace(/\\alph\\\*/g,"\\alph*")
      .replace(/\\\\,/g,"\\,").replace(/\\\\\\ /g,"\\\\ "));
    warnings.add("Removed chat escaping. Check subscripts, equation boundaries and matrix rows.");
  }
  return rows;
}

// Called after solution removal. Never run a package, conditional or macro body.
function prepareTemplate(lines,warnings,aliases,fail){
  const packages=new Set("geometry amsmath amssymb amsthm mathtools enumitem fancyhdr xcolor hyperref amsfonts graphicx".split(" "));
  let preamble=false;
  const layout="Page formatting, running headers and author/date fields are omitted. Check for missing instructions.";
  for(let i=0;i<lines.length;i++){
    const s=lines[i].replace(/(?<!\\)%.*/,"").trim();
    if(/^\\documentclass\b/.test(s)){
      preamble=true;
      const cls=s.match(/^\\documentclass\[([^\]]+)\]\{(article|exam)\}$/);
      if(cls){
        const opts=cls[1].split(",").map(x=>x.trim());
        if(opts.some(x=>!/^(?:a4paper|letterpaper|a5paper|addpoints|1[012]pt|oneside|twoside)$/.test(x)))
          fail("Unsupported class options. Remove answer switches and custom options.",i+1);
        if(opts.some(x=>/paper|side/.test(x))) warnings.add(layout);
        lines[i]="\\documentclass{"+cls[2]+"}";
      }
      continue;
    }
    if(s==="\\begin{document}") preamble=false;
    if(/^\\thispagestyle\{(?:plain|empty|fancy|headings)\}$/.test(s)){
      warnings.add(layout);lines[i]="";continue;
    }
    if(!preamble || !s) continue;
    const pkg=s.match(/^\\usepackage(?:\[([a-zA-Z0-9 .,=]+)\])?\{([a-zA-Z, ]+)\}$/);
    if(pkg){
      const names=pkg[2].split(",").map(x=>x.trim());
      if(names.some(x=>!packages.has(x)) || (pkg[1] && pkg[2]!=="geometry"))
        fail("Unsupported package or options. Use the package list in README.md.",i+1);
      if(s!=="\\usepackage{amsmath}") warnings.add("Package declarations skipped. Check maths and layout in the preview.");
    }else if(/^\\(?:pagestyle|fancyhf|[lcr](?:head|foot)|author|date)\{[^{}]*\}$/.test(s)){
      warnings.add(layout);
    }else if(/^\\theoremstyle\{(?:definition|plain|remark)\}$/.test(s) ||
             /^\\newtheorem\{(?:problem|exercise|question)\}\{[^{}\\]+\}$/.test(s)){
      warnings.add("Problems are numbered as questions. Check numbering and part labels.");
    }else if(/^\\newenvironment\{solution\}/.test(s)){
      // Only accept the formatting wrapper. Never skip ahead to an arbitrary brace.
      const wrapper=lines.slice(i,i+5).map(x=>x.replace(/%.*/,"").trim()).join("");
      if(!/^\\newenvironment\{solution\}\{\\par\\noindent\\textbf\{\\color\{[a-zA-Z]+\}Solution\. *\}\\ignorespaces\}\{\\hfill\$\\blacksquare\$\\par\\medskip\}$/.test(wrapper))
        fail("Unsupported solution definition. Use standalone solution blocks without custom logic.",i+1);
      lines.fill("",i,i+5);
      warnings.add("Solution styling skipped. Check the number of removed solutions.");
      continue;
    }else if(/^\\newcommand\b/.test(s)){
      const m=s.match(/^\\newcommand\s*\{\\([A-Za-z]+)\}\s*\{(\\mathbb\{[A-Z]\})\}$/);
      if(!m || commands.has(m[1]) || aliases.has(m[1]) || /^(?:if|end|begin|solution|answer|input|print|choice|question|part|item|CorrectChoice)/i.test(m[1]))
        fail("Only unique maths shortcuts like \\newcommand{\\R}{\\mathbb{R}} are supported.",i+1);
      aliases.set(m[1],m[2]);
      warnings.add("Number-set shortcuts expanded. Check the symbols.");
    }else{
      const title=s.match(/^\\title\{\\textbf\{([^{}\\$]+)\}\}$/);
      if(title) lines[i]="\\title{"+title[1]+"}";
      continue;
    }
    lines[i]="";
  }
}

function prepareMath(source,aliases,fail){
  const expanded=source.replace(/\\([A-Za-z]+|.)/g,(token,name)=>aliases.get(name)??token);
  // Only rectangular, non-nested matrices may contain row and column separators.
  const outside=expanded.replace(/\\begin\{(pmatrix|bmatrix|matrix|vmatrix)\}([\s\S]*?)\\end\{\1\}/g,(_,name,body)=>{
    if(/\\(?:begin|end)\b/.test(body)) fail("Nested matrices are unsupported.");
    const rows=body.split("\\\\").map(row=>row.split("&"));
    if(rows.some(row=>row.length!==rows[0].length || row.some(cell=>!cell.trim())))
      fail("Check matrix rows. Use & between entries and \\\\ between equal-length rows.");
    if(rows.length===2 && rows[0].length===1)
      fail("MathJax can read a two-entry column as a binomial. Describe the column in words.");
    if(name==="vmatrix" && rows.length!==rows[0].length)
      fail("Use a square matrix for a determinant.");
    return rows.flat().join(" ");
  });
  for(const [token] of outside.matchAll(/\\(?:[a-zA-Z]+|.)/g)){
    if(!commands.has(token.slice(1)) && !/^\\[,;:! %{}|]$/.test(token))
      fail("Unsupported maths command "+token+". Check matrix boundaries or see README.md.");
  }
  return expanded;
}
