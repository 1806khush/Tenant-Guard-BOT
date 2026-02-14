// ==========================================
//  FLOATING WIDGET TOGGLE
// ==========================================
let isAuthWidgetOpen = false;

const authWidgetBtn = document.getElementById('auth-widget-btn');
const authWidgetContainer = document.getElementById('auth-widget-container');
const authBackdrop = document.getElementById('auth-backdrop');

if (authWidgetBtn) {
    authWidgetBtn.addEventListener('click', () => {
        isAuthWidgetOpen = !isAuthWidgetOpen;
        
        if (isAuthWidgetOpen) {
            authWidgetContainer.classList.add('active');
            authBackdrop.classList.add('active');
            authWidgetBtn.classList.add('active');
            authWidgetBtn.querySelector('i').className = 'fas fa-times';
            document.body.style.overflow = 'hidden';
        } else {
            authWidgetContainer.classList.remove('active');
            authBackdrop.classList.remove('active');
            authWidgetBtn.classList.remove('active');
            authWidgetBtn.querySelector('i').className = 'fas fa-sign-in-alt';
            document.body.style.overflow = '';
        }
    });
}

// Close widget when clicking backdrop
if (authBackdrop) {
    authBackdrop.addEventListener('click', () => {
        if (authWidgetBtn) authWidgetBtn.click();
    });
}

// Auto-open widget on page load
setTimeout(() => {
    if (authWidgetBtn && !isAuthWidgetOpen) {
        authWidgetBtn.click();
    }
}, 300);

// ==========================================
//  AUTHENTICATION FUNCTIONALITY
// ==========================================
document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const tabsContainer = document.getElementById('tabs-container');
    const tabLogin = document.getElementById('tab-login');
    const tabRegister = document.getElementById('tab-register');
    const loginForm = document.getElementById('login-form');
    const registerForm = document.getElementById('register-form');
    const forgotPasswordForm = document.getElementById('forgot-password-form');
    const resetPasswordForm = document.getElementById('reset-password-form');
    const errorBanner = document.getElementById('error-banner');
    const successBanner = document.getElementById('success-banner');
    const showForgotPassword = document.getElementById('show-forgot-password');
    const backToLogin = document.getElementById('back-to-login');

    // Check URL for reset token FIRST (before auth check)
    const urlParams = new URLSearchParams(window.location.search);
    const resetToken = urlParams.get('token');
    
    // If reset token is present, show reset form and don't redirect
    if (resetToken) {
        showForm('reset-password');
    } else {
        // Only check auth and redirect if NO token present
        fetch('/api/check_auth')
            .then(res => res.json())
            .then(data => {
                if (data.is_authenticated) {
                    window.location.href = '/chat-interface';
                }
            })
            .catch(err => {
                console.log("Auth check skipped:", err);
            });
    }

    // Show Success Message
    function showSuccess(msg) {
        hideError();
        if (successBanner) {
            successBanner.textContent = msg;
            successBanner.classList.remove('hidden');
            successBanner.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        }
    }

    // Show Error Message
    function showError(msg) {
        hideSuccess();
        if (errorBanner) {
            errorBanner.textContent = msg;
            errorBanner.classList.remove('hidden');
            errorBanner.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        }
    }

    // Hide Error
    function hideError() {
        if (errorBanner) errorBanner.classList.add('hidden');
    }

    // Hide Success
    function hideSuccess() {
        if (successBanner) successBanner.classList.add('hidden');
    }

    // Show Specific Form
    function showForm(formName) {
        hideError();
        hideSuccess();
        
        // Hide all forms
        if (loginForm) loginForm.classList.remove('active');
        if (registerForm) registerForm.classList.remove('active');
        if (forgotPasswordForm) forgotPasswordForm.classList.remove('active');
        if (resetPasswordForm) resetPasswordForm.classList.remove('active');

        // Show/hide tabs
        if (formName === 'forgot-password' || formName === 'reset-password') {
            if (tabsContainer) tabsContainer.classList.add('hidden');
        } else {
            if (tabsContainer) tabsContainer.classList.remove('hidden');
        }

        // Show selected form
        if (formName === 'login' && loginForm) {
            loginForm.classList.add('active');
            if (tabLogin) {
                tabLogin.classList.add('active');
                if (tabRegister) tabRegister.classList.remove('active');
            }
        } else if (formName === 'register' && registerForm) {
            registerForm.classList.add('active');
            if (tabRegister) {
                tabRegister.classList.add('active');
                if (tabLogin) tabLogin.classList.remove('active');
            }
        } else if (formName === 'forgot-password' && forgotPasswordForm) {
            forgotPasswordForm.classList.add('active');
        } else if (formName === 'reset-password' && resetPasswordForm) {
            resetPasswordForm.classList.add('active');
        }
    }

    // Tab Switching
    if (tabLogin) {
        tabLogin.addEventListener('click', () => {
            showForm('login');
        });
    }

    if (tabRegister) {
        tabRegister.addEventListener('click', () => {
            showForm('register');
        });
    }

    // Show Forgot Password
    if (showForgotPassword) {
        showForgotPassword.addEventListener('click', (e) => {
            e.preventDefault();
            showForm('forgot-password');
        });
    }

    // Back to Login from Forgot Password
    if (backToLogin) {
        backToLogin.addEventListener('click', (e) => {
            e.preventDefault();
            showForm('login');
        });
    }

    // ==========================================
    //  LOGIN
    // ==========================================
    if (loginForm) {
        loginForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            hideError();
            
            const email = document.getElementById('login-email').value.trim();
            const password = document.getElementById('login-password').value;
            
            if (!email || !password) {
                showError("Please fill in all fields.");
                return;
            }
            
            try {
                const res = await fetch('/api/login', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ email, password })
                });
                
                const data = await res.json();
                
                if (res.ok) {
                    showSuccess("Login successful! Redirecting...");
                    setTimeout(() => {
                        window.location.href = '/chat-interface';
                    }, 1000);
                } else {
                    showError(data.error || "Login failed. Please try again.");
                }
            } catch (err) {
                console.error(err);
                showError("Network error. Please check your connection.");
            }
        });
    }

    // ==========================================
    //  REGISTER (FIXED - Day 36)
    // ==========================================
    if (registerForm) {
        registerForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            hideError();
            
            const name = document.getElementById('reg-name').value.trim();
            const email = document.getElementById('reg-email').value.trim();
            const password = document.getElementById('reg-password').value;
            const confirm = document.getElementById('reg-confirm').value;
            
            if (!name || !email || !password || !confirm) {
                showError("Please fill in all fields.");
                return;
            }
            
            if (password !== confirm) {
                showError("Passwords do not match.");
                return;
            }
            
            if (password.length < 2) {
                showError("Password must be at least 2 characters long.");
                return;
            }
            
            try {
                const res = await fetch('/api/register', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ name, email, password })
                });
                
                const data = await res.json();
                
                if (res.ok) {
                    // FIXED: Redirect to chat interface instead of login
                    showSuccess("Account created! Redirecting to chat...");
                    registerForm.reset();
                    setTimeout(() => {
                        window.location.href = '/chat-interface';
                    }, 1000);
                } else {
                    showError(data.error || "Registration failed. Please try again.");
                }
            } catch (err) {
                console.error(err);
                showError("Network error. Please check your connection.");
            }
        });
    }

    // ==========================================
    //  FORGOT PASSWORD
    // ==========================================
    if (forgotPasswordForm) {
        forgotPasswordForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            hideError();
            
            const email = document.getElementById('forgot-email').value.trim();
            
            if (!email) {
                showError("Please enter your email address.");
                return;
            }
            
            try {
                const res = await fetch('/api/forgot-password', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ email })
                });
                
                const data = await res.json();
                
                if (res.ok) {
                    showSuccess(
                        "Password reset link sent! Check the server console for the link. " +
                        "In production, this would be emailed to you."
                    );
                    forgotPasswordForm.reset();
                } else {
                    showError(data.error || "Failed to send reset link.");
                }
            } catch (err) {
                console.error(err);
                showError("Network error. Please check your connection.");
            }
        });
    }

    // ==========================================
    //  RESET PASSWORD
    // ==========================================
    if (resetPasswordForm) {
        resetPasswordForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            hideError();
            
            const newPassword = document.getElementById('new-password').value;
            const confirmPassword = document.getElementById('confirm-new-password').value;
            
            if (!newPassword || !confirmPassword) {
                showError("Please fill in all fields.");
                return;
            }
            
            if (newPassword !== confirmPassword) {
                showError("Passwords do not match.");
                return;
            }
            
            if (newPassword.length < 2) {
                showError("Password must be at least 2 characters long.");
                return;
            }
            
            try {
                const res = await fetch('/api/reset-password', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        token: resetToken,
                        new_password: newPassword
                    })
                });
                
                const data = await res.json();
                
                if (res.ok) {
                    showSuccess("Password reset successful! Redirecting to login...");
                    resetPasswordForm.reset();
                    setTimeout(() => {
                        window.location.href = '/login';
                    }, 2000);
                } else {
                    showError(data.error || "Failed to reset password. Token may be invalid or expired.");
                }
            } catch (err) {
                console.error(err);
                showError("Network error. Please check your connection.");
            }
        });
    }
});