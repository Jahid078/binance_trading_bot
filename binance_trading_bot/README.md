# Binance Futures Testnet – Simplified Trading Bot

This is a **simplified crypto trading bot** for the **Binance USDT-M Futures Testnet**, written in Python.

It is designed as a **hiring task** for the role:

> **Junior Python Developer – Crypto Trading Bot**

---

## Features

- Uses the **official Binance Futures API** through `python-binance`
- Connects to **Binance Futures Testnet (USDT-M)**  
  - Uses the base URL mentioned in the assignment:  
    `https://testnet.binancefuture.com`
- Place **Market** and **Limit** orders
- Supports **BUY** and **SELL** sides
- Simple **Stop-Limit** order implementation (Bonus)
- Command-line interface (CLI) with argument parsing & validation
- Centralized **logging**:
  - All API requests and responses
  - Errors and exceptions
  - Logs stored under `logs/bot.log`
- Clear separation of:
  - `BasicBot` class (core trading logic)
  - CLI (user input & output)
  - Logging configuration

---

## Project Structure

```text
binance_trading_bot/
├── README.md
├── requirements.txt
├── config.example.env
├── main.py              # CLI entry point
├── bot.py               # BasicBot implementation
└── logger_config.py     # Logging setup
```

---

## 1. Setup Instructions

### 1.1. Clone & Install Dependencies

```bash
pip install -r requirements.txt
```

### 1.2. Register on Binance Futures Testnet

1. Go to Binance Futures Testnet and create an account.
2. Generate **API Key** and **Secret** for **USDT-M Futures Testnet**.
3. Enable Futures permissions if required.

---

## 2. Configuration

You can pass your keys in two ways:

### Option A – Environment Variables (Recommended)

1. Copy the example config:

```bash
cp config.example.env .env
```

2. Edit `.env` and put your actual keys:

```bash
API_KEY=YOUR_TESTNET_API_KEY
API_SECRET=YOUR_TESTNET_API_SECRET
```

Then run:

```bash
export $(grep -v '^#' .env | xargs)
```

or use any other method to load environment variables.

### Option B – Pass Keys as CLI Arguments

You can also provide keys directly:

```bash
python main.py   --api-key YOUR_TESTNET_API_KEY   --api-secret YOUR_TESTNET_API_SECRET   --symbol BTCUSDT   --side BUY   --type MARKET   --quantity 0.001
```

---

## 3. Usage

### 3.1. Place a Market Order

```bash
python main.py   --symbol BTCUSDT   --side BUY   --type MARKET   --quantity 0.001
```

### 3.2. Place a Limit Order

```bash
python main.py   --symbol BTCUSDT   --side SELL   --type LIMIT   --price 90000   --quantity 0.001
```

### 3.3. Place a Stop-Limit Order (Bonus)

```bash
python main.py   --symbol BTCUSDT   --side SELL   --type STOP_LIMIT   --stop-price 88000   --price 87900   --quantity 0.001
```

### 3.4. Interactive Mode

If you call `python main.py` **without arguments**, the script will ask
you step-by-step in the terminal:

```bash
python main.py
```

You will be prompted for:

- API key & secret (if not available in env)
- Symbol
- Side (BUY / SELL)
- Order type (MARKET / LIMIT / STOP_LIMIT)
- Quantity
- Price / Stop price (if required)

---

## 4. Logging

All logs go to:

```text
logs/bot.log
```

The log includes:

- Timestamp
- Level (INFO / ERROR / DEBUG)
- Message
- API requests (parameters sent)
- Raw API responses
- Exception tracebacks for debugging

You should **attach `logs/bot.log`** when sending the assignment email.

---

## 5. How to Run a Quick Test

After setting up keys:

```bash
python main.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

Check:

- Console output → should show order status and details
- `logs/bot.log` → should contain request and response information

---

## 6. Notes

- This code is intentionally **kept simple and readable** for hiring evaluation.
- Error handling is implemented, but you can easily extend it further.
- The `BasicBot` class is written for **reusability**:
  - You can import it in other scripts
  - Or integrate it into a larger trading framework later.

---

## 7. Assignment Submission

As per the instructions, once you test the bot:

1. Push this project to GitHub (or zip the folder).
2. Attach / share the **repository link** and **log file**.
3. Send them along with your **resume** to:

- `saami@bajarangs.com`
- `nagasai@bajarangs.com`
- `chetan@bajarangs.com`

CC: `sonika@primetrade.ai`  

**Subject line:**

```text
Junior Python Developer – Crypto Trading Bot
```

Good luck and happy testing on the Binance Futures Testnet 🚀
