// Read only the student-facing DOM, after MathJax has generated speech.
;(() => {
  const main = document.querySelector("main");
  const fr = document.documentElement.lang === "fr";
  const style = document.createElement("style");
  style.textContent = [
    ".prompt{border:1px solid currentColor;border-radius:.55em;padding:.65em .85em;margin:.75em 0;cursor:pointer}",
    ".prompt:hover,.prompt:focus-within{box-shadow:0 0 0 2px currentColor}",
    ".prompt button{font:inherit;font-weight:600;font-size:.9em;min-height:44px;background:transparent;color:inherit;cursor:pointer;border:0;text-decoration:underline;padding:.2em}",
    ".prompt .inline,.prompt .display{cursor:auto}",
    ".announce{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}"
  ].join("\n");
  document.head.append(style);
  const live = document.createElement("div");
  live.className = "announce";
  live.setAttribute("role","status");
  live.setAttribute("aria-atomic","true");
  document.body.append(live);
  let timer;
  function speakable(node){
    if(node.nodeType === Node.TEXT_NODE) return node.data;
    if(node.matches(".inline,.display")){
      return node.querySelector("mjx-container").getAttribute("data-semantic-speech-none");
    }
    const text = Array.from(node.childNodes,speakable).join("");
    if(node.matches("li")){
      const letter = String.fromCharCode(65 + Array.from(node.parentNode.children).indexOf(node));
      return " " + (fr ? "Choix " : "Choice ") + letter + ". " + text;
    }
    return text + " ";
  }
  function install(){
    const title = fr ? "Lire l’énoncé" : "Read prompt";
    const blocks = Array.from(main.children);
    for(const [i,heading] of blocks.entries()){
      const question = heading.matches("h2[id],h3[id]");
      const part = heading.matches("h3:not([id]),h4") && /^(Part|Partie) [a-z]\b/.test(heading.textContent);
      if(!question && !part) continue;
      const content = [];
      for(let j=i+1;j<blocks.length && blocks[j].matches("p,.display,ol");j++) content.push(blocks[j]);
      if(!content.length || !content.some(n=>n.matches("p,ol") &&
          Array.from(n.childNodes).some(x=>x.nodeType===Node.TEXT_NODE && x.data.trim() || x.nodeName==="LI"))) continue;
      const box = document.createElement("div");
      box.className = "prompt";
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = title;
      const reading = [...content];
      if(question){
        const partTag = heading.matches("h2") ? "h3:not([id])" : "h4";
        for(let j=i+1+content.length;j<blocks.length;j++){
          const next = blocks[j];
          if(!next.matches("p,.display,ol") &&
            !(next.matches(partTag) && /^(Part|Partie) [a-z]\b/.test(next.textContent))) break;
          reading.push(next);
        }
      }
      const text = reading.map(speakable).join("").replace(/\s+/g," ").trim();
      button.setAttribute("aria-label",title+". "+text);
      heading.after(box);
      box.append(button,...content);
      function replay(){
        clearTimeout(timer);
        live.textContent="";
        timer=setTimeout(()=>{live.textContent=text;},250);
      }
      box.addEventListener("click",event=>{
        if(event.target.closest(".inline,.display") || !window.getSelection().isCollapsed) return;
        if(document.activeElement === button) replay();
        else button.focus({preventScroll:true});
      });
    }
  }
  function ready(){
    return Array.from(main.querySelectorAll(".inline,.display")).every(n=>
      n.querySelector("mjx-container")?.getAttribute("data-semantic-speech-none"));
  }
  if(ready()) install();
  else {
    const observer=new MutationObserver(()=>{
      if(!ready()) return;
      observer.disconnect();
      install();
    });
    observer.observe(main,{subtree:true,childList:true,attributes:true,attributeFilter:["data-semantic-speech-none"]});
  }
})();
