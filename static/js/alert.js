document.addEventListener('DOMContentLoaded', function() {
    let alerts = document.querySelectorAll('.auto-dismiss');
alerts.forEach(function(alert) {
    setTimeout(function () {
        alert.style.opacity = '0';
        setTimeout(function () {
            alert.remove();
        }, 2000); // Wait for fade to complete
    }, 5000); // Wait before starting fade
        });
    });