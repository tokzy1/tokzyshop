# Приём оплаты в боте: Telegram Stars, CryptoBot, ручное подтверждение (карта/СБП по чеку)
import os, json, re, time, base64, math, asyncio, random, urllib.request
from telegram import Update, InlineKeyboardButton as B, InlineKeyboardMarkup as M, LabeledPrice
from telegram.ext import (CommandHandler, CallbackQueryHandler, MessageHandler, PreCheckoutQueryHandler,
                          ContextTypes, ApplicationHandlerStop, filters)

BASE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://tokzy1.github.io/tokzyshop/"
F_ORD, F_CFG = os.path.join(BASE, "pay_orders.json"), os.path.join(BASE, "pay_config.json")

def jload(p, d):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return d

def jsave(p, x):
    json.dump(x, open(p, "w", encoding="utf-8"), ensure_ascii=False)

def cfg():
    c = {"stars_per_rub": 0.6, "card_text": "", "crypto": "", "support": "@TT_TOKZY"}
    c.update(jload(F_CFG, {}))
    return c

def owner():
    try:
        return int(re.search(r"\d{5,}", open(os.path.join(BASE, "owner.txt"), encoding="utf-8").read()).group(0))
    except Exception:
        return 0

def fetch(path):
    return urllib.request.urlopen(SITE + path + "?t=%d" % time.time(), timeout=15).read().decode()

def site_prices():
    out = {"MARKUP": 50, "OVR": {}, "ADD": [], "HIDE": [], "NEWCAT": []}
    txt = fetch("prices.js")
    for k in out:
        m = re.search(r"window\.%s\s*=\s*(.*?);\s*$" % k, txt, re.M)
        if m:
            try:
                out[k] = json.loads(m.group(1))
            except Exception:
                pass
    return out

def resolve(code):
    try:
        c, i, r = code.split("-", 2)
        pid = base64.urlsafe_b64decode(r + "=" * (-len(r) % 4)).decode()
        cat, P = json.loads(fetch("catalog.json")), site_prices()
        names = {x["id"]: x["n"] for x in cat}
        names.update({n["id"]: n["n"] for n in P["NEWCAT"]})
        if c not in names:
            return None
        if i.startswith("a"):
            a = P["ADD"][int(i[1:])]
            if a["c"] != c:
                return None
            item, price = a["n"], a["p"]
        else:
            it = next(x["items"] for x in cat if x["id"] == c)[int(i)]
            item = it[0]
            price = P["OVR"].get(c + "|" + item)
            if price is None and it[2]:
                price = it[2] + P["MARKUP"]
        if c + "|" + item in P["HIDE"]:
            return None
        return {"cat": names[c], "item": item, "price": price, "pid": pid}
    except Exception:
        return None

async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not ctx.args:
        return
    o = await asyncio.to_thread(resolve, ctx.args[0])
    msg = update.message
    if not o:
        await msg.reply_text("Не удалось найти товар. Откройте магазин и выберите товар заново.")
        raise ApplicationHandlerStop
    if not o["price"]:
        await msg.reply_text("Цена на этот товар по запросу. Напишите " + cfg()["support"])
        raise ApplicationHandlerStop
    oid = "%06x" % random.randrange(16 ** 6)
    u, orders = update.effective_user, jload(F_ORD, {})
    orders[oid] = dict(o, uid=u.id, user=u.username or u.full_name, t=int(time.time()), st="new")
    jsave(F_ORD, orders)
    c, kb = cfg(), [[B("⭐ Telegram Stars", callback_data="pay:%s:s" % oid)]]
    if c["crypto"]:
        kb.append([B("💎 CryptoBot (крипта)", callback_data="pay:%s:c" % oid)])
    if c["card_text"]:
        kb.append([B("💳 Карта / СБП (по чеку)", callback_data="pay:%s:m" % oid)])
    await msg.reply_text("🧾 Заказ %s\n%s — %s\nВаш ID: %s\nК оплате: %s ₽\n\nВыберите способ оплаты:" %
                         (oid, o["cat"], o["item"], o["pid"], o["price"]), reply_markup=M(kb))
    raise ApplicationHandlerStop

def crypto(method, data):
    req = urllib.request.Request("https://pay.crypt.bot/api/" + method, data=json.dumps(data).encode(),
        headers={"Crypto-Pay-API-Token": cfg()["crypto"], "Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=20).read().decode())

async def paid(bot, oid, how):
    orders = jload(F_ORD, {})
    o = orders.get(oid)
    if not o or o["st"] == "paid":
        return
    o["st"] = "paid"
    jsave(F_ORD, orders)
    await bot.send_message(o["uid"], "✅ Оплата получена (заказ %s). Заказ принят, скоро выдам товар." % oid)
    if owner():
        await bot.send_message(owner(), "💰 ОПЛАЧЕНО (%s)\nЗаказ %s\n%s — %s\nID: %s\nСумма: %s ₽\nПокупатель: %s" %
                               (how, oid, o["cat"], o["item"], o["pid"], o["price"], o["user"]))

async def poll(bot, oid, inv):
    for _ in range(180):
        await asyncio.sleep(10)
        try:
            r = await asyncio.to_thread(crypto, "getInvoices", {"invoice_ids": str(inv)})
            items = (r.get("result") or {}).get("items") or []
            if items and items[0].get("status") == "paid":
                return await paid(bot, oid, "CryptoBot")
        except Exception:
            pass

async def cb_pay(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    _, oid, how = q.data.split(":")
    o = jload(F_ORD, {}).get(oid)
    if not o or o["st"] == "paid":
        return
    cid = q.message.chat_id
    if how == "s":
        stars = max(1, math.ceil(o["price"] * cfg()["stars_per_rub"]))
        await ctx.bot.send_invoice(chat_id=cid, title=o["item"][:32], description="%s, ID %s" % (o["cat"], o["pid"]),
            payload=oid, provider_token="", currency="XTR", prices=[LabeledPrice(o["item"][:30], stars)])
    elif how == "c":
        try:
            r = await asyncio.to_thread(crypto, "createInvoice", {"currency_type": "fiat", "fiat": "RUB",
                "amount": str(o["price"]), "description": (o["cat"] + " " + o["item"])[:200], "payload": oid, "expires_in": 1800})
            inv = r["result"]
            await ctx.bot.send_message(cid, "Оплатите по ссылке (30 минут):\n" + inv["bot_invoice_url"])
            asyncio.create_task(poll(ctx.bot, oid, inv["invoice_id"]))
        except Exception:
            await ctx.bot.send_message(cid, "Не получилось создать счёт CryptoBot. Выберите другой способ или напишите " + cfg()["support"])
    else:
        ctx.user_data["rcpt"] = oid
        await ctx.bot.send_message(cid, "%s\n\nСумма: %s ₽, номер заказа: %s\nПосле оплаты пришлите сюда скриншот чека." %
                                   (cfg()["card_text"], o["price"], oid))

async def receipt(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    oid = ctx.user_data.get("rcpt")
    o = jload(F_ORD, {}).get(oid) if oid else None
    if not o or o["st"] == "paid" or not owner():
        return
    m = update.message
    await ctx.bot.forward_message(owner(), m.chat_id, m.message_id)
    await ctx.bot.send_message(owner(), "🧾 Чек по заказу %s\n%s — %s\nID: %s\nСумма: %s ₽\nПокупатель: %s" %
        (oid, o["cat"], o["item"], o["pid"], o["price"], o["user"]),
        reply_markup=M([[B("✅ Оплачено", callback_data="ok:" + oid), B("❌ Отклонить", callback_data="no:" + oid)]]))
    await m.reply_text("Чек получен, проверяю. Это займёт немного времени.")

async def cb_adm(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != owner():
        return
    act, oid = q.data.split(":")
    if act == "ok":
        await paid(ctx.bot, oid, "по чеку")
        await q.edit_message_text(q.message.text + "\n\n✅ Подтверждено")
    else:
        o = jload(F_ORD, {}).get(oid)
        if o:
            await ctx.bot.send_message(o["uid"], "Платёж по заказу %s не подтверждён. Напишите %s" % (oid, cfg()["support"]))
        await q.edit_message_text(q.message.text + "\n\n❌ Отклонено")

async def pre(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    o = jload(F_ORD, {}).get(update.pre_checkout_query.invoice_payload)
    await update.pre_checkout_query.answer(ok=bool(o and o["st"] != "paid"), error_message="Заказ уже оплачен или не найден")

async def got_stars(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await paid(ctx.bot, update.message.successful_payment.invoice_payload, "Stars")

async def paycfg(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != owner():
        return
    a, c = ctx.args, jload(F_CFG, {})
    if len(a) >= 2 and a[0] in ("stars", "card", "crypto", "support"):
        v = " ".join(a[1:])
        c[{"stars": "stars_per_rub", "card": "card_text", "crypto": "crypto", "support": "support"}[a[0]]] = float(v) if a[0] == "stars" else v
        jsave(F_CFG, c)
        if a[0] == "crypto":
            try:
                await update.message.delete()
            except Exception:
                pass
        await ctx.bot.send_message(update.effective_chat.id, "✅ Сохранено: " + a[0])
        return
    k = cfg()
    await update.message.reply_text("Настройки оплаты:\n⭐ Stars на 1 ₽: %s\n💎 CryptoBot: %s\n💳 Реквизиты: %s\nКонтакт: %s\n\nИзменить:\n/paycfg stars 0.6\n/paycfg card Сбер 0000 0000 0000 0000, Имя Ф.\n/paycfg crypto ТОКЕН\n/paycfg support @ник" %
        (k["stars_per_rub"], "включён" if k["crypto"] else "выключен", k["card_text"] or "не заданы", k["support"]))

def register(app):
    app.add_handler(CommandHandler("start", start), group=-1)
    app.add_handler(CommandHandler("paycfg", paycfg))
    app.add_handler(CallbackQueryHandler(cb_pay, pattern=r"^pay:"))
    app.add_handler(CallbackQueryHandler(cb_adm, pattern=r"^(ok|no):"))
    app.add_handler(PreCheckoutQueryHandler(pre))
    app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, got_stars))
    app.add_handler(MessageHandler(filters.PHOTO | filters.Document.ALL, receipt), group=1)
