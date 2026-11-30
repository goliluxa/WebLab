// ЛР №8: карусель. Автопереключение, стрелки, индикаторы и пауза.
(function () {
    const carousel = document.getElementById('myCarousel');
    if (!carousel) return;
    const slides = Array.from(carousel.querySelectorAll('.carousel-slide'));
    const dots = Array.from(carousel.querySelectorAll('[data-slide-to]'));
    const toggle = carousel.querySelector('.carousel-toggle');
    let index = 0;
    let timer = null;
    let paused = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    function show(i) {
        index = (i + slides.length) % slides.length;
        slides.forEach((slide, n) => {
            slide.hidden = n !== index;
            slide.classList.toggle('active', n === index);
            if (n === index) dots[n].setAttribute('aria-current', 'true');
            else dots[n].removeAttribute('aria-current');
        });
    }
    function stop() { clearInterval(timer); timer = null; }
    function start() {
        stop();
        if (!paused && !carousel.matches(':hover') && !carousel.contains(document.activeElement)) {
            timer = setInterval(() => show(index + 1), Number(carousel.dataset.interval));
        }
    }
    function updateToggle() {
        toggle.textContent = paused ? 'Продолжить' : 'Пауза';
        toggle.setAttribute('aria-label', paused ? 'Продолжить карусель' : 'Приостановить карусель');
    }
    carousel.querySelector('.carousel-prev').addEventListener('click', () => { show(index - 1); start(); });
    carousel.querySelector('.carousel-next').addEventListener('click', () => { show(index + 1); start(); });
    dots.forEach((dot, n) => dot.addEventListener('click', () => { show(n); start(); }));
    toggle.addEventListener('click', () => { paused = !paused; updateToggle(); start(); });
    carousel.addEventListener('mouseenter', stop);
    carousel.addEventListener('mouseleave', start);
    carousel.addEventListener('focusin', stop);
    carousel.addEventListener('focusout', () => setTimeout(start, 0));
    show(0); updateToggle(); start();
})();
