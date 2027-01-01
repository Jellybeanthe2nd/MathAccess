"use strict";
const example = String.raw`\title{From algebra to calculus}
Show your working. Give exact answers.

\section{Algebra}
\begin{enumerate}
\item Simplify $\frac{x^2-9}{x-3}$ for $x \ne 3$.

Explain the restriction on $x$.
\item Find both roots of
\[x^2 = 12\]
Write the positive root in the form $a\sqrt{3}$.
\end{enumerate}

\section{Calculus and series}
\begin{enumerate}
\item Evaluate
\[\int_0^2 (3x^2+1)\,dx\]
\item Find the sum
\[\sum_{k=1}^{5} \frac{1}{k(k+1)}\]
\end{enumerate}
`;
const examExample=String.raw`\documentclass{exam}
\noprintanswers
\begin{document}
\begin{questions}
\question[7] Select the value of $\frac{6}{3}$.
\begin{choices}
\choice One
\CorrectChoice Two
\choice Three
\end{choices}
\begin{solution}
SECRETORCHID. The second option is correct.
\end{solution}
\question Compute each quantity.
\begin{parts}
\part[4] Evaluate $\sqrt{25}$.
\part[9] Simplify $x^2 x^3$.
\end{parts}
\end{questions}
\end{document}
`;
const get=id=>document.getElementById(id);
const input=get("source"), frame=document.querySelector("iframe"), save=get("save");
let revision=0, output="";
function reset(message){
  revision++;output="";save.disabled=true;
  if(message) frame.srcdoc="";
  get("error").textContent="";
  get("status").textContent=message;
}
function preview(){
  reset("");
  try{
    const result=convert(input.value,get("language").value);
    frame.srcdoc=output=result.html;
    save.disabled=false;
    get("status").textContent="Preview ready · Questions "+result.questions+" · Expressions "+result.formulas+" · Solution blocks removed "+result.solutions + (result.warnings.length ? " · Review changes. "+result.warnings.join(" ") : "");
  }catch(err){frame.srcdoc="";get("error").textContent=err.message;}
}
get("language").onchange=preview;
input.oninput=()=>reset("Source changed. Update the preview to download.");
get("update").onclick=preview;
function replaceAllowed(){
  return !input.value || [example,examExample].includes(input.value) ||
    confirm("Replace the current source? Unsaved edits will be lost.");
}
function loadExample(text){
  if(!replaceAllowed()) return;
  get("language").value="en";
  input.value=text;
  preview();
}
get("sample").onclick=()=>loadExample(example);
get("exam").onclick=()=>loadExample(examExample);
get("file").onchange=async event=>{
  const files=Array.from(event.target.files);
  event.target.value="";
  if(!files.length || !replaceAllowed())return;
  reset("Reading files…");
  const current=revision;
  try{
    const text=await readProject(files);
    if(current!==revision)return;
    input.value=text;
    preview();
  }catch(err){
    if(current===revision){
      reset("Import failed. Previous source retained.");
      get("error").textContent=err.message;
    }
  }
};
save.onclick=()=>{
  if(!output)return;
  let html;
  try {
    html=studentCopy(output,get("language").value,get("format").value==="explore");
  } catch {
    get("error").textContent="MathJax is unavailable. Extract the whole folder or select MathML.";
    return;
  }
  const a=document.createElement("a");
  a.href=URL.createObjectURL(new Blob([html],{type:"text/html;charset=utf-8"}));
  a.download="worksheet.html";a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),30000);
};
get("language").value="en";input.value=example;preview();
