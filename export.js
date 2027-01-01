"use strict";

// The only allowed executable is a fixed, build-time hashed vendor script.
// The worksheet stays in the body as native MathML if scripts are blocked.
function studentCopy(html, language, enhanced) {
  if (!enhanced) return html;
  const [configs, notices, engine] = speechBundle;
  const [hash, config] = configs[language];
  const policy = "default-src 'none'; style-src 'unsafe-inline'; " +
    "script-src 'sha256-" + hash + "'; font-src data:; worker-src blob:; base-uri 'none'; form-action 'none'";
  const help = language === "fr"
    ? "Cliquez sur le texte ou activez Lire l’énoncé pour écouter avec votre lecteur d’écran. Activez le bouton pour répéter. Utilisez Tab (Option + Tab dans Safari) pour atteindre une formule. Appuyez sur Entrée puis utilisez les flèches pour l’explorer. Échap pour quitter."
    : "Click the question text or activate Read prompt to hear the whole prompt with your screen reader. Activate the button to repeat. Use Tab (Option + Tab in Safari) to reach a formula. Press Enter and use the arrow keys to explore it. Press Escape to exit.";
  return html.replace("default-src 'none'; style-src 'unsafe-inline'", policy)
    .replace("</h1>", "</h1><details><summary>" +
      (language === "fr" ? "Explorer les formules" : "Explore the maths") +
      "</summary><p>" + help + "</p></details>")
    .replace("</body>", () => "<script>" + notices + config + engine + "</script></body>");
}
