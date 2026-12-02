# 🌱 AgriVision Azure — AI-Based Crop Disease Identification & Advisory System

An end-to-end **Python + Streamlit + Microsoft Azure** web application that helps farmers identify crop leaf diseases across **Tomato**, **Potato**, and **Corn (Maize)** (12 classes), receive bilingual (**English & Kannada — ಕನ್ನಡ**) preventive guidance, track longitudinal leaf progression, and escalate uncertain cases to agricultural experts.

---

## ✨ Key Features

- **12-Class Crop Disease Screening**:
  - **Tomato**: Early blight, Late blight, Bacterial spot, Leaf mold, Healthy leaf
  - **Potato**: Early blight, Late blight, Healthy leaf
  - **Corn (Maize)**: Common rust, Northern leaf blight, Cercospora leaf spot, Healthy leaf
- **Image Preprocessing & Quality Validation**: Resizes images to `224×224`, normalizes pixel tensors, checks brightness/sharpness/leaf coverage, and renders a visual **Lesion & Chlorosis Segmentation Overlay**.
- **Bilingual Farmer Interface (English & ಕನ್ನಡ)**: Translates navigation, predictions, symptoms, preventive practices, field sanitation, and downloadable advisory reports.
- **Confidence-Based Guardrails**: Flags high (`>=80%`), moderate (`60–79%`), and uncertain (`<60%`) predictions with photo-retake and Agricultural Extension Officer advice.
- **History & Side-by-Side Image Comparison**: Compares earlier vs. recent leaf scans over time.
- **Admin Dashboard & Expert Consultation Queue**: Interactive crop-wise frequency charts, CSV export, and expert review workflow.
- **Dual-Mode Azure Architecture**: Automatically connects to **Azure Machine Learning**, **Azure Blob Storage**, **Azure SQL Database**, and **Azure Key Vault** when configured, with seamless **Local Fallback Mode** (`Local Vision Engine + SQLite + Local Disk`) for offline demos.

---

## 📁 Project Structure

```text
agri-vision-azure/
├── app.py                         # Main Streamlit web application
├── config.py                      # .env + Azure Key Vault configuration loader
├── requirements.txt               # Web app runtime dependencies
├── requirements-azure-ml.txt      # MobileNetV2 training & Azure ML SDK dependencies
├── startup.sh                     # Azure App Service startup command
├── Dockerfile                     # Container image for Azure App Service / Container Apps
├── .env.example                   # Environment template for Azure credentials
├── knowledge/
│   ├── disease_catalog.py         # 12-class bilingual disease symptoms & advisory DB
│   └── translations.py            # English & Kannada UI strings
├── ml/
│   ├── image_processor.py         # 224x224 preprocessing, quality check & lesion mask
│   ├── local_classifier.py        # Offline CV feature classifier fallback
│   └── sample_generator.py        # Built-in sample leaf image generator
├── services/
│   ├── inference_service.py       # Azure ML endpoint client + local fallback
│   ├── storage_service.py         # Azure Blob Storage + local uploads store
│   ├── database_service.py        # Azure SQL + SQLite persistence layer
│   └── demo_seed.py               # Initial sample history & expert tickets
├── azure_ml/
│   ├── train_mobilenetv2.py       # PlantVillage MobileNetV2 training script
│   ├── score.py                   # Azure ML Managed Online Endpoint scoring script
│   ├── conda_env.yml              # Azure ML inference environment
│   └── deploy_to_azure_ml.py      # SDK v2 model registration & endpoint deployment
├── docs/
│   └── AZURE_DEPLOYMENT_GUIDE.md  # Step-by-step Azure CLI deployment & viva guide
└── tests/
    └── test_app_pipeline.py       # Automated pipeline & bilingual tests
```

---

## 🚀 Running Locally

```bash
cd agri-vision-azure
pip install -r requirements.txt
python -m streamlit run app.py
```

Run automated tests:

```bash
python -m unittest discover -s tests -v
```

---

## ☁️ Deploying to Microsoft Azure

See [docs/AZURE_DEPLOYMENT_GUIDE.md](docs/AZURE_DEPLOYMENT_GUIDE.md) for complete Azure CLI commands to provision Azure Storage, Azure SQL, Azure Key Vault, Azure Machine Learning Managed Online Endpoint, and Azure App Service.
