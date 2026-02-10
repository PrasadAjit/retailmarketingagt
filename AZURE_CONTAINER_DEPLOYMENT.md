# Azure Container Apps Deployment Guide
## Deploy Retail Marketing Agent to Azure (Portal Only - No CLI Required)

---

## 📋 Prerequisites
- Azure account with active subscription
- Your application files ready (Dockerfile created ✅)
- Your `.env` file with API keys

---

## 🚀 Deployment Steps

### **Part A: Prepare Your Files**

#### 1. **Verify Required Files**
Ensure you have these files in your project folder:
- ✅ `Dockerfile` (created)
- ✅ `.dockerignore` (created)
- ✅ `app.py`
- ✅ `requirements.txt`
- ✅ `.env` (with your API keys)
- ✅ `src/` folder
- ✅ `images/` folder

#### 2. **Create a ZIP file**
- Select all files in your project folder (NOT the folder itself)
- Right-click → Send to → Compressed (zipped) folder
- Name it: `retail-marketing-agent.zip`
- Keep this ZIP ready for upload

---

### **Part B: Create Azure Container Registry (ACR)**

#### 3. **Login to Azure Portal**
- Go to: https://portal.azure.com
- Sign in with your Azure account

#### 4. **Create Container Registry**
1. Click **"Create a resource"** (top left)
2. Search for **"Container Registry"**
3. Click **"Create"**

**Fill in the details:**
- **Subscription**: Select your subscription
- **Resource Group**: Click "Create new" → Name it: `retail-marketing-rg`
- **Registry name**: `retailmarketingacr` (must be globally unique, lowercase only)
- **Location**: Select closest to you (e.g., `East US`)
- **SKU**: Select **"Basic"** (cheapest option)

4. Click **"Review + Create"** → **"Create"**
5. Wait 2-3 minutes for deployment to complete
6. Click **"Go to resource"**

#### 5. **Enable Admin Access**
1. In your Container Registry, left menu → **"Access keys"**
2. Toggle **"Admin user"** to **Enabled**
3. **Copy and save**:
   - Login server (e.g., `retailmarketingacr.azurecr.io`)
   - Username (usually same as registry name)
   - Password (copy password, NOT password2)

---

### **Part C: Build & Push Docker Image using Cloud Shell**

#### 6. **Open Azure Cloud Shell**
1. In Azure Portal, click the **Cloud Shell icon** (>_) in the top toolbar
2. Select **"Bash"** when prompted
3. If first time: Click **"Create storage"** (it's free within limits)

#### 7. **Upload Your ZIP File**
1. In Cloud Shell window, click the **"Upload/Download files"** icon (⤒)
2. Click **"Upload"**
3. Select your `retail-marketing-agent.zip` file
4. Wait for upload to complete (progress bar will show)

#### 8. **Extract and Navigate**
Run these commands one by one:

```bash
# Unzip the project
unzip retail-marketing-agent.zip -d retail-marketing-agent

# Navigate to the project
cd retail-marketing-agent

# Verify files
ls -la
```

You should see: `Dockerfile`, `app.py`, `requirements.txt`, `src/`, `images/`, etc.

#### 9. **Build Docker Image**
Run this command (replace `retailmarketingacr` with YOUR registry name):

```bash
az acr build --registry retailmarketingacr --image retail-marketing-agent:v1 .
```

**This will take 10-15 minutes**. You'll see:
- Uploading files
- Building layers
- Pushing to registry
- Final message: `Run ID: xxx was successful`

---

### **Part D: Create Azure Container App**

#### 10. **Create Container App**
1. In Azure Portal, click **"Create a resource"**
2. Search for **"Container App"**
3. Click **"Create"**

#### 11. **Basics Tab**
- **Subscription**: Your subscription
- **Resource Group**: Select `retail-marketing-rg` (same as ACR)
- **Container app name**: `retail-marketing-app`
- **Region**: Same as your ACR (e.g., `East US`)

**Container Apps Environment:**
- Click **"Create new"**
- Name: `retail-marketing-env`
- Click **"Create"**

Click **"Next: Container >"**

#### 12. **Container Tab**

**Image source:**
- Select **"Azure Container Registry"**

**Image and tag:**
- **Registry**: Select `retailmarketingacr`
- **Image**: Select `retail-marketing-agent`
- **Tag**: Select `v1`

**Container resource allocation:**
- **CPU cores**: `2` CPU
- **Memory**: `4` Gi (minimum for the app)

Click **"Next: Ingress >"**

#### 13. **Ingress Tab**
- **Ingress**: Toggle to **"Enabled"**
- **Ingress traffic**: Select **"Accepting traffic from anywhere"**
- **Ingress type**: **"HTTP"**
- **Target port**: Enter `7860`

Click **"Next: Environment variables >"** (IMPORTANT!)

#### 14. **Environment Variables Tab**
Click **"+ Add"** for each of these environment variables:

**Add these one by one:**

| Name | Value (from your .env file) |
|------|----------------------------|
| `AZURE_OPENAI_API_KEY` | (paste your key) |
| `AZURE_OPENAI_ENDPOINT` | (paste your endpoint) |
| `DALLE_API_KEY` | (paste your DALL-E key) |
| `DALLE_API_ENDPOINT` | (paste your DALL-E endpoint) |
| `DALLE_MODEL` | `dall-e-3` |
| `GRADIO_SERVER_NAME` | `0.0.0.0` |
| `GRADIO_SERVER_PORT` | `7860` |

**How to add each variable:**
1. Click **"+ Add"**
2. Type the **Name** (e.g., `AZURE_OPENAI_API_KEY`)
3. Paste the **Value** from your `.env` file
4. Click outside the row to save
5. Repeat for all variables

#### 15. **Review and Create**
1. Click **"Review + Create"**
2. Review all settings
3. Click **"Create"**
4. Wait 3-5 minutes for deployment

#### 16. **Get Your Application URL**
1. Once deployed, click **"Go to resource"**
2. In the **Overview** page, look for **"Application URL"**
3. Copy the URL (e.g., `https://retail-marketing-app.nicecoast-12345678.eastus.azurecontainerapps.io`)
4. **IMPORTANT**: Add `/` at the end if needed
5. Open this URL in your browser

---

## 🎉 Your App is Live!

Your Retail Marketing Agent Dashboard should now be running on Azure!

---

## 🔄 Updating Your App (After Changes)

If you make changes to your code:

### **Option 1: Using Cloud Shell (Recommended)**

1. Open Azure Cloud Shell
2. Navigate to your project:
   ```bash
   cd retail-marketing-agent
   ```

3. Upload new files:
   - Click Upload icon → select changed files
   - Or create new ZIP and upload → unzip

4. Rebuild and push:
   ```bash
   az acr build --registry retailmarketingacr --image retail-marketing-agent:v2 .
   ```

5. Update Container App:
   - Go to your Container App in Portal
   - Left menu → **"Containers"**
   - Click **"Edit and deploy"**
   - Under Image tag, change `v1` to `v2`
   - Click **"Save"**
   - Click **"Create"** to deploy new revision

### **Option 2: Using Portal Only**

1. Create new ZIP with your updated code
2. Follow steps 7-9 again with a new version tag (v2, v3, etc.)
3. Update Container App as shown above

---

## 📊 Monitoring & Management

### **View Logs**
1. Go to your Container App
2. Left menu → **"Log stream"**
3. See real-time application logs

### **Metrics**
1. Left menu → **"Metrics"**
2. View CPU, Memory, Request counts

### **Scale Settings**
1. Left menu → **"Scale"**
2. Adjust min/max replicas
3. Set scaling rules (CPU, memory, HTTP requests)

### **Environment Variables**
1. Left menu → **"Containers"**
2. Click **"Edit and deploy"**
3. Expand **"Environment variables"**
4. Add/modify/delete variables
5. Click **"Save"** → **"Create"**

---

## 💰 Cost Estimates

**Basic setup costs (approximate):**
- Container Registry (Basic SKU): ~$5/month
- Container App: Pay-as-you-go
  - 2 vCPU, 4 GB RAM, running 24/7: ~$70-90/month
  - With auto-scaling (idle when not used): ~$20-40/month

**Cost optimization tips:**
1. Scale to 0 replicas when not in use
2. Use "Consumption" workload profile
3. Set up auto-scaling rules
4. Delete resources when testing is complete

---

## ❌ Troubleshooting

### **App Not Loading**
1. Check Container App logs (Log stream)
2. Verify all environment variables are set correctly
3. Ensure Target port is `7860`
4. Check if application is healthy in "Revisions" tab

### **Image Build Failed**
1. Check Cloud Shell output for errors
2. Verify Dockerfile syntax
3. Ensure all dependencies in requirements.txt exist
4. Try rebuilding with verbose: `az acr build --registry retailmarketingacr --image retail-marketing-agent:v1 . --verbose`

### **Out of Memory Errors**
1. Increase memory allocation: Container App → Containers → Edit → Memory to 6-8 Gi
2. Optimize your code to use less memory

### **502 Bad Gateway**
1. Container might be starting up (wait 2-3 minutes)
2. Check Target port is `7860`
3. Check application logs for startup errors

---

## 🗑️ Cleanup (Delete Resources)

When you're done testing:

1. Go to **Resource Groups**
2. Select `retail-marketing-rg`
3. Click **"Delete resource group"**
4. Type the resource group name to confirm
5. Click **"Delete"**

This deletes everything and stops billing.

---

## 📞 Support

If you encounter issues:
1. Check Azure Container Apps documentation: https://learn.microsoft.com/en-us/azure/container-apps/
2. Review application logs in Log stream
3. Check Azure status page: https://status.azure.com/

---

## ✅ Deployment Checklist

- [ ] Created Dockerfile
- [ ] Created .dockerignore
- [ ] Created ZIP file
- [ ] Created Container Registry
- [ ] Enabled Admin user in ACR
- [ ] Uploaded ZIP to Cloud Shell
- [ ] Built Docker image
- [ ] Created Container App
- [ ] Configured Ingress (port 7860)
- [ ] Added all environment variables
- [ ] Got Application URL
- [ ] Tested application in browser

---

**🎊 Congratulations! Your Retail Marketing Agent is deployed on Azure!**
