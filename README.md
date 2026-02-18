# Equity Valuation & Strategic Advisory Pro

![Status](https://img.shields.io/badge/Status-Active-success)
![Python](https://img.shields.io/badge/Backend-FastAPI-blue)
![React](https://img.shields.io/badge/Frontend-Next.js-black)
![Finance](https://img.shields.io/badge/Domain-Investment%20Banking-green)

## Executive Summary

**Strategic Valuation Pro** is an algorithmic equity valuation platform designed to automate the core workflows of an Investment Banking Analyst. It replaces manual Excel modeling with a high-performance Python calculation engine and a reactive Web Dashboard.

This project demonstrates the intersection of **Quantitative Finance** and **Full-Stack Software Engineering**, providing real-time sensitivity analysis that would traditionally require manual data tables in Excel.

### Key Features
- **Automated DCF Engine**: Projects Free Cash Flows (FCF) over a 5-10 year horizon using user-defined CAGRs and margins.
- **Dynamic Sensitivity Analysis**: Generates real-time "Football Field" valuation matrices (WACC vs. Terminal Growth) using vectorised Python operations.
- **Comparable Company Analysis**: Ingests market data to triangulate valuation using EV/Revenue, EV/EBITDA, and P/E multiples.
- **Institutional-Grade UI**: A "Dark Mode" dashboard inspired by the Bloomberg Terminal, built with Next.js and Tailwind CSS.

---

## Technical Architecture

The application follows a decoupled client-server architecture to ensure scalability and separation of concerns.

```mermaid
graph TD
    User[User / Analyst] -->|HTTP Requests| Frontend[Next.js Dashboard]
    Frontend -->|JSON Payload| API[FastAPI Backend]
    
    subgraph "Calculation Engine (Python)"
        API --> DCF[DCF Model]
        API --> Comps[Comps Engine]
        DCF --> Pandas[Pandas Time-Series]
        DCF --> NumPy[NumPy Vector Math]
    end
    
    subgraph "Data Layer"
        Comps --> MarketData[Market Data Mock/API]
    end
```

### Tech Stack
- **Backend**: Python 3.10+, FastAPI (high-concurrency async API), Pandas & NumPy (Financial Math).
- **Frontend**: Next.js 14 (App Router), TypeScript, Tailwind CSS, Recharts (Visualization).
- **DevOps**: Docker-ready, modular directory structure.

---

## Financial Methodology

### Discounted Cash Flow (DCF)
The model calculates **Unlevered Free Cash Flow (UFCF)** as:
$$
\text{UFCF} = \text{EBIT} \times (1 - \text{Tax Rate}) + \text{D\&A} - \text{CapEx} - \Delta \text{NWC}
$$

These cash flows are discounted using the **Weighted Average Cost of Capital (WACC)**. The Terminal Value is derived using the **Gordon Growth Method**:
$$
\text{Terminal Value} = \frac{\text{Final FCF} \times (1 + g)}{WACC - g}
$$

### Comparable Analysis
The `CompsEngine` aggregates peer data to derive median multiples. It normalizes Enterprise Value (EV) for differences in capital structure (Cash/Debt) to verify the intrinsic DCF valuation.

---

## Installation & Usage

### Prerequisites
- Node.js 18+
- Python 3.10+

### Quick Start
1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/strategic-valuation-pro.git
   cd strategic-valuation-pro
   ```

2. **Run Initialization Script**
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

3. **Manual Start (Alternative)**
   - Backend:
     ```bash
     cd backend
     virtualenv venv
     source venv/bin/activate
     pip install -r requirements.txt
     uvicorn app.main:app --reload
     ```
   - Frontend:
     ```bash
     cd frontend
     npm run dev
     ```

4. **Access the Dashboard**
   Open [http://localhost:3000](http://localhost:3000) to view the Valuation Dashboard.

---

## License
MIT License.
