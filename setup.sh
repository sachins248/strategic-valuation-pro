#!/bin/bash

echo "🚀 Starting Strategic Valuation Pro Setup..."

echo "📦 Setting up Backend..."
cd backend
python3 -m venv venv
source venv/bin/activate
python3 -m pip install -r requirements.txt
echo "✅ Backend dependencies installed."

echo "📦 Setting up Frontend..."
cd ../frontend
npm install
echo "✅ Frontend dependencies installed."

echo "✅ Setup Complete! Run 'uvicorn app.main:app --reload' in /backend and 'npm run dev' in /frontend to start."
