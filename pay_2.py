# Приём оплаты в боте:
# ⭐ Stars, 💎 CryptoBot, 💳 карта/СБП онлайн (Telegram Payments, токен от BotFather),
# 💳 карта/СБП по чеку, 🪙 крипта на кошелёк (по хешу/скрину), 👛 баланс, 🎟 промокоды
import os, json, re, time, base64, math, asyncio, random, urllib.request
from telegram import Update, InlineKeyboardButton as B, InlineKeyboardMarkup as M, LabeledPrice
from telegram.ext import (CommandHandler, CallbackQueryHandler, MessageHandler, PreCheckoutQueryHandler,
                          ContextTypes, ApplicationHandlerStop, filters)

BASE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://tokzy1.github.io/tokzyshop/"
F_ORD, F_CFG = os.path.join(BASE, "pay_orders.json"), os.path.join(BASE, "pay_config.json")
F_BAL, F_PRM = os.path.join(BASE, "pay_balance.json"), os.path.join(BASE, "pay_promos.json")


def jload(p, d):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return d


def jsave(p, x):
    json.dump(x, open(p, "w", encoding="utf-8"), ensure_ascii=False)


def cfg():
    c = {"stars_per_rub": 0.6, "card_text": "", "crypto": "", "support": "@TT_TOKZY", "yk": "", "wallet": ""}
    c.update(jload(F_CFG, {}))
    return c


def owner():
    try:
        return int(re.search(r"\d{5,}", open(os.path.join(BASE, "owner.txt"), encoding="utf-8").read()).group(0))
    except Exception:
        return 0


def fmt(x):
    x = round(float(x), 2)
    return str(int(x)) if x == int(x) else "%.2f" % x


def balance(uid):
    return float(jload(F_BAL, {}).get(str(uid), 0))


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
            if price is None and len(it) > 2 and it[2]:
                price = it[2] + P["MARKUP"]
        if c + "|" + item in P["HIDE"]:
            return None
        return {"cat": names[c], "item": item, "price": price, "pid": pid}
    except Exception:
        return None


# ---------- заказ: текст и кнопки ----------

def order_text(oid, o):
    t = "🧾 Заказ %s\n%s — %s\nВаш ID: %s\n" % (oid, o["cat"], o["item"], o["pid"])
    if o.get("promo"):
        t += "🎟 Промокод %s: −%s ₽\n" % (o["promo"], fmt(o["orig"] - o["price"]))
    return t + "К оплате: %s ₽\n\nВыберите способ оплаты:" % fmt(o["price"])


def order_kb(oid, o):
    c = cfg()
    kb = [[B("⭐ Telegram Stars", callback_data="pay:%s:s" % oid)]]
    if c["yk"]:
        kb.append([B("💳 Карта / СБП (онлайн)", callback_data="pay:%s:y" % oid)])
    if c["crypto"]:
        kb.append([B("💎 CryptoBot (крипта)", callback_data="pay:%s:c" % oid)])
    if c["wallet"]:
        kb.append([B("🪙 Крипта на кошелёк", callback_data="pay:%s:w" % oid)])
    if c["card_text"]:
        kb.append([B("💳 Карта / СБП (по чеку)", callback_data="pay:%s:m" % oid)])
    bal = balance(o["uid"])
    if bal >= o["price"] > 0:
        kb.append([B("👛 С баланса (%s ₽)" % fmt(bal), callback_data="pay:%s:b" % oid)])
    if jload(F_PRM, {}) and not o.get("promo"):
        kb.append([B("🎟 Есть промокод", callback_data="pay:%s:p" % oid)])
    return M(kb)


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
    await msg.reply_text(order_text(oid, orders[oid]), reply_markup=order_kb(oid, orders[oid]))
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
    if o.get("promo"):  # списываем использование промокода только при оплате
        pr = jload(F_PRM, {})
        p = pr.get(o["promo"])
        if p:
            p["left"] = p.get("left", 1) - 1
            p.setdefault("used", []).append(o["uid"])
            jsave(F_PRM, pr)
    await bot.send_message(o["uid"], "✅ Оплата получена (заказ %s). Заказ принят, скоро выдам товар." % oid)
    if owner():
        extra = "\nПромокод: %s (−%s ₽)" % (o["promo"], fmt(o["orig"] - o["price"])) if o.get("promo") else ""
        await bot.send_message(owner(), "💰 ОПЛАЧЕНО (%s)\nЗаказ %s\n%s — %s\nID: %s\nСумма: %s ₽%s\nПокупатель: %s" %
                               (how, oid, o["cat"], o["item"], o["pid"], fmt(o["price"]), extra, o["user"]))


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
    if not o or o["st"] == "paid" or o["uid"] != q.from_user.id:
        return
    cid = q.message.chat_id
    c = cfg()
    if how == "s":
        stars = max(1, math.ceil(o["price"] * c["stars_per_rub"]))
        await ctx.bot.send_invoice(chat_id=cid, title=o["item"][:32], description="%s, ID %s" % (o["cat"], o["pid"]),
            payload=oid, provider_token="", currency="XTR", prices=[LabeledPrice(o["item"][:30], stars)])
    elif how == "y":
        if not c["yk"]:
            return
        await ctx.bot.send_invoice(chat_id=cid, title=o["item"][:32], description="%s, ID %s" % (o["cat"], o["pid"]),
            payload=oid, provider_token=c["yk"], currency="RUB",
            prices=[LabeledPrice(o["item"][:30], int(round(o["price"] * 100)))])
    elif how == "c":
        try:
            r = await asyncio.to_thread(crypto, "createInvoice", {"currency_type": "fiat", "fiat": "RUB",
                "amount": fmt(o["price"]), "description": (o["cat"] + " " + o["item"])[:200], "payload": oid, "expires_in": 1800})
            inv = r["result"]
            await ctx.bot.send_message(cid, "Оплатите по ссылке (30 минут):\n" + inv["bot_invoice_url"])
            asyncio.create_task(poll(ctx.bot, oid, inv["invoice_id"]))
        except Exception:
            await ctx.bot.send_message(cid, "Не получилось создать счёт CryptoBot. Выберите другой способ или напишите " + c["support"])
    elif how == "w":
        ctx.user_data["rcpt"] = oid
        await ctx.bot.send_message(cid, "%s\n\nСумма: %s ₽ (в эквиваленте по курсу), заказ: %s\n"
            "После перевода пришлите сюда хеш транзакции (TXID) или скриншот." % (c["wallet"], fmt(o["price"]), oid))
    elif how == "b":
        bal = jload(F_BAL, {})
        k = str(o["uid"])
        if float(bal.get(k, 0)) < o["price"]:
            await ctx.bot.send_message(cid, "Недостаточно средств на балансе.")
            return
        bal[k] = round(float(bal[k]) - o["price"], 2)
        jsave(F_BAL, bal)
        await paid(ctx.bot, oid, "баланс")
    elif how == "p":
        ctx.user_data["promo_for"] = oid
        await ctx.bot.send_message(cid, "Введите промокод одним сообщением:")
    else:
        ctx.user_data["rcpt"] = oid
        await ctx.bot.send_message(cid, "%s\n\nСумма: %s ₽, номер заказа: %s\nПосле оплаты пришлите сюда скриншот чека." %
                                   (c["card_text"], fmt(o["price"]), oid))


async def apply_promo(update, ctx, oid, code):
    msg, orders = update.message, jload(F_ORD, {})
    o = orders.get(oid)
    if not o or o["st"] == "paid" or o["uid"] != update.effective_user.id:
        return
    code = code.strip().upper()
    p = jload(F_PRM, {}).get(code)
    if o.get("promo"):
        await msg.reply_text("К этому заказу промокод уже применён.")
    elif not p or p.get("left", 0) <= 0 or o["uid"] in p.get("used", []):
        await msg.reply_text("Промокод не найден или уже недействителен.")
    else:
        base = o.get("orig", o["price"])
        d = base * p["val"] / 100 if p["type"] == "pct" else p["val"]
        o.update(orig=base, price=max(1, round(base - d, 2)), promo=code)
        jsave(F_ORD, orders)
    await msg.reply_text(order_text(oid, o), reply_markup=order_kb(oid, o))


async def text_in(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    oid = ctx.user_data.pop("promo_for", None)
    if oid:
        return await apply_promo(update, ctx, oid, update.message.text or "")
    if ctx.user_data.get("rcpt"):
        await receipt(update, ctx)


async def receipt(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    oid = ctx.user_data.get("rcpt")
    o = jload(F_ORD, {}).get(oid) if oid else None
    if not o or o["st"] == "paid" or not owner():
        return
    ctx.user_data.pop("rcpt", None)
    m = update.message
    await ctx.bot.forward_message(owner(), m.chat_id, m.message_id)
    await ctx.bot.send_message(owner(), "🧾 Чек/платёж по заказу %s\n%s — %s\nID: %s\nСумма: %s ₽\nПокупатель: %s" %
        (oid, o["cat"], o["item"], o["pid"], fmt(o["price"]), o["user"]),
        reply_markup=M([[B("✅ Оплачено", callback_data="ok:" + oid), B("❌ Отклонить", callback_data="no:" + oid)]]))
    await m.reply_text("Получил, проверяю. Это займёт немного времени.")


async def cb_adm(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != owner():
        return
    act, oid = q.data.split(":")
    if act == "ok":
        await paid(ctx.bot, oid, "по чеку/хешу")
        await q.edit_message_text(q.message.text + "\n\n✅ Подтверждено")
    else:
        o = jload(F_ORD, {}).get(oid)
        if o:
            await ctx.bot.send_message(o["uid"], "Платёж по заказу %s не подтверждён. Напишите %s" % (oid, cfg()["support"]))
        await q.edit_message_text(q.message.text + "\n\n❌ Отклонено")


async def pre(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    o = jload(F_ORD, {}).get(update.pre_checkout_query.invoice_payload)
    await update.pre_checkout_query.answer(ok=bool(o and o["st"] != "paid"), error_message="Заказ уже оплачен или не найден")


async def got_pay(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    sp = update.message.successful_payment
    await paid(ctx.bot, sp.invoice_payload, "Stars" if sp.currency == "XTR" else "карта/СБП онлайн")


# ---------- команды пользователя ----------

async def cmd_balance(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👛 Ваш баланс: %s ₽\nПополнение: напишите %s" % (fmt(balance(update.effective_user.id)), cfg()["support"]))


# ---------- команды владельца ----------

async def paycfg(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != owner():
        return
    a, c = ctx.args, jload(F_CFG, {})
    keys = {"stars": "stars_per_rub", "card": "card_text", "crypto": "crypto", "support": "support", "yk": "yk", "wallet": "wallet"}
    if len(a) >= 2 and a[0] in keys:
        v = " ".join(a[1:])
        if v == "-" and a[0] != "stars":
            v = ""
        try:
            c[keys[a[0]]] = float(v) if a[0] == "stars" else v
        except ValueError:
            await update.message.reply_text("Нужно число, например: /paycfg stars 0.6")
            return
        jsave(F_CFG, c)
        if a[0] in ("crypto", "yk"):  # токены не оставляем в чате
            try:
                await update.message.delete()
            except Exception:
                pass
        await ctx.bot.send_message(update.effective_chat.id, "✅ Сохранено: " + a[0])
        return
    k = cfg()
    on = lambda v: "включено" if v else "выключено"
    await update.message.reply_text(
        "Настройки оплаты:\n⭐ Stars на 1 ₽: %s\n💳 Карта/СБП онлайн: %s\n💎 CryptoBot: %s\n🪙 Кошелёк: %s\n💳 Реквизиты (по чеку): %s\nКонтакт: %s\n\n"
        "Изменить:\n/paycfg stars 0.6\n/paycfg yk ТОКЕН_ПРОВАЙДЕРА (из @BotFather → Payments)\n/paycfg crypto ТОКЕН\n"
        "/paycfg wallet USDT TRC20: Txxxx...\n/paycfg card Сбер 0000 0000 0000 0000, Имя Ф.\n/paycfg support @ник\n"
        "Отключить способ: /paycfg yk -  (просто дефис)\n\n"
        "Баланс: /addbal ID_юзера сумма\nПромокоды: /promo" %
        (k["stars_per_rub"], on(k["yk"]), on(k["crypto"]), k["wallet"] or "не задан", k["card_text"] or "не заданы", k["support"]))


async def addbal(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != owner():
        return
    try:
        uid, s = str(int(ctx.args[0])), float(ctx.args[1].replace(",", "."))
    except Exception:
        await update.message.reply_text("Формат: /addbal ID_юзера сумма (можно с минусом)")
        return
    bal = jload(F_BAL, {})
    bal[uid] = round(float(bal.get(uid, 0)) + s, 2)
    jsave(F_BAL, bal)
    await update.message.reply_text("✅ Баланс %s: %s ₽" % (uid, fmt(bal[uid])))
    if s > 0:
        try:
            await ctx.bot.send_message(int(uid), "👛 Баланс пополнен на %s ₽. Сейчас: %s ₽" % (fmt(s), fmt(bal[uid])))
        except Exception:
            pass


async def promo(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != owner():
        return
    a, pr = ctx.args, jload(F_PRM, {})
    try:
        if a and a[0] == "add":
            code, val, uses = a[1].upper(), a[2], int(a[3]) if len(a) > 3 else 1
            pr[code] = {"type": "pct", "val": float(val[:-1])} if val.endswith("%") else {"type": "rub", "val": float(val)}
            pr[code].update(left=uses, used=[])
            jsave(F_PRM, pr)
            await update.message.reply_text("✅ Промокод %s создан" % code)
            return
        if a and a[0] == "del":
            pr.pop(a[1].upper(), None)
            jsave(F_PRM, pr)
            await update.message.reply_text("🗑 Удалён")
            return
    except Exception:
        pass
    rows = ["%s — %s, осталось %s" % (k, ("%s%%" % fmt(v["val"])) if v["type"] == "pct" else ("%s ₽" % fmt(v["val"])), v.get("left", 0))
            for k, v in pr.items()]
    await update.message.reply_text("Промокоды:\n" + ("\n".join(rows) or "нет") +
        "\n\n/promo add КОД 10% 50  — скидка 10%, 50 использований\n/promo add КОД 100 1  — скидка 100 ₽, 1 использование\n/promo del КОД")


def register(app):
    app.add_handler(CommandHandler("start", start), group=-1)
    app.add_handler(CommandHandler("paycfg", paycfg))
    app.add_handler(CommandHandler("addbal", addbal))
    app.add_handler(CommandHandler("promo", promo))
    app.add_handler(CommandHandler("balance", cmd_balance))
    app.add_handler(CallbackQueryHandler(cb_pay, pattern=r"^pay:"))
    app.add_handler(CallbackQueryHandler(cb_adm, pattern=r"^(ok|no):"))
    app.add_handler(PreCheckoutQueryHandler(pre))
    app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, got_pay))
    app.add_handler(MessageHandler(filters.PHOTO | filters.Document.ALL, receipt), group=1)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_in), group=1)
