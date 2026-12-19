/* Links para arquivos do repositório (README, .md, .py).
   No GitHub Pages (usuario.github.io/repositorio/...) aponta para a visualização
   formatada no GitHub (github.com/usuario/repositorio/blob/main/...).
   Localmente, mantém o caminho relativo. Uso: <a data-gh="projeto-x/README.md">  */
(function () {
  var host = location.hostname;
  var m = host.match(/^([^.]+)\.github\.io$/i);
  var parts = location.pathname.split('/').filter(Boolean);
  var repoBase = null;
  if (m) {
    var user = m[1];
    // site de projeto: /repositorio/... ; site de usuário: repositório = usuario.github.io
    var isUserSite = !parts.length || /\.html?$/.test(parts[0]) || /^projeto-/.test(parts[0]) || parts[0] === 'assets';
    var repo = isUserSite ? host : parts[0];
    repoBase = 'https://github.com/' + user + '/' + repo + '/blob/main/';
  }
  // caminho da página atual relativo à raiz do repositório
  var depth = document.documentElement.getAttribute('data-depth') | 0;
  var rel = depth ? Array(depth + 1).join('../') : '';
  document.querySelectorAll('a[data-gh]').forEach(function (a) {
    var p = a.getAttribute('data-gh');
    a.href = repoBase ? repoBase + p : rel + p;
    if (repoBase) { a.target = '_blank'; a.rel = 'noopener'; }
  });
})();
