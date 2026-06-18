# Health Prediction Application

A complete Health Prediction Application using Python, Streamlit, SQLite, and Hugging Face's Free Inference API. This application stores patient blood test information and predicts possible health risks using the power of open-source AI.

## Features

- **Dashboard**: View high-level statistics like total patients, high glucose counts, and recent records.
- **Add Patient**: Save new patient records and automatically generate AI-based health risk remarks.
- **View Patients**: Explore all saved records in a searchable, sortable table. Export data to CSV.
- **Manage Records**: Edit existing patient data (which regenerates the AI analysis) or delete records with confirmation.
- **Fallback Logic**: Reliable rule-based logic in case the Hugging Face API is unavailable.
- **Responsive Layout**: Designed with Streamlit for a smooth and intuitive UI.

## Tech Stack

- Python
- Streamlit
- SQLite
- Pandas
- Hugging Face Inference API
- python-dotenv

## Installation Steps

1. **Clone the repository:**
   ```bash
   git clone <repository_url>
   cd health_prediction_app
   ```

2. **Create a virtual environment (optional but recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install the dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

Execute the following command to start the Streamlit server:
```bash
streamlit run app.py
```

The application will open in your default browser, typically at `http://localhost:8501`.
