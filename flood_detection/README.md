# Flood Detection

A Flask dashboard that estimates flood risk for a Tamil Nadu location using current weather data and a trained machine-learning model.

## Requirements

- Python 3.10 or newer
- An OpenWeather API key

## Setup

Clone the repository and open its directory:

```powershell
git clone https://github.com/mohanavel63/Flood_detection.git
cd Flood_detection
```

Create a virtual environment and install the Python dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Set your OpenWeather API key for the current PowerShell session:

```powershell
$env:OPENWEATHER_API_KEY = "your-api-key"
```

Start the dashboard:

```powershell
python app.py
```

Open <http://127.0.0.1:5000> in your browser.

## Train the model

The trained model and encoders are included in `model/`. To retrain them using `dataset.csv`, install the listed dependencies and run:

```powershell
python train_model.py
```

Keep API keys and other credentials out of source control. The `.gitignore` excludes local environment files.
