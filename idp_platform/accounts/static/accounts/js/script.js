document.querySelectorAll('.card').forEach(card => {
    card.addEventListener('click', () => {
        // Example: Redirect to a specific URL based on the card text
        const title = card.querySelector('h3').innerText;
        if (title === "Start Now") {
            window.location.href = "/chat/";
        } else {
            window.location.href = "/api-docs/";
        }
    });
});