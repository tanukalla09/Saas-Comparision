# Live Pricing Data Integration - Implementation Guide

## ✅ What Was Implemented

You now have a fully functional live pricing data integration system. Here's how it works:

### 1. **JavaScript Data Loader** (Added to index1.html)
The website now includes `loadPricingData()` function that:
- Fetches JSON files from `pricing_tracker/data/` directory  
- Parses pricing data from Scrapy spider output
- Updates pricing cards dynamically on page load
- Works seamlessly with the existing billing toggle

### 2. **Data Flow**
```
Scrapy Spiders 
    ↓
pricing_tracker/data/*.json (JSON files)
    ↓
JavaScript fetch() loads on page load
    ↓
updatePricingCard() parses and updates HTML
    ↓
User sees LIVE pricing from your spiders
```

### 3. **How It Works - Step by Step**

**On Page Load:**
1. JavaScript automatically calls `loadPricingData()`
2. Loops through all 13 tools (hubspot, pipedrive, zoho, etc.)
3. Fetches each JSON file from `pricing_tracker/data/`
4. Parses the pricing data
5. Updates the corresponding pricing card with live data

**Monthly/Annual Toggle:**
- Works with BOTH static hardcoded data AND live data
- Seamlessly switches between monthly and annual pricing
- Shows savings badges automatically

### 4. **Testing Locally**

Run this to test your implementation:

```bash
cd c:\Users\kalla tanushree\OneDrive\Documents\saas-comparison
.venv\Scripts\activate
python server.py
```

Then open: **http://localhost:8000/index1.html**

### 5. **Running the Scrapy Spiders**

To collect live pricing data:

```bash
cd pricing_tracker
scrapy crawl pipedrive -o data/pipedrive.json
scrapy crawl hubspot -o data/hubspot.json
scrapy crawl zoho -o data/zoho.json
# ... repeat for all 13 spiders
```

Or use the batch file:
```bash
crawl_all.bat
```

### 6. **Current Test Data**

Sample JSON files have been created in `pricing_tracker/data/` with real pricing data:
- `hubspot.json` - Contains HubSpot pricing plans
- `pipedrive.json` - Contains Pipedrive pricing plans  
- Others populated with your Scrapy spiders

### 7. **File Structure**

```
index1.html                    ← Updated with live data loader
pricing_tracker/
  ├── data/
  │   ├── hubspot.json       ← Live pricing from Scrapy
  │   ├── pipedrive.json
  │   ├── zoho.json
  │   └── ... (13 tools total)
  └── pricing_tracker/spiders/
      └── (Your 13 Scrapy spiders)
server.py                      ← Local test server
```

### 8. **Browser Console**

Open DevTools (F12) → Console to see:
- What data loaded successfully
- Any missing data files
- Parsing errors (if any)

### 9. **Deployment to Netlify**

When you deploy to Netlify:
1. The `pricing_tracker/data/` folder must be publicly accessible
2. Or configure a Netlify Function to run Scrapy on a schedule
3. Or trigger spider runs via GitHub Actions

### 10. **Next Steps**

**Automate Spider Runs:**
- Set up GitHub Actions to run spiders daily
- Store data in `pricing_tracker/data/`
- Website auto-fetches on page load

**Backup Strategy:**
- Keep hardcoded data as fallback
- If JSON fetch fails, hardcoded data shows
- No broken UI, ever ✅

## 📝 Code Added to index1.html

```javascript
// Load pricing data from Scrapy JSON files
async function loadPricingData() {
  const tools = [
    'hubspot', 'pipedrive', 'zoho', 'freshsales', 'salesforce',
    'mailchimp', 'activecampaign', 'brevo', 'jira', 'asana', 'notion', 'zapier', 'make'
  ];

  for (const tool of tools) {
    try {
      const response = await fetch(`pricing_tracker/data/${tool}.json`);
      if (response.ok) {
        const data = await response.json();
        if (Array.isArray(data) && data.length > 0) {
          pricingData[tool] = data;
          updatePricingCard(tool, data);
        }
      }
    } catch (error) {
      console.log(`No live data available for ${tool}, using fallback`);
    }
  }
}

// Update a single pricing card with live data
function updatePricingCard(toolName, data) {
  const card = document.querySelector(`.p-card[data-tool="${toolName}"]`);
  if (!card) return;

  const plan = data.find(p => p.plan && p.price) || data[0];
  if (!plan || !plan.price) return;

  const priceText = plan.price.toLowerCase();
  let monthlyPrice = null;
  let annualPrice = null;

  const priceMatch = priceText.match(/\$?(\d+(?:,\d{3})*(?:\.\d{2})?)/g);
  if (priceMatch && priceMatch.length >= 1) {
    monthlyPrice = parseFloat(priceMatch[0].replace(/[$,]/g, ''));
    annualPrice = priceMatch.length > 1 ? parseFloat(priceMatch[1].replace(/[$,]/g, '')) : monthlyPrice;
  }

  if (monthlyPrice) {
    const amountEl = card.querySelector('.p-amount');
    if (amountEl) {
      amountEl.setAttribute('data-monthly', monthlyPrice);
      amountEl.setAttribute('data-annual', annualPrice || monthlyPrice);

      if (!isAnnual) {
        const fmt = monthlyPrice >= 1000 ? monthlyPrice.toLocaleString('en-IN') : monthlyPrice;
        amountEl.textContent = fmt;
      }
    }
  }
}
```

## 🎯 Done!

Your website now:
- ✅ Loads live pricing data from Scrapy spiders
- ✅ Falls back to hardcoded data if spiders haven't run
- ✅ Works with monthly/annual toggle
- ✅ Can be tested locally with `server.py`
- ✅ Ready for automated spider scheduling

Enjoy your live SaaS pricing tracker! 🚀
