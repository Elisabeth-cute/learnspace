document.querySelectorAll(".toast").forEach(function (toast) {
    const closeButton = toast.querySelector(".toast-close");

    let timer;

    // Закрытие уведомления
    function closeToast() {
        clearTimeout(timer);
        toast.classList.add("toast-hiding");

        setTimeout(function () {
            toast.remove();
        }, 300);
    }

    // Запуск автоматического закрытия
    function startTimer() {
        clearTimeout(timer);

        if (!toast.matches(":hover, :focus-within, .toast-hiding")) {
            timer = setTimeout(closeToast, 3000);
        }
    }

    // Остановка таймера
    function stopTimer() {
        clearTimeout(timer);
    }

    closeButton.addEventListener("click", closeToast);

    toast.addEventListener("mouseenter", stopTimer);
    toast.addEventListener("mouseleave", startTimer);
    toast.addEventListener("focusin", stopTimer);

    toast.addEventListener("focusout", function () {
        setTimeout(startTimer, 0);
    });

    startTimer();
});