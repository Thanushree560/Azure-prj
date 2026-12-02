# Microsoft Azure Deployment & Professor Viva Guide

## 1. Architecture Overview

```
Farmer Browser
   │
   ▼
Azure App Service (Streamlit + Python 3.11)
   ├──► Azure Key Vault (Managed Identity secrets)
   ├──► Azure Machine Learning Managed Online Endpoint (MobileNetV2 12-class model)
   ├──► Azure Blob Storage (leaf-images container)
   └──► Azure SQL Database (farmers, analysis_history, expert_consultations)
```

> **Why Azure Machine Learning instead of Azure Custom Vision or generic Azure AI Vision?**
> - Standard **Azure AI Vision** is a general-purpose image tagger, not a crop pathology classifier.
> - **Azure Custom Vision** is scheduled for retirement on **September 25, 2028**, so Microsoft recommends **Azure Machine Learning** (Custom MobileNetV2 / AutoML for Images) for new production AI projects.

---

## 2. Step-by-Step Azure Deployment Commands

### Step 1: Create Resource Group & Core Azure Resources
```bash
az login
az group create --name rg-agrivision --location centralindia

# Storage Account + Blob Container
az storage account create --name stagrivision01 --resource-group rg-agrivision --location centralindia --sku Standard_LRS
az storage container create --name leaf-images --account-name stagrivision01

# Azure Key Vault
az keyvault create --name kv-agrivision-01 --resource-group rg-agrivision --location centralindia
```

### Step 2: Provision Azure SQL Database
```bash
az sql server create --name sql-agrivision-01 --resource-group rg-agrivision --location centralindia --admin-user agriadmin --admin-password "<StrongPassword!123>"
az sql db create --resource-group rg-agrivision --server sql-agrivision-01 --name crop_advisory_db --service-objective Basic
```

### Step 3: Train & Deploy MobileNetV2 on Azure Machine Learning
```bash
# Install ML dependencies locally or in Azure ML Compute
pip install -r requirements-azure-ml.txt

# Train on PlantVillage (filtered to the 12 Tomato/Potato/Corn classes)
python azure_ml/train_mobilenetv2.py --data_dir ./data/plantvillage --output_dir ./outputs/model --epochs 12

# Deploy to Azure ML Managed Online Endpoint
az ml workspace create --name mlw-agrivision --resource-group rg-agrivision --location centralindia
python azure_ml/deploy_to_azure_ml.py \
  --subscription_id "<SUBSCRIPTION_ID>" \
  --resource_group rg-agrivision \
  --workspace_name mlw-agrivision \
  --model_path ./outputs/model \
  --endpoint_name agrivision-crop-endpoint
```

### Step 4: Deploy Streamlit App to Azure App Service
```bash
az appservice plan create --name plan-agrivision --resource-group rg-agrivision --sku B1 --is-linux
az webapp create --resource-group rg-agrivision --plan plan-agrivision --name agrivision-crop-app --runtime "PYTHON:3.11"
az webapp config set --resource-group rg-agrivision --name agrivision-crop-app --startup-file "startup.sh"

# Configure environment variables (or store in Key Vault & reference via Managed Identity)
az webapp config appsettings set --resource-group rg-agrivision --name agrivision-crop-app --settings \
  APP_MODE=azure \
  AZURE_ML_ENDPOINT_URL="https://<endpoint>.centralindia.inference.ml.azure.com/score" \
  AZURE_ML_API_KEY="<PRIMARY_KEY>" \
  AZURE_STORAGE_CONNECTION_STRING="<BLOB_CONN_STR>" \
  AZURE_SQL_CONNECTION_STRING="<MSSQL_PYODBC_STR>"
```

---

## 3. Key Talking Points for Professor Evaluation
1. **End-to-End Real-World Problem**: Bridges the gap between first symptom visibility and agricultural expert confirmation, preventing yield loss and blind pesticide misuse.
2. **Dual-Mode Resilience**: Automatically operates in **Azure Cloud Mode** when credentials are supplied and gracefully falls back to **Local Vision + SQLite + Local Disk** for offline demos and unit testing.
3. **Responsible AI Guardrails**: Confidence thresholds (`>=80%` High, `60–79%` Moderate, `<60%` Uncertain) trigger photo-retake and KVK expert escalation rather than overconfident diagnosis.
4. **Farmer Accessibility**: Bilingual **English & Kannada (ಕನ್ನಡ)** interface, downloadable reports, longitudinal before/after image comparison, and crop-wise admin analytics.
