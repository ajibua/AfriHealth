// AfriHealth Medical Triage - Client-side JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Handle form submission with loading state
    const intakeForm = document.getElementById('intakeForm');
    
    if (intakeForm) {
        intakeForm.addEventListener('submit', function(e) {
            const btnText = document.getElementById('btnText');
            const btnLoader = document.getElementById('btnLoader');
            const submitBtn = intakeForm.querySelector('button[type="submit"]');
            
            // Show loader
            if (btnText && btnLoader && submitBtn) {
                btnText.style.display = 'none';
                btnLoader.style.display = 'inline-block';
                submitBtn.disabled = true;
                submitBtn.style.opacity = '0.7';
                submitBtn.style.cursor = 'not-allowed';
            }
        });
    }

    // Form validation with real-time feedback
    const symptomsField = document.getElementById('symptoms');
    if (symptomsField) {
        symptomsField.addEventListener('input', function() {
            const charCount = this.value.length;
            let feedbackEl = document.getElementById('symptoms-feedback');
            
            if (!feedbackEl) {
                feedbackEl = document.createElement('small');
                feedbackEl.id = 'symptoms-feedback';
                feedbackEl.style.display = 'block';
                feedbackEl.style.marginTop = '0.5rem';
                this.parentNode.appendChild(feedbackEl);
            }
            
            if (charCount === 0) {
                feedbackEl.textContent = '';
                feedbackEl.style.color = '';
            } else if (charCount < 10) {
                feedbackEl.textContent = `Please provide more details (${charCount}/10 characters minimum)`;
                feedbackEl.style.color = '#dc3545';
            } else {
                feedbackEl.textContent = `✓ Good description (${charCount} characters)`;
                feedbackEl.style.color = '#28a745';
            }
        });
        
        symptomsField.addEventListener('blur', function() {
            if (this.value.length > 0 && this.value.length < 10) {
                this.setCustomValidity('Please provide a more detailed description (at least 10 characters)');
            } else {
                this.setCustomValidity('');
            }
        });
    }

    // Add smooth scroll to top on page load
    window.scrollTo({ top: 0, behavior: 'smooth' });

    // Add animation to cards on scroll
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
            }
        });
    }, observerOptions);

    document.querySelectorAll('.card').forEach(card => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        card.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        observer.observe(card);
    });

    // Handle download button with feedback
    const downloadBtn = document.querySelector('a[href*="/report/"]');
    if (downloadBtn) {
        downloadBtn.addEventListener('click', function(e) {
            const originalText = this.textContent;
            this.textContent = '⏳ Generating PDF...';
            this.style.pointerEvents = 'none';
            
            setTimeout(() => {
                this.textContent = '✓ Download Started';
                setTimeout(() => {
                    this.textContent = originalText;
                    this.style.pointerEvents = 'auto';
                }, 2000);
            }, 1000);
        });
    }

    // Add input focus animations
    document.querySelectorAll('input, textarea').forEach(input => {
        input.addEventListener('focus', function() {
            this.parentElement.style.transform = 'scale(1.01)';
            this.parentElement.style.transition = 'transform 0.2s ease';
        });
        
        input.addEventListener('blur', function() {
            this.parentElement.style.transform = 'scale(1)';
        });
    });
});

