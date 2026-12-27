(() => {
  const $ = s => document.querySelector(s);
  const all = s => [...document.querySelectorAll(s)];
  const menu = $('#menu'), packages = $('#packages');
  for (const btn of [menu, packages].filter(Boolean)) {
    const el = document.getElementById(btn.getAttribute('aria-controls'));
    const open = () => btn.getAttribute('aria-expanded') === 'true';
    function set(on) {
      btn.setAttribute('aria-expanded', on);
      if (btn === menu) {
        el.classList.toggle('expanded', on);
        if (on) el.querySelector('a').focus({preventScroll:true});
      } else {
        el.hidden = !on;
        if (on && el.getBoundingClientRect().bottom > innerHeight) {
          el.scrollIntoView({block:'nearest'});
        }
      }
    }
    btn.addEventListener('click', () => set(!open()));
    document.addEventListener('click', event => {
      if (!btn.contains(event.target) && open()) set(false);
    });
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape' && open()) { set(false); btn.focus({preventScroll:true}); }
    });
    document.addEventListener('focusin', e => {
      if (open() && !btn.contains(e.target) && !el.contains(e.target)) set(false);
    });
  }
  const slides = all('.slide'), controls = all('[data-slide]');
  if (slides.length) {
    let active = 0, start;
    function show(index) {
      active = (index + slides.length) % slides.length;
      slides.forEach((s,i) => {
        s.hidden = i !== active;
        controls[i].setAttribute('aria-pressed', String(i === active));
      });
      $('#slide-status').textContent = slides[active].dataset.name + ', ' + (active+1) + ' of ' + slides.length;
    }
    $('.slide-next').onclick = () => show(active+1);
    $('.slide-back').onclick = () => show(active-1);
    controls.forEach((btn,i) => btn.onclick = () => show(i));
    $('.showcase').addEventListener('keydown', e => {
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
        e.preventDefault();
        show(active + (e.key === 'ArrowRight' ? 1 : -1));
        controls[active].focus({preventScroll:true});
      }
    });
    const zone = $('.slides');
    zone.addEventListener('touchstart', e => { start = e.touches.length === 1 ? e.touches[0] : null; }, {passive:true});
    zone.addEventListener('touchend', e => {
      if (!start) return;
      const end = e.changedTouches[0], dx = end.clientX - start.clientX;
      if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(end.clientY - start.clientY)*1.5) show(active + (dx < 0 ? 1 : -1));
      start = null;
    }, {passive:true});
  }
  if ('HTMLDialogElement' in window) {
    const dialog = document.createElement('dialog');
    dialog.setAttribute('aria-label','Full-size dashboard screenshot');
    dialog.innerHTML = '<button type="button" class="icon-btn" aria-label="Close preview">' + $('#menu .i-close').outerHTML + '</button><img alt=""><a class="link">Open original image</a>';
    document.body.append(dialog);
    dialog.addEventListener('click', e => { if (e.target === dialog || e.target.closest('button')) dialog.close(); });
    all('a[data-zoom]').forEach(a => {
      a.addEventListener('click', e => {
        if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
        e.preventDefault();
        dialog.querySelector('img').src = a.href;
        dialog.querySelector('img').alt = a.querySelector('img').alt;
        dialog.querySelector('a').href = a.href;
        dialog.showModal();
      });
    });
  }
  all('pre').forEach(pre => {
    const wrap = document.createElement('div');
    wrap.className = 'code-box';
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.textContent = 'Copy';
    btn.setAttribute('aria-label','Copy to clipboard');
    pre.replaceWith(wrap);
    wrap.append(pre,btn);
    btn.onclick = async () => {
      try {
        await navigator.clipboard.writeText(pre.textContent.trimEnd());
        btn.textContent = 'Copied';
      } catch {
        const range = document.createRange();
        range.selectNodeContents(pre);
        getSelection().removeAllRanges();
        getSelection().addRange(range);
        btn.textContent = 'Selected';
      }
      setTimeout(()=> btn.textContent='Copy',2200);
    };
  });
  const sections = all('article section');
  if (sections.length) {
    let prev, queued = false;
    function progress(){
      const current = sections.filter(s=>s.getBoundingClientRect().top < Math.max(185, innerHeight*.3)).pop() || sections[0];
      if (prev !== current) {
        all('.toc a').forEach(a => {
          if (a.hash === '#' + current.id) a.setAttribute('aria-current','location');
          else a.removeAttribute('aria-current');
        });
        prev = current;
      }
      queued = false;
    }
    addEventListener('scroll',()=>{ if (!queued) {queued = true; requestAnimationFrame(progress);} },{passive:true});
    progress();
  }
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  if ('IntersectionObserver' in window && !reduced.matches) {
    const watch = new IntersectionObserver(entries => entries.forEach(({target,isIntersecting})=>{
      if (isIntersecting) {
        target.classList.add('in-view');
        watch.unobserve(target);
      }
    }),{rootMargin:'0px 0px 30px 0px'});
    all('.mode,.inside,.browser-block,.instrument,.package').forEach(el => watch.observe(el));
  }
  function spotlight(e) {
    const r = e.currentTarget.getBoundingClientRect();
    e.currentTarget.style.setProperty('--spot-x', e.clientX - r.left + 'px');
    e.currentTarget.style.setProperty('--spot-y', e.clientY - r.top + 'px');
  }
  all('.mode,.package,.browser-block').forEach(el => {
    el.addEventListener('pointermove',spotlight,{passive:true});
  });
})();
(() => {
  const head = document.querySelector('.doc-head');
  if (!head) return;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  head.addEventListener('pointermove', e => {
    if (reduce.matches || e.pointerType==='touch') return;
    const r = head.getBoundingClientRect();
    head.style.setProperty('--orbit-x', (83 + 8 * (e.clientX-r.left)/r.width) + '%');
    head.style.setProperty('--orbit-y', (12 + 16 * (e.clientY-r.top)/r.height) + '%');
  }, {passive:true});
})();
