// AuthHelper.js - Production-ready authentication helper
class AuthHelper {
    // Auto-detect environment
    static get BASE_URL() {
        // For production on Render
        if (window.location.hostname.includes('netlify.app') || 
            window.location.hostname.includes('vercel.app') ||
            window.location.hostname !== 'localhost' && 
            window.location.hostname !== '127.0.0.1') {
            return 'https://decimeter-backend.onrender.com/api';
        }
        // For local development
        return 'http://localhost:5000/api';
    }
    
    // Check if user is logged in
    static async checkLoginStatus() {
        try {
            const token = localStorage.getItem('authToken');
            if (!token) return false;
            
            const response = await fetch(`${this.BASE_URL}/auth/verify`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${token}`,
                    'Content-Type': 'application/json'
                }
            });
            
            if (response.ok) {
                const data = await response.json();
                if (data.success) {
                    localStorage.setItem('decimeterUser', JSON.stringify(data.user));
                    return true;
                }
            }
            
            // Clear invalid token
            this.clearAuth();
            return false;
            
        } catch (error) {
            console.error('Auth check failed:', error);
            return false;
        }
    }
    
    // Get current user
    static getUser() {
        try {
            const userStr = localStorage.getItem('decimeterUser');
            return userStr ? JSON.parse(userStr) : null;
        } catch {
            return null;
        }
    }
    
    // Login user
    static async login(email, password) {
        try {
            const response = await fetch(`${this.BASE_URL}/auth/login`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ email, password })
            });
            
            const data = await response.json();
            
            if (data.success) {
                // Save token and user data
                localStorage.setItem('authToken', data.token);
                localStorage.setItem('decimeterUser', JSON.stringify(data.user));
                
                // Update UI
                this.updateAuthUI();
                
                return { success: true, user: data.user };
            } else {
                return { success: false, error: data.error };
            }
            
        } catch (error) {
            console.error('Login error:', error);
            return { success: false, error: 'Network error. Please check your connection.' };
        }
    }
    
    // Register user
    static async register(userData) {
        try {
            const response = await fetch(`${this.BASE_URL}/auth/register`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(userData)
            });
            
            const data = await response.json();
            
            if (data.success) {
                // Save token and user data
                localStorage.setItem('authToken', data.token);
                localStorage.setItem('decimeterUser', JSON.stringify(data.user));
                
                // Update UI
                this.updateAuthUI();
                
                return { success: true, user: data.user };
            } else {
                return { success: false, error: data.error };
            }
            
        } catch (error) {
            console.error('Registration error:', error);
            return { success: false, error: 'Network error. Please check your connection.' };
        }
    }
    
    // Logout user
    static logout() {
        this.clearAuth();
        window.location.href = 'index.html';
    }
    
    // Clear authentication data
    static clearAuth() {
        localStorage.removeItem('authToken');
        localStorage.removeItem('decimeterUser');
        this.updateAuthUI();
    }
    
    // Update UI based on auth status
    static updateAuthUI() {
        const user = this.getUser();
        const loginLink = document.getElementById('loginLink');
        const userInfo = document.getElementById('userInfo');
        const userName = document.getElementById('userName');
        
        if (user && loginLink && userInfo && userName) {
            loginLink.style.display = 'none';
            userInfo.style.display = 'flex';
            userName.textContent = user.name || user.email;
        } else if (loginLink && userInfo) {
            loginLink.style.display = 'block';
            userInfo.style.display = 'none';
        }
    }
    
    // Get authorization header
    static getAuthHeader() {
        const token = localStorage.getItem('authToken');
        return token ? { 'Authorization': `Bearer ${token}` } : {};
    }
}

// CartHelper.js - Cart operations helper
class CartHelper {
    // Get cart items
    static async getCart() {
        try {
            const response = await fetch(`${AuthHelper.BASE_URL}/cart/items`, {
                headers: {
                    'Content-Type': 'application/json',
                    ...AuthHelper.getAuthHeader()
                }
            });
            
            if (response.status === 401) {
                // Not logged in
                return { success: false, error: 'Please login to view cart' };
            }
            
            const data = await response.json();
            return data;
            
        } catch (error) {
            console.error('Get cart error:', error);
            return { success: false, error: 'Failed to load cart. Please try again.' };
        }
    }
    
    // Add item to cart
    static async addToCart(productId, quantity = 1, size = 'M', color = 'Black') {
        try {
            const response = await fetch(`${AuthHelper.BASE_URL}/cart/items`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    ...AuthHelper.getAuthHeader()
                },
                body: JSON.stringify({
                    product_id: productId,
                    quantity: quantity,
                    size: size,
                    color: color
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                // Update cart count in UI
                this.updateCartCount(data.total_items);
                return { success: true, message: data.message };
            } else {
                return { success: false, error: data.error };
            }
            
        } catch (error) {
            console.error('Add to cart error:', error);
            return { success: false, error: 'Failed to add item to cart. Please try again.' };
        }
    }
    
    // Remove item from cart
    static async removeCartItem(itemId) {
        try {
            const response = await fetch(`${AuthHelper.BASE_URL}/cart/items/${itemId}`, {
                method: 'DELETE',
                headers: {
                    'Content-Type': 'application/json',
                    ...AuthHelper.getAuthHeader()
                }
            });
            
            const data = await response.json();
            return data;
            
        } catch (error) {
            console.error('Remove cart item error:', error);
            return { success: false, error: 'Failed to remove item. Please try again.' };
        }
    }
    
    // Update cart item quantity
    static async updateCartItem(itemId, quantity) {
        try {
            const response = await fetch(`${AuthHelper.BASE_URL}/cart/items/${itemId}`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                    ...AuthHelper.getAuthHeader()
                },
                body: JSON.stringify({ quantity: quantity })
            });
            
            const data = await response.json();
            return data;
            
        } catch (error) {
            console.error('Update cart item error:', error);
            return { success: false, error: 'Failed to update item. Please try again.' };
        }
    }
    
    // Get cart count
    static async getCartCount() {
        try {
            const response = await fetch(`${AuthHelper.BASE_URL}/cart/count`, {
                headers: {
                    'Content-Type': 'application/json',
                    ...AuthHelper.getAuthHeader()
                }
            });
            
            if (response.status === 401) {
                // Not logged in
                return { success: false, count: 0 };
            }
            
            const data = await response.json();
            return data;
            
        } catch (error) {
            console.error('Get cart count error:', error);
            return { success: false, count: 0 };
        }
    }
    
    // Update cart count in UI
    static async updateCartCount(count = null) {
        const cartCountElements = document.querySelectorAll('.cart-count');
        
        if (count === null) {
            const result = await this.getCartCount();
            count = result.success ? result.count : 0;
        }
        
        cartCountElements.forEach(element => {
            element.textContent = count;
        });
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', async function() {
    // Check auth status
    await AuthHelper.checkLoginStatus();
    AuthHelper.updateAuthUI();
    
    // Update cart count
    await CartHelper.updateCartCount();
    
    // Show API status
    try {
        const response = await fetch(`${AuthHelper.BASE_URL}/health`);
        if (response.ok) {
            console.log('✅ Backend API is connected');
        }
    } catch (error) {
        console.warn('⚠️ Backend API is not available');
    }
});