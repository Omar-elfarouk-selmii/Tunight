// Tunis By Night - Main JavaScript File

// ========== Mobile Menu Toggle ==========
document.addEventListener('DOMContentLoaded', function() {
    const mobileMenuBtn = document.getElementById('mobile-menu-btn');
    const mobileMenu = document.getElementById('mobile-menu');
    
    if (mobileMenuBtn && mobileMenu) {
        mobileMenuBtn.addEventListener('click', function() {
            mobileMenu.classList.toggle('hidden');
        });
    }
});

// ========== Smooth Scroll ==========
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// ========== Flash Message Auto-Hide ==========
setTimeout(function() {
    const alerts = document.querySelectorAll('[role="alert"]');
    alerts.forEach(function(alert) {
        alert.style.transition = 'opacity 0.5s ease';
        alert.style.opacity = '0';
        setTimeout(function() {
            alert.remove();
        }, 500);
    });
}, 5000); // Hide after 5 seconds

// ========== Toggle Favorite (AJAX) ==========
function toggleFavorite(placeId) {
    // Show loading state
    const btn = event.target.closest('button');
    const originalHTML = btn.innerHTML;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
    btn.disabled = true;

    fetch(`/toggle-favorite/${placeId}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        }
    })
    .then(response => response.json())
    .then(data => {
        // Reload page to update UI
        location.reload();
    })
    .catch(error => {
        console.error('Error:', error);
        btn.innerHTML = originalHTML;
        btn.disabled = false;
        alert('Failed to update favorite. Please try again.');
    });
}

// ========== Mark as Visited (AJAX) ==========
function markVisited(placeId) {
    const btn = event.target.closest('button');
    const originalHTML = btn.innerHTML;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
    btn.disabled = true;

    fetch(`/mark-visited/${placeId}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        }
    })
    .then(response => response.json())
    .then(data => {
        location.reload();
    })
    .catch(error => {
        console.error('Error:', error);
        btn.innerHTML = originalHTML;
        btn.disabled = false;
        alert('Failed to mark as visited. Please try again.');
    });
}

// ========== Form Validation ==========
const forms = document.querySelectorAll('form');
forms.forEach(form => {
    form.addEventListener('submit', function(e) {
        const requiredFields = form.querySelectorAll('[required]');
        let isValid = true;

        requiredFields.forEach(field => {
            if (!field.value.trim()) {
                isValid = false;
                field.classList.add('border-red-500');
                
                // Remove error class after user types
                field.addEventListener('input', function() {
                    this.classList.remove('border-red-500');
                });
            }
        });

        if (!isValid) {
            e.preventDefault();
            alert('Please fill in all required fields.');
        }
    });
});

// ========== Real-time Search Filter (for places/events) ==========
function filterItems(searchTerm, containerSelector, itemSelector) {
    const container = document.querySelector(containerSelector);
    if (!container) return;

    const items = container.querySelectorAll(itemSelector);
    searchTerm = searchTerm.toLowerCase();

    items.forEach(item => {
        const text = item.textContent.toLowerCase();
        if (text.includes(searchTerm)) {
            item.style.display = '';
            item.classList.add('animate-fade-in');
        } else {
            item.style.display = 'none';
        }
    });
}

// ========== Budget Range Slider ==========
function updateBudgetDisplay() {
    const minInput = document.querySelector('input[name="budget_min"]');
    const maxInput = document.querySelector('input[name="budget_max"]');
    const display = document.getElementById('budget-display');

    if (minInput && maxInput && display) {
        const min = minInput.value || 0;
        const max = maxInput.value || 'Unlimited';
        display.textContent = `${min} - ${max} TND`;
    }
}

// ========== Loading Spinner ==========
function showLoading() {
     const spinner = document.createElement('div');
     spinner.id = 'loading-spinner';
     spinner.className = 'fixed top-0 left-0 w-full h-full bg-black bg-opacity-50 flex items-center justify-center z-50';
     spinner.innerHTML = '<div class="spinner"></div>';
     document.body.appendChild(spinner);
 }

function hideLoading() {
    const spinner = document.getElementById('loading-spinner');
    if (spinner) {
        spinner.remove();
    }
}

// ========== Confirm Delete Actions ==========
function confirmDelete(message) {
    return confirm(message || 'Are you sure you want to delete this item?');
}

// ========== Copy to Clipboard ==========
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(function() {
        // Show success message
        const toast = document.createElement('div');
        toast.className = 'fixed top-4 right-4 bg-green-500 text-white px-6 py-3 rounded-lg shadow-lg z-50';
        toast.textContent = 'Copied to clipboard!';
        document.body.appendChild(toast);
        
        setTimeout(function() {
            toast.remove();
        }, 2000);
    }).catch(function(err) {
        console.error('Failed to copy:', err);
    });
}

// ========== Rating Stars Interaction ==========
function initializeRatingStars() {
    const ratingContainers = document.querySelectorAll('.rating-stars');
    
    ratingContainers.forEach(container => {
        const stars = container.querySelectorAll('.star');
        const input = container.querySelector('input[name="rating"]');
        
        stars.forEach((star, index) => {
            star.addEventListener('click', function() {
                const rating = index + 1;
                if (input) input.value = rating;
                
                // Update star display
                stars.forEach((s, i) => {
                    if (i < rating) {
                        s.classList.add('text-gold');
                        s.classList.remove('text-gray-300');
                    } else {
                        s.classList.add('text-gray-300');
                        s.classList.remove('text-gold');
                    }
                });
            });
            
            // Hover effect
            star.addEventListener('mouseenter', function() {
                const rating = index + 1;
                stars.forEach((s, i) => {
                    if (i < rating) {
                        s.classList.add('text-yellow-400');
                    }
                });
            });
            
            container.addEventListener('mouseleave', function() {
                const currentRating = input ? input.value : 0;
                stars.forEach((s, i) => {
                    s.classList.remove('text-yellow-400');
                    if (i < currentRating) {
                        s.classList.add('text-gold');
                    }
                });
            });
        });
    });
}

// ========== Initialize on Page Load ==========
document.addEventListener('DOMContentLoaded', function() {
    initializeRatingStars();
    
    // Add fade-in animation to cards
    const cards = document.querySelectorAll('.hover-lift');
    cards.forEach((card, index) => {
        setTimeout(() => {
            card.classList.add('animate-fade-in');
        }, index * 100);
    });
    
    // Lazy load images
    const images = document.querySelectorAll('img[data-src]');
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.removeAttribute('data-src');
                observer.unobserve(img);
            }
        });
    });
    
    images.forEach(img => imageObserver.observe(img));
});

// ========== API Helper Functions ==========

// Fetch places with filters
async function fetchPlaces(filters = {}) {
    const params = new URLSearchParams(filters);
    const response = await fetch(`/api/places?${params}`);
    return await response.json();
}

// Fetch events
async function fetchEvents(category = 'all') {
    const response = await fetch(`/api/events?category=${category}`);
    return await response.json();
}

// Get analytics stats
async function getAnalytics() {
    const response = await fetch('/api/analytics/stats');
    return await response.json();
}

// ========== Export functions for use in HTML ==========
window.toggleFavorite = toggleFavorite;
window.markVisited = markVisited;
window.filterItems = filterItems;
window.confirmDelete = confirmDelete;
window.copyToClipboard = copyToClipboard;
window.showLoading = showLoading;
window.hideLoading = hideLoading;