const testimonials = document.querySelectorAll('.testimonial');
const dots = document.querySelectorAll('.dot');
const slider = document.getElementById('testimonials-slider');
let currentSlide = 0;
let sliderTimer = null;
const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

function showSlide(index) {
    if (!testimonials.length) return;

    testimonials.forEach((testimonial, i) => {
        testimonial.classList.remove('active');
        if (dots[i]) {
            dots[i].classList.remove('active');
            dots[i].removeAttribute('aria-current');
        }
    });

    if (index >= testimonials.length) {
        currentSlide = 0;
    } else if (index < 0) {
        currentSlide = testimonials.length - 1;
    } else {
        currentSlide = index;
    }

    testimonials[currentSlide].classList.add('active');
    if (dots[currentSlide]) {
        dots[currentSlide].classList.add('active');
        dots[currentSlide].setAttribute('aria-current', 'true');
    }
}

function startSlider() {
    if (reduceMotion || testimonials.length < 2) return;
    stopSlider();
    sliderTimer = window.setInterval(() => {
        showSlide(currentSlide + 1);
    }, 5000);
}

function stopSlider() {
    if (sliderTimer) {
        window.clearInterval(sliderTimer);
        sliderTimer = null;
    }
}

dots.forEach((dot, index) => {
    dot.addEventListener('click', () => {
        showSlide(index);
        startSlider();
    });
});

document.querySelectorAll('.slider-arrow').forEach((button) => {
    button.addEventListener('click', () => {
        const direction = Number(button.getAttribute('data-dir') || '1');
        showSlide(currentSlide + direction);
        startSlider();
    });
});

if (slider) {
    slider.addEventListener('mouseenter', stopSlider);
    slider.addEventListener('mouseleave', startSlider);
    slider.addEventListener('focusin', stopSlider);
    slider.addEventListener('focusout', startSlider);
}

startSlider();

document.addEventListener('click', (e) => {
    const btn = e.target.closest('.video-placeholder');
    if (!btn) return;

    const videoId = btn.getAttribute('data-video-id');
    if (!videoId) return;

    const iframe = document.createElement('iframe');
    const origin = encodeURIComponent(window.location.origin);
    iframe.src = `https://www.youtube.com/embed/${videoId}?autoplay=1&rel=0&origin=${origin}`;
    iframe.title = 'Презентационное видео Елены Макаровой';
    iframe.loading = 'lazy';
    iframe.referrerPolicy = 'strict-origin-when-cross-origin';
    iframe.setAttribute('referrerpolicy', 'strict-origin-when-cross-origin');
    iframe.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
    iframe.allowFullscreen = true;

    btn.replaceWith(iframe);
});

document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
    anchor.addEventListener('click', function (e) {
        const target = document.querySelector(this.getAttribute('href'));
        if (!target) return;
        e.preventDefault();
        target.scrollIntoView({
            behavior: reduceMotion ? 'auto' : 'smooth',
            block: 'start'
        });
    });
});

function updateFloatingCta() {
    const cta = document.querySelector('.floating-cta');
    if (!cta) return;

    const footer = document.querySelector('footer');
    const nearFooter = footer
        ? footer.getBoundingClientRect().top < window.innerHeight - 40
        : false;
    const shouldShow = window.scrollY > 250 && !nearFooter;
    cta.classList.toggle('is-visible', shouldShow);
}

window.addEventListener('scroll', updateFloatingCta, { passive: true });
window.addEventListener('load', updateFloatingCta);
