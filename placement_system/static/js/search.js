// Global Search Functionality with autocomplete
(function(){
  function debounce(fn, wait){
    let t; return function(...args){ clearTimeout(t); t=setTimeout(()=>fn.apply(this,args), wait); };
  }

  function highlight(text, term){
    if(!term) return text;
    const re = new RegExp('('+term.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+')','gi');
    return text.replace(re, '<mark class="bg-warning text-dark px-1">$1</mark>');
  }

  document.addEventListener('DOMContentLoaded', ()=>{
    const input = document.getElementById('global-search-input');
    const button = document.getElementById('global-search-button');
    const container = document.getElementById('search-suggestions');
    
    if(!input || !container) return;

    let selectedIndex = -1;
    let suggestions = [];

    // Search on button click or Enter key
    function performSearch() {
      const q = input.value.trim();
      if(q.length >= 2) {
        window.location.href = `/search?q=${encodeURIComponent(q)}`;
      }
    }

    if(button) {
      button.addEventListener('click', performSearch);
    }

    input.addEventListener('keydown', function(e) {
      if(e.key === 'Enter') {
        e.preventDefault();
        if(selectedIndex >= 0 && suggestions[selectedIndex]) {
          input.value = suggestions[selectedIndex].text;
          container.style.display = 'none';
        }
        performSearch();
      } else if(e.key === 'ArrowDown') {
        e.preventDefault();
        selectedIndex = Math.min(selectedIndex + 1, suggestions.length - 1);
        updateSelection();
      } else if(e.key === 'ArrowUp') {
        e.preventDefault();
        selectedIndex = Math.max(selectedIndex - 1, -1);
        updateSelection();
      } else if(e.key === 'Escape') {
        container.style.display = 'none';
      }
    });

    const fetchSuggestions = debounce(function(){
      const q = input.value.trim();
      if(!q || q.length < 2){ 
        container.style.display='none'; 
        container.innerHTML=''; 
        suggestions = [];
        return; 
      }

      fetch(`/api/search/suggestions?q=${encodeURIComponent(q)}`)
        .then(r=>r.json())
        .then(data=>{
          container.innerHTML = '';
          suggestions = data.suggestions || [];
          selectedIndex = -1;
          
          if(suggestions.length === 0){
            container.style.display='none';
            return;
          }
          
          suggestions.slice(0, 8).forEach((item, idx)=>{
            const el = document.createElement('a');
            el.href = '#';
            el.className = 'list-group-item list-group-item-action';
            el.innerHTML = `
              <div class="d-flex align-items-center">
                <i class="bi ${getIconForType(item.type)} me-2"></i>
                <div>
                  <div>${highlight(item.text, q)}</div>
                  <small class="text-muted">${item.category || ''}</small>
                </div>
              </div>
            `;
            el.addEventListener('click', function(e){
              e.preventDefault();
              input.value = item.text;
              container.style.display = 'none';
              performSearch();
            });
            el.addEventListener('mouseenter', function(){
              selectedIndex = idx;
              updateSelection();
            });
            container.appendChild(el);
          });
          container.style.display='block';
        })
        .catch(err=>{
          console.error('Search suggestions error:', err);
          container.style.display='none';
        });
    }, 300);

    function updateSelection() {
      const items = container.querySelectorAll('.list-group-item');
      items.forEach((item, idx) => {
        if(idx === selectedIndex) {
          item.classList.add('active');
        } else {
          item.classList.remove('active');
        }
      });
    }

    function getIconForType(type) {
      const icons = {
        'job': 'bi-briefcase',
        'company': 'bi-building',
        'student': 'bi-mortarboard',
        'skill': 'bi-star'
      };
      return icons[type] || 'bi-search';
    }

    input.addEventListener('input', fetchSuggestions);

    // Close suggestions when clicking outside
    document.addEventListener('click', function(e){
      if(!input.contains(e.target) && !container.contains(e.target)){
        container.style.display='none';
      }
    });
  });
})();
