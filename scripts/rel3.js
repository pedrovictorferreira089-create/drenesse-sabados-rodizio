(function () {
  "use strict";
  const tip = document.getElementById("tip");
  function mostrar(e) {
    const el = e.currentTarget, linhas = (el.getAttribute("data-tip") || "").split("|");
    tip.replaceChildren();
    linhas.forEach((t, i) => { const d = document.createElement("div"); if (i === 0) { const b = document.createElement("b"); b.textContent = t; d.append(b); } else d.textContent = t; tip.append(d); });
    tip.hidden = false;
    const r = el.getBoundingClientRect();
    const x = e.clientX != null && e.type.startsWith("pointer") ? e.clientX : r.left + r.width / 2;
    const y = e.clientY != null && e.type.startsWith("pointer") ? e.clientY : r.top;
    const w = tip.offsetWidth, h = tip.offsetHeight;
    tip.style.left = Math.max(8, Math.min(window.innerWidth - w - 8, x + 14)) + "px";
    tip.style.top = Math.max(8, y - h - 12 < 8 ? y + 18 : y - h - 12) + "px";
  }
  const esconder = () => { tip.hidden = true; };
  document.querySelectorAll("[data-tip]").forEach((el) => {
    el.addEventListener("pointermove", mostrar);
    el.addEventListener("focus", mostrar);
    el.addEventListener("pointerleave", esconder);
    el.addEventListener("blur", esconder);
  });
  window.addEventListener("scroll", esconder, { passive: true });
  /* em tela estreita, o gráfico de cenários rola dentro da caixa: começa mostrando a linha do zero e os valores */
  document.querySelectorAll(".svgbox.rolagem").forEach((box) => {
    const ajustar = () => { if (box.scrollWidth > box.clientWidth) box.scrollLeft = box.scrollWidth; };
    ajustar(); window.addEventListener("resize", ajustar);
  });
})();
