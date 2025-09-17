// Global variables
let currentSlide = 0;
let slideInterval;
let slides, indicators, totalSlides;

// Initialize global variables when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    slides = document.querySelectorAll('.carousel-slide');
    indicators = document.querySelectorAll('.indicator');
    totalSlides = slides.length;
    
    initializeCarousel();
    initializeNavigation();
    initializeLanguageSwitcher();
    initializeMobileMenu();
    startAutoSlide();
});

// Language data
const translations = {
    en: {
        'Find Your Dream Home': 'Find Your Dream Home',
        'Trouvez Votre Maison de Rêve': 'Find Your Dream Home',
        'Advanced AI-powered real estate search': 'Advanced AI-powered real estate search',
        'Smart Home Solutions': 'Smart Home Solutions',
        'Solutions de Maison Intelligente': 'Smart Home Solutions',
        'Integrated smart home technology': 'Integrated smart home technology',
        'Market Analytics': 'Market Analytics',
        'Analyses de Marché': 'Market Analytics',
        'Comprehensive market insights and trends': 'Comprehensive market insights and trends',
        'About Our Application': 'About Our Application',
        'À Propos de Notre Application': 'About Our Application',
        'SmartHome software helps you choose your home with peace of mind and comfort': 'SmartHome software helps you choose your home with peace of mind and comfort',
        'Le logiciel SmartHome vous aide à choisir votre maison en toute tranquillité et confort': 'SmartHome software helps you choose your home with peace of mind and comfort',
        'AI-Powered Search': 'AI-Powered Search',
        'Recherche Alimentée par l\'IA': 'AI-Powered Search',
        'Market Analytics': 'Market Analytics',
        'Analyses de Marché': 'Market Analytics',
        'Smart Home Integration': 'Smart Home Integration',
        'Intégration de Maison Intelligente': 'Smart Home Integration',
        'Mobile App': 'Mobile App',
        'Application Mobile': 'Mobile App',
        'Download Our App': 'Download Our App',
        'Téléchargez Notre Application': 'Download Our App',
        'Get started with SmartHome Realtor today and experience the future of real estate.': 'Get started with SmartHome Realtor today and experience the future of real estate.',
        'Web Application': 'Web Application',
        'Application Web': 'Web Application',
        'Access from any browser': 'Access from any browser',
        'Accès depuis n\'importe quel navigateur': 'Access from any browser',
        'Android App': 'Android App',
        'Application Android': 'Android App',
        'Download from Google Play': 'Download from Google Play',
        'Télécharger depuis Google Play': 'Download from Google Play',
        'iOS App': 'iOS App',
        'Application iOS': 'iOS App',
        'Download from App Store': 'Download from App Store',
        'Télécharger depuis l\'App Store': 'Download from App Store',
        'About Us': 'About Us',
        'À Propos de Nous': 'About Us',
        'We are a team of passionate real estate professionals and technology experts dedicated to revolutionizing the way people buy and sell properties. Our mission is to make real estate transactions more transparent, efficient, and accessible through cutting-edge technology.': 'We are a team of passionate real estate professionals and technology experts dedicated to revolutionizing the way people buy and sell properties. Our mission is to make real estate transactions more transparent, efficient, and accessible through cutting-edge technology.',
        'Properties Listed': 'Properties Listed',
        'Propriétés Listées': 'Properties Listed',
        'Happy Clients': 'Happy Clients',
        'Clients Satisfaits': 'Happy Clients',
        'Cities Covered': 'Cities Covered',
        'Villes Couvertes': 'Cities Covered',
        'Your trusted real estate partner': 'Your trusted real estate partner',
        'Votre partenaire immobilier de confiance': 'Your trusted real estate partner',
        'Quick Links': 'Quick Links',
        'Liens Rapides': 'Quick Links',
        'Home': 'Home',
        'Accueil': 'Home',
        'About': 'About',
        'À Propos': 'About',
        'App': 'App',
        'Application': 'App',
        'Download': 'Download',
        'Télécharger': 'Download',
        'Contact': 'Contact'
    },
    fr: {
        'Find Your Dream Home': 'Trouvez Votre Maison de Rêve',
        'Trouvez Votre Maison de Rêve': 'Trouvez Votre Maison de Rêve',
        'Advanced AI-powered real estate search': 'Recherche immobilière avancée alimentée par l\'IA',
        'Smart Home Solutions': 'Solutions de Maison Intelligente',
        'Solutions de Maison Intelligente': 'Solutions de Maison Intelligente',
        'Integrated smart home technology': 'Technologie de maison intelligente intégrée',
        'Market Analytics': 'Analyses de Marché',
        'Analyses de Marché': 'Analyses de Marché',
        'Comprehensive market insights and trends': 'Insights et tendances du marché complets',
        'About Our Application': 'À Propos de Notre Application',
        'À Propos de Notre Application': 'À Propos de Notre Application',
        'SmartHome software helps you choose your home with peace of mind and comfort': 'Le logiciel SmartHome vous aide à choisir votre maison en toute tranquillité et confort',
        'Le logiciel SmartHome vous aide à choisir votre maison en toute tranquillité et confort': 'Le logiciel SmartHome vous aide à choisir votre maison en toute tranquillité et confort',
        'AI-Powered Search': 'Recherche Alimentée par l\'IA',
        'Recherche Alimentée par l\'IA': 'Recherche Alimentée par l\'IA',
        'Market Analytics': 'Analyses de Marché',
        'Analyses de Marché': 'Analyses de Marché',
        'Smart Home Integration': 'Intégration de Maison Intelligente',
        'Intégration de Maison Intelligente': 'Intégration de Maison Intelligente',
        'Mobile App': 'Application Mobile',
        'Application Mobile': 'Application Mobile',
        'Download Our App': 'Téléchargez Notre Application',
        'Téléchargez Notre Application': 'Téléchargez Notre Application',
        'Get started with SmartHome Realtor today and experience the future of real estate.': 'Commencez avec SmartHome Realtor aujourd\'hui et découvrez l\'avenir de l\'immobilier.',
        'Web Application': 'Application Web',
        'Application Web': 'Application Web',
        'Access from any browser': 'Accès depuis n\'importe quel navigateur',
        'Accès depuis n\'importe quel navigateur': 'Accès depuis n\'importe quel navigateur',
        'Android App': 'Application Android',
        'Application Android': 'Application Android',
        'Download from Google Play': 'Télécharger depuis Google Play',
        'Télécharger depuis Google Play': 'Télécharger depuis Google Play',
        'iOS App': 'Application iOS',
        'Application iOS': 'Application iOS',
        'Download from App Store': 'Télécharger depuis l\'App Store',
        'Télécharger depuis l\'App Store': 'Télécharger depuis l\'App Store',
        'About Us': 'À Propos de Nous',
        'À Propos de Nous': 'À Propos de Nous',
        'We are a team of passionate real estate professionals and technology experts dedicated to revolutionizing the way people buy and sell properties. Our mission is to make real estate transactions more transparent, efficient, and accessible through cutting-edge technology.': 'Nous sommes une équipe de professionnels de l\'immobilier passionnés et d\'experts en technologie dédiés à révolutionner la façon dont les gens achètent et vendent des propriétés. Notre mission est de rendre les transactions immobilières plus transparentes, efficaces et accessibles grâce à une technologie de pointe.',
        'Properties Listed': 'Propriétés Listées',
        'Propriétés Listées': 'Propriétés Listées',
        'Happy Clients': 'Clients Satisfaits',
        'Clients Satisfaits': 'Clients Satisfaits',
        'Cities Covered': 'Villes Couvertes',
        'Villes Couvertes': 'Villes Couvertes',
        'Your trusted real estate partner': 'Votre partenaire immobilier de confiance',
        'Votre partenaire immobilier de confiance': 'Votre partenaire immobilier de confiance',
        'Quick Links': 'Liens Rapides',
        'Liens Rapides': 'Liens Rapides',
        'Home': 'Accueil',
        'Accueil': 'Accueil',
        'About': 'À Propos',
        'À Propos': 'À Propos',
        'App': 'Application',
        'Application': 'Application',
        'Download': 'Télécharger',
        'Télécharger': 'Télécharger',
        'Contact': 'Contact'
    }
};

// This is now handled above

// Carousel functionality
function initializeCarousel() {
    if (slides.length === 0) {
        console.log('No slides found');
        return;
    }
    
    // Set initial slide
    showSlide(0);
    console.log('Carousel initialized with', slides.length, 'slides');
}

function showSlide(n) {
    // Hide all slides
    slides.forEach(slide => slide.classList.remove('active'));
    indicators.forEach(indicator => indicator.classList.remove('active'));
    
    // Show current slide
    if (slides[n]) {
        slides[n].classList.add('active');
    }
    if (indicators[n]) {
        indicators[n].classList.add('active');
    }
    
    currentSlide = n;
}

// Make functions global
window.changeSlide = function(direction) {
    let newSlide = currentSlide + direction;
    
    if (newSlide >= totalSlides) {
        newSlide = 0;
    } else if (newSlide < 0) {
        newSlide = totalSlides - 1;
    }
    
    console.log('Changing slide from', currentSlide, 'to', newSlide);
    showSlide(newSlide);
}

window.currentSlide = function(n) {
    console.log('Going to slide', n);
    showSlide(n - 1);
}

function startAutoSlide() {
    slideInterval = setInterval(() => {
        changeSlide(1);
    }, 5000); // Change slide every 5 seconds
}

function stopAutoSlide() {
    clearInterval(slideInterval);
}

// Navigation functionality
function initializeNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');
    
    // Add click event listeners to navigation links
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            
            // Remove active class from all links
            navLinks.forEach(l => l.classList.remove('active'));
            
            // Add active class to clicked link
            this.classList.add('active');
            
            // Get target section
            const targetSection = this.getAttribute('data-section');
            
            // Scroll to target section
            const target = document.getElementById(targetSection);
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

// Language switching functionality
function initializeLanguageSwitcher() {
    const langButtons = document.querySelectorAll('.lang-btn');
    
    langButtons.forEach(button => {
        button.addEventListener('click', function() {
            const selectedLang = this.getAttribute('data-lang');
            
            // Remove active class from all buttons
            langButtons.forEach(btn => btn.classList.remove('active'));
            
            // Add active class to clicked button
            this.classList.add('active');
            
            // Switch language
            switchLanguage(selectedLang);
        });
    });
}

// Mobile menu functionality
function initializeMobileMenu() {
    const mobileToggle = document.querySelector('.mobile-menu-toggle');
    const navMenu = document.querySelector('.nav-menu');
    
    if (mobileToggle && navMenu) {
        mobileToggle.addEventListener('click', function() {
            this.classList.toggle('active');
            navMenu.classList.toggle('mobile-open');
        });
        
        // Close mobile menu when clicking on a link
        const navLinks = navMenu.querySelectorAll('.nav-link');
        navLinks.forEach(link => {
            link.addEventListener('click', function() {
                mobileToggle.classList.remove('active');
                navMenu.classList.remove('mobile-open');
            });
        });
        
        // Close mobile menu when clicking outside
        document.addEventListener('click', function(e) {
            if (!mobileToggle.contains(e.target) && !navMenu.contains(e.target)) {
                mobileToggle.classList.remove('active');
                navMenu.classList.remove('mobile-open');
            }
        });
    }
}

function switchLanguage(lang) {
    const elements = document.querySelectorAll('[data-en], [data-fr]');
    
    elements.forEach(element => {
        const enText = element.getAttribute('data-en');
        const frText = element.getAttribute('data-fr');
        
        if (lang === 'fr' && frText) {
            element.textContent = frText;
        } else if (lang === 'en' && enText) {
            element.textContent = enText;
        }
    });
    
    // Debug log
    console.log('Language switched to:', lang);
    console.log('Elements found:', elements.length);
}

// Pause carousel on hover
document.addEventListener('DOMContentLoaded', function() {
    const carousel = document.querySelector('.carousel-container');
    
    if (carousel) {
        carousel.addEventListener('mouseenter', stopAutoSlide);
        carousel.addEventListener('mouseleave', startAutoSlide);
    }
});

// Smooth scrolling for anchor links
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

// Add scroll effect to navbar and back to top button
window.addEventListener('scroll', function() {
    const navbar = document.querySelector('.navbar');
    const backToTop = document.querySelector('.back-to-top');
    
    if (window.scrollY > 100) {
        navbar.style.background = 'rgba(255, 255, 255, 0.98)';
        navbar.style.boxShadow = '0 2px 20px rgba(0, 0, 0, 0.1)';
        if (backToTop) {
            backToTop.classList.add('show');
        }
    } else {
        navbar.style.background = 'rgba(255, 255, 255, 0.95)';
        navbar.style.boxShadow = 'none';
        if (backToTop) {
            backToTop.classList.remove('show');
        }
    }
});

// Back to top function
window.scrollToTop = function() {
    window.scrollTo({
        top: 0,
        behavior: 'smooth'
    });
};

// Add animation on scroll
function animateOnScroll() {
    const elements = document.querySelectorAll('.feature, .stat, .download-btn');
    
    elements.forEach(element => {
        const elementTop = element.getBoundingClientRect().top;
        const elementVisible = 150;
        
        if (elementTop < window.innerHeight - elementVisible) {
            element.style.opacity = '1';
            element.style.transform = 'translateY(0)';
        }
    });
}

// Initialize animation styles
document.addEventListener('DOMContentLoaded', function() {
    const elements = document.querySelectorAll('.feature, .stat, .download-btn');
    
    elements.forEach(element => {
        element.style.opacity = '0';
        element.style.transform = 'translateY(20px)';
        element.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
    });
    
    // Initial animation check
    animateOnScroll();
});

// Add scroll event listener for animations
window.addEventListener('scroll', animateOnScroll);

// Mobile menu toggle (if needed in future)
function toggleMobileMenu() {
    const navMenu = document.querySelector('.nav-menu');
    navMenu.classList.toggle('active');
}

// Add touch support for carousel on mobile
let touchStartX = 0;
let touchEndX = 0;

document.addEventListener('DOMContentLoaded', function() {
    const carousel = document.querySelector('.carousel-container');
    
    if (carousel) {
        carousel.addEventListener('touchstart', function(e) {
            touchStartX = e.changedTouches[0].screenX;
        });
        
        carousel.addEventListener('touchend', function(e) {
            touchEndX = e.changedTouches[0].screenX;
            handleSwipe();
        });
    }
});

function handleSwipe() {
    const swipeThreshold = 50;
    const diff = touchStartX - touchEndX;
    
    if (Math.abs(diff) > swipeThreshold) {
        if (diff > 0) {
            // Swipe left - next slide
            changeSlide(1);
        } else {
            // Swipe right - previous slide
            changeSlide(-1);
        }
    }
}
