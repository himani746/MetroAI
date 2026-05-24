# Product Requirements — Kochi Metro Intelligence V2

## Objective

An AI-powered smart transit platform for Kochi Metro that predicts passenger demand, optimizes train scheduling, visualizes live operations, and provides real-time commuter assistance.

---

## Target Users

| User | Description |
|------|-------------|
| Commuter | Daily metro passenger using journey planner and live map |
| Operator | Metro staff managing schedules and alerts |
| Admin | Control room administrator with full system access |
| Transit Planner | Analyst reviewing demand forecasts and analytics |

---

## Features

### Commuter
- Live metro map with real-time train positions
- Journey planner (route, stops, duration, fare)
- ETA prediction per station and direction
- Station search
- Dark / light mode
- Mobile responsive

### Operator
- AI demand forecasting dashboard
- Hourly passenger predictions
- Peak-hour alerts
- Schedule management

### Admin
- Dynamic train frequency optimization
- AI headway approval / rejection workflow
- Manual override system
- Live passenger load analytics
- System health monitoring

### AI / ML
- LSTM-based hourly passenger prediction
- Event-aware demand forecasting (impact levels 0–5)
- Fleet-constrained headway optimization (25 trains, 975 pax/train)
- Peak load classification (PEAK / NORMAL / LOW)

---

## Out of Scope (V2)

- Online ticket booking or payment gateway
- Native mobile apps (iOS / Android)
- Multi-city or multi-line metro support
- Real GPS integration with physical trains
- Voice assistant or AI chatbot
- Offline mode
- Multi-language support
- Push notifications
