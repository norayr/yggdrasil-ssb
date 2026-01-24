#!/usr/bin/env python3
"""
Simple web UI for Secure Scuttlebutt (go-ssb)
Single-file version with embedded HTML
"""

import subprocess
import json
import re
from datetime import datetime
from flask import Flask, request, jsonify, Response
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

        /* Highlight the post you jumped to via #anchor */
        .feed-item:target {
            outline: 2px solid #3498db;
            box-shadow: 0 0 0 4px rgba(52, 152, 219, 0.15);
            scroll-margin-top: 12px;
        }

        .reply-links {
            font-size: 12px;
            color: #7f8c8d;
            margin-top: 6px;
        }

        .reply-links a {
            color: #3498db;
            text-decoration: none;
            font-family: monospace;
        }

        .reply-links a:hover {
            text-decoration: underline;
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
        
        .feed-files {
            margin-top: 12px;
        }
        
        .feed-file-ref {
            display: inline-block;
            padding: 6px 12px;
            background: #e8f4f8;
            border-radius: 4px;
            font-size: 12px;
            font-family: monospace;
            color: #2980b9;
            margin-right: 8px;
            margin-bottom: 8px;
        }
        
        .feed-actions {
            margin-top: 12px;
            padding-top: 8px;
            border-top: 1px solid #f5f5f5;
            display: flex;
            gap: 10px;
        }
        
        .like-btn {
            padding: 4px 12px;
            background: #fff;
            border: 1px solid #95a5a6;
            color: #7f8c8d;
            border-radius: 4px;
            cursor: pointer;
            font-size: 12px;
            transition: all 0.2s;
        }
        
        .like-btn:hover {
            background: #ecf0f1;
            border-color: #7f8c8d;
        }
        
        .like-btn.liked {
            background: #e3f2fd;
            border-color: #2196f3;
            color: #1976d2;
        }
        
        .like-btn.liked:hover {
            background: #bbdefb;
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
                    <input type="text" id="postRecps" placeholder="Private recipients (optional): @...=.ed25519 @...=.ed25519" style="width:100%; margin-top:10px; padding:10px; border:1px solid #ddd; border-radius:4px; font-size:14px; font-family: inherit;" />
                    <div id="replyBanner" style="display:none; margin-top:10px; padding:8px; background:#fff3cd; border:1px solid #ffeeba; border-radius:4px; font-size:13px;">
                        Replying to <span id="replyTarget" style="font-family:monospace;"></span>
                        <button onclick="clearReply()" style="margin-left:10px; padding:4px 10px; background:#95a5a6; color:white; border:none; border-radius:3px; cursor:pointer;">Cancel reply</button>
                    </div>
                    <div style="margin-top: 10px; display: flex; gap: 10px; align-items: center;">
                        <input type="file" id="fileInput" style="flex: 1;">
                        <button onclick="publishPost()">Publish</button>
                    </div>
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
        let replyRoot = null;
        let replyBranch = null;
        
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


                // Build an index so replies can link to (and preview) their parent posts.
                const byKey = {};
                entries.forEach(e => {
                    if (e && e.key) {
                        byKey[e.key] = snippetForText(e.text || '');
                    }
                });
                
                const feed = document.getElementById('feed');
                
                if (entries.length === 0) {
                    feed.innerHTML = '<div class="loading">No messages yet</div>';
                    return;
                }
                
                feed.innerHTML = entries.map(entry => {
                    const isMe = entry.author === myFeedId;
                    const authorClass = isMe ? 'me' : '';
                    const authorDisplay = isMe ? 'You' : entry.author.substring(0, 20) + '...';


                    const msgKey = entry.key || '';
                    const domId = domIdForMsgKey(msgKey);

                    let replyLinks = '';
                    if (entry.root || entry.branch) {
                        const rootKey = entry.root || '';
                        const branchKey = entry.branch || '';
                        const rootId = rootKey ? domIdForMsgKey(rootKey) : '';
                        const branchId = branchKey ? domIdForMsgKey(branchKey) : '';

                        const rootPreview = rootKey && byKey[rootKey] ? byKey[rootKey] : '';
                        const branchPreview = branchKey && byKey[branchKey] ? byKey[branchKey] : '';

                        const rootLink = rootKey
                            ? `<a href="#${rootId}" title="${escapeHtml(rootKey)}">root</a>${rootPreview ? ` <span style="color:#7f8c8d;">“${escapeHtml(rootPreview)}”</span>` : ''}`
                            : '';

                        const branchLink = branchKey
                            ? `<a href="#${branchId}" title="${escapeHtml(branchKey)}">reply-to</a>${branchPreview ? ` <span style="color:#7f8c8d;">“${escapeHtml(branchPreview)}”</span>` : ''}`
                            : '';

                        if (rootKey && branchKey && rootKey === branchKey) {
                            replyLinks = `<div class="reply-links">↳ ${rootLink}</div>`;
                        } else {
                            const sep = (rootLink && branchLink) ? ' · ' : '';
                            replyLinks = `<div class="reply-links">↳ ${rootLink}${sep}${branchLink}</div>`;
                        }
                    }
                    
                    let imagesHtml = '';
                    if (entry.images && entry.images.length > 0) {
                        imagesHtml = '<div class="feed-images">' +
                            entry.images.map(img => {
                                const ref = img.link || '';
                                const mime = img.type || 'application/octet-stream';
                                const name = img.name || 'image';
                                const src = `/blob?ref=${encodeURIComponent(ref)}&type=${encodeURIComponent(mime)}`;
                                return `
                                    <div style="margin-bottom: 10px;">
                                        <div style="font-size:12px; font-family:monospace; color:#7f8c8d; margin-bottom:6px;">
                                            🖼️ ${escapeHtml(name)}
                                        </div>
                                        <img
                                            src="${src}"
                                            alt="${escapeHtml(name)}"
                                            style="max-width: 520px; width: 100%; height: auto; border-radius: 6px; border: 1px solid #ecf0f1;"
                                            onerror="onImageError(this, '${escapeHtml(ref)}', '${escapeHtml(mime)}', '${escapeHtml(name)}')"
                                        />
                                    </div>
                                `;
                            }).join('') +
                            '</div>';
                    }
                    
                    let filesHtml = '';
                    if (entry.files && entry.files.length > 0) {
                        filesHtml = '<div class="feed-files">' + 
                            entry.files.map(file => 
                                `<span class="feed-file-ref" title="${escapeHtml(file.name || 'file')}">📎 ${escapeHtml(file.name || 'file')}</span>`
                            ).join('') + 
                            '</div>';
                    }
                    
                    let actionsHtml = '';
                    if (entry.type === 'post' && entry.key) {
                        const likes = entry.likes || {count: 0, user_liked: false};
                        const likeText = likes.user_liked ? '💙 Unlike' : '🤍 Like';
                        const likeClass = likes.user_liked ? 'like-btn liked' : 'like-btn';
                        const likeCountText = likes.count > 0 ? ` (${likes.count})` : '';

                        const rootKey = entry.root || entry.key;
                        
                        actionsHtml = `<div class="feed-actions">
                            <button class="${likeClass}" onclick="likePost('${entry.key}', ${likes.user_liked})">${likeText}${likeCountText}</button>
                            <button class="like-btn" onclick="startReply('${rootKey}', '${entry.key}')">↩ Reply</button>
                            <button class="like-btn" onclick="dmAuthor('${entry.author}')">✉ DM</button>
                        </div>`;
                    }
                    
                    return `
                        <div class="feed-item" id="${domId}">
                            <div class="feed-header">
                                <span class="feed-author ${authorClass}">${authorDisplay}</span>
                                <span class="feed-time">${entry.time}</span>
                            </div>
                            ${replyLinks}
                            <div class="feed-content">${escapeHtml(entry.text)}</div>
                            ${imagesHtml}
                            ${filesHtml}
                            <span class="feed-type">${entry.type}</span>
                            ${actionsHtml}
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
            const recpsRaw = document.getElementById('postRecps').value;
            const fileInput = document.getElementById('fileInput');
            const file = fileInput.files[0];

            const recps = recpsRaw
                .split(/\\s+/)
                .map(s => s.trim())
                .filter(s => s.length > 0);
            
            // If there's a file, use the file upload endpoint
            if (file) {
                const formData = new FormData();
                formData.append('file', file);
                formData.append('text', text);
                    if (recps.length > 0) formData.append('recps', JSON.stringify(recps));
                    if (replyRoot) formData.append('root', replyRoot);
                    if (replyBranch) formData.append('branch', replyBranch);
                
                try {
                    const response = await fetch('/api/post-with-file', {
                        method: 'POST',
                        body: formData
                    });
                    
                    const result = await response.json();
                    
                    if (response.ok) {
                        showMessage('Post with file published!', 'success');
                        document.getElementById('postText').value = '';
                        document.getElementById('postRecps').value = '';
                        clearReply();
                        fileInput.value = '';
                        setTimeout(() => refreshFeed(), 1000);
                    } else {
                        showMessage(result.error || 'Failed to post', 'error');
                    }
                } catch (error) {
                    showMessage('Error posting with file', 'error');
                }
            } else {
                // No file, just post text
                if (!text.trim()) {
                    showMessage('Please enter a message', 'error');
                    return;
                }
                
                try {
                    const response = await fetch('/api/post', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ text, recps, root: replyRoot, branch: replyBranch })
                    });
                    
                    const result = await response.json();
                    
                    if (response.ok) {
                        showMessage('Message posted successfully!', 'success');
                        document.getElementById('postText').value = '';
                        document.getElementById('postRecps').value = '';
                        clearReply();
                        setTimeout(() => refreshFeed(), 1000);
                    } else {
                        showMessage(result.error || 'Failed to post message', 'error');
                    }
                } catch (error) {
                    showMessage('Error posting message', 'error');
                }
            }
        }

        function startReply(rootKey, branchKey) {
            replyRoot = rootKey;
            replyBranch = branchKey;
            document.getElementById('replyTarget').textContent = branchKey;
            document.getElementById('replyBanner').style.display = 'block';
            // small UX: focus input
            document.getElementById('postText').focus();
        }

        function clearReply() {
            replyRoot = null;
            replyBranch = null;
            document.getElementById('replyBanner').style.display = 'none';
            document.getElementById('replyTarget').textContent = '';
        }

        function dmAuthor(authorId) {
            document.getElementById('postRecps').value = authorId;
            clearReply();
            document.getElementById('postText').focus();
        }
        
        async function likePost(messageKey, isLiked) {
            if (!messageKey) {
                showMessage('Cannot like: message key not available', 'error');
                return;
            }
            
            try {
                const response = await fetch('/api/like', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ 
                        message_id: messageKey,
                        unlike: isLiked  // If already liked, send unlike
                    })
                });
                
                const result = await response.json();
                
                if (response.ok) {
                    showMessage(result.message || (isLiked ? 'Unliked!' : 'Liked!'), 'success');
                    // Reload feed to show updated like status
                    loadFeed();
                } else {
                    showMessage(result.error || 'Failed to like', 'error');
                }
            } catch (error) {
                showMessage('Error liking post', 'error');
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

        // Convert an SSB message key like %...=.sha256 into a safe DOM id.
        function domIdForMsgKey(key) {
            return 'msg_' + String(key || '').replace(/[^a-zA-Z0-9_-]/g, '_');
        }

        function snippetForText(t) {
            t = String(t || '');
            // remove the "reply arrow" prefix we display
            t = t.replace(/^↳\s*/, '');
            // keep it short
            if (t.length > 80) t = t.slice(0, 80) + '…';
            return t;
        }


        function onImageError(imgEl, ref, mime, name) {
            const wrapper = document.createElement('div');
            wrapper.style.padding = '10px';
            wrapper.style.border = '1px dashed #ccc';
            wrapper.style.borderRadius = '6px';
            wrapper.style.background = '#fafafa';
            wrapper.innerHTML = `
                <div style="font-size:12px; color:#7f8c8d; margin-bottom:8px;">
                    Missing blob: <span style="font-family:monospace;">${ref}</span>
                </div>
                <button style="padding:6px 10px; border:none; border-radius:4px; cursor:pointer; background:#3498db; color:white;"
                        onclick="fetchBlobAndRetry(this, '${ref}', '${mime}')">
                    Fetch blob from peers
                </button>
            `;
            imgEl.replaceWith(wrapper);
        }

        async function fetchBlobAndRetry(btnEl, ref, mime) {
            btnEl.disabled = true;
            btnEl.textContent = 'Requesting...';

            try {
                const response = await fetch('/api/blob-want', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ ref })
                });
                const data = await response.json();

                if (!response.ok) {
                    btnEl.textContent = 'Fetch failed';
                    showMessage(data.error || 'Failed to request blob', 'error');
                    return;
                }

                btnEl.textContent = 'Requested! Retrying...';
                setTimeout(() => {
                    refreshFeed();
                }, 1500);
            } catch (e) {
                btnEl.textContent = 'Fetch error';
                showMessage('Error requesting blob', 'error');
            }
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


# --- Blob serving (images/files) -------------------------------------------

BLOB_REF_RE = re.compile(r'^&[A-Za-z0-9+/=]+\.sha256$')

def run_sbotcli_bytes(args, timeout=45):
    """Execute sbotcli command and return raw bytes on stdout."""
    try:
        cmd = ['sbotcli'] + args
        result = subprocess.run(cmd, capture_output=True, timeout=timeout)
        return result.stdout, result.stderr, result.returncode
    except subprocess.TimeoutExpired:
        return b"", b"Command timeout", 1
    except Exception as e:
        return b"", str(e).encode('utf-8', 'replace'), 1

@app.route('/blob')
def serve_blob():
    """Serve an SSB blob to the browser: /blob?ref=&...sha256&type=image/png"""
    ref = (request.args.get('ref') or '').strip()
    mime = (request.args.get('type') or '').strip() or 'application/octet-stream'

    if not BLOB_REF_RE.match(ref):
        return Response("Invalid blob ref\n", status=400, mimetype="text/plain")

    # Keep MIME sane (avoid weird header injection)
    if not re.match(r'^[a-zA-Z0-9][a-zA-Z0-9!#$&^_.+-]*/[a-zA-Z0-9][a-zA-Z0-9!#$&^_.+-]*$', mime):
        mime = 'application/octet-stream'

    out, err, code = run_sbotcli_bytes(['blobs', 'get', ref], timeout=45)
    if code != 0 or not out:
        msg = (err or b"blob not available").decode('utf-8', 'replace')
        return Response(msg + "\n", status=404, mimetype="text/plain")

    return Response(out, mimetype=mime)

@app.route('/api/blob-want', methods=['POST'])
def api_blob_want():
    """Ask sbot to fetch a blob from peers (best-effort)."""
    data = request.json or {}
    ref = (data.get('ref') or '').strip()

    if not BLOB_REF_RE.match(ref):
        return jsonify({'error': 'Invalid blob ref'}), 400

    stdout, stderr, code = run_sbotcli(['blobs', 'want', ref])

    if code == 0:
        return jsonify({'success': True, 'message': 'Requested blob from peers'})
    else:
        return jsonify({'error': (stderr or stdout or 'Failed to request blob')}), 500

# --------------------------------------------------------------------------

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
    """Get SSB log entries - returns list of (key, entry) tuples"""
    stdout, stderr, code = run_sbotcli(['log'])
    if code != 0:
        return []
    
    # Parse entries line by line - each line should be a complete JSON object
    # Format is typically: key<space>value or just the value object
    entries = []
    
    for line in stdout.strip().split('\n'):
        if not line.strip():
            continue
        try:
            # Try to parse as JSON directly
            entry = json.loads(line)
            entries.append(entry)
        except:
            # If that fails, try to extract JSON object
            # Handle both single-line and multi-line by using brace counting
            pass
    
    # If line-based didn't work, use brace counting method
    if not entries:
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
        import hashlib
        import base64
        
        # Compute SSB message key
        # The key is SHA256 hash of the canonical JSON of the ENTIRE message
        # Canonical = sorted keys, no whitespace, specific encoding
        try:
            # SSB uses very specific JSON canonicalization
            canonical = json.dumps(entry, separators=(',', ':'), sort_keys=True, ensure_ascii=False)
            hash_bytes = hashlib.sha256(canonical.encode('utf-8')).digest()
            # SSB format: % + base64(hash) + .sha256
            key = '%' + base64.standard_b64encode(hash_bytes).decode('ascii') + '.sha256'
        except Exception as e:
            # Fallback identifier if hash computation fails
            sequence = entry.get('sequence', 0)
            author = entry.get('author', '')[:15]
            key = f"msg{sequence}:{author}"
            print(f"Warning: Could not compute message key for seq {sequence}: {e}")
        
        author = entry.get('value', {}).get('author', entry.get('author', 'unknown'))
        content = entry.get('value', {}).get('content', entry.get('content', {}))
        timestamp = entry.get('value', {}).get('timestamp', entry.get('timestamp', 0))
        
        # Convert timestamp (milliseconds) to readable format
        dt = datetime.fromtimestamp(timestamp / 1000.0)
        time_str = dt.strftime('%Y-%m-%d %H:%M:%S')
        
        # Public messages have dict content. Private messages are boxed and stored as a string ending in `.box`.
        if isinstance(content, str) and content.endswith('.box'):
            msg_type = 'post'
            text = '🔒 (private message: encrypted .box)'
        else:
            msg_type = content.get('type', 'unknown') if isinstance(content, dict) else 'unknown'
            text = ''

        root = None
        branch = None
        
        # Handle different message types
        if msg_type == 'post' and isinstance(content, dict):
            text = content.get('text', '')
            root = content.get('root')
            branch = content.get('branch')
            # Check if it's a reply
            if root:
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
        
        elif msg_type == 'tag':
            tagged = content.get('tagged', False)
            tag_msg = content.get('message', '')[:30]
            if tagged:
                text = f"Tagged message: {tag_msg}..."
            else:
                text = f"Tag metadata"
        
        else:
            text = f"({msg_type} message)"
        
        # Handle mentions (images, etc)
        mentions = content.get('mentions', []) if isinstance(content, dict) else []
        images = [m for m in mentions if m.get('type', '').startswith('image/')]
        files = [m for m in mentions if not m.get('type', '').startswith('image/')]
        
        return {
            'key': key,
            'author': author,
            'time': time_str,
            'timestamp': timestamp,
            'type': msg_type,
            'text': text,
            'root': root,
            'branch': branch,
            'images': images,
            'files': files,
            'raw': content
        }
    except Exception as e:
        print(f"Error parsing entry: {e}")
        return None

def get_contacts_summary(entries):
    """Extract contacts and their message counts"""
    contacts = defaultdict(lambda: {'count': 0, 'name': None})
    my_id = get_whoami()
    
    # First pass: collect names from 'about' messages
    for entry in entries:
        content = entry.get('value', {}).get('content', entry.get('content', {}))
        # Private messages arrive as boxed strings ("...==.box"), not dicts.
        if not isinstance(content, dict):
            continue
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
    """Get feed entries with like information"""
    limit = int(request.args.get('limit', 100))
    entries = get_log(limit)
    my_id = get_whoami()
    
    # First pass: collect all votes
    votes_by_message = {}  # message_key -> {author: value}
    
    for entry in entries:
        parsed = parse_feed_entry(entry)
        if parsed and parsed['type'] == 'vote':
            vote_link = entry.get('value', {}).get('content', entry.get('content', {})).get('vote', {}).get('link', '')
            vote_value = entry.get('value', {}).get('content', entry.get('content', {})).get('vote', {}).get('value', 0)
            vote_author = parsed['author']
            
            if vote_link:
                if vote_link not in votes_by_message:
                    votes_by_message[vote_link] = {}
                votes_by_message[vote_link][vote_author] = vote_value
    
    # Second pass: build feed with like info, excluding vote messages
    parsed_entries = []
    for entry in reversed(entries):  # Newest first
        parsed = parse_feed_entry(entry)
        if parsed and parsed['type'] != 'vote':  # Don't show vote messages separately
            msg_key = parsed['key']
            
            # Add like information
            likes = votes_by_message.get(msg_key, {})
            like_count = sum(1 for v in likes.values() if v > 0)
            user_liked = likes.get(my_id, 0) > 0
            
            parsed['likes'] = {
                'count': like_count,
                'user_liked': user_liked
            }
            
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
    data = request.json or {}
    text = (data.get('text') or '').strip()
    root = (data.get('root') or '').strip()
    branch = (data.get('branch') or '').strip()
    recps = data.get('recps') or []
    
    if not text:
        return jsonify({'error': 'Empty message'}), 400
    
    args = ['publish', 'post']
    if root:
        args += ['--root', root]
    if branch:
        args += ['--branch', branch]

    # private message recipients: multiple --recps flags
    FEED_RE = re.compile(r'^@[A-Za-z0-9+/=]+\.ed25519$')
    if isinstance(recps, list):
        for r in recps:
            r = (r or '').strip()
            if not r:
                continue
            if not FEED_RE.match(r):
                return jsonify({'error': f'Invalid recipient: {r}'}), 400
            args += ['--recps', r]

    args.append(text)

    stdout, stderr, code = run_sbotcli(args)
    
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
    """Get messages from a specific author with like information"""
    entries = get_log(500)
    my_id = get_whoami()
    
    # First pass: collect all votes
    votes_by_message = {}
    for entry in entries:
        parsed = parse_feed_entry(entry)
        if parsed and parsed['type'] == 'vote':
            vote_link = entry.get('value', {}).get('content', entry.get('content', {})).get('vote', {}).get('link', '')
            vote_value = entry.get('value', {}).get('content', entry.get('content', {})).get('vote', {}).get('value', 0)
            vote_author = parsed['author']
            
            if vote_link:
                if vote_link not in votes_by_message:
                    votes_by_message[vote_link] = {}
                votes_by_message[vote_link][vote_author] = vote_value
    
    # Second pass: filter by author and add like info
    author_entries = []
    for entry in reversed(entries):
        author = entry.get('value', {}).get('author', entry.get('author', ''))
        if author == author_id:
            parsed = parse_feed_entry(entry)
            if parsed and parsed['type'] != 'vote':
                msg_key = parsed['key']
                
                # Add like information
                likes = votes_by_message.get(msg_key, {})
                like_count = sum(1 for v in likes.values() if v > 0)
                user_liked = likes.get(my_id, 0) > 0
                
                parsed['likes'] = {
                    'count': like_count,
                    'user_liked': user_liked
                }
                
                author_entries.append(parsed)
    
    return jsonify(author_entries)

@app.route('/api/like', methods=['POST'])
def api_like():
    """Like or unlike a message"""
    data = request.json
    message_id = data.get('message_id', '').strip()
    unlike = data.get('unlike', False)  # True to unlike
    
    if not message_id:
        return jsonify({'error': 'No message ID provided'}), 400
    
    # Create vote message
    # value: 1 for like, 0 for unlike
    vote_content = {
        "type": "vote",
        "vote": {
            "link": message_id,
            "value": 0 if unlike else 1,
            "expression": "Like"
        }
    }
    
    try:
        # Use stdin to pass JSON to sbotcli
        import subprocess
        process = subprocess.Popen(
            ['sbotcli', 'publish', 'raw'],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        vote_json = json.dumps(vote_content)
        try:
            stdout, stderr = process.communicate(input=vote_json, timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            return jsonify({'error': 'Timeout publishing vote'}), 500
        
        code = process.returncode
        
        if code == 0:
            action = 'Unliked' if unlike else 'Liked'
            return jsonify({'success': True, 'message': f'{action}!'})
        else:
            error_msg = stderr or stdout or 'Failed to publish vote'
            print(f"Like error (code {code}): {error_msg}")  # Log for debugging
            return jsonify({'error': error_msg}), 500
            
    except Exception as e:
        print(f"Like exception: {str(e)}")  # Log for debugging
        return jsonify({'error': str(e)}), 500

@app.route('/api/post-with-file', methods=['POST'])
def api_post_with_file():
    """Publish a post with an attached file (blob)"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    text = (request.form.get('text') or '').strip()
    root = (request.form.get('root') or '').strip()
    branch = (request.form.get('branch') or '').strip()
    recps_raw = request.form.get('recps')  # JSON array from client
    recps = []
    try:
        if recps_raw:
            recps = json.loads(recps_raw)
    except Exception:
        recps = []
    
    if not file.filename:
        return jsonify({'error': 'No file selected'}), 400
    
    # Save file temporarily
    import tempfile
    import os
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        file.save(tmp.name)
        tmp_path = tmp.name
    
    try:
        # Try Method 1: Add blob using file path
        import subprocess
        process = subprocess.Popen(
            ['sbotcli', 'blobs', 'add', tmp_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        try:
            stdout, stderr = process.communicate(timeout=30)  # Longer timeout for files
        except subprocess.TimeoutExpired:
            process.kill()
            return jsonify({'error': 'Timeout uploading blob'}), 500
        
        code = process.returncode
        
        # If method 1 failed, try method 2: stdin
        if code != 0:
            print(f"Method 1 (file path) failed, trying method 2 (stdin)")
            print(f"Method 1 stderr: {stderr}")
            
            # Try reading file and sending via stdin
            with open(tmp_path, 'rb') as f:
                file_content = f.read()
            
            process = subprocess.Popen(
                ['sbotcli', 'blobs', 'add'],  # No file path
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            try:
                stdout, stderr = process.communicate(input=file_content, timeout=30)
                stdout = stdout.decode('utf-8') if isinstance(stdout, bytes) else stdout
                stderr = stderr.decode('utf-8') if isinstance(stderr, bytes) else stderr
            except subprocess.TimeoutExpired:
                process.kill()
                return jsonify({'error': 'Timeout uploading blob (method 2)'}), 500
            
            code = process.returncode
        
        if code != 0:
            error_msg = stderr or stdout or 'Failed to add blob'
            print(f"Blob add error: {error_msg}")
            return jsonify({'error': 'Failed to add blob: ' + error_msg}), 500
        
        # Debug: print full output
        print(f"Blob add stdout: {repr(stdout)}")
        print(f"Blob add stderr: {repr(stderr)}")
        
        # Extract blob reference from output
        # sbotcli outputs structured logging: blobs.add="&HASH=.sha256"
        blob_ref = None
        
        # Check both stdout and stderr
        for output in [stdout, stderr]:
            if not output:
                continue
            
            # Method 1: Look for blobs.add="..." pattern (structured logging)
            import re
            match = re.search(r'blobs\.add="(&[A-Za-z0-9+/=]+\.sha256)"', output)
            if match:
                blob_ref = match.group(1)
                print(f"Found blob ref via structured logging: {blob_ref}")
                break
            
            # Method 2: Look for standalone blob reference
            match = re.search(r'(&[A-Za-z0-9+/=]+\.sha256)', output)
            if match:
                blob_ref = match.group(1)
                print(f"Found blob ref via pattern: {blob_ref}")
                break
        
        if not blob_ref or not blob_ref.startswith('&'):
            print(f"Invalid blob ref extracted: {repr(blob_ref)}")
            print(f"Full stdout was: {repr(stdout)}")
            return jsonify({'error': 'Invalid blob reference - could not extract from sbotcli output'}), 500
        
        # Determine file type with better MIME type detection
        filename = file.filename
        mime_type = file.content_type or 'application/octet-stream'
        
        # Try to get better MIME type from filename
        import mimetypes
        guessed_type, _ = mimetypes.guess_type(filename)
        if guessed_type:
            mime_type = guessed_type
        
        print(f"File: {filename}, MIME type: {mime_type}")
        
        # Create post with mention
        post_content = {
            "type": "post",
            "text": text or filename,
            "mentions": [
                {
                    "link": blob_ref,
                    "name": filename,
                    "type": mime_type
                }
            ]
        }

        # Replies (classic tangles)
        if root:
            post_content["root"] = root
        if branch:
            post_content["branch"] = branch

        # Private posts: adding `recps` triggers boxing in SSB stacks
        if recps_raw:
            try:
                recps = json.loads(recps_raw)
                if isinstance(recps, list):
                    FEED_RE = re.compile(r'^@[A-Za-z0-9+/=]+\.ed25519$')
                    cleaned = []
                    for r in recps:
                        r = (r or '').strip()
                        if r and FEED_RE.match(r):
                            cleaned.append(r)
                    if cleaned:
                        post_content["recps"] = cleaned
            except Exception:
                pass

        # (root/branch already set above; recps handled via recps_raw)
        
        # Publish using stdin
        process = subprocess.Popen(
            ['sbotcli', 'publish', 'raw'],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        try:
            stdout, stderr = process.communicate(input=json.dumps(post_content), timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            return jsonify({'error': 'Timeout publishing post'}), 500
        
        code = process.returncode
        
        if code == 0:
            return jsonify({'success': True, 'message': 'Posted with file!', 'blob_ref': blob_ref})
        else:
            error_msg = stderr or stdout or 'Failed to publish'
            print(f"Post with file error: {error_msg}")
            return jsonify({'error': 'Failed to publish: ' + error_msg}), 500
            
    finally:
        # Clean up temp file
        try:
            os.unlink(tmp_path)
        except:
            pass

if __name__ == '__main__':
    print("Starting SSB Web UI (single-file version)...")
    print("Open http://localhost:8080 in your browser")
    app.run(host='127.0.0.1', port=8080, debug=True)
