/**
 * mermaid-init.js — 初始化本地 Mermaid 渲染
 */
document.addEventListener("DOMContentLoaded", function () {
  if (typeof mermaid !== "undefined") {
    mermaid.initialize({
      startOnLoad: true,
      theme: "default",
      securityLevel: "strict",
    });
  }
});
