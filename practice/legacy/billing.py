# -*- coding: utf-8 -*-
# billing.py -- генерация счетов. НЕ ТРОГАТЬ без согласования с бухгалтерией!!!
# автор: ушёл в 2019, документации нет
# TODO: переписать (2018)

import datetime

TAX = 0.2
_cache = {}
DEBUG = False
cnt = 0


def calc(o, t=None, flag=False, round_mode=1):
    global cnt
    cnt += 1
    if t is None:
        t = TAX
    s = 0
    lines = []
    for i in o.get("items", []):
        p = i["price_cents"] / 100.0
        q = i.get("qty", 1)
        if q > 10:
            # оптовая скидка, договорились с отделом продаж
            p = p * 0.97
        if i.get("sku", "").startswith("SVC-"):
            # услуги без НДС
            line = p * q
            lines.append((i["sku"], q, line, 0))
        else:
            line = p * q
            tx = line * t
            if round_mode == 1:
                tx = round(tx, 2)
            elif round_mode == 2:
                tx = int(tx * 100) / 100.0
            lines.append((i["sku"], q, line, tx))
        s += line
    if flag:
        # flag = клиент из старой программы лояльности
        if s > 500:
            s = s - 25
        else:
            s = s * 0.95
    tax_total = 0
    for l in lines:
        tax_total += l[3]
    total = s + tax_total
    if o.get("customer") in _cache:
        _cache[o.get("customer")] += total
    else:
        _cache[o.get("customer")] = total
    if DEBUG:
        print("calc", cnt, total)
    return round(s, 2), round(tax_total, 2), round(total, 2), lines


def make_invoice(o, flag=False):
    s, tx, tot, lines = calc(o, flag=flag)
    d = datetime.date.today()
    if d.month == 12 and d.day > 20:
        note = "Счёт будет выставлен в январе"
    else:
        note = ""
    out = "СЧЁТ\n"
    out += "Клиент: " + str(o.get("customer", "?")) + "\n"
    out += "Дата: " + d.strftime("%d.%m.%Y") + "\n"
    out += "-" * 30 + "\n"
    for l in lines:
        out += "%s x%d = %.2f (НДС %.2f)\n" % (l[0], l[1], l[2], l[3])
    out += "-" * 30 + "\n"
    out += "Без НДС: %.2f\n" % s
    out += "НДС: %.2f\n" % tx
    out += "ИТОГО: %.2f\n" % tot
    if note:
        out += note + "\n"
    if _cache.get(o.get("customer"), 0) > 10000:
        out += "VIP-клиент\n"
    return out
