# Trident AI ✨

Trident AI is a comprehensive data analysis, preprocessing, and visualization platform. It features a modernized, glassmorphism-inspired **Streamlit frontend** and a robust **Node.js backend**. The application is designed to help users upload, analyze, and visualize structured (CSV) and unstructured (PDF, Images) data seamlessly.

## Features
- **Data Visualization (`Trident Visual Studio`)**: Generate custom interactive charts (Bar, Pie, Line, Scatter) using your uploaded CSV datasets.
- **Machine Learning Data Preprocessing Engine**: Automatically cleans data, handles missing values, removes duplicates, scales numbers, and neutralizes outliers.
- **Unstructured Data Parsing**: Capable of reading text from PDF documents and displaying uploaded images.
- **Persistent Sessions & Authentication**: User login/signup capabilities with data and chat history stored securely in MongoDB.
- **Pin Insights**: Save and pin critical interactions or model insights to your sidebar for easy access later.

## Architecture
- **Frontend**: Python 3.x with Streamlit, Plotly, and Pandas.
- **Backend Storage**: Node.js (Express/Multer) handles large file uploads and routing.
- **Database**: MongoDB handles user authentication, session data, and chat states.

---

## Prerequisites

Before running this project, ensure you have the following installed on your machine:
- [Python 3.8+](https://www.python.org/downloads/)
- [Node.js](https://nodejs.org/en/)
- [MongoDB](https://www.mongodb.com/try/download/community) (Running locally on default port `27017`)

---

## Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/trident-ai.git
cd trident-ai
```

### 2. Frontend Setup (Streamlit/Python)
Open a terminal and navigate to the project root directory.

*Create and activate a virtual environment (Optional but Recommended):*
```bash
# On Windows
python -m venv .venv
.\.venv\Scripts\activate

# On Mac/Linux
python -m venv .venv
source .venv/bin/activate
```

*Install dependencies:*
```bash
pip install -r trident-frontend/requirements.txt
```

### 3. Backend Setup (Node.js)
Open a **new** terminal and navigate to the backend folder:
```bash
cd trident-backend
npm install
```

---

## Running the Application

You will need to run the frontend, the backend, and MongoDB simultaneously. 

1. **Start MongoDB**: Make sure your local MongoDB instance is running.
2. **Start the Node.js Backend**:
   ```bash
   cd trident-backend
   node server.js
   ```
3. **Start the Streamlit Frontend**:
   ```bash
   # From the root directory
   streamlit run trident-frontend/app.py
   ```

The application will automatically open in your default browser (usually at `http://localhost:8501`).

---

## Tech Stack
* **Python** | **Streamlit** | **Pandas** | **Plotly** (Frontend & Data Science)
* **Node.js** | **Express** (API & Internal File Management)
* **MongoDB** | **PyMongo** (NoSQL Database)
