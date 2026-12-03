/**
 * SkillMatchAI — Shared Interactive UI Script
 * Handles mobile menu toggling, animated stat counters, flash alert dismissal,
 * password visibility toggling, and registration role selection.
 */

document.addEventListener("DOMContentLoaded", () => {
    // 1. Mobile Navigation Toggle
    const toggleBtn = document.getElementById("mobileMenuToggle");
    const navMenu = document.getElementById("navMenu");

    if (toggleBtn && navMenu) {
        toggleBtn.addEventListener("click", () => {
            navMenu.classList.toggle("open");
            const expanded = navMenu.classList.contains("open");
            toggleBtn.setAttribute("aria-expanded", String(expanded));
        });
    }

    // 2. Animated Statistics Counter (runs when visible in viewport)
    const counters = document.querySelectorAll("[data-counter]");
    if (counters.length > 0) {
        const animateCounter = (el) => {
            const target = parseFloat(el.getAttribute("data-counter"));
            const suffix = el.getAttribute("data-suffix") || "";
            const isDecimal = String(target).includes(".");
            const duration = 1200;
            const startTime = performance.now();

            const tick = (now) => {
                const elapsed = Math.min((now - startTime) / duration, 1);
                const eased = 1 - Math.pow(1 - elapsed, 3);
                const current = target * eased;
                el.textContent = (isDecimal ? current.toFixed(1) : Math.round(current)) + suffix;
                if (elapsed < 1) {
                    requestAnimationFrame(tick);
                }
            };

            requestAnimationFrame(tick);
        };

        if ("IntersectionObserver" in window) {
            const observer = new IntersectionObserver(
                (entries, obs) => {
                    entries.forEach((entry) => {
                        if (entry.isIntersecting) {
                            animateCounter(entry.target);
                            obs.unobserve(entry.target);
                        }
                    });
                },
                { threshold: 0.35 }
            );
            counters.forEach((counter) => observer.observe(counter));
        } else {
            counters.forEach(animateCounter);
        }
    }

    // 3. Flash Alert Close Buttons
    document.querySelectorAll(".flash-close").forEach((btn) => {
        btn.addEventListener("click", () => {
            const alert = btn.closest(".flash-alert");
            if (alert) {
                alert.remove();
            }
        });
    });

    // 4. Show / Hide Password Toggle (Login & Register)
    document.querySelectorAll("[data-toggle-password]").forEach((btn) => {
        btn.addEventListener("click", () => {
            const targetId = btn.getAttribute("data-toggle-password");
            const input = document.getElementById(targetId);
            if (!input) return;

            const isPassword = input.type === "password";
            input.type = isPassword ? "text" : "password";
            btn.setAttribute("aria-label", isPassword ? "Hide password" : "Show password");
            btn.setAttribute("aria-pressed", String(isPassword));

            const eyeOpen = btn.querySelector(".icon-eye-open");
            const eyeClosed = btn.querySelector(".icon-eye-closed");
            if (eyeOpen && eyeClosed) {
                eyeOpen.style.display = isPassword ? "none" : "block";
                eyeClosed.style.display = isPassword ? "block" : "none";
            }
        });
    });

    // 5. Registration Role Switcher (Show/Hide Company Name for Recruiters)
    const roleInputs = document.querySelectorAll('input[name="role"]');
    const companyGroup = document.getElementById("companyFieldGroup");
    if (roleInputs.length > 0 && companyGroup) {
        const updateCompanyVisibility = () => {
            const selected = document.querySelector('input[name="role"]:checked');
            const isRecruiter = selected && selected.value === "recruiter";
            companyGroup.style.display = isRecruiter ? "block" : "none";
        };
        roleInputs.forEach((radio) => radio.addEventListener("change", updateCompanyVisibility));
        updateCompanyVisibility();
    }
});
