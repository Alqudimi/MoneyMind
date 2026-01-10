document.addEventListener('DOMContentLoaded', () => {
    const mainHeading = document.getElementById('main-heading');

    if (mainHeading) {
        const colors = ['#e74c3c', '#8e44ad', '#2ecc71', '#f39c12', '#3498db'];
        let currentColorIndex = 0;

        mainHeading.addEventListener('click', () => {
            currentColorIndex = (currentColorIndex + 1) % colors.length;
            mainHeading.style.color = colors[currentColorIndex];
        });
    }
});
