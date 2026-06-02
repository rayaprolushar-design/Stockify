# 📦 Stockify v2 — AI-Powered Retail Inventory Intelligence

> Turn daily sales data into smart inventory decisions. Built for Indian small retailers.

---

## 🚀 What's New in v2

| Feature | v1 | v2 |
|---|---|---|
| Data upload (CSV/Excel) | ✅ | ✅ |
| Basic charts | ✅ | ✅ |
| ABC Inventory Classification | ❌ | ✅ |
| Demand Forecasting (Prophet) | ❌ | ✅ |
| Slow-mover detection | ❌ | ✅ |
| Reorder recommendations | ❌ | ✅ |
| AI plain-English insights (Claude) | ❌ | ✅ |
| Weekly demand patterns | ❌ | ✅ |
| Category breakdown | ❌ | ✅ |
| Interactive product comparison | ❌ | ✅ |
| Sample data demo mode | ❌ | ✅ |
| Dark mode UI | ❌ | ✅ |

---

## 🛠️ Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
streamlit run app.py
```

### 3. Open in browser
Go to: `http://localhost:8501`

---

## 🤖 AI Insights Setup

1. Get a free API key at [console.anthropic.com](https://console.anthropic.com)
2. Paste it in the sidebar under **AI Insights**
3. Click **Generate AI Insights** after loading data

---

## 📁 Your Sales File Format

Your CSV/Excel should have these columns (names are flexible):

| Column | Required | Accepted Names |
|---|---|---|
| Date | ✅ | Date, Sale Date, Order Date |
| Product | ✅ | Product, Item, Product Name |
| Quantity | ✅ | Quantity, QTY, Units Sold |
| Revenue | ✅ | Revenue, Sales, Amount |
| Category | Optional | Category, Type |
| Unit Price | Optional | Unit Price, Price, MRP |

Supports: Vyapar exports, Tally exports, custom CSV/Excel

---

## 📂 Project Structure

```
stockify_v2/
├── app.py              # Main Streamlit application
├── analytics.py        # Core analytics engine
├── charts.py           # Plotly chart builders
├── sample_data.py      # Indian retail sample data generator
├── requirements.txt    # Python dependencies
└── .streamlit/
    └── config.toml     # Theme configuration
```

---

## 🚢 Deploy to Streamlit Cloud

1. Push this folder to a GitHub repo
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your repo → set main file as `app.py`
4. Add `ANTHROPIC_API_KEY` as a secret (optional)
5. Deploy!

---

## 🗺️ Roadmap

- [ ] Phase 2: User accounts + persistent history (Supabase)
- [ ] Phase 2: WhatsApp/Email weekly report delivery
- [ ] Phase 2: Seasonal event detection (Diwali, etc.)
- [ ] Phase 3: Multi-store support
- [ ] Phase 3: Hindi/Telugu language support
- [ ] Phase 3: Mobile-first React frontend

---

Built with ❤️ for India's 63 million small retailers.
