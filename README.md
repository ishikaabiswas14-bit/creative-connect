\# Creative Connect — AI-Powered Artist \& Venue Booking Platform



MCA Capstone Project · PES University  

\*\*Author:\*\* Ishika Biswas (PES1PG25CA086)  

\*\*Guide:\*\* Ms. Harshitha M, Assistant Professor, PES University



\-  \*\*Live Demo:\*\* https://creative-connect-e6v5.onrender.com  

\-  \*\*GitHub Repository:\*\* https://github.com/ishikaabiswas14-bit/creative-connect



\---



\##  Abstract



Creative Connect is an intelligent marketplace that unifies artist discovery, venue booking, trusted payments, and negotiation for the creative arts industry in India. Its core innovation is a \*\*Hybrid Recommendation Engine\*\* combining:



\- \*\*Content-Based Filtering (TF-IDF + Cosine Similarity)\*\* to solve the cold-start problem for new artists with zero booking history.

\- \*\*Collaborative Filtering (k-NN)\*\* for history-based matching.

\- \*\*K-Means Clustering\*\* for automated artist tiering (Budget, Mid-Tier, Premium).



The platform also features a \*\*simulated Escrow Wallet\*\* (deposit → hold → completion → release/dispute), in-app \*\*price-lock negotiation\*\*, multi-level document verification, reviews, and live \*\*Chart.js analytics dashboards\*\*.



\---



\##  Problem Statement



The creative arts gig economy faces a critical discovery challenge:



\- Approximately \*\*95% of gig workers have little or no booking history\*\*, so traditional recommendation systems fail to recommend them.

\- Existing platforms suffer from \*\*popularity bias\*\* (new artists are never seen).

\- \*\*No secure escrow protection\*\* leaves artists vulnerable to non-payment.

\- Negotiation happens \*\*off-platform\*\* (WhatsApp/Instagram) with no price locking or structured scheduling.



\---



\##  Proposed Solution



1\. \*\*Hybrid AI Matchmaking\*\* — TF-IDF content features + k-NN collaborative signal + K-Means tiering.

2\. \*\*Cold-Start Solution\*\* — New artists are ranked using profile features (category, city, experience, price) instead of booking history.

3\. \*\*Real-Time Negotiation\*\* — Built-in chat to propose and lock prices.

4\. \*\*Dynamic Escrow Wallet\*\* — Deposit → Hold → Completion → Release (7-day auto-settlement / dispute flow).

5\. \*\*Trust \& Verification\*\* — Multi-level document verification, ratings, and reviews.

6\. \*\*Analytics Dashboard\*\* — Live business insights using Chart.js.



\---



\##  Dataset \& Scale



\- \*\*10,000\*\* enriched artists

\- \*\*5,000\*\* venues

\- \*\*493\*\* Indian cities

\- \*\*8\*\* artist categories: Singer, DJ, Dancer, Painter, Photographer, Chef, Makeup Artist, Mehndi Artist

\- \*\*14\*\* relational tables in TiDB Cloud (MySQL-compatible)



\---



\##  Tech Stack



| Layer | Technologies |

|---|---|

| Backend | Python, Flask, Gunicorn, REST APIs |

| AI / ML | scikit-learn (TF-IDF, Cosine Similarity, k-NN, K-Means), Pandas, NumPy |

| Database | TiDB Cloud Starter (MySQL-compatible, TLS/SSL with `ca.pem`) |

| Frontend | HTML5, CSS3 (Glassmorphism UI), JavaScript ES6, Chart.js |

| Auth / Security | SHA-256 password hashing, CORS, environment variables |

| Deployment | Render (Singapore) + TiDB Cloud (AWS Singapore) |

| Dev Tools | VS Code, Git, GitHub, PowerShell, MySQL Workbench |



\---



\##  Architecture



A unified Flask WSGI application (`wsgi.py`) merges six API modules into one service:



```text

Browser (HTML / JS / Chart.js)

&#x20;       │

&#x20;       ▼

Gunicorn + Flask (wsgi.py)

&#x20;       ├── api\_mysql.py        → AI recommender (TF-IDF + k-NN + K-Means)

&#x20;       ├── auth\_api.py         → Register / Login

&#x20;       ├── booking\_api.py      → Bookings, wallet, escrow, chat

&#x20;       ├── verification\_api.py → Document verification

&#x20;       ├── revenue\_api.py      → Revenue split \& projections

&#x20;       └── review\_api.py       → Ratings \& reviews

&#x20;       │

&#x20;       ▼

TiDB Cloud (creative\_connect — 14 tables, TLS via ca.pem)

```



\### Key project files

\- `wsgi.py` — unified Flask entry point used by Gunicorn on Render

\- `dataset\_generation/ai\_model/api\_mysql.py` — hybrid recommender + `/recommend` API

\- `dataset\_generation/ai\_model/db\_config.py` — loads `.env` and TiDB TLS config

\- `dataset\_generation/ai\_model/frontend/` — HTML, CSS, JS pages

\- `schema.sql` — 14-table database schema

\- `ca.pem` — TiDB Cloud CA certificate (public, required for TLS)



\---



\##  Local Setup



\### 1. Clone the repository

```bash

git clone https://github.com/ishikaabiswas14-bit/creative-connect.git

cd creative-connect

```



\### 2. Install dependencies

```bash

pip install -r requirements.txt

```



\### 3. Create `.env` in the project root

```env

DB\_HOST=your-tidb-host

DB\_PORT=4000

DB\_USER=your-prefix.root

DB\_PASSWORD=your-tidb-password

DB\_NAME=creative\_connect

CA\_CERT\_PATH=./ca.pem

SECRET\_KEY=your-long-random-secret

```



\### 4. Place the TiDB CA certificate

Put `ca.pem` in the project root (already committed).



\### 5. Run locally

```bash

python wsgi.py

```

Open: `http://127.0.0.1:5000`



\---



\##  Deployment (Render + TiDB Cloud)



\- \*\*Build Command:\*\* `pip install -r requirements.txt`

\- \*\*Start Command:\*\* `gunicorn -b 0.0.0.0:$PORT wsgi:app`

\- \*\*Region:\*\* Singapore

\- \*\*Environment Variables on Render:\*\*

&#x20; `DB\_HOST`, `DB\_PORT`, `DB\_USER`, `DB\_PASSWORD`, `DB\_NAME`, `CA\_CERT\_PATH`, `SECRET\_KEY`



> Note: Render Free instances spin down after 15 minutes of inactivity, so the first request after idle may take \~50 seconds to wake up.



\---



\##  Literature Survey Highlights



1\. \*\*Smart Contract Escrow for Decentralised Freelancing Platforms\*\* (Kumari et al., 2026) — motivated the 7-day auto-settlement escrow logic.

2\. \*\*Decentralized Freelancing Platform with Smart-Contract Escrow \& AI Talent Matching\*\* (Murthy et al., 2026) — validated end-to-end AI booking + payment workflow.

3\. \*\*AI-Powered Freelancing Platform with Escrow Payments and Skill Verification\*\* (Swaroop et al., 2025) — confirmed escrow + AI matching as industry direction.

4\. \*\*Cross-Task Collaborative Meta-Learning for Cold-Start Recommendations\*\* (Du et al., 2025) — validated cold-start as a major research challenge.

5\. \*\*Dual Enhanced Meta-Learning With Adaptive Task Scheduler for Cold-Start Recommendation\*\* (He et al., 2025) — cold-start academic grounding.

6\. \*\*FairCoRe: Fairness-Aware Recommendation\*\* (Bin et al., 2025) — supported content-based filtering under uncertainty.

7\. \*\*Personalized Recommendation System Based on Meta-Learning in Gig Economy\*\* (Ma et al., 2024) — foundational paper showing 95% of gig workers lack history.

8\. \*\*Enhanced Freelance Matching: Integrated Data Analysis and ML Techniques\*\* (Sahnoun \& Elhadjamor, 2024) — technical blueprint for TF-IDF + k-NN + cosine similarity.

9\. \*\*Clustering-Based Frequent Pattern Mining for Cold-Start\*\* (Kannout et al., 2024) — motivated K-Means tiering + clustering.

10\. \*\*Evaluation of Trust in Blockchain-Based Crowdwork Systems (Creative Industry)\*\* (Hartono et al., 2023) — motivated verification badges and escrow trust features.



\---



\## Limitations \& Future Work



\- Escrow payments are \*\*simulated\*\* — no live Razorpay/Stripe gateway integrated yet.

\- Dataset is \*\*synthetic / enriched\*\* for academic demonstration.

\- Render Free tier has cold-start delay (\~50s after inactivity).

\- Future improvements:

&#x20; - Meta-learning / adaptive cold-start models

&#x20; - bcrypt / Argon2 password hashing

&#x20; - Live payment gateway integration

&#x20; - Real-time WebSocket chat (Socket.IO)

&#x20; - Live video KYC verification

&#x20; - Real user feedback data collection



\---

