import re, shutil
P = "/data/data/com.termux/files/home/TOKZY_SHOP_BOT/shop_bot.py"
s = open(P, encoding="utf-8").read()
if "pay.register(app)" in s:
    raise SystemExit("уже подключено")
m = re.search(r"^([ \t]*)app\.run_polling\(", s, re.M)
if not m:
    raise SystemExit("❌ не нашёл app.run_polling, ничего не менял")
shutil.copy(P, P + ".bak22")
s = s[:m.start()] + m.group(1) + "import pay; pay.register(app)\n" + s[m.start():]
compile(s, P, "exec")
open(P, "w", encoding="utf-8").write(s)
print("✅ оплата подключена")
