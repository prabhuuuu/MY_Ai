
let thread = null;

const chat = document.querySelector('#chat');
const events = document.querySelector('#events');
const approval = document.querySelector('#approval');

// Display a message in the chat
function bubble(text, cls) {
    const d = document.createElement('div');
    d.className = 'bubble ' + cls;
    d.textContent = text;

    chat.append(d);
    chat.scrollTop = chat.scrollHeight;
}

// Send a POST request
async function post(url, data) {
    const r = await fetch(url, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(data)
    });

    const j = await r.json();

    if (!r.ok) {
        throw Error(
            typeof j.detail === 'string'
                ? j.detail
                : 'Request failed'
        );
    }

    return j;
}

// Refresh agent events
async function refresh() {
    if (!thread) return;

    const r = await fetch(
        '/api/events/' + encodeURIComponent(thread)
    );

    const rows = await r.json();

    events.replaceChildren();

    rows.forEach(x => {
        const d = document.createElement('div');
        d.className = 'event';

        const b = document.createElement('b');
        b.textContent = x.kind;

        const s = document.createElement('small');
        s.textContent = JSON.stringify(x.detail);

        d.append(b, s);
        events.append(d);
    });
}

// Render the agent response
function render(x) {
    thread = x.thread_id;

    if (x.status === 'approval_required') {
        approval.classList.remove('hidden');

        document.querySelector('#approvalText').textContent =
            'Order ' + x.approval.order_id +
            ' · $' + x.approval.amount +
            ' · ' + x.approval.reason;

        bubble(
            'A human reviewer must approve this refund.',
            'ai'
        );

    } else {
        approval.classList.add('hidden');
        bubble(x.answer, 'ai');
    }

    refresh();
}

// Handle chat form submission
document.querySelector('#form').addEventListener(
    'submit',
    async e => {
        e.preventDefault();

        const input = document.querySelector('#question');
        const q = input.value.trim();

        if (!q) return;

        input.value = '';
        bubble(q, 'user');

        try {
            const response = await post('/api/chat', {
                question: q,
                thread_id: thread
            });

            render(response);

        } catch (err) {
            bubble('Error: ' + err.message, 'ai');
        }
    }
);

// Handle human approval or rejection
async function decide(approved) {
    try {
        const r = await fetch('/api/approve', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                thread_id: thread,
                approved: approved
            })
        });

        const data = await r.json();

        if (!r.ok) {
            throw Error(data.detail || 'Approval failed');
        }

        render(data);

    } catch (err) {
        bubble('Error: ' + err.message, 'ai');
    }
}

// Approval button
document.querySelector('#yes').onclick = () => {
    decide(true);
};

// Rejection button
document.querySelector('#no').onclick = () => {
    decide(false);
};

// Start a new case
document.querySelector('#new').onclick = () => {
    thread = null;

    approval.classList.add('hidden');
    chat.replaceChildren();

    events.textContent = 'Agent events will appear here.';

    bubble(
        'New case started. Enter an order number.',
        'ai'
    );
};
