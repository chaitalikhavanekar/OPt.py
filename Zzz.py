"""
Streamlit app: Illiquid Option / Algo Wash Trade Simulation

Save this file as `streamlit_algo_simulation.py` and run with:
    pip install streamlit pandas matplotlib
    streamlit run streamlit_algo_simulation.py

This app simulates an algorithm acting as both buyer and seller in an illiquid option
market. It demonstrates how wash trades can push the price above the fair value,
leading a human trader to buy high and incur losses when the algo resets the market.
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from io import StringIO

# -----------------------------------------------
# Streamlit UI setup
# -----------------------------------------------
st.set_page_config(page_title="Algo Option Simulation", layout="wide")
st.title("💹 Illiquid Option Market Simulation (Algo vs Human)")

st.markdown("""
This simulation shows how an algorithm (acting as both buyer and seller)
can manipulate an illiquid option price.  
The algo starts with a **bid at 20** and an **ask at 80**.  
When a human places a buy order slightly above the bid (at 21),  
the algo gradually raises its own bid to **22**, **30**, ... until it reaches  
the **fair value (40)** and beyond, eventually selling to the human at **48 (20% above fair value)**.  
Then it resets to 20/100, leaving the human at a loss.
""")

# -----------------------------------------------
# Parameters
# -----------------------------------------------
col1, col2, col3 = st.columns(3)
with col1:
    fair_price = st.number_input("Fair Value of Option", value=40)
with col2:
    human_entry_price = st.number_input("Human Entry Price", value=21)
with col3:
    markup = st.slider("Algo Markup Above Fair Value (%)", 10, 50, 20)

# -----------------------------------------------
# Simulation Logic
# -----------------------------------------------
initial_bid = 20
initial_ask = 80

algo_trades = []
price = initial_bid

# Algo pushes price up
while price < fair_price:
    next_price = min(price + 5, fair_price)
    algo_trades.append({"Trader": "Algo", "Action": "Buy", "Price": next_price})
    price = next_price

# Human enters and algo sells 20% above fair value
sell_price = fair_price * (1 + markup / 100)
algo_trades.append({"Trader": "Human", "Action": "Buy", "Price": sell_price})
algo_trades.append({"Trader": "Algo", "Action": "Sell", "Price": sell_price})

# Reset to illiquid market again
algo_trades.append({"Trader": "Algo", "Action": "Reset Bid", "Price": initial_bid})
algo_trades.append({"Trader": "Algo", "Action": "Reset Ask", "Price": initial_ask})

df = pd.DataFrame(algo_trades)

# -----------------------------------------------
# Results
# -----------------------------------------------
st.subheader("📊 Trade Log")
st.dataframe(df, use_container_width=True)

# Compute P&L for human
human_loss = round(sell_price - fair_price, 2)
human_loss_pct = round((human_loss / sell_price) * 100, 2)

st.subheader("💰 Human Trader Result")
st.write(f"**Bought at:** {sell_price}")
st.write(f"**Fair Value:** {fair_price}")
st.write(f"**Unrealized Loss:** {human_loss} ({human_loss_pct}%)")

# -----------------------------------------------
# Plot
# -----------------------------------------------
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(df.index, df["Price"], marker="o", label="Transaction Price")
ax.axhline(fair_price, color="green", linestyle="--", label="Fair Value")
ax.set_title("Algo Wash Trade Simulation")
ax.set_xlabel("Trade Number")
ax.set_ylabel("Price")
ax.legend()
st.pyplot(fig)

# -----------------------------------------------
# Notes
# -----------------------------------------------
st.markdown("""
**Observation:**  
- The algo manipulates the displayed price to attract human buyers.  
- The human ends up purchasing **20% above fair value**, immediately in loss.  
- After the trade, the algo resets to its initial illiquid state.
""")
