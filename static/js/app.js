(function(){
  const loader = document.getElementById('global-loader');

  window.toggleSidebar = function(){
    const el = document.querySelector('.sidebar');
    if(!el) return;
    el.classList.toggle('open');
  }

  function showLoader(){
    if(!loader) return;
    loader.classList.add('show');
    loader.setAttribute('aria-hidden','false');
  }
  function hideLoader(){
    if(!loader) return;
    loader.classList.remove('show');
    loader.setAttribute('aria-hidden','true');
  }

  // Auto-hide loader if shown
  window.addEventListener('pageshow', hideLoader);

  // Loading for forms and filter submits
  document.addEventListener('submit', function(e){
    const form = e.target;
    if(form && form.matches('[data-loading]')){
      // Optional confirm
      const confirmMsg = form.getAttribute('data-confirm');
      if(confirmMsg && !window.confirm(confirmMsg)){
        e.preventDefault();
        return;
      }
      showLoader();
    }
  });

  // Toasts
  const toasts = Array.isArray(window.__FLASHES__) ? window.__FLASHES__ : [];
  toasts.forEach(t => createToast(t.category, t.message));

  function iconFor(cat){
    switch(cat){
      case 'success': return 'fa-circle-check';
      case 'danger': return 'fa-circle-xmark';
      case 'warning': return 'fa-triangle-exclamation';
      default: return 'fa-circle-info';
    }
  }

  function titleFor(cat){
    switch(cat){
      case 'success': return 'Success';
      case 'danger': return 'Error';
      case 'warning': return 'Notice';
      default: return 'Info';
    }
  }

  function createToast(category, message){
    const root = document.getElementById('toast-root');
    if(!root) return;

    const cat = (category || 'info').toLowerCase();
    const el = document.createElement('div');
    el.className = `toast ${cat}`;
    el.innerHTML = `
      <div class="t-icon"><i class="fa-solid ${iconFor(cat)}"></i></div>
      <div class="t-body">
        <div class="t-title">${titleFor(cat)}</div>
        <div class="t-msg">${escapeHtml(message || '')}</div>
      </div>
      <button class="t-close" aria-label="Close"><i class="fa-solid fa-xmark"></i></button>
    `;

    el.querySelector('.t-close').addEventListener('click', () => {
      el.remove();
    });

    root.appendChild(el);
    setTimeout(() => {
      el.style.opacity = '0';
      el.style.transform = 'translateY(-6px)';
      el.style.transition = 'all .2s ease';
      setTimeout(() => el.remove(), 220);
    }, 4200);
  }

  function escapeHtml(s){
    return String(s)
      .replaceAll('&','&amp;')
      .replaceAll('<','&lt;')
      .replaceAll('>','&gt;')
      .replaceAll('"','&quot;')
      .replaceAll("'",'&#039;');
  }

})();
