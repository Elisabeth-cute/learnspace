document.addEventListener("DOMContentLoaded", function () {
    const passwordFields = document.querySelectorAll(
        'input[type="password"]'
    );

    passwordFields.forEach(function (input) {
        const wrapper = document.createElement("div");
        wrapper.className = "password-wrapper";

        input.parentNode.insertBefore(wrapper, input);
        wrapper.appendChild(input);

        const button = document.createElement("button");

        button.type = "button";
        button.className = "password-toggle";
        button.setAttribute("aria-label", "Показать пароль");
        button.setAttribute("aria-pressed", "false");

        const eyeIcon = `
            <svg width="20" height="20" viewBox="0 0 24 24"
                 fill="none" stroke="currentColor"
                 stroke-width="1.7" stroke-linecap="round"
                 stroke-linejoin="round" aria-hidden="true">
                <path d="M2 12Q12 -4 22 12Q12 28 2 12Z"/>
                <circle cx="12" cy="12" r="3"/>
            </svg>
        `;

        const eyeOffIcon = `
            <svg width="20" height="20" viewBox="0 0 24 24"
                 fill="none" stroke="currentColor"
                 stroke-width="1.7" stroke-linecap="round"
                 stroke-linejoin="round" aria-hidden="true">
                <path d="M3 3L21 21"/>
                <path d="M10 5Q17 4 22 12L19 16"/>
                <path d="M6 6Q3 8 2 12Q12 28 18 18"/>
            </svg>
        `;

        button.innerHTML = eyeIcon;

        button.addEventListener("click", function () {
            if (input.type === "password") {
                input.type = "text";
                button.innerHTML = eyeOffIcon;
                button.setAttribute("aria-label", "Скрыть пароль");
                button.setAttribute("aria-pressed", "true");
            } else {
                input.type = "password";
                button.innerHTML = eyeIcon;
                button.setAttribute("aria-label", "Показать пароль");
                button.setAttribute("aria-pressed", "false");
            }
        });

        wrapper.appendChild(button);
    });
});