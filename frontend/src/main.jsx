import React from 'react'
import { createRoot } from 'react-dom/client'
import App from './App-complete.jsx'
import './styles.css'

console.log('Budget Management System - Frontend Initialized');

// Simple health check
async function checkBackendHealth() {
  try {
    const response = await fetch('/api/health');
    const data = await response.json();
    console.log('Backend Health:', data);
    return data;
  } catch (error) {
    console.log('Backend not available yet:', error.message);
    return null;
  }
}

// Initialize React app
const container = document.getElementById('app');
const root = createRoot(container);

// Render the app
root.render(<App />);

// Check backend health
checkBackendHealth();

export { checkBackendHealth };
