 function toggleForm() {
            let loginForm = document.getElementById("loginForm");
            let registerForm = document.getElementById("registerForm");
            let toggleText = document.getElementById("toggleText");

            if (loginForm.style.display === "none") {
                loginForm.style.display = "block";
                registerForm.style.display = "none";
                toggleText.innerText = "Nog geen account? Registreer hier.";
            } else {
                loginForm.style.display = "none";
                registerForm.style.display = "block";
                toggleText.innerText = "Al een account? Log hier in.";
            }
        }
        function checkAge() {
            let age = document.getElementById("age").value;
            let guardianFields = document.getElementById("guardianFields");
            guardianFields.style.display = (age < 18) ? "block" : "none";
        }