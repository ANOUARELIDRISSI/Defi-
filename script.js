document.addEventListener('DOMContentLoaded', () => {
    const button = document.getElementById('clickMe');
    const message = document.getElementById('message');

    button.addEventListener('click', () => {
        message.textContent = 'Button clicked! Have a great day!';
    });
});
