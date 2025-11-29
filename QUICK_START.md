# HarvestHub Enhanced - Quick Start Guide

## 🚀 What's New

The HarvestHub app now features:
- ✨ Modern UI with glassmorphism effects
- 📊 Interactive Chart.js visualizations on all dashboards
- 🥬 High-quality crop images from Unsplash
- 📱 Mobile-first responsive design
- 🎨 Professional green + orange color scheme

## 📦 Installation & Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Train ML Models (if not done already)
```bash
python train_chatbot.py
```

### 3. Run the Application
```bash
python run.py
```

### 4. Access the App
Open your browser to: `http://127.0.0.1:5000`

## 👥 Test Users

### Create Test Accounts
1. **Farmer Account**:
   - Go to `/register.html`
   - Select role: "Farmer"
   - Create account

2. **Restaurant Account**:
   - Go to `/register.html`
   - Select role: "Restaurant"
   - Create account

3. **Admin Account**:
   - Register any user
   - Manually change role to 'admin' in database

## 🎯 Feature Walkthrough

### Farmer Dashboard (`/farmer/dashboard.html`)
- View revenue trends (6-month chart)
- See top-selling crops (pie chart)
- Monitor order status (bar chart)
- Track stock levels (doughnut chart)
- Add crops with auto-image selection
- Manage incoming orders

### Restaurant Dashboard (`/restaurant/dashboard.html`)
- Browse crops with beautiful image gallery
- View order history timeline
- Analyze spending by category
- See top suppliers ranking
- Check delivery success rate
- Add crops to cart and checkout

### Admin Dashboard (`/admin/dashboard.html`)
- Monitor platform revenue trends
- Track user growth (farmers vs restaurants)
- View orders by category distribution
- Analyze most demanded crops
- Manage all users in system

## 🎨 Customization

### Changing Color Scheme
Edit `app/static/css/dashboard.css`:
```css
:root {
    --primary-green: #28a745;  /* Change to your color */
    --accent-orange: #fd7e14;   /* Change to your color */
}
```

### Adding More Crop Images
Edit `crop_images.json`:
```json
{
  "vegetables": {
    "your-crop-name": "https://images.unsplash.com/photo-xxxxx?w=300"
  }
}
```

## 🐛 Troubleshooting

### Charts Not Showing
- Ensure Chart.js CDN is accessible (check internet connection)
- Check browser console for JavaScript errors
- Verify analytics endpoints return data

### Images Not Loading
- Check internet connection for Unsplash CDN
- Verify `crop_images.json` file exists
- Check browser console for 404 errors

### No Data in Analytics
- Create some test orders first
- Analytics require existing data to visualize
- Use the seed_data.py script (if created)

## 📚 Technologies Used

- **Backend**: Flask, SQLAlchemy, JWT
- **Frontend**: HTML5, CSS3, JavaScript
- **UI Framework**: Bootstrap 5
- **Charts**: Chart.js 4.4.0
- **Images**: Unsplash API
- **Database**: SQLite

## 🎉 Demo Tips

For best demo presentation:
1. Have sample data ready (multiple farmers, crops, orders)
2. Show mobile responsiveness (resize browser)
3. Demonstrate chart interactivity (hover tooltips)
4. Highlight the image gallery in restaurant dashboard
5. Show admin analytics for platform overview

---

**Enjoy your modernized HarvestHub! 🌾✨**
