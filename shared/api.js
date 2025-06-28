// shared/api.js

const API_BASE = process.env.REACT_APP_API_BASE || 'http://localhost:5000';

export async function predictFraud(data) {
  const res = await fetch(`${API_BASE}/api/predict/fraud`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  });
  return res.json();
}

export async function predictIntrusion(data) {
  const res = await fetch(`${API_BASE}/api/predict/intrusion`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  });
  return res.json();
}

export async function scanVulnerability(data) {
  const res = await fetch(`${API_BASE}/api/scan/vulnerability`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  });
  return res.json();
}

export async function getBlockchain() {
  const res = await fetch(`${API_BASE}/api/blockchain/chain`);
  return res.json();
} 