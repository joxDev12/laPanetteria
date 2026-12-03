const mobileMenu = document.getElementById('mobileMenu');

mobileMenu.addEventListener('click', (event) => {
    if (event.target.closest('a[href^="#"]')) {
        bootstrap.Offcanvas.getInstance(mobileMenu)?.hide();
    }
});
