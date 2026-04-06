document.addEventListener('DOMContentLoaded', () => {
    const inputField = document.getElementById('user-input');
    const sendBtn = document.getElementById('send-btn');
    const chatHistory = document.getElementById('chat-history');
    const chatContainer = document.getElementById('chat-container');
    const welcomeScreen = document.getElementById('welcome-screen');

    // Auto-resize textarea
    inputField.addEventListener('input', function() {
        this.style.height = 'auto';
        this.style.height = (this.scrollHeight) + 'px';
        if (this.value.trim() !== '') {
            sendBtn.classList.add('active');
        } else {
            sendBtn.classList.remove('active');
        }
    });

    // Handle Enter key 
    inputField.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    sendBtn.addEventListener('click', sendMessage);

    async function sendMessage() {
        const query = inputField.value.trim();
        if (!query) return;

        // Hide welcome screen on first message
        if (welcomeScreen.style.display !== 'none') {
            welcomeScreen.style.display = 'none';
        }

        inputField.value = '';
        inputField.style.height = 'auto';
        sendBtn.classList.remove('active');

        appendMessage('user', query);

        const loadingId = 'loading-' + Date.now();
        appendLoading(loadingId);

        try {
            const response = await fetch('http://127.0.0.1:8000/query', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query: query })
            });
            const data = await response.json();

            // Transform Markdown
            let formattedAnswer = data.answer || 'No response generated.';
            formattedAnswer = formattedAnswer
                .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
                .replace(/\*(.*?)\*/g, '<em>$1</em>')
                .replace(/\n\n/g, '</p><p>')
                .replace(/\n/g, '<br/>');
            
            const mainContentHtml = '<p>' + formattedAnswer + '</p>';
            let metadataHTML = '';
            
            const models = data.models || [];
            const subAgents = data.sub_agents || [];
            const sources = data.sources || [];

            if (models.length > 0 || subAgents.length > 0 || sources.length > 0) {
                metadataHTML += '<details class="metadata-details">';
                metadataHTML += '<summary>▶ Developer & Agent Traces</summary>';
                metadataHTML += '<div class="metadata-content">';
                
                if (models.length > 0) {
                    metadataHTML += '<strong>Models Engaged:</strong><ul>';
                    models.forEach(m => {
                        metadataHTML += '<li>' + m + '</li>';
                    });
                    metadataHTML += '</ul>';
                }

                if (subAgents.length > 0) {
                    metadataHTML += '<strong>Sub-Agents Dispatched:</strong><ul>';
                    subAgents.forEach(a => {
                        metadataHTML += '<li>' + a + '</li>';
                    });
                    metadataHTML += '</ul>';
                }

                if (sources.length > 0) {
                    metadataHTML += '<strong>Database Sources Retrieved:</strong><ul>';
                    sources.forEach(s => {
                        metadataHTML += '<li><div class="source-block">' + JSON.stringify(s, null, 2) + '</div></li>';
                    });
                    metadataHTML += '</ul>';
                }

                metadataHTML += '</div></details>';
            }

            removeLoading(loadingId);
            appendMessage('ai', mainContentHtml + metadataHTML, true);

        } catch (error) {
            console.error('Fetch error:', error);
            removeLoading(loadingId);
            appendMessage('ai', '<p style="color: #ef4444;"><strong>Connection Error:</strong> Cannot reach the LLAMP backend. Ensure the FastAPI server is running.</p>', true);
        }
    }

    function appendMessage(role, contentHTML, isRawHtml = false) {
        const msgDiv = document.createElement('div');
        msgDiv.className = role === 'user' ? 'message user-message' : 'message ai-message';

        const iconHtml = role === 'user' ? '<i class="fa-solid fa-user"></i>' : '<i class="fa-solid fa-microchip"></i>';
        const innerContent = isRawHtml ? contentHTML : '<p>' + escapeHTML(contentHTML) + '</p>';

        msgDiv.innerHTML = '<div class="avatar">' + iconHtml + '</div><div class="content">' + innerContent + '</div>';
        
        chatHistory.appendChild(msgDiv);
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }

    function appendLoading(id) {
        const msgDiv = document.createElement('div');
        msgDiv.className = 'message ai-message';
        msgDiv.id = id;
        
        msgDiv.innerHTML = '<div class="avatar"><i class="fa-solid fa-microchip"></i></div><div class="content" style="display: flex; align-items: center; padding-top:6px; color:#6b7280; font-size:0.85rem;">Studying crystal structures <span class="typing-dot"></span><span class="typing-dot"></span><span class="typing-dot"></span></div>';
        
        chatHistory.appendChild(msgDiv);
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }

    function removeLoading(id) {
        const el = document.getElementById(id);
        if (el) el.remove();
    }

    function escapeHTML(str) {
        return str.replace(/</g, "&lt;").replace(/>/g, "&gt;");
    }
});
