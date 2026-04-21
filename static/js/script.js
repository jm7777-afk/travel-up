// ==================== VARIABLES GLOBALES ====================
let currentUser = null;
let travelPackages = [];
let currentSlide = 0;
let totalSlides = 0;
let autoSlideInterval;
let currentPackageId = null;

// ==================== INICIALIZACIÓN ====================
document.addEventListener('DOMContentLoaded', async () => {
    await loadUser();
    await loadDestinations();
    initCarousel();
    initMap();
    initChatbotFloat();
    setupEventListeners();
    loadTestimonials();
    setupFilters();
    addDarkModeButton();
    loadTheme();
    
    // Ocultar loader
    setTimeout(hideLoader, 800);
});

function hideLoader() {
    const loader = document.getElementById('global-loader');
    if (loader) {
        loader.classList.add('hide');
        setTimeout(() => loader.style.display = 'none', 500);
    }
}

// ==================== LOADER ====================
setTimeout(hideLoader, 3000);

// ==================== API CALLS ====================
async function apiCall(url, options = {}) {
    const res = await fetch(url, {
        headers: { 'Content-Type': 'application/json' },
        ...options
    });
    return res.json();
}

// ==================== USUARIO ====================
async function loadUser() {
    try {
        const res = await apiCall('/api/user');
        if (res.success && res.user) {
            currentUser = res.user;
            
            document.getElementById('btnLogin').style.display = 'none';
            const userMenu = document.getElementById('userMenu');
            if (userMenu) userMenu.style.display = 'block';
            
            const nameParts = currentUser.name.split(' ');
            let initials = nameParts.length >= 2 ? 
                (nameParts[0][0] + nameParts[1][0]).toUpperCase() : 
                nameParts[0].substring(0, 2).toUpperCase();
            
            document.getElementById('userNameShort').textContent = initials;
            document.getElementById('userAvatarIcon').style.display = 'none';
            document.getElementById('dropdownUserName').textContent = currentUser.name;
            document.getElementById('dropdownUserEmail').textContent = currentUser.email;
            
            if (currentUser.is_admin) {
                const dropdown = document.getElementById('userDropdown');
                const adminLink = document.createElement('a');
                adminLink.href = '/admin';
                adminLink.innerHTML = '🎯 Panel Admin';
                const logoutBtn = document.getElementById('logoutBtn');
                if (logoutBtn) dropdown.insertBefore(adminLink, logoutBtn);
            }
        }
    } catch (error) {
        console.error('Error:', error);
    }
}

async function login(email, password) {
    const res = await apiCall('/api/login', {
        method: 'POST',
        body: JSON.stringify({ email, password })
    });
    if (res.success) {
        showToast('✅ Sesión iniciada', 'success');
        setTimeout(() => location.reload(), 1000);
    } else {
        showToast('❌ ' + res.message, 'error');
    }
}

async function register(name, email, password) {
    const res = await apiCall('/api/register', {
        method: 'POST',
        body: JSON.stringify({ name, email, password })
    });
    if (res.success) {
        showToast('✅ Registro exitoso, ahora inicia sesión', 'success');
        showLoginModal();
    } else {
        showToast('❌ ' + res.message, 'error');
    }
}

async function makeBooking(destinationId) {
    if (!currentUser) {
        showToast('🔐 Inicia sesión para reservar', 'error');
        showLoginModal();
        return;
    }
    const res = await apiCall('/api/book', {
        method: 'POST',
        body: JSON.stringify({ 
            destination_id: destinationId, 
            travelers: 1, 
            travel_date: new Date().toISOString().split('T')[0] 
        })
    });
    if (res.success) {
        showToast(`🎉 Reserva creada! Total: $${res.total_price}`, 'success');
        document.getElementById('packageModal').style.display = 'none';
    } else {
        showToast('❌ ' + (res.message || 'Error'), 'error');
    }
}

function makeBookingFromModal() {
    if (currentPackageId) {
        makeBooking(currentPackageId);
    }
}

// ==================== DESTINOS ====================
async function loadDestinations() {
    try {
        travelPackages = await apiCall('/api/destinations');
        renderPackages();
    } catch (error) {
        console.error('Error:', error);
    }
}

function renderPackages() {
    const grid = document.getElementById('packagesGrid');
    if (!grid) return;
    
    if (travelPackages.length === 0) {
        grid.innerHTML = '<p style="text-align:center;">No hay destinos disponibles</p>';
        return;
    }
    
    grid.innerHTML = travelPackages.map(pkg => `
        <div class="package-card">
            <img src="${pkg.image_url}" class="package-image" alt="${pkg.title}" loading="lazy">
            <div class="package-content">
                <h3 class="package-title">${pkg.title}</h3>
                <p class="package-description">${pkg.description.substring(0, 100)}...</p>
                <span class="package-category">🏷️ ${pkg.category}</span>
                <div class="package-price">💰 $${pkg.price}</div>
                <button class="package-btn" onclick='showPackageDetails(${JSON.stringify(pkg)})'>Ver Detalles</button>
                <button class="booking-btn" onclick='makeBooking(${pkg.id})'>📅 Reservar Ahora</button>
            </div>
        </div>
    `).join('');
}

function showPackageByTitle(title) {
    const pkg = travelPackages.find(p => p.title === title);
    if (pkg) {
        showPackageDetails(pkg);
    } else {
        showToast('🔍 Paquete no encontrado', 'error');
        document.getElementById('packages').scrollIntoView({ behavior: 'smooth' });
    }
}

function showPackageDetails(pkg) {
    currentPackageId = pkg.id;
    const modal = document.getElementById('packageModal');
    if (!modal) return;
    
    document.getElementById('packageModalTitle').textContent = pkg.title;
    document.getElementById('packageModalImage').src = pkg.image_url;
    document.getElementById('packageModalDescription').textContent = pkg.description;
    document.getElementById('packageModalPrice').innerHTML = `💰 $${pkg.price}`;
    
    const includesList = document.getElementById('packageIncludes');
    if (includesList) {
        includesList.innerHTML = `
            <li>✓ Vuelos internacionales</li>
            <li>✓ Alojamiento 4 estrellas</li>
            <li>✓ Desayunos incluidos</li>
            <li>✓ Tours guiados</li>
            <li>✓ Seguro de viaje</li>
        `;
    }
    
    document.getElementById('packageItinerary').innerHTML = `
        <strong>Día 1:</strong> Llegada y bienvenida<br>
        <strong>Día 2-4:</strong> Tours principales<br>
        <strong>Día 5-6:</strong> Tiempo libre<br>
        <strong>Día 7:</strong> Regreso
    `;
    
    modal.style.display = 'flex';
}

// ==================== CARRUSEL ====================
function initCarousel() {
    const slides = document.querySelectorAll('.carousel-item');
    const indicators = document.querySelectorAll('.indicator');
    totalSlides = slides.length;
    if (totalSlides === 0) return;
    
    function updateCarousel() {
        const carousel = document.querySelector('.carousel');
        if (carousel) carousel.style.transform = `translateX(-${currentSlide * 20}%)`;
        indicators.forEach((ind, i) => ind.classList.toggle('active', i === currentSlide));
    }
    
    window.moveSlide = function(direction) {
        currentSlide = (currentSlide + direction + totalSlides) % totalSlides;
        updateCarousel();
        resetAutoSlide();
    };
    
    window.goToSlide = function(index) {
        currentSlide = index;
        updateCarousel();
        resetAutoSlide();
    };
    
    function startAutoSlide() {
        autoSlideInterval = setInterval(() => window.moveSlide(1), 5000);
    }
    function resetAutoSlide() {
        clearInterval(autoSlideInterval);
        startAutoSlide();
    }
    
    updateCarousel();
    startAutoSlide();
}

// ==================== MAPA ====================
function initMap() {
    const mapContainer = document.getElementById('travel-map');
    if (!mapContainer || typeof L === 'undefined') return;
    
    const map = L.map('travel-map').setView([20, 0], 2);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png').addTo(map);
    
    const destinations = [
        { name: "París", lat: 48.8566, lng: 2.3522 },
        { name: "Tokio", lat: 35.6762, lng: 139.6503 },
        { name: "Nueva York", lat: 40.7128, lng: -74.0060 },
        { name: "Roma", lat: 41.9028, lng: 12.4964 },
        { name: "Bali", lat: -8.4095, lng: 115.1889 },
        { name: "Cancún", lat: 21.1619, lng: -86.8515 }
    ];
    
    destinations.forEach(dest => {
        L.marker([dest.lat, dest.lng]).addTo(map).bindPopup(`<b>${dest.name}</b>`);
    });
}

// ==================== FILTROS ====================
function setupFilters() {
    const searchInput = document.getElementById('searchDestinations');
    const categorySelect = document.getElementById('categoryFilter');
    if (searchInput) searchInput.addEventListener('keyup', filterDestinations);
    if (categorySelect) categorySelect.addEventListener('change', filterDestinations);
}

function filterDestinations() {
    const searchTerm = document.getElementById('searchDestinations')?.value.toLowerCase() || '';
    const category = document.getElementById('categoryFilter')?.value || 'all';
    const packages = document.querySelectorAll('.package-card');
    
    packages.forEach(pkg => {
        const title = pkg.querySelector('.package-title')?.textContent.toLowerCase() || '';
        const desc = pkg.querySelector('.package-description')?.textContent.toLowerCase() || '';
        const pkgCategory = pkg.querySelector('.package-category')?.textContent.replace('🏷️ ', '') || '';
        const matchesSearch = title.includes(searchTerm) || desc.includes(searchTerm);
        const matchesCategory = category === 'all' || pkgCategory === category;
        pkg.style.display = matchesSearch && matchesCategory ? 'block' : 'none';
    });
}

// ==================== TESTIMONIOS ====================
function loadTestimonials() {
    const testimonials = [
        { name: "María García", text: "Excelente servicio, todo fue perfecto.", rating: 5, avatar: "👩" },
        { name: "Carlos López", text: "Mi viaje a Maldivas fue increíble.", rating: 5, avatar: "👨" },
        { name: "Ana Rodríguez", text: "La mejor agencia de viajes.", rating: 4, avatar: "👩" }
    ];
    
    const grid = document.getElementById('testimonialsGrid');
    if (grid) {
        grid.innerHTML = testimonials.map(t => `
            <div class="testimonial-card">
                <div class="testimonial-avatar">${t.avatar}</div>
                <p>"${t.text}"</p>
                <p><strong>${t.name}</strong></p>
                <div>${'⭐'.repeat(t.rating)}</div>
            </div>
        `).join('');
    }
}

// ==================== CHATBOT ====================
function initChatbotFloat() {
    const chatbotHTML = `
        <div id="chatbot-float">
            <div id="chatbot-toggle"><span id="chatbot-toggle-icon">💬</span></div>
            <div id="chatbot-window">
                <div id="chatbot-header"><span>🤖 Travel Assistant</span><button id="chatbot-close">✕</button></div>
                <div id="chatbot-messages"><div class="chatbot-msg bot">¡Hola! ¿Qué tipo de experiencia buscas?</div></div>
                <div id="chatbot-suggestions">
                    <button data-suggestion="playa">🏖️ Playas</button>
                    <button data-suggestion="aventura">⛰️ Aventura</button>
                    <button data-suggestion="cultura">🏛️ Cultura</button>
                    <button data-suggestion="luna">❤️ Luna de miel</button>
                </div>
                <div id="chatbot-input-area">
                    <input type="text" id="chatbot-input" placeholder="Escribe...">
                    <button id="chatbot-send">Enviar</button>
                </div>
            </div>
        </div>
    `;
    document.body.insertAdjacentHTML('beforeend', chatbotHTML);
    
    const toggle = document.getElementById('chatbot-toggle');
    const windowDiv = document.getElementById('chatbot-window');
    const closeBtn = document.getElementById('chatbot-close');
    const sendBtn = document.getElementById('chatbot-send');
    const input = document.getElementById('chatbot-input');
    const messagesDiv = document.getElementById('chatbot-messages');
    
    const responses = {
        playa: "🌊 Te recomiendo Maldivas, Cancún o Bali. ¿Te interesa?",
        aventura: "⛰️ Costa Rica, Nepal o Nueva Zelanda son perfectos.",
        cultura: "🏛️ Roma, Kioto o Estambul tienen gran riqueza cultural.",
        luna: "❤️ Santorini, París o Maldivas para tu luna de miel."
    };
    
    function addMessage(text, sender) {
        const msg = document.createElement('div');
        msg.className = `chatbot-msg ${sender}`;
        msg.textContent = text;
        messagesDiv.appendChild(msg);
        messagesDiv.scrollTop = messagesDiv.scrollHeight;
    }
    
    function getResponse(text) {
        const lower = text.toLowerCase();
        if (lower.includes('playa')) return responses.playa;
        if (lower.includes('aventura')) return responses.aventura;
        if (lower.includes('cultura')) return responses.cultura;
        if (lower.includes('luna')) return responses.luna;
        return "¿Buscas playa, aventura, cultura o luna de miel?";
    }
    
    function sendMessage() {
        const text = input.value.trim();
        if (!text) return;
        addMessage(text, 'user');
        input.value = '';
        setTimeout(() => addMessage(getResponse(text), 'bot'), 500);
    }
    
    toggle.onclick = () => windowDiv.style.display = windowDiv.style.display === 'flex' ? 'none' : 'flex';
    closeBtn.onclick = () => windowDiv.style.display = 'none';
    sendBtn.onclick = sendMessage;
    input.onkeypress = (e) => e.key === 'Enter' && sendMessage();
    
    document.querySelectorAll('#chatbot-suggestions button').forEach(btn => {
        btn.onclick = () => {
            input.value = btn.textContent;
            sendMessage();
        };
    });
}

// ==================== NEWSLETTER ====================
async function subscribeNewsletter() {
    const email = document.getElementById('newsletterEmail')?.value;
    if (!email) return showToast('📧 Ingresa un email', 'error');
    const res = await apiCall('/api/subscribe', { method: 'POST', body: JSON.stringify({ email }) });
    showToast(res.success ? '✅ Suscrito' : res.message, res.success ? 'success' : 'error');
    if (res.success) document.getElementById('newsletterEmail').value = '';
}

// ==================== TOAST ====================
function showToast(message, type = 'info') {
    let toast = document.getElementById('toast-notification');
    if (!toast) {
        toast = document.createElement('div');
        toast.id = 'toast-notification';
        toast.className = 'toast-notification';
        document.body.appendChild(toast);
    }
    toast.textContent = message;
    toast.className = `toast-notification ${type} show`;
    setTimeout(() => toast.classList.remove('show'), 3000);
}

// ==================== MODO OSCURO ====================
function addDarkModeButton() {
    if (document.querySelector('.dark-mode-toggle')) return;
    const btn = document.createElement('button');
    btn.innerHTML = '🌙';
    btn.className = 'dark-mode-toggle';
    btn.onclick = toggleDarkMode;
    document.body.appendChild(btn);
}

function toggleDarkMode() {
    document.body.classList.toggle('dark-mode');
    const isDark = document.body.classList.contains('dark-mode');
    localStorage.setItem('theme', isDark ? 'dark' : 'light');
    document.querySelector('.dark-mode-toggle').innerHTML = isDark ? '☀️' : '🌙';
    showToast(isDark ? '🌙 Modo oscuro' : '☀️ Modo claro', 'info');
}

function loadTheme() {
    if (localStorage.getItem('theme') === 'dark') {
        document.body.classList.add('dark-mode');
        document.querySelector('.dark-mode-toggle').innerHTML = '☀️';
    }
}

// ==================== EVENTOS ====================
function setupEventListeners() {
    document.getElementById('btnLogin').onclick = () => document.getElementById('loginModal').style.display = 'flex';
    document.getElementById('logoutBtn').onclick = async () => { await apiCall('/api/logout'); location.reload(); };
    
    document.querySelectorAll('.close-modal, .package-modal-close').forEach(btn => {
        btn.onclick = () => {
            document.getElementById('loginModal').style.display = 'none';
            document.getElementById('registerModal').style.display = 'none';
            document.getElementById('packageModal').style.display = 'none';
        };
    });
    
    document.getElementById('loginForm').onsubmit = async (e) => {
        e.preventDefault();
        await login(document.getElementById('email').value, document.getElementById('password').value);
    };
    
    document.getElementById('registerForm').onsubmit = async (e) => {
        e.preventDefault();
        const pwd = document.getElementById('registerPassword').value;
        const confirm = document.getElementById('confirmPassword').value;
        if (pwd !== confirm) return showToast('Las contraseñas no coinciden', 'error');
        await register(document.getElementById('name').value, document.getElementById('registerEmail').value, pwd);
    };
    
    document.getElementById('goToRegister').onclick = (e) => { e.preventDefault(); showRegisterModal(); };
    document.getElementById('goToLogin').onclick = (e) => { e.preventDefault(); showLoginModal(); };
}

function showLoginModal() {
    document.getElementById('loginModal').style.display = 'flex';
    document.getElementById('registerModal').style.display = 'none';
}

function showRegisterModal() {
    document.getElementById('loginModal').style.display = 'none';
    document.getElementById('registerModal').style.display = 'flex';
}