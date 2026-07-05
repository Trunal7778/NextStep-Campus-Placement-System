// Theme and UI utilities: sidebar toggle, toast helper (dark mode disabled)
(function(){
  // Dark theme disabled - force light mode
  const body = document.body;
  body.classList.remove('dark');
  
  const sidebar = document.getElementById('sidebar');
  const sidebarToggle = document.getElementById('sidebarToggle');

  // initialize
  document.addEventListener('DOMContentLoaded', ()=>{
    // Force light theme always
    body.classList.remove('dark');

    if(sidebarToggle && sidebar){
      sidebarToggle.addEventListener('click', ()=>{
        // responsive: on small screens use show class to slide in
        if(window.matchMedia('(max-width: 991px)').matches){
          sidebar.classList.toggle('show');
        } else {
          sidebar.classList.toggle('collapsed');
          document.getElementById('contentContainer').classList.toggle('sidebar-collapsed');
        }
      });
    }

    // click outside to hide sidebar on mobile
    document.addEventListener('click', (e)=>{
      if(window.matchMedia('(max-width: 991px)').matches){
        if(sidebar && sidebar.classList.contains('show')){
          if(!sidebar.contains(e.target) && !sidebarToggle.contains(e.target)){
            sidebar.classList.remove('show');
          }
        }
      }
    });
  });

  // small helper to show toast (Bootstrap 5 toast)
  window.showToast = function(message, opts={type:'info',delay:4000}){
    const container = document.getElementById('toastContainer');
    if(!container) return;
    const id = 't'+Date.now();
    const cls = opts.type === 'success' ? 'text-success' : opts.type === 'danger' ? 'text-danger' : 'text-body';
    const toastHtml = `\
      <div id="${id}" class="toast align-items-center text-bg-light border-0 mb-2" role="alert" aria-live="assertive" aria-atomic="true" data-bs-delay="${opts.delay}">\
        <div class="d-flex">\
          <div class="toast-body ${cls}">${message}</div>\
          <button type="button" class="btn-close btn-close-dark me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>\
        </div>\
      </div>\
    `;
    container.insertAdjacentHTML('beforeend', toastHtml);
    const el = document.getElementById(id);
    const bs = new bootstrap.Toast(el); bs.show();
  };
})();
