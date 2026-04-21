// repo-mind presentation framework — navigation
// Arrow keys, click zones, Home/End. Progress bar + slide counter update automatically.

(function () {
  const slides = document.querySelectorAll('.slide');
  const progress = document.getElementById('progress');
  const counter = document.getElementById('counter');
  let current = 0;
  const total = slides.length;

  function show(n) {
    if (n < 0 || n >= total) return;
    slides[current].classList.remove('active');
    current = n;
    slides[current].classList.add('active');
    if (progress) progress.style.width = ((current + 1) / total * 100) + '%';
    if (counter) counter.textContent = (current + 1) + ' / ' + total;
  }

  document.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowRight' || e.key === ' ') { e.preventDefault(); show(current + 1); }
    if (e.key === 'ArrowLeft') { e.preventDefault(); show(current - 1); }
    if (e.key === 'Home') { e.preventDefault(); show(0); }
    if (e.key === 'End') { e.preventDefault(); show(total - 1); }
  });

  document.addEventListener('click', (e) => {
    // Ignore clicks on interactive elements
    if (e.target.closest('a, button, input, textarea, select')) return;
    if (e.clientX > window.innerWidth / 2) show(current + 1);
    else show(current - 1);
  });

  show(0);
})();
