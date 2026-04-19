# 🎬 YouTube Data Pipeline - Dynamic Topic Extraction System

## ✨ What's New

The system has been **upgraded with dynamic topic-based video extraction**. You can now:

1. **Select from 10 YouTube topics** using the dashboard dropdown
2. **Extract exactly 50 videos** for each topic with one click
3. **Process data in real-time** through the ETL pipeline
4. **View live analytics** with auto-updating charts and statistics
5. **Compare topics** by re-extracting and switching between them

---

## 🚀 Quick Start

### **1. Start the New Dynamic System**

```bash
python app_dynamic.py
```

### **2. Open Dashboard**

```
http://localhost:5000
```

### **3. Select Topic & Extract**

1. Click the dropdown: **📌 Select a Topic**
2. Choose one of 10 available topics
3. Click **🔍 Extract 50 Videos**
4. Watch as data is extracted, processed, and dashboard updates

---

## 📚 10 Available Topics

| # | Topic | YouTube Keywords |
|---|-------|-----------------|
| 1 | **AI & Automation Tools** | AI automation tools machine learning |
| 2 | **Immersive Gaming (Roblox/Minecraft)** | roblox minecraft gaming |
| 3 | **High-Spec Tech Reviews** | tech reviews gadgets unboxing |
| 4 | **Generative AI Explainers** | generative AI chatGPT tutorial |
| 5 | **Dramatized Storytelling** | storytelling revenge betrayal drama |
| 6 | **Personal Finance & Investing** | personal finance investing stocks |
| 7 | **Smart Home & IoT Integration** | smart home IoT automation |
| 8 | **Digital Nomad & Remote Work** | digital nomad remote work lifestyle |
| 9 | **Cybersecurity & Data Privacy** | cybersecurity hacking privacy |
| 10 | **Authentic Day in the Life Vlogs** | day in the life vlog routine |

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────┐
│         DASHBOARD (HTML + JavaScript)               │
│  - Topic Dropdown Selector                          │
│  - Extract Button (Triggers API)                    │
│  - Real-time Charts (Chart.js)                      │
│  - Statistics Cards & Data Table                    │
└────────────────┬────────────────────────────────────┘
                 │ POST /api/extract
                 ↓
┌─────────────────────────────────────────────────────┐
│    FLASK BACKEND (Python)                           │
│  - app_dynamic.py                                   │
│  - Topic Manager (10 categories)                    │
│  - YouTube API Integration                          │
└────────────────┬────────────────────────────────────┘
                 │
        ┌────────┴────────┐
        ↓                 ↓
   EXTRACT          TRANSFORM
   (YouTube         (Pandas)
    API)            ├─ Clean data
   ↓                ├─ Remove duplicates
   Raw JSON         ├─ Parse dates
   (50 videos)      ├─ Calculate metrics
                    ↓
                    CSV File
                    (50 rows)
                    │
                    ├─ /api/stats → Stats Card
                    ├─ /api/videos-by-month → Line Chart
                    ├─ /api/title-length-distribution → Bar Chart
                    ├─ /api/top-channels → Horizontal Bar
                    ├─ /api/latest-videos → Data Table
                    │
                    ↓
             DASHBOARD UPDATE
             (Real-time refresh)
```

---

## 🔌 API Endpoints

### **Topic Extraction**
```
POST /api/extract
Content-Type: application/json

Request Body:
{
  "topic": "ai"  // or "gaming", "tech-reviews", etc.
}

Response:
{
  "status": "success",
  "topic": "AI & Automation Tools",
  "videos_count": 50,
  "message": "Successfully extracted 50 videos for 'AI & Automation Tools'"
}
```

### **Get Available Topics**
```
GET /api/topics

Response:
[
  {"key": "ai", "name": "AI & Automation Tools"},
  {"key": "gaming", "name": "Immersive Gaming (Roblox/Minecraft)"},
  ...
]
```

### **Get Statistics**
```
GET /api/stats

Response:
{
  "total_videos": 50,
  "unique_channels": 39,
  "avg_title_length": 51.9,
  "oldest_date": "2021-06-27T11:22:38+00:00",
  "newest_date": "2026-04-09T22:45:42+00:00",
  "last_updated": "2026-04-10T12:30:45.123456"
}
```

### **Other Endpoints**
```
GET /api/videos                      → All 50 videos
GET /api/videos-by-month             → Monthly trends
GET /api/title-length-distribution  → Title length distribution
GET /api/top-channels                → Top 10 channels
GET /api/latest-videos               → Latest 10 videos
```

---

## 📊 Dashboard Features

### **1. Topic Selector Section**
- Dropdown with 10 topics
- Extract button (triggers API)
- Refresh button (reload dashboard)
- Status message (success/error/loading)

### **2. Statistics Cards** (Real-time)
- Total Videos: 50 (extracted count)
- Unique Channels: dynamic count
- Avg Title Length: calculated metric
- Last Updated: live timestamp
- **Current Topic Badge**: shows which topic's data is displayed

### **3. Interactive Charts**

**Videos by Month** (Line Chart)
- X-axis: Publication months
- Y-axis: Video count
- Shows trends over time
- Hover tooltips with values

**Title Length Distribution** (Bar Chart)
- Bins: <30, 31-40, 41-50, 51-60, 61-70, 71-80, 81-100, 100+
- Color-coded bars
- Shows variety in title lengths

**Top 10 Channels** (Horizontal Bar Chart)
- Ranked by video count
- Shows most active creators
- Sorted in descending order

### **4. Videos Data Table**
- Shows latest 10 videos
- Columns: Title, Channel (badge), Date, Length
- Sorted by publication date
- Hoverable rows

---

## ⚡ Step-by-Step Usage Guide

### **Step 1: Open Dashboard**
```
http://localhost:5000
```

You'll see:
- Topic dropdown (empty initially)
- Extract & Refresh buttons
- Empty stats (0 videos)
- Empty charts
- Message: "Select a topic and extract videos to see data"

### **Step 2: Select a Topic**
Click the dropdown and choose a topic:
```
Example: "AI & Automation Tools"
```

### **Step 3: Extract Videos**
Click **🔍 Extract 50 Videos**

Status messages show:
1. **Loading**: "Extracting 50 videos from YouTube API..." (spinning icon)
2. **Success**: "✅ Successfully extracted 50 videos for 'AI & Automation Tools'"

### **Step 4: Dashboard Auto-Updates**
The dashboard automatically:
- Fetches fresh data
- Updates statistics
- Redraws all charts
- Populates data table
- Displays current topic badge

### **Step 5: View Analytics**
Explore:
- How many channels posted about this topic
- Title length patterns
- Publication timeline
- Top creators producing content
- Latest videos

### **Step 6: Switch Topics** (Optional)
Select a different topic and extract again:
- Dashboard shows new data
- Charts update immediately
- Statistics refresh
- Compare different topics

---

## 🔧 Technical Details

### **Files Changed/Added**

| File | Purpose |
|------|---------|
| `app_dynamic.py` | Enhanced Flask server with topic extraction |
| `dashboard/index_dynamic.html` | New dashboard with topic selector |

### **File Structure**
```
youtube-pipeline/
├── app_dynamic.py                 ← START HERE
├── dashboard/
│   └── index_dynamic.html        ← New dashboard
├── data/
│   ├── raw/videos.json           (Updated per topic)
│   └── processed/videos.csv      (Updated per topic)
├── scripts/
│   ├── extract.py
│   ├── transform.py
│   └── load.py
└── config/
    └── config.py
```

### **Data Flow**

```
1. User selects topic
2. Click "Extract 50 Videos"
   ↓
3. POST /api/extract {topic: "ai"}
   ↓
4. Backend:
   - Queries YouTube API with topic keywords
   - Gets ~50 relevant videos
   - Extracts: title, channel, date, description, thumbnail
   - Saves raw data → data/raw/videos.json
   
5. Transform:
   - Parse JSON structure
   - Extract video_id, channel_title, published_at
   - Calculate title_length
   - Remove duplicates
   - Convert to DataFrame
   - Save → data/processed/videos.csv

6. Frontend (Client-side):
   - fetch('/api/stats')
   - fetch('/api/videos-by-month')
   - fetch('/api/title-length-distribution')
   - fetch('/api/top-channels')
   - fetch('/api/latest-videos')
   
7. Dashboard:
   - Updates stat cards
   - Redraws charts
   - Repopulates table
   - Shows topic badge
   - Refreshes every 30 seconds
```

---

## 🎯 Live Example Workflow

### **Scenario: Extract AI Videos**

1. **Dashboard loads** → Topic dropdown populated
2. **User selects** → "AI & Automation Tools"
3. **User clicks** → "Extract 50 Videos"
4. **System executes**:
   ```
   YouTube Query: "AI automation tools machine learning"
   Max Results: 50
   Region: US
   ```
5. **Response includes videos like**:
   - "How to Use ChatGPT for Business Automation"
   - "Building AI Models with Python"
   - "Automation Tools That Save Time"
   - etc. (50 total)

6. **Data Processing**:
   ```
   Raw videos extracted: 50
   After dedup: 47 unique videos
   Processed & saved to CSV
   ```

7. **Dashboard Updates**:
   ```
   Total Videos: 47
   Unique Channels: 28
   Avg Title Length: 53.2
   Date Range: Last 2 years
   Top Channel: "TechInnovators" (3 videos)
   ```

8. **Charts Show**:
   - Publishing patterns (most from 2025-2026)
   - Titles: mostly 50-70 characters
   - Top creators: TechInnovators, AI Explained, etc.

---

## ⚙️ Configuration

### **YouTube API Key** (config/config.py)
```python
YOUTUBE_API_KEY = "AIzaSyDlwspbfyYc-ldvxGMSJ2LV6OfxXEJx7MI"
```

### **Topic Keywords** (app_dynamic.py)
```python
TOPICS = {
    "ai": {
        "name": "AI & Automation Tools",
        "keywords": "AI automation tools machine learning"
    },
    # ... other topics
}
```

To modify keywords, edit the `TOPICS` dictionary in `app_dynamic.py`.

---

## 🚨 Error Handling

| Scenario | Message | Solution |
|----------|---------|----------|
| No topic selected | "Please select a topic first" | Click dropdown & select |
| API key invalid | "API key not valid" | Update config/config.py |
| No videos found | "0 videos extracted" | Try different keywords |
| Server error | "Error loading data" | Check terminal for errors |

---

## 📈 Performance

- **Extraction Time**: ~3-5 seconds (YouTube API)
- **Transform Time**: <1 second (Processing)
- **Dashboard Update**: <1 second (UI refresh)
- **Auto-refresh**: Every 30 seconds
- **Concurrent Users**: Single instance (development)

---

## 🔄 Auto-Refresh Behavior

Dashboard automatically refreshes every 30 seconds:
```javascript
setInterval(loadDashboard, 30000);  // 30 seconds
```

Refresh shows:
- Latest data from CSV
- Updated statistics
- Fresh chart data
- Current topic badge

---

## 🎨 UI/UX Features

- **Responsive Design**: Works on desktop, tablet, mobile
- **Gradient Theme**: Purple to blue (#667eea → #764ba2)
- **Loading Spinner**: Shows extraction in progress
- **Status Messages**: Success (green), Error (red), Loading (blue)
- **Hover Effects**: Cards lift on hover
- **Interactive Charts**: Tooltips, legends, responsive
- **Color-coded**: Different colors for different data categories

---

## 🔮 Possible Enhancements

✅ **Completed**:
- Dynamic topic selection
- Real-time extraction
- Auto-updating dashboard
- Multiple data visualizations

🚀 **Future Ideas**:
- [ ] Save & compare topic extractions
- [ ] Video statistics (views, likes, comments)
- [ ] Sentiment analysis on descriptions
- [ ] Trending keywords per topic
- [ ] Export data to PDF/Excel
- [ ] Database persistence
- [ ] User authentication
- [ ] Custom topic creation
- [ ] Scheduled extractions
- [ ] Email notifications

---

## 📝 Summary

**What You Have Now**:
- ✅ **10 Topic Categories** to choose from
- ✅ **One-Click Extraction** of 50 videos per topic
- ✅ **Real-time ETL Pipeline** (Extract → Transform → Load)
- ✅ **Dynamic Dashboard** with 4 interactive charts
- ✅ **Live Statistics** with current topic badge
- ✅ **Auto-Refresh** every 30 seconds
- ✅ **REST APIs** for data access
- ✅ **Responsive Design** for all devices

**How It Works**:
1. Select a topic from dropdown
2. Click "Extract 50 Videos"
3. Backend queries YouTube API
4. Data is processed & cleaned
5. Dashboard updates automatically
6. View real-time analytics by topic

**Technology Stack**:
- **Backend**: Python, Flask, Pandas
- **Frontend**: HTML5, CSS3, JavaScript, Chart.js
- **Data Source**: YouTube Data API v3
- **Storage**: CSV files

---

## 🎉 Ready to Use!

The dynamic YouTube data extraction system is **live and ready**!

```
🚀 Server: http://localhost:5000
📊 Try extracting: "AI & Automation Tools"
🔄 Watch dashboard update in real-time
```

Happy data exploration! 🎬📊
