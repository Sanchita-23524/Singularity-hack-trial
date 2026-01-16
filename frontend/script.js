// Configuration
const API_BASE_URL = 'http://localhost:8000';
const REFRESH_INTERVAL = 3600000; // 1 hour

// State
let cachedData = {
    summary: null,
    emails: [],
    events: [],
    messages: [],
    linkedin: []
};

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    loadDashboard();
});

// Setup event listeners
function setupEventListeners() {
    document.getElementById('refreshBtn').addEventListener('click', loadDashboard);
    document.getElementById('settingsBtn').addEventListener('click', () => {
        alert('Settings panel coming soon!');
    });

    // Auto-refresh every hour
    setInterval(loadDashboard, REFRESH_INTERVAL);
}

// Load dashboard data
async function loadDashboard() {
    try {
        showLoading(true);

        // Get configuration
        const config = {
            include_emails: document.getElementById('includeEmails').checked,
            include_calendar: document.getElementById('includeCalendar').checked,
            include_messages: document.getElementById('includeMessages').checked,
            include_linkedin: document.getElementById('includeLinkedIn').checked,
            ai_model: document.getElementById('modelSelect').value
        };

        // Fetch summary
        const summaryResponse = await fetchAPI('/api/summarize', {
            method: 'POST',
            body: JSON.stringify(config)
        });

        if (summaryResponse) {
            cachedData.summary = summaryResponse;
            displaySummary(summaryResponse);
        }

        // Fetch individual data sources in parallel
        const [emails, events, messages, linkedin] = await Promise.all([
            config.include_emails ? fetchAPI('/api/emails') : Promise.resolve(null),
            config.include_calendar ? fetchAPI('/api/calendar') : Promise.resolve(null),
            config.include_messages ? fetchAPI('/api/messages') : Promise.resolve(null),
            config.include_linkedin ? fetchAPI('/api/linkedin') : Promise.resolve(null)
        ]);

        if (emails) {
            cachedData.emails = emails.emails || [];
            displayEmailCount(emails.count || 0);
        }

        if (events) {
            cachedData.events = events.events || [];
            displayEventCount(events.count || 0);
            displayEvents(events.events || []);
        }

        if (messages) {
            cachedData.messages = messages.messages || [];
            displayMessageCount(messages.count || 0);
        }

        if (linkedin) {
            cachedData.linkedin = linkedin.notifications || [];
        }

        showLoading(false);

    } catch (error) {
        console.error('Error loading dashboard:', error);
        showError('Failed to load dashboard. Please try again.');
        showLoading(false);
    }
}

// Display summary
function displaySummary(data) {
    const summaryEl = document.getElementById('summaryText');
    const timeEl = document.getElementById('generatedTime');

    if (data.daily_summary) {
        summaryEl.textContent = data.daily_summary;
    }

    // Display priority tasks
    const tasksContainer = document.getElementById('priorityTasks');
    tasksContainer.innerHTML = '';

    if (data.priority_tasks && data.priority_tasks.length > 0) {
        data.priority_tasks.forEach((task, index) => {
            const taskEl = document.createElement('div');
            taskEl.className = 'task-item medium text-gray-200 cursor-pointer hover:shadow-lg';
            
            // Determine priority
            const priority = determinePriority(index, data.priority_tasks.length);
            taskEl.className = `task-item ${priority} text-gray-200 cursor-pointer hover:shadow-lg`;

            taskEl.innerHTML = `
                <div class="flex items-start gap-3">
                    <input type="checkbox" class="mt-1 cursor-pointer rounded">
                    <div class="flex-1">
                        <p class="font-medium">${task}</p>
                        <p class="text-sm opacity-75 mt-1">Priority: <span class="capitalize">${priority}</span></p>
                    </div>
                </div>
            `;

            taskEl.querySelector('input[type="checkbox"]').addEventListener('change', (e) => {
                if (e.target.checked) {
                    taskEl.style.opacity = '0.6';
                    taskEl.style.textDecoration = 'line-through';
                } else {
                    taskEl.style.opacity = '1';
                    taskEl.style.textDecoration = 'none';
                }
            });

            tasksContainer.appendChild(taskEl);
        });
    } else {
        tasksContainer.innerHTML = '<div class="text-gray-400 text-center py-4">No priority tasks</div>';
    }

    // Update time
    if (data.generated_at) {
        const time = new Date(data.generated_at);
        timeEl.textContent = time.toLocaleTimeString('en-US', {
            hour: '2-digit',
            minute: '2-digit'
        });
    }
}

// Display email count
function displayEmailCount(count) {
    document.getElementById('emailCount').textContent = count;
}

// Display event count
function displayEventCount(count) {
    document.getElementById('eventCount').textContent = count;
}

// Display message count
function displayMessageCount(count) {
    document.getElementById('messageCount').textContent = count;
}

// Display events
function displayEvents(events) {
    const container = document.getElementById('eventsList');
    container.innerHTML = '';

    if (events.length === 0) {
        container.innerHTML = '<div class="text-gray-400 text-center py-8">No events scheduled for today</div>';
        return;
    }

    events.forEach(event => {
        const eventEl = document.createElement('div');
        eventEl.className = 'event-card';

        const startTime = formatTime(event.start || '');
        const endTime = formatTime(event.end || '');

        eventEl.innerHTML = `
            <div class="flex items-start justify-between">
                <div class="flex-1">
                    <h4 class="font-semibold text-white">${event.summary || 'Event'}</h4>
                    <p class="text-sm text-gray-400 mt-1">
                        <i class="fas fa-clock mr-2"></i> ${startTime} - ${endTime}
                    </p>
                    ${event.location ? `<p class="text-sm text-gray-400"><i class="fas fa-map-marker-alt mr-2"></i> ${event.location}</p>` : ''}
                    ${event.attendees ? `<p class="text-sm text-gray-400 mt-1"><i class="fas fa-users mr-2"></i> ${event.attendees} attendees</p>` : ''}
                </div>
                <i class="fas fa-chevron-right text-purple-400 mt-1"></i>
            </div>
        `;

        container.appendChild(eventEl);
    });
}

// Helper functions
function fetchAPI(endpoint, options = {}) {
    const headers = {
        'Content-Type': 'application/json',
        ...options.headers
    };

    return fetch(`${API_BASE_URL}${endpoint}`, {
        ...options,
        headers
    })
    .then(response => {
        if (!response.ok) {
            throw new Error(`API Error: ${response.status}`);
        }
        return response.json();
    })
    .catch(error => {
        console.error('API Error:', error);
        return null;
    });
}

function showLoading(show) {
    const loading = document.getElementById('loadingState');
    const content = document.getElementById('dashboardContent');

    if (show) {
        loading.classList.remove('hidden');
        content.classList.add('hidden');
    } else {
        loading.classList.add('hidden');
        content.classList.remove('hidden');
    }
}

function showError(message) {
    const alertEl = document.createElement('div');
    alertEl.className = 'fixed top-4 right-4 bg-red-600 text-white px-6 py-4 rounded-lg shadow-xl z-50';
    alertEl.textContent = message;
    document.body.appendChild(alertEl);

    setTimeout(() => {
        alertEl.remove();
    }, 5000);
}

function formatTime(dateString) {
    if (!dateString) return 'TBD';

    try {
        const date = new Date(dateString);
        return date.toLocaleTimeString('en-US', {
            hour: 'numeric',
            minute: '2-digit',
            hour12: true
        });
    } catch {
        return dateString;
    }
}

function determinePriority(index, total) {
    const ratio = index / total;
    if (ratio < 0.3) return 'high';
    if (ratio < 0.7) return 'medium';
    return 'low';
}

// Modal functions
function viewEmails() {
    showModal('Unread Emails', cachedData.emails.map(email => `
        <div class="mb-4 pb-4 border-b border-slate-700">
            <p class="font-semibold text-white">${email.subject}</p>
            <p class="text-sm text-gray-400 mt-1">From: ${email.from}</p>
            <p class="text-sm text-gray-500 mt-1">${email.date}</p>
            <p class="text-gray-300 mt-2">${email.body || 'No preview available'}</p>
        </div>
    `).join(''));
}

function viewCalendar() {
    showModal("Today's Events", cachedData.events.map(event => `
        <div class="mb-4 pb-4 border-b border-slate-700">
            <p class="font-semibold text-white">${event.summary}</p>
            <p class="text-sm text-gray-400 mt-1">${formatTime(event.start)} - ${formatTime(event.end)}</p>
            ${event.location ? `<p class="text-sm text-gray-400">${event.location}</p>` : ''}
            ${event.description ? `<p class="text-gray-300 mt-2">${event.description}</p>` : ''}
        </div>
    `).join(''));
}

function viewMessages() {
    showModal('Messages', cachedData.messages.length > 0 ? 
        cachedData.messages.map(msg => `
            <div class="mb-4 pb-4 border-b border-slate-700">
                <p class="font-semibold text-white">${msg.from || 'Unknown'}</p>
                <p class="text-gray-300 mt-2">${msg.body || 'No message content'}</p>
            </div>
        `).join('') : 
        '<p class="text-gray-400">No messages</p>'
    );
}

function showModal(title, content) {
    document.getElementById('modalTitle').textContent = title;
    document.getElementById('modalContent').innerHTML = content;
    document.getElementById('detailModal').classList.remove('hidden');
}

function closeModal() {
    document.getElementById('detailModal').classList.add('hidden');
}

// Close modal on outside click
document.getElementById('detailModal')?.addEventListener('click', (e) => {
    if (e.target === document.getElementById('detailModal')) {
        closeModal();
    }
});
