#!/usr/bin/env python3
"""
Simple web UI for Secure Scuttlebutt (go-ssb)
Single-file version with embedded HTML
"""

import subprocess
import json
import re
from datetime import datetime
from flask import Flask, request, jsonify
from collections import defaultdict

app = Flask(__name__)

# Embedded HTML template
HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SSB Web UI</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: #f5f5f5;
            color: #333;
        }
        
        .container {
            display: flex;
            height: 100vh;
        }
        
        .sidebar {
            width: 300px;
            background: #2c3e50;
            color: white;
            overflow-y: auto;
            display: flex;
            flex-direction: column;
        }
        
        .profile {
            padding: 20px;
            background: #34495e;
            border-bottom: 1px solid #2c3e50;
        }
        
        .profile h2 {
            font-size: 14px;
            margin-bottom: 8px;
            color: #95a5a6;
            text-transform: uppercase;
        }
        
        .profile .feed-id {
            font-size: 12px;
            word-break: break-all;
            color: #ecf0f1;
            font-family: monospace;
        }
        
        .contacts {
            flex: 1;
            overflow-y: auto;
        }
        
        .contacts h3 {
            padding: 15px 20px;
            font-size: 14px;
            color: #95a5a6;
            text-transform: uppercase;
        }
        
        .contact-item {
            padding: 12px 20px;
            border-bottom: 1px solid rgba(255,255,255,0.1);
            cursor: pointer;
            transition: background 0.2s;
        }
        
        .contact-item:hover {
            background: rgba(255,255,255,0.05);
        }
        
        .contact-item.active {
            background: rgba(52, 152, 219, 0.3);
            border-left: 3px solid #3498db;
        }
        
        .contact-name {
            font-size: 14px;
            color: #ecf0f1;
            margin-bottom: 4px;
            font-weight: 500;
        }
        
        .contact-id {
            font-size: 13px;
            font-family: monospace;
            color: #ecf0f1;
            margin-bottom: 4px;
        }
        
        .contact-count {
            font-size: 12px;
            color: #95a5a6;
        }
        
        .main {
            flex: 1;
            display: flex;
            flex-direction: column;
            background: white;
        }
        
        .header {
            padding: 20px;
            background: white;
            border-bottom: 2px solid #ecf0f1;
        }
        
        .header h1 {
            font-size: 24px;
            margin-bottom: 15px;
        }
        
        .actions {
            display: flex;
            gap: 10px;
            margin-bottom: 10px;
        }
        
        .actions button {
            padding: 8px 16px;
            background: #3498db;
            color: white;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-size: 14px;
        }
        
        .actions button:hover {
            background: #2980b9;
        }
        
        .refresh-btn {
            background: #95a5a6 !important;
        }
        
        .refresh-btn:hover {
            background: #7f8c8d !important;
        }
        
        .post-form {
            margin-top: 15px;
        }
        
        .post-form textarea {
            width: 100%;
            padding: 12px;
            border: 1px solid #ddd;
            border-radius: 4px;
            font-family: inherit;
            font-size: 14px;
            resize: vertical;
            min-height: 80px;
        }
        
        .post-form button {
            margin-top: 10px;
            padding: 10px 20px;
            background: #27ae60;
            color: white;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-size: 14px;
        }
        
        .post-form button:hover {
            background: #229954;
        }
        
        .feed {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
        }
        
        .feed-item {
            background: white;
            border: 1px solid #ecf0f1;
            border-radius: 8px;
            padding: 16px;
            margin-bottom: 16px;
        }
        
        .feed-header {
            display: flex;
            justify-content: space-between;
            margin-bottom: 12px;
            padding-bottom: 8px;
            border-bottom: 1px solid #f5f5f5;
        }
        
        .feed-author {
            font-size: 12px;
            font-family: monospace;
            color: #3498db;
            font-weight: 500;
        }
        
        .feed-author.me {
            color: #27ae60;
        }
        
        .feed-time {
            font-size: 12px;
            color: #95a5a6;
        }
        
        .feed-content {
            font-size: 14px;
            line-height: 1.6;
            color: #333;
            white-space: pre-wrap;
        }
        
        .feed-images {
            margin-top: 12px;
        }
        
        .feed-image-ref {
            display: inline-block;
            padding: 6px 12px;
            background: #ecf0f1;
            border-radius: 4px;
            font-size: 12px;
            font-family: monospace;
            color: #7f8c8d;
            margin-right: 8px;
            margin-bottom: 8px;
        }
        
        .feed-type {
            display: inline-block;
            margin-top: 8px;
            padding: 4px 8px;
            background: #ecf0f1;
            color: #7f8c8d;
            font-size: 11px;
            border-radius: 3px;
            text-transform: uppercase;
        }
        
        .loading {
            text-align: center;
            padding: 40px;
            color: #95a5a6;
        }
        
        .error {
            background: #e74c3c;
            color: white;
            padding: 12px 20px;
            margin: 10px 20px;
            border-radius: 4px;
        }
        
        .success {
            background: #27ae60;
            color: white;
            padding: 12px 20px;
            margin: 10px 20px;
            border-radius: 4px;
        }
        
        .modal {
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: rgba(0,0,0,0.5);
            z-index: 1000;
        }
        
        .modal.active {
            display: flex;
            align-items: center;
            justify-content: center;
        }
        
        .modal-content {
            background: white;
            padding: 30px;
            border-radius: 8px;
            max-width: 500px;
            width: 90%;
        }
        
        .modal-content h2 {
            margin-bottom: 20px;
        }
        
        .modal-content input {
            width: 100%;
            padding: 10px;
            margin-bottom: 15px;
            border: 1px solid #ddd;
            border-radius: 4px;
            font-size: 14px;
        }
        
        .modal-buttons {
            display: flex;
            gap: 10px;
            justify-content: flex-end;
        }
        
        .modal-buttons button {
            padding: 10px 20px;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-size: 14px;
        }
        
        .btn-cancel {
            background: #95a5a6;
            color: white;
        }
        
        .btn-submit {
            background: #3498db;
            color: white;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="sidebar">
            <div class="profile">
                <h2>Your Profile</h2>
                <div class="feed-id" id="myFeedId">Loading...</div>
            </div>
            <div class="contacts">
                <h3>Contacts</h3>
                <div id="contactsList">
                    <div class="loading">Loading contacts...</div>
                </div>
            </div>
        </div>
        
        <div class="main">
            <div class="header">
                <h1>SSB Feed</h1>
                <div id="filterStatus" style="display: none; margin-bottom: 10px; padding: 8px; background: #ecf0f1; border-radius: 4px; font-size: 14px;">
                    Showing messages from: <strong id="filterAuthor"></strong>
                    <button onclick="clearFilter()" style="margin-left: 10px; padding: 4px 12px; background: #95a5a6; color: white; border: none; border-radius: 3px; cursor: pointer;">Show All</button>
                </div>
                <div class="actions">
                    <button onclick="refreshFeed()" class="refresh-btn">Refresh Feed</button>
                    <button onclick="showConnectModal()">Connect to Peer</button>
                    <button onclick="showFollowModal()">Follow Contact</button>
                </div>
                <div class="post-form">
                    <textarea id="postText" placeholder="Write a message..."></textarea>
                    <button onclick="publishPost()">Publish</button>
                </div>
            </div>
            
            <div class="feed" id="feed">
                <div class="loading">Loading feed...</div>
            </div>
        </div>
    </div>
    
    <!-- Connect Modal -->
    <div class="modal" id="connectModal">
        <div class="modal-content">
            <h2>Connect to Peer</h2>
            <input type="text" id="connectAddress" placeholder="net:[IPV6]:8008~shs:BASE64KEY">
            <div class="modal-buttons">
                <button class="btn-cancel" onclick="closeModal('connectModal')">Cancel</button>
                <button class="btn-submit" onclick="connectPeer()">Connect</button>
            </div>
        </div>
    </div>
    
    <!-- Follow Modal -->
    <div class="modal" id="followModal">
        <div class="modal-content">
            <h2>Follow Contact</h2>
            <input type="text" id="followFeedId" placeholder="@BASE64KEY...=.ed25519">
            <div class="modal-buttons">
                <button class="btn-cancel" onclick="closeModal('followModal')">Cancel</button>
                <button class="btn-submit" onclick="followContact()">Follow</button>
            </div>
        </div>
    </div>
    
    <script>
        let myFeedId = '';
        let currentFilter = null;  // null = all, or a specific author ID
        
        async function loadProfile() {
            try {
                const response = await fetch('/api/whoami');
                const data = await response.json();
                myFeedId = data.id;
                document.getElementById('myFeedId').textContent = data.id;
            } catch (error) {
                console.error('Failed to load profile:', error);
                document.getElementById('myFeedId').textContent = 'Error loading profile';
            }
        }
        
        async function loadContacts() {
            try {
                const response = await fetch('/api/contacts');
                const contacts = await response.json();
                
                const contactsList = document.getElementById('contactsList');
                
                if (contacts.length === 0) {
                    contactsList.innerHTML = '<div class="loading">No contacts yet</div>';
                    return;
                }
                
                contactsList.innerHTML = contacts.map(contact => {
                    const activeClass = currentFilter === contact.id ? 'active' : '';
                    return `
                        <div class="contact-item ${activeClass}" onclick="filterByAuthor('${contact.id}')">
                            <div class="contact-name">${escapeHtml(contact.display_name)}</div>
                            <div class="contact-id">${contact.short_id}</div>
                            <div class="contact-count">${contact.count} messages</div>
                        </div>
                    `;
                }).join('');
            } catch (error) {
                console.error('Failed to load contacts:', error);
                document.getElementById('contactsList').innerHTML = 
                    '<div class="loading">Error loading contacts</div>';
            }
        }
        
        async function loadFeed(authorId = null) {
            try {
                const url = authorId ? `/api/author/${encodeURIComponent(authorId)}` : '/api/feed';
                const response = await fetch(url);
                const entries = await response.json();
                
                const feed = document.getElementById('feed');
                
                if (entries.length === 0) {
                    feed.innerHTML = '<div class="loading">No messages yet</div>';
                    return;
                }
                
                feed.innerHTML = entries.map(entry => {
                    const isMe = entry.author === myFeedId;
                    const authorClass = isMe ? 'me' : '';
                    const authorDisplay = isMe ? 'You' : entry.author.substring(0, 20) + '...';
                    
                    let imagesHtml = '';
                    if (entry.images && entry.images.length > 0) {
                        imagesHtml = '<div class="feed-images">' + 
                            entry.images.map(img => 
                                `<span class="feed-image-ref" title="${escapeHtml(img.name || 'image')}">🖼️ ${escapeHtml(img.name || 'image')}</span>`
                            ).join('') + 
                            '</div>';
                    }
                    
                    return `
                        <div class="feed-item">
                            <div class="feed-header">
                                <span class="feed-author ${authorClass}">${authorDisplay}</span>
                                <span class="feed-time">${entry.time}</span>
                            </div>
                            <div class="feed-content">${escapeHtml(entry.text)}</div>
                            ${imagesHtml}
                            <span class="feed-type">${entry.type}</span>
                        </div>
                    `;
                }).join('');
            } catch (error) {
                console.error('Failed to load feed:', error);
                document.getElementById('feed').innerHTML = 
                    '<div class="loading">Error loading feed</div>';
            }
        }
        
        async function publishPost() {
            const text = document.getElementById('postText').value;
            
            if (!text.trim()) {
                showMessage('Please enter a message', 'error');
                return;
            }
            
            try {
                const response = await fetch('/api/post', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ text })
                });
                
                const result = await response.json();
                
                if (response.ok) {
                    showMessage('Message posted successfully!', 'success');
                    document.getElementById('postText').value = '';
                    setTimeout(() => refreshFeed(), 1000);
                } else {
                    showMessage(result.error || 'Failed to post message', 'error');
                }
            } catch (error) {
                showMessage('Error posting message', 'error');
            }
        }
        
        async function connectPeer() {
            const address = document.getElementById('connectAddress').value;
            
            if (!address.trim()) {
                showMessage('Please enter an address', 'error');
                return;
            }
            
            try {
                const response = await fetch('/api/connect', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ address })
                });
                
                const result = await response.json();
                
                if (response.ok) {
                    showMessage('Connected successfully!', 'success');
                    closeModal('connectModal');
                    document.getElementById('connectAddress').value = '';
                } else {
                    showMessage(result.error || 'Failed to connect', 'error');
                }
            } catch (error) {
                showMessage('Error connecting to peer', 'error');
            }
        }
        
        async function followContact() {
            const feedId = document.getElementById('followFeedId').value;
            
            if (!feedId.trim()) {
                showMessage('Please enter a feed ID', 'error');
                return;
            }
            
            try {
                const response = await fetch('/api/follow', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ feed_id: feedId })
                });
                
                const result = await response.json();
                
                if (response.ok) {
                    showMessage('Following contact!', 'success');
                    closeModal('followModal');
                    document.getElementById('followFeedId').value = '';
                } else {
                    showMessage(result.error || 'Failed to follow', 'error');
                }
            } catch (error) {
                showMessage('Error following contact', 'error');
            }
        }
        
        function filterByAuthor(authorId) {
            if (currentFilter === authorId) {
                // Clicking same author again - show all
                clearFilter();
            } else {
                currentFilter = authorId;
                loadFeed(authorId);
                loadContacts();  // Update to show active state
                
                // Show filter status
                document.getElementById('filterStatus').style.display = 'block';
                document.getElementById('filterAuthor').textContent = authorId.substring(0, 30) + '...';
            }
        }
        
        function clearFilter() {
            currentFilter = null;
            loadFeed();
            loadContacts();
            document.getElementById('filterStatus').style.display = 'none';
        }
        
        function refreshFeed() {
            loadFeed(currentFilter);
            loadContacts();
        }
        
        function showConnectModal() {
            document.getElementById('connectModal').classList.add('active');
        }
        
        function showFollowModal() {
            document.getElementById('followModal').classList.add('active');
        }
        
        function closeModal(modalId) {
            document.getElementById(modalId).classList.remove('active');
        }
        
        function showMessage(text, type) {
            const msg = document.createElement('div');
            msg.className = type;
            msg.textContent = text;
            document.querySelector('.header').appendChild(msg);
            setTimeout(() => msg.remove(), 3000);
        }
        
        function escapeHtml(text) {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }
        
        // Load data on page load
        window.addEventListener('DOMContentLoaded', () => {
            loadProfile();
            loadFeed();
            loadContacts();
            
            // Auto-refresh every 30 seconds
            setInterval(() => {
                loadFeed(currentFilter);
                loadContacts();
            }, 30000);
        });
        
        // Close modals when clicking outside
        window.addEventListener('click', (e) => {
            if (e.target.classList.contains('modal')) {
                e.target.classList.remove('active');
            }
        });
    </script>
</body>
</html>'''

def run_sbotcli(args):
    """Execute sbotcli command and return output"""
    try:
        cmd = ['sbotcli'] + args
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return result.stdout, result.stderr, result.returncode
    except subprocess.TimeoutExpired:
        return "", "Command timeout", 1
    except Exception as e:
        return "", str(e), 1

def get_whoami():
    """Get current user's feed ID"""
    stdout, stderr, code = run_sbotcli(['call', 'whoami'])
    if code == 0 and stdout:
        try:
            data = json.loads(stdout)
            return data.get('id', '')
        except:
            # Try to extract with regex
            match = re.search(r'"id":\s*"(@[^"]+)"', stdout)
            if match:
                return match.group(1)
    return ""

def get_log(limit=100):
    """Get SSB log entries"""
    stdout, stderr, code = run_sbotcli(['log'])
    if code != 0:
        return []
    
    # Better JSON parsing - handle both single-line and multi-line entries
    entries = []
    buffer = ""
    brace_count = 0
    
    for char in stdout:
        if char == '{':
            if brace_count == 0:
                buffer = '{'
            else:
                buffer += char
            brace_count += 1
        elif char == '}':
            buffer += char
            brace_count -= 1
            if brace_count == 0:
                try:
                    entry = json.loads(buffer)
                    entries.append(entry)
                except:
                    pass
                buffer = ""
        elif brace_count > 0:
            buffer += char
    
    return entries[-limit:] if entries else []

def parse_feed_entry(entry):
    """Parse a feed entry into displayable format"""
    try:
        author = entry.get('value', {}).get('author', entry.get('author', 'unknown'))
        content = entry.get('value', {}).get('content', entry.get('content', {}))
        timestamp = entry.get('value', {}).get('timestamp', entry.get('timestamp', 0))
        
        # Convert timestamp (milliseconds) to readable format
        dt = datetime.fromtimestamp(timestamp / 1000.0)
        time_str = dt.strftime('%Y-%m-%d %H:%M:%S')
        
        msg_type = content.get('type', 'unknown')
        text = ''
        
        # Handle different message types
        if msg_type == 'post':
            text = content.get('text', '')
            # Check if it's a reply
            if content.get('root'):
                text = f"↳ {text}"
        
        elif msg_type == 'contact':
            contact_id = content.get('contact', '')[:20] + '...'
            if content.get('following'):
                text = f"Started following {contact_id}"
            elif content.get('blocking'):
                text = f"Blocked {contact_id}"
            else:
                text = f"Unfollowed {contact_id}"
        
        elif msg_type == 'about':
            about_id = content.get('about', '')
            name = content.get('name', '')
            description = content.get('description', '')
            if about_id == author:
                # Self-description
                if name:
                    text = f"Set name to: {name}"
                if description:
                    text += f"\n{description}" if text else f"Set description: {description}"
            else:
                text = f"About {about_id[:20]}..."
                if name:
                    text += f" - Name: {name}"
        
        elif msg_type == 'vote':
            vote_link = content.get('vote', {}).get('link', '')[:30] + '...'
            vote_value = content.get('vote', {}).get('value', 0)
            expression = content.get('vote', {}).get('expression', 'Vote')
            if vote_value > 0:
                text = f"👍 {expression} on {vote_link}"
            else:
                text = f"👎 Removed vote on {vote_link}"
        
        elif msg_type == 'pub':
            pub_addr = content.get('address', {})
            host = pub_addr.get('host', '')
            port = pub_addr.get('port', 8008)
            text = f"Published pub: {host}:{port}"
        
        else:
            text = f"({msg_type} message)"
        
        # Handle mentions (images, etc)
        mentions = content.get('mentions', [])
        images = [m for m in mentions if m.get('type', '').startswith('image/')]
        
        return {
            'author': author,
            'time': time_str,
            'timestamp': timestamp,
            'type': msg_type,
            'text': text,
            'images': images,
            'raw': content
        }
    except Exception as e:
        return None

def get_contacts_summary(entries):
    """Extract contacts and their message counts"""
    contacts = defaultdict(lambda: {'count': 0, 'name': None})
    my_id = get_whoami()
    
    # First pass: collect names from 'about' messages
    for entry in entries:
        content = entry.get('value', {}).get('content', entry.get('content', {}))
        if content.get('type') == 'about':
            about_id = content.get('about', '')
            name = content.get('name', '')
            if name and about_id:
                contacts[about_id]['name'] = name
    
    # Second pass: count messages per author
    for entry in entries:
        author = entry.get('value', {}).get('author', entry.get('author', ''))
        if author and author != my_id:
            contacts[author]['count'] += 1
    
    return dict(contacts)

@app.route('/')
def index():
    """Main page"""
    return HTML_TEMPLATE

@app.route('/api/whoami')
def api_whoami():
    """Get current user info"""
    feed_id = get_whoami()
    return jsonify({
        'id': feed_id,
        'short_id': feed_id[:20] + '...' if len(feed_id) > 20 else feed_id
    })

@app.route('/api/feed')
def api_feed():
    """Get feed entries"""
    limit = int(request.args.get('limit', 100))
    entries = get_log(limit)
    
    parsed_entries = []
    for entry in reversed(entries):  # Newest first
        parsed = parse_feed_entry(entry)
        if parsed:
            parsed_entries.append(parsed)
    
    return jsonify(parsed_entries)

@app.route('/api/contacts')
def api_contacts():
    """Get contacts summary"""
    entries = get_log(500)  # More entries to catch more about messages
    contacts = get_contacts_summary(entries)
    
    # Sort by message count
    sorted_contacts = [
        {
            'id': feed_id,
            'count': data['count'],
            'name': data['name'],
            'short_id': feed_id[:20] + '...',
            'display_name': data['name'] if data['name'] else feed_id[:20] + '...'
        }
        for feed_id, data in sorted(contacts.items(), key=lambda x: x[1]['count'], reverse=True)
    ]
    
    return jsonify(sorted_contacts)

@app.route('/api/post', methods=['POST'])
def api_post():
    """Publish a new post"""
    data = request.json
    text = data.get('text', '').strip()
    
    if not text:
        return jsonify({'error': 'Empty message'}), 400
    
    stdout, stderr, code = run_sbotcli(['publish', 'post', text])
    
    if code == 0:
        return jsonify({'success': True, 'message': 'Posted successfully'})
    else:
        return jsonify({'error': stderr or 'Failed to post'}), 500

@app.route('/api/follow', methods=['POST'])
def api_follow():
    """Follow a contact"""
    data = request.json
    feed_id = data.get('feed_id', '').strip()
    
    if not feed_id:
        return jsonify({'error': 'No feed ID provided'}), 400
    
    stdout, stderr, code = run_sbotcli(['publish', 'contact', '--following', feed_id])
    
    if code == 0:
        return jsonify({'success': True, 'message': f'Following {feed_id}'})
    else:
        return jsonify({'error': stderr or 'Failed to follow'}), 500

@app.route('/api/connect', methods=['POST'])
def api_connect():
    """Connect to a peer"""
    data = request.json
    multiserver_addr = data.get('address', '').strip()
    
    if not multiserver_addr:
        return jsonify({'error': 'No address provided'}), 400
    
    stdout, stderr, code = run_sbotcli(['connect', multiserver_addr])
    
    if code == 0:
        return jsonify({'success': True, 'message': 'Connected successfully'})
    else:
        return jsonify({'error': stderr or 'Failed to connect'}), 500

@app.route('/api/author/<author_id>')
def api_author_feed(author_id):
    """Get messages from a specific author"""
    entries = get_log(500)
    
    author_entries = []
    for entry in reversed(entries):
        author = entry.get('value', {}).get('author', entry.get('author', ''))
        if author == author_id:
            parsed = parse_feed_entry(entry)
            if parsed:
                author_entries.append(parsed)
    
    return jsonify(author_entries)

if __name__ == '__main__':
    print("Starting SSB Web UI (single-file version)...")
    print("Open http://localhost:8080 in your browser")
    app.run(host='127.0.0.1', port=8080, debug=True)
