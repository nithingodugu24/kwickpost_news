// Function to smoothly scroll to the top of the page
function scrollToTop() {
    const c = document.documentElement.scrollTop || document.body.scrollTop;
    if (c > 0) {
        window.requestAnimationFrame(scrollToTop);
        window.scrollTo(0, c - c / 8);
    }
}

// Get the button element
const mybutton = document.getElementById("backToTopBtn");

// Show or hide the button based on scroll position
window.addEventListener("scroll", () => {
    if (document.body.scrollTop > 20 || document.documentElement.scrollTop > 20) {
        mybutton.style.display = "block";
    } else {
        mybutton.style.display = "none";
    }
});

// Scroll to top when the button is clicked
mybutton.addEventListener("click", () => {
    scrollToTop();
});
