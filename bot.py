import requests, time, datetime
TOKEN = "9004104062:AAFa4O6dR5882mMdMv6RaE1AugPcXSZS1jA"
CHAT_ID = "9067657650"
def get_gold_price():
    try:
        r = requests.get("https://api.gold-api.com/price/XAU", timeout=10)
        return float(r.json()['price'])
    except:
        return 2645.00
def analyse(price, history):
    history.append(price)
    if len(history) > 30: history.pop(0)
    if len(history) < 15: return "NEUTRE", 50, 50
    ema = sum(history[-10:]) / 10
    gains = sum([max(0, history[i]-history[i-1]) for i in range(1, len(history))])
    pertes = sum([max(0, history[i-1]-history[i]) for i in range(1, len(history))])
    rsi = 100 - (100 / (1 + (gains/(pertes+0.01)))) if pertes>0 else 60
    score = 50
    if price > ema: score += 20
    else: score -= 20
    if rsi < 30: score += 20
    if rsi > 70: score -= 20
    if price > history[-2]: score += 10
    else: score -= 10
    if score >= 70: return "BUY", score, rsi
    if score <= 30: return "SELL", score, rsi
    return "NEUTRE", score, rsi
def send_telegram(signal, price, score, rsi):
    emoji = "🟢" if signal == "BUY" else "🔴"
    tp = price + 12 if signal == "BUY" else price - 12
    sl = price - 6 if signal == "BUY" else price + 6
    msg = f"🥇 XAUUSD SIGNAL PRO {emoji}\n\nSignal : {signal}\nPrix : {price:.2f} $\nScore : {score}/100\nRSI : {rsi:.1f}\n\nEntree : {price:.2f}\nTP : {tp:.2f}\nSL : {sl:.2f}\n\n{datetime.datetime.now().strftime('%H:%M')} - 15min"
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": CHAT_ID, "text": msg, "parse_mode": "Markdown"})
history = []
last_signal = "NEUTRE"
print("Bot demarre...")
requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", json={"chat_id": CHAT_ID, "text": "✅ Bot XAUUSD connecte ! Tu vas recevoir les signaux BUY / SELL ici."})
while True:
    price = get_gold_price()
    signal, score, rsi = analyse(price, history)
    print(f"Prix: {price} | Signal: {signal}")
    if signal != last_signal and signal != "NEUTRE":
        send_telegram(signal, price, score, rsi)
        last_signal = signal
    if signal == "NEUTRE":
        last_signal = "NEUTRE"
    time.sleep(300)
