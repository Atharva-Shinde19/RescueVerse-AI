
# 🚨 RescueVerse AI
### AI-Powered Disaster Response & Rescue Management Platform

<p align="center">
  <img src="https://img.shields.io/badge/AI-Powered-blue?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Python-FastAPI-green?style=for-the-badge&logo=fastapi" />
  <img src="https://img.shields.io/badge/React-Frontend-61DAFB?style=for-the-badge&logo=react" />
  <img src="https://img.shields.io/badge/YOLO11-Object%20Detection-purple?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Database-PostgreSQL-blue?style=for-the-badge&logo=postgresql" />
</p>

---

## 🌍 Overview

**RescueVerse AI** is an AI-powered disaster response and rescue management platform designed to support emergency response teams, particularly the National Disaster Response Force (NDRF), in disaster situations.

The platform leverages Artificial Intelligence and Computer Vision to analyze images, detect important objects, and assist rescue teams in understanding disaster environments.

It provides a centralized interface for managing rescue missions, analyzing uploaded images, and generating mission-related information to support faster and more informed emergency response operations.

Our goal is to bridge the gap between AI technology and real-world disaster management.

## 🎯 Problem Statement

During natural disasters and emergency situations, rescue teams face several challenges:

- Identifying people and important objects in disaster-affected areas.
- Analyzing visual information from affected locations.
- Managing multiple rescue missions efficiently.
- Accessing relevant information during time-critical operations.
- Coordinating rescue activities and maintaining mission reports.

Traditional approaches can involve significant manual effort and delays.

**RescueVerse AI aims to address these challenges through an intelligent, AI-assisted rescue management system.**

## 💡 Key Features

### 🤖 AI-Based Object Detection
- Powered by YOLO11n (You Only Look Once).
- Detects objects from uploaded images.
- Helps analyze visual information from disaster-affected environments.
- Displays detection results for further assessment.

### 🚑 Mission Management
- Dedicated Active Mission interface.
- Centralized mission-related information.
- Organized rescue operation workflow.

### 📊 Mission Reports
- Dedicated mission reporting interface.
- Structured presentation of mission information.
- Supports documentation and monitoring of rescue activities.

### 🎙️ Voice & Text Assistance
- Supports voice-based and text-based instructions.
- Designed to make interaction more accessible during emergency operations.

### 🖥️ Interactive Dashboard
- Modern React-based interface.
- Dedicated sections for:
  - Home
  - Active Mission
  - Mission Report
  - About
  - Support

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| React.js | Frontend development |
| Python | Backend development |
| FastAPI | REST API development |
| YOLO11n | AI-powered object detection |
| Ultralytics | Computer vision framework |
| PostgreSQL | Database management |
| HTML5 & CSS3 | UI structure and styling |
| JavaScript | Frontend functionality |

## 🏗️ System Architecture

```text
             RESCUEVERSE AI
                    |
          +---------+---------+
          |                   |
     React.js UI          User Input
          |                   |
          +---------+---------+
                    |
               FastAPI
               Backend
                    |
          +---------+---------+
          |                   |
     YOLO11n Model       PostgreSQL
          |                   |
    Object Detection     Data Storage
          |                   |
          +---------+---------+
                    |
             Detection Results
                    |
             Dashboard & Reports
```

## ⚙️ How It Works

1. **Access the Platform:** Users interact with the RescueVerse AI dashboard.
2. **Upload an Image:** Users provide an image for AI-based visual analysis.
3. **AI Processing:** The FastAPI backend processes the request and utilizes the YOLO11n model for object detection.
4. **View Results:** Detected objects and relevant information are displayed on the dashboard.
5. **Manage Missions:** Users can access active mission information and mission reports.

## 📂 Project Structure

```text
RescueVerse-AI/
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── assets/
│   │   └── App.jsx
│   └── package.json
│
├── backend/
│   ├── main.py
│   ├── models/
│   ├── routes/
│   ├── services/
│   └── requirements.txt
│
├── README.md
└── .gitignore
```

*Note: The structure above is illustrative. Adjust it to match the actual repository.*

## 🚀 Installation & Setup

### Prerequisites

Make sure you have installed:

- Python 3.10+
- Node.js and npm
- PostgreSQL
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/RescueVerse-AI.git

cd RescueVerse-AI
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the environment:

**Windows:**
```bash
venv\Scripts\activate
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the FastAPI server:

```bash
uvicorn main:app --reload
```

Backend API documentation:

```text
http://127.0.0.1:8000/docs
```

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Open the local frontend URL displayed in your terminal.

## 🔮 Future Enhancements

- Real-time disaster monitoring and image analysis.
- Integration with drone-based image feeds.
- Geolocation-based rescue coordination.
- AI-based disaster severity assessment.
- Intelligent rescue prioritization.
- Integration with emergency response systems.
- Advanced mission analytics and reporting.
- Multilingual voice assistance.

## 🌟 Project Vision

RescueVerse AI envisions a smarter and more efficient disaster response ecosystem where Artificial Intelligence assists rescue teams in making informed decisions, analyzing disaster environments, and coordinating emergency operations.

**Technology can save time. The right technology can help save lives.**

## 👨‍💻 Team & Contributors

Developed as an AI-powered disaster management and rescue coordination project.

**Project:** RescueVerse AI

**Domain:** Artificial Intelligence | Computer Vision | Disaster Management

**AI Model:** YOLO11n

**Backend:** Python & FastAPI

**Frontend:** React.js

**Database:** PostgreSQL

---

<p align="center">
  <b>🚨 RescueVerse AI — Intelligent Technology for Smarter Disaster Response.</b>
</p>
