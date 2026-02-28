// База данных товаров (замените на свои товары)
const products = [
    {
        id: 1,
        name: 'Смартфон X Pro',
        description: 'Современный смартфон с отличной камерой и мощным процессором',
        price: 49990,
        image: 'https://via.placeholder.com/300x200'
    },
    {
        id: 2,
        name: 'Ноутбук Ultra',
        description: 'Легкий и мощный ноутбук для работы и развлечений',
        price: 79990,
        image: 'https://via.placeholder.com/300x200'
    },
    {
        id: 3,
        name: 'Наушники SoundMax',
        description: 'Беспроводные наушники с шумоподавлением',
        price: 12990,
        image: 'https://via.placeholder.com/300x200'
    },
    {
        id: 4,
        name: 'Умные часы WatchFit',
        description: 'Отслеживание активности и уведомления со смартфона',
        price: 15990,
        image: 'https://via.placeholder.com/300x200'
    },
    {
        id: 5,
        name: 'Планшет TabPro',
        description: 'Компактный планшет для учебы и развлечений',
        price: 32990,
        image: 'https://via.placeholder.com/300x200'
    },
    {
        id: 6,
        name: 'Фитнес-браслет Active',
        description: 'Мониторинг пульса, сна и физической активности',
        price: 4990,
        image: 'https://via.placeholder.com/300x200'
    }
];

// Ключ для хранения корзины в localStorage
const CART_STORAGE_KEY = 'shoppingCart';

// Инициализация корзины
let cart = [];

// Загрузка корзины из localStorage при запуске
function loadCart() {
    const savedCart = localStorage.getItem(CART_STORAGE_KEY);
    if (savedCart) {
        cart = JSON.parse(savedCart);
    }
    updateCartCount();
    renderCartPage();
    renderOrderSummary();
}

// Сохранение корзины в localStorage
function saveCart() {
    localStorage.setItem(CART_STORAGE_KEY, JSON.stringify(cart));
    updateCartCount();
    renderCartPage();
    renderOrderSummary();
}

// Обновление счетчика товаров в корзине
function updateCartCount() {
    const cartCounts = document.querySelectorAll('#cartCount');
    const totalItems = cart.reduce((sum, item) => sum + item.quantity, 0);
    cartCounts.forEach(el => {
        el.textContent = totalItems;
    });
}

// Добавление товара в корзину
function addToCart(productId) {
    const product = products.find(p => p.id === productId);
    if (!product) return;

    const existingItem = cart.find(item => item.id === productId);
    
    if (existingItem) {
        existingItem.quantity += 1;
    } else {
        cart.push({
            id: product.id,
            name: product.name,
            price: product.price,
            image: product.image,
            quantity: 1
        });
    }
    
    saveCart();
    showNotification('Товар добавлен в корзину');
}

// Удаление товара из корзины
function removeFromCart(productId) {
    cart = cart.filter(item => item.id !== productId);
    saveCart();
    showNotification('Товар удален из корзины');
}

// Обновление количества товара
function updateQuantity(productId, newQuantity) {
    const item = cart.find(item => item.id === productId);
    if (item) {
        if (newQuantity <= 0) {
            removeFromCart(productId);
        } else {
            item.quantity = newQuantity;
            saveCart();
        }
    }
}

// Очистка корзины
function clearCart() {
    if (confirm('Вы уверены, что хотите очистить корзину?')) {
        cart = [];
        saveCart();
        showNotification('Корзина очищена');
    }
}

// Получение общей суммы корзины
function getCartTotal() {
    return cart.reduce((total, item) => total + (item.price * item.quantity), 0);
}

// Отображение страницы корзины
function renderCartPage() {
    const cartItemsContainer = document.getElementById('cartItems');
    const emptyCartEl = document.getElementById('emptyCart');
    const cartWithItemsEl = document.getElementById('cartWithItems');
    const cartTotalEl = document.getElementById('cartTotal');

    if (!cartItemsContainer) return;

    if (cart.length === 0) {
        emptyCartEl.classList.remove('hidden');
        cartWithItemsEl.classList.add('hidden');
        return;
    }

    emptyCartEl.classList.add('hidden');
    cartWithItemsEl.classList.remove('hidden');

    // Отрисовка товаров в корзине
    cartItemsContainer.innerHTML = cart.map(item => `
        <div class="cart-item" data-id="${item.id}">
            <img src="${item.image}" alt="${item.name}" class="cart-item-image">
            <div class="cart-item-details">
                <h3 class="cart-item-title">${item.name}</h3>
                <div class="cart-item-price">${item.price.toLocaleString()} ₽</div>
                <div class="cart-item-quantity">
                    <button class="quantity-btn" onclick="updateQuantity(${item.id}, ${item.quantity - 1})" ${item.quantity <= 1 ? 'disabled' : ''}>-</button>
                    <span class="quantity-value">${item.quantity}</span>
                    <button class="quantity-btn" onclick="updateQuantity(${item.id}, ${item.quantity + 1})">+</button>
                </div>
                <div class="cart-item-total">Итого: ${(item.price * item.quantity).toLocaleString()} ₽</div>
            </div>
            <button class="remove-item-btn" onclick="removeFromCart(${item.id})">Удалить</button>
        </div>
    `).join('');

    cartTotalEl.textContent = `${getCartTotal().toLocaleString()} ₽`;
}

// Отображение сводки заказа на странице оформления
function renderOrderSummary() {
    const orderItemsContainer = document.getElementById('orderItems');
    const orderTotalEl = document.getElementById('orderTotal');

    if (!orderItemsContainer) return;

    if (cart.length === 0) {
        // Если корзина пуста, перенаправляем на главную
        window.location.href = 'index.html';
        return;
    }

    orderItemsContainer.innerHTML = cart.map(item => `
        <div class="order-item">
            <span>${item.name} x${item.quantity}</span>
            <span>${(item.price * item.quantity).toLocaleString()} ₽</span>
        </div>
    `).join('');

    orderTotalEl.textContent = `${getCartTotal().toLocaleString()} ₽`;
}

// Обработка оформления заказа
function processOrder(event) {
    event.preventDefault();

    // Получаем данные формы
    const name = document.getElementById('name')?.value;
    const email = document.getElementById('email')?.value;
    const phone = document.getElementById('phone')?.value;
    const address = document.getElementById('address')?.value;

    if (!name || !email || !phone || !address) {
        showNotification('Пожалуйста, заполните все поля', 'error');
        return;
    }

    if (cart.length === 0) {
        showNotification('Корзина пуста', 'error');
        return;
    }

    // Сохраняем информацию о заказе для страницы успеха
    const orderInfo = {
        items: cart,
        total: getCartTotal(),
        customer: { name, email, phone, address },
        date: new Date().toISOString(),
        orderNumber: 'ORD-' + Date.now()
    };

    localStorage.setItem('lastOrder', JSON.stringify(orderInfo));
    
    // Здесь должна быть интеграция с Stripe
    // Пока просто перенаправляем на страницу успеха
    window.location.href = 'success.html';
}

// Отображение информации о заказе на странице успеха
function displayOrderSuccess() {
    const orderInfoEl = document.getElementById('orderInfo');
    if (!orderInfoEl) return;

    const lastOrder = localStorage.getItem('lastOrder');
    if (lastOrder) {
        const order = JSON.parse(lastOrder);
        orderInfoEl.innerHTML = `
            <p><strong>Номер заказа:</strong> ${order.orderNumber}</p>
            <p><strong>Сумма:</strong> ${order.total.toLocaleString()} ₽</p>
            <p><strong>Дата:</strong> ${new Date(order.date).toLocaleString()}</p>
        `;
        
        // Очищаем корзину после успешного заказа
        cart = [];
        saveCart();
        
        // Очищаем информацию о последнем заказе через 5 минут
        setTimeout(() => {
            localStorage.removeItem('lastOrder');
        }, 300000);
    }
}

// Показ уведомлений
function showNotification(message, type = 'success') {
    // Создаем элемент уведомления
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 1rem;
        background-color: ${type === 'success' ? '#27ae60' : '#e74c3c'};
        color: white;
        border-radius: 4px;
        z-index: 1000;
        animation: slideIn 0.3s ease;
    `;

    document.body.appendChild(notification);

    // Удаляем уведомление через 3 секунды
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 3000);
}

// Добавляем стили для анимации уведомлений
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

// Инициализация при загрузке страницы
document.addEventListener('DOMContentLoaded', () => {
    loadCart();
    displayOrderSuccess();
});

// Экспорт функций для глобального доступа
window.addToCart = addToCart;
window.removeFromCart = removeFromCart;
window.updateQuantity = updateQuantity;
window.clearCart = clearCart;
window.processOrder = processOrder;