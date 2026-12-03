# Stage de recherche 

## Description
This project aims to process and visualise data from the ASIt (Atlas Syntaxique d'Italie).  
These data are from https://nakala.fr/10.34847/nkl.0e7c4aq7 and were published by Mr Diego PESCARINI.
The user is able to interact directly with the data (changing types, removing ) and to choose a type of visualisation.

## Requirements

Make sure you have installed:

- Python 3.13 or higher
- Git

## Installation

### 1. Clone the repository

``` 
git clone https://github.com/elodie-rebaudi/stage-recherche.git
cd stage-recherche 
```

### 2. Create a virtual environment

``` 
python -m venv .venv
```

Activate it:

**Windows (Git Bash) :**
```
source .venv/Scripts/activate
```

**Windows (Powershell) :**
```
.venv\Scripts\Activate.ps1
```

**Linux / macOS :**
```
source .venv/bin/activate
```

### 3. Install dependencies

``` 
pip install -r requirements.txt
```

## Configuration

All required data files are included in the repository.  
No additional configuration is needed.

## Run the application

```
streamlit run app/main.py
```

The application should automatically open in your default browser.

## Project structure

```
stage-recherche/
│
├── .venv/
│
├── app/
│   └── ├──components/
│          └── ├──dataset_summary.py  
│       ├──logic/
│          └── ├──data_loader_.py
│          └── ├──preprocessing.py
│          └── ├──visualisation.py
│
├── datasets/
│   └──├──brut/
│
├── requirements.txt
├── README.md
├── resume_technique.md
├── .gitignore
```

## Troubleshooting

If you encounter issues:

- Make sure your virtual environment is activated.
- Check that all dependencies are installed.
- Verify that you are using the correct Python version.
