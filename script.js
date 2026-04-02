document.addEventListener('DOMContentLoaded', () => {
    // 1. Existing Feature: Simple Button Click
    const button = document.getElementById('clickMe');
    const message = document.getElementById('message');

    if (button && message) {
        button.addEventListener('click', () => {
            message.textContent = 'Button clicked! Have a great day!';
            message.style.color = 'var(--primary-color)';
        });
    }

    // 2. New Feature: Dark Mode Toggle
    const themeToggle = document.getElementById('theme-toggle');
    const currentTheme = localStorage.getItem('theme');

    if (currentTheme) {
        document.documentElement.setAttribute('data-theme', currentTheme);
        if (currentTheme === 'dark') {
            themeToggle.textContent = '☀️ Toggle Light Mode';
        }
    }

    themeToggle.addEventListener('click', () => {
        let theme = document.documentElement.getAttribute('data-theme');
        if (theme === 'dark') {
            document.documentElement.removeAttribute('data-theme');
            localStorage.setItem('theme', 'light');
            themeToggle.textContent = '🌙 Toggle Dark Mode';
        } else {
            document.documentElement.setAttribute('data-theme', 'dark');
            localStorage.setItem('theme', 'dark');
            themeToggle.textContent = '☀️ Toggle Light Mode';
        }
    });

    // 3. New Feature: Contact Form Handling
    const contactForm = document.getElementById('contact-form');
    const formStatus = document.getElementById('form-status');

    if (contactForm) {
        contactForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const formData = new FormData(contactForm);
            const name = formData.get('name');
            
            // Simulate form submission
            formStatus.textContent = `Thank you, ${name}! Your message has been sent (simulated).`;
            formStatus.style.color = '#4CAF50';
            contactForm.reset();
        });
    }
});
