// Chatbot Logic
document.addEventListener('DOMContentLoaded', function() {
    const chatbotToggle = document.getElementById('chatbot-toggle');
    const chatbotWidget = document.getElementById('chatbot-widget');
    const closeChat = document.getElementById('close-chat');
    const sendChat = document.getElementById('send-chat');
    const chatInput = document.getElementById('chat-input');
    const messagesContainer = document.getElementById('chatbot-messages');

    // Toggle Widget
    chatbotToggle.addEventListener('click', () => {
        chatbotWidget.style.display = 'flex';
        chatbotToggle.style.display = 'none';
    });

    closeChat.addEventListener('click', () => {
        chatbotWidget.style.display = 'none';
        chatbotToggle.style.display = 'block';
    });

    // Send Message
    async function sendMessage() {
        const message = chatInput.value.trim();
        if (!message) return;

        // Add user message
        addMessage(message, 'user-message');
        chatInput.value = '';

        // Call API
        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message: message })
            });
            const data = await response.json();
            
            // Add bot response
            addMessage(data.reply, 'bot-message');
        } catch (error) {
            addMessage("Sorry, I'm having trouble connecting.", 'bot-message');
        }
    }

    sendChat.addEventListener('click', sendMessage);
    chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendMessage();
    });

    function addMessage(text, className) {
        const div = document.createElement('div');
        div.classList.add('message', className);
        div.textContent = text;
        messagesContainer.appendChild(div);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }
    
    // Auth State Management (Simple)
    const token = localStorage.getItem('access_token');
    const user = JSON.parse(localStorage.getItem('user'));
    const navLinks = document.getElementById('nav-links');
    const logoutBtn = document.getElementById('logout-btn');
    
    if (token && user) {
        // Logged in
        let dashboardLink = '';
        if (user.role === 'farmer') dashboardLink = '/farmer/dashboard.html';
        else if (user.role === 'restaurant') dashboardLink = '/restaurant/dashboard.html';
        else if (user.role === 'admin') dashboardLink = '/admin/dashboard.html';
        
        navLinks.innerHTML = `
            <li class="nav-item"><a class="nav-link" href="${dashboardLink}">Dashboard</a></li>
            <li class="nav-item"><span class="nav-link">Hello, ${user.username}</span></li>
        `;
        logoutBtn.style.display = 'block';
        
        logoutBtn.addEventListener('click', () => {
            localStorage.removeItem('access_token');
            localStorage.removeItem('user');
            window.location.href = '/login.html';
        });
    }
});
