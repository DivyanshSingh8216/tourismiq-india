# TourismIQ India

An interactive **Indian Tourism Analytics Dashboard** prototype built with Streamlit, Pandas, Plotly, and Folium.

> This dashboard uses predefined demonstration data and does not represent official real-time tourism statistics.

## Features

- **Overview** — KPI cards (total visitors, most visited destination, best tourism month, average visitors), a monthly trend line, top 10 destinations, tourism by region, and a category donut chart, plus an auto-generated key insight.
- **Destination Analysis** — Pick any of the 28 destinations to see its profile: total/average visitors, peak month, a monthly trend, domestic vs. international visitor split, and a search-interest chart.
- **Seasonality** — A destination × month heatmap of visitor volume, plus a month selector showing the top 5 destinations for that month.
- **India Map** — An interactive Folium map with a marker for every destination. Click a marker to see destination, state, total visitors, peak month, and category.

## Data

`tourism_data.csv` contains 12 months of synthetic data (2025) for 28 popular Indian destinations (Goa, Puri, Jaipur, Udaipur, Manali, Shimla, Srinagar, Leh, Kerala, Munnar, Ooty, Coorg, Varanasi, Agra, Delhi, Mumbai, Darjeeling, Gangtok, Shillong, Rishikesh, Andaman, Amritsar, Mysore, Pondicherry, Khajuraho, Konark, Ayodhya, Tirupati), with realistic seasonal patterns (e.g., Goa peaks Nov–Jan, Leh peaks May–Sep when mountain passes are open, Jaipur/Agra peak Oct–Feb).

Columns: `date, destination, state, region, tourism_category, tourist_visitors, domestic_visitors, international_visitors, search_interest, weather_score`

To regenerate the dataset with different randomness, edit and re-run `generate_data.py` (not required to run the app — the CSV is already included).

## Project Structure

```
tourismiq-india/
├── app.py              # Streamlit application
├── tourism_data.csv    # Predefined demonstration dataset
├── requirements.txt
└── README.md
```

## Setup & Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

## Tech Stack

Python · Streamlit · Pandas · Plotly · Folium (via `streamlit-folium`)

No databases, authentication, external/live APIs, machine learning, or cloud deployment are used — everything runs locally from the bundled CSV.
