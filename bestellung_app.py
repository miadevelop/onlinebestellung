"""
Online-Bestellvorgang – Streamlit Demo
Abhängigkeiten: pip install streamlit python-statemachine
Starten:        streamlit run bestellung_app.py
"""

import streamlit as st
from statemachine import StateMachine, State

# ─────────────────────────────────────────────
# Produktkatalog
# ─────────────────────────────────────────────

PRODUCTS = [
    {
        "id": "p01",
        "name": "Mechanical Keyboard TKL",
        "emoji": "⌨️",
        "price": 129.99,
        "category": "Computer",
    },
    {
        "id": "p02",
        "name": "Wireless Mouse Pro",
        "emoji": "🖱️",
        "price": 59.99,
        "category": "Computer",
    },
    {
        "id": "p03",
        "name": "27 Zoll 4K Monitor",
        "emoji": "🖥️",
        "price": 349.99,
        "category": "Computer",
    },
    {
        "id": "p04",
        "name": "USB-C Hub 7-in-1",
        "emoji": "🔌",
        "price": 39.99,
        "category": "Zubehoer",
    },
    {
        "id": "p05",
        "name": "Noise Cancelling Headset",
        "emoji": "🎧",
        "price": 89.99,
        "category": "Audio",
    },
    {
        "id": "p06",
        "name": "Webcam Full HD 1080p",
        "emoji": "📷",
        "price": 49.99,
        "category": "Computer",
    },
    {
        "id": "p07",
        "name": "Laptop-Staender Aluminium",
        "emoji": "💻",
        "price": 34.99,
        "category": "Zubehoer",
    },
    {
        "id": "p08",
        "name": "LED Schreibtischlampe",
        "emoji": "💡",
        "price": 29.99,
        "category": "Buero",
    },
    {
        "id": "p09",
        "name": "Ergonomischer Buerostuhl",
        "emoji": "🪑",
        "price": 299.99,
        "category": "Buero",
    },
    {
        "id": "p10",
        "name": "Mousepad XL Gaming",
        "emoji": "🎮",
        "price": 19.99,
        "category": "Zubehoer",
    },
    {
        "id": "p11",
        "name": "SSD 1TB extern",
        "emoji": "💾",
        "price": 79.99,
        "category": "Speicher",
    },
    {
        "id": "p12",
        "name": "HDMI Kabel 2m",
        "emoji": "🔗",
        "price": 9.99,
        "category": "Kabel",
    },
]

VERSAND_OPTIONEN = [
    {"name": "Standard (3-5 Werktage)", "preis": 3.99},
    {"name": "Express (1-2 Werktage)", "preis": 7.99},
    {"name": "Same Day", "preis": 14.99},
]

# ─────────────────────────────────────────────
# State Machine
# ─────────────────────────────────────────────


class BestellungStateMachine(StateMachine):
    in_cart = State("Warenkorb", initial=True)
    checkout_started = State("Kasse geoeffnet")
    awaiting_payment = State("Warte auf Zahlung")
    paid = State("Bezahlt")
    processing = State("In Bearbeitung")
    shipped = State("Versendet")
    delivered = State("Zugestellt")
    completed = State("Abgeschlossen", final=True)
    cancelled = State("Storniert", final=True)
    refunded = State("Erstattet", final=True)
    on_hold = State("Zurueckgestellt")

    zur_kasse = in_cart.to(checkout_started)
    adresse_gewaehlt = checkout_started.to(awaiting_payment)
    zahlung_erfolgt = awaiting_payment.to(paid)
    lager_bestaetigt = paid.to(processing)
    an_logistik = processing.to(shipped)
    zugestellt = shipped.to(delivered)
    frist_abgelaufen = delivered.to(completed)
    zurueck_warenkorb = checkout_started.to(in_cart)
    zurueck_checkout = awaiting_payment.to(checkout_started)
    stornieren = (
        in_cart.to(cancelled)
        | checkout_started.to(cancelled)
        | awaiting_payment.to(cancelled)
        | on_hold.to(cancelled)
    )
    zahlung_fehlgeschlagen = awaiting_payment.to(cancelled)
    nicht_verfuegbar = paid.to(on_hold) | processing.to(on_hold)
    support_freigegeben = on_hold.to(processing)
    ruecksendung = delivered.to(refunded) | processing.to(refunded)


# ─────────────────────────────────────────────
# Zustand-Metadaten
# ─────────────────────────────────────────────

STATE_META = {
    "in_cart": {
        "label": "Warenkorb",
        "color": "#3B82F6",
        "icon": "🛒",
        "step": 1,
        "description": "Artikel liegen im Warenkorb. Der Kunde hat noch nicht mit dem Checkout begonnen.",
    },
    "checkout_started": {
        "label": "Kasse geoeffnet",
        "color": "#8B5CF6",
        "icon": "📋",
        "step": 2,
        "description": "Der Checkout-Prozess wurde gestartet. Adresse und Versandmethode werden erfasst.",
    },
    "awaiting_payment": {
        "label": "Warte auf Zahlung",
        "color": "#F59E0B",
        "icon": "💳",
        "step": 3,
        "description": "Adresse und Versand sind gewaehlt. Das System wartet auf die Zahlungsbestaetigung.",
    },
    "paid": {
        "label": "Bezahlt",
        "color": "#10B981",
        "icon": "✅",
        "step": 4,
        "description": "Zahlung erfolgreich eingegangen. Das Lager wird zur Verfuegbarkeitsbestaetigung benachrichtigt.",
    },
    "processing": {
        "label": "In Bearbeitung",
        "color": "#06B6D4",
        "icon": "⚙️",
        "step": 5,
        "description": "Das Lager hat die Verfuegbarkeit bestaetigt. Die Bestellung wird kommissioniert und verpackt.",
    },
    "shipped": {
        "label": "Versendet",
        "color": "#6366F1",
        "icon": "🚚",
        "step": 6,
        "description": "Das Paket wurde an den Logistikdienstleister uebergeben und ist unterwegs.",
    },
    "delivered": {
        "label": "Zugestellt",
        "color": "#84CC16",
        "icon": "📦",
        "step": 7,
        "description": "Das Paket wurde erfolgreich zugestellt. Die Ruecksendefrist laeuft.",
    },
    "completed": {
        "label": "Abgeschlossen",
        "color": "#22C55E",
        "icon": "🎉",
        "step": 8,
        "description": "Die Ruecksendefrist ist abgelaufen. Die Bestellung ist vollstaendig abgeschlossen.",
    },
    "cancelled": {
        "label": "Storniert",
        "color": "#EF4444",
        "icon": "❌",
        "step": None,
        "description": "Die Bestellung wurde storniert.",
    },
    "refunded": {
        "label": "Erstattet",
        "color": "#F97316",
        "icon": "💸",
        "step": None,
        "description": "Die Ware wurde zurueckgeschickt und der Betrag erstattet.",
    },
    "on_hold": {
        "label": "Zurueckgestellt",
        "color": "#94A3B8",
        "icon": "⏸️",
        "step": None,
        "description": "Ein Artikel ist nicht verfuegbar. Der Support muss eingreifen.",
    },
}

MAIN_PATH = [
    "in_cart",
    "checkout_started",
    "awaiting_payment",
    "paid",
    "processing",
    "shipped",
    "delivered",
    "completed",
]

ACTIONS = {
    "in_cart": [
        ("zur_kasse", "Zur Kasse", "primary", "Checkout-Prozess starten"),
        ("stornieren", "Stornieren", "secondary", "Bestellung abbrechen"),
    ],
    "checkout_started": [
        (
            "adresse_gewaehlt",
            "Adresse und Versand bestaetigen",
            "primary",
            "Weiter zur Zahlung",
        ),
        ("zurueck_warenkorb", "Zurueck zum Warenkorb", "secondary", "Zurueck"),
        ("stornieren", "Stornieren", "secondary", "Bestellung abbrechen"),
    ],
    "awaiting_payment": [
        (
            "zahlung_erfolgt",
            "Zahlung simulieren (Erfolg)",
            "primary",
            "Webhook: Zahlung erfolgreich",
        ),
        (
            "zahlung_fehlgeschlagen",
            "Zahlung fehlgeschlagen",
            "secondary",
            "Webhook: Zahlung abgelehnt",
        ),
        (
            "zurueck_checkout",
            "Zurueck zur Kasse",
            "secondary",
            "Zahlungsmethode aendern",
        ),
    ],
    "paid": [
        (
            "lager_bestaetigt",
            "Lager bestaetigt Verfuegbarkeit",
            "primary",
            "Lager-Callback",
        ),
        (
            "nicht_verfuegbar",
            "Artikel nicht verfuegbar",
            "secondary",
            "Auf Hold setzen",
        ),
    ],
    "processing": [
        ("an_logistik", "An Logistik uebergeben", "primary", "Paket uebergeben"),
        ("nicht_verfuegbar", "Problem - Hold", "secondary", "Lagerprobleme"),
        ("ruecksendung", "Ruecksendung einleiten", "secondary", "Rueckabwicklung"),
    ],
    "shipped": [
        ("zugestellt", "Zustellung bestaetigen", "primary", "Carrier-Callback")
    ],
    "delivered": [
        (
            "frist_abgelaufen",
            "Ruecksendefrist abgelaufen",
            "primary",
            "Bestellung abschliessen",
        ),
        (
            "ruecksendung",
            "Ruecksendung einleiten",
            "secondary",
            "Rueckabwicklung starten",
        ),
    ],
    "completed": [],
    "cancelled": [],
    "refunded": [],
    "on_hold": [
        (
            "support_freigegeben",
            "Support: Freigeben",
            "primary",
            "Bestellung wieder aufnehmen",
        ),
        ("stornieren", "Stornieren", "secondary", "Endgueltig abbrechen"),
    ],
}

TRANSITION_LABELS = {
    "zur_kasse": "Nutzer klickt 'Zur Kasse'",
    "adresse_gewaehlt": "Adresse & Versand gewaehlt",
    "zahlung_erfolgt": "Zahlung erfolgreich (Webhook)",
    "zahlung_fehlgeschlagen": "Zahlung fehlgeschlagen",
    "lager_bestaetigt": "Lager bestaetigt Verfuegbarkeit",
    "an_logistik": "Paket an Logistik uebergeben",
    "zugestellt": "Zustellbestaetigung erhalten",
    "frist_abgelaufen": "Ruecksendefrist abgelaufen",
    "stornieren": "Bestellung storniert",
    "nicht_verfuegbar": "Artikel nicht verfuegbar",
    "support_freigegeben": "Support gibt Bestellung frei",
    "ruecksendung": "Ruecksendung eingeleitet",
    "zurueck_warenkorb": "Zurueck zum Warenkorb",
    "zurueck_checkout": "Zurueck zur Kasse",
}

# ─────────────────────────────────────────────
# Session State
# ─────────────────────────────────────────────


def init_session():
    if "sm" not in st.session_state:
        st.session_state.sm = BestellungStateMachine()
        st.session_state.history = []
        st.session_state.order_id = "ORD-2026-00042"
        st.session_state.cart = {}
        st.session_state.versand = VERSAND_OPTIONEN[0]["name"]


def current_state_id():
    return st.session_state.sm.current_state.id


def trigger_action(action_name: str):
    label = TRANSITION_LABELS.get(action_name, action_name)
    try:
        getattr(st.session_state.sm, action_name)()
        new_state = current_state_id()
        st.session_state.history.append(
            {
                "action": label,
                "state": STATE_META[new_state]["icon"]
                + " "
                + STATE_META[new_state]["label"],
            }
        )
    except Exception as e:
        st.error(f"Uebergang nicht moeglich: {e}")


def reset_order():
    st.session_state.sm = BestellungStateMachine()
    st.session_state.history = []
    st.session_state.order_id = f"ORD-2026-{id(st.session_state.sm) % 100000:05d}"
    st.session_state.cart = {}
    st.session_state.versand = VERSAND_OPTIONEN[0]["name"]


# ─────────────────────────────────────────────
# Warenkorb-Hilfsfunktionen
# ─────────────────────────────────────────────


def cart_total_items():
    return sum(st.session_state.cart.values())


def cart_subtotal():
    total = 0.0
    for pid, qty in st.session_state.cart.items():
        p = next((x for x in PRODUCTS if x["id"] == pid), None)
        if p:
            total += p["price"] * qty
    return total


def versand_preis():
    v = next(
        (x for x in VERSAND_OPTIONEN if x["name"] == st.session_state.versand),
        VERSAND_OPTIONEN[0],
    )
    return v["preis"]


def cart_total():
    return cart_subtotal() + versand_preis()


def add_to_cart(pid: str):
    st.session_state.cart[pid] = st.session_state.cart.get(pid, 0) + 1


def remove_from_cart(pid: str):
    if pid in st.session_state.cart:
        if st.session_state.cart[pid] > 1:
            st.session_state.cart[pid] -= 1
        else:
            del st.session_state.cart[pid]


def delete_from_cart(pid: str):
    st.session_state.cart.pop(pid, None)


# ─────────────────────────────────────────────
# UI-Komponenten
# ─────────────────────────────────────────────


def render_css():
    st.markdown(
        """
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');
            html, body, [class*="css"] {
                font-family: 'Inter', sans-serif;
                background-color: #f8fafc;
                color: #1e293b;
            }
            .stApp { background-color: #f8fafc; }
            .block-container { padding-top: 1.5rem; }
            h1, h2, h3, h4 { font-family: 'Inter', sans-serif; font-weight: 800; color: #0f172a; }
            .stButton > button {
                border-radius: 10px !important;
                font-weight: 600 !important;
                font-size: 0.9em !important;
                padding: 0.5em 0.9em !important;
                transition: all 0.15s ease !important;
            }
            .stButton > button:hover {
                transform: translateY(-1px);
                box-shadow: 0 4px 12px rgba(0,0,0,0.1) !important;
            }
            .stProgress > div > div { border-radius: 99px; }
            [data-testid="stSidebar"] {
                background: #ffffff;
                border-right: 1px solid #e2e8f0;
            }
            .total-box {
                background: #eff6ff;
                border: 2px solid #3B82F6;
                border-radius: 12px;
                padding: 16px 20px;
                margin-top: 10px;
            }
        </style>
    """,
        unsafe_allow_html=True,
    )


def render_progress_bar(state_id: str):
    step = STATE_META[state_id].get("step")
    total = len(MAIN_PATH)
    if step:
        st.progress((step - 1) / (total - 1))
        cols = st.columns(total)
        for i, sid in enumerate(MAIN_PATH):
            meta = STATE_META[sid]
            s = meta.get("step") or 0
            with cols[i]:
                if sid == state_id:
                    st.markdown(
                        f"<div style='text-align:center;font-size:1.4em'>{meta['icon']}</div>"
                        f"<div style='text-align:center;font-size:0.6em;font-weight:700;color:{meta['color']}'>"
                        f"{meta['label']}</div>",
                        unsafe_allow_html=True,
                    )
                elif s < step:
                    st.markdown(
                        f"<div style='text-align:center;font-size:1.2em;opacity:0.35'>{meta['icon']}</div>",
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        f"<div style='text-align:center;font-size:1.2em;opacity:0.18'>{meta['icon']}</div>",
                        unsafe_allow_html=True,
                    )
    else:
        st.progress(0.0)


def render_state_card(state_id: str):
    meta = STATE_META[state_id]
    color = meta["color"]
    bg = "#f1f5f9"
    if state_id == "completed":
        bg = "#f0fdf4"
    if state_id in ("cancelled", "refunded"):
        bg = "#fff1f2"
    if state_id == "on_hold":
        bg = "#fffbeb"
    st.markdown(
        f"<div style='background:{bg};border:2px solid {color};border-radius:16px;"
        f"padding:22px 26px;margin:10px 0;box-shadow:0 4px 16px {color}22'>"
        f"<div style='font-size:2.2em;margin-bottom:4px'>{meta['icon']}</div>"
        f"<div style='font-size:1.4em;font-weight:800;color:{color}'>{meta['icon']} {meta['label']}</div>"
        f"<div style='font-size:0.88em;color:#475569;margin-top:8px;line-height:1.5'>{meta['description']}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )


def render_actions(state_id: str):
    actions = ACTIONS.get(state_id, [])
    if not actions:
        st.info("Dies ist ein Endzustand. Keine weiteren Aktionen moeglich.")
        return

    st.markdown("#### Verfuegbare Aktionen")

    if state_id == "in_cart" and cart_total_items() == 0:
        st.warning("Bitte lege zuerst Artikel in den Warenkorb.")
        sec = [a for a in actions if a[2] != "primary"]
        if sec:
            st.markdown("---")
            cols = st.columns(len(sec))
            for col, (trigger, label, _, help_text) in zip(cols, sec):
                with col:
                    if st.button(
                        label,
                        use_container_width=True,
                        help=help_text,
                        key=f"act_{trigger}",
                    ):
                        trigger_action(trigger)
                        st.rerun()
        return

    primary = [a for a in actions if a[2] == "primary"]
    secondary = [a for a in actions if a[2] != "primary"]

    for trigger, label, _, help_text in primary:
        if st.button(
            label,
            use_container_width=True,
            help=help_text,
            type="primary",
            key=f"act_{trigger}",
        ):
            trigger_action(trigger)
            st.rerun()

    if secondary:
        st.markdown("---")
        cols = st.columns(len(secondary))
        for col, (trigger, label, _, help_text) in zip(cols, secondary):
            with col:
                if st.button(
                    label,
                    use_container_width=True,
                    help=help_text,
                    key=f"act_{trigger}",
                ):
                    trigger_action(trigger)
                    st.rerun()


def render_product_catalog():
    st.markdown("### Produktkatalog")
    categories = ["Alle"] + sorted(set(p["category"] for p in PRODUCTS))
    cat = st.selectbox(
        "Kategorie", categories, label_visibility="collapsed", key="cat_filter"
    )
    filtered = (
        PRODUCTS if cat == "Alle" else [p for p in PRODUCTS if p["category"] == cat]
    )

    for p in filtered:
        in_cart_qty = st.session_state.cart.get(p["id"], 0)
        c1, c2, c3 = st.columns([5, 2, 2])
        with c1:
            badge = ""
            if in_cart_qty > 0:
                badge = (
                    f"<span style='background:#3B82F6;color:white;border-radius:99px;"
                    f"padding:2px 9px;font-size:0.72em;font-weight:700;margin-left:8px'>"
                    f"{in_cart_qty} im Korb</span>"
                )
            st.markdown(
                f"<div style='background:#fff;border:1.5px solid #e2e8f0;border-radius:10px;"
                f"padding:10px 14px;margin-bottom:6px'>"
                f"<span style='font-size:1.4em'>{p['emoji']}</span>&nbsp;"
                f"<strong>{p['name']}</strong>"
                f"<span style='font-size:0.75em;color:#94a3b8;margin-left:6px'>{p['category']}</span>"
                f"{badge}</div>",
                unsafe_allow_html=True,
            )
        with c2:
            st.markdown(
                f"<div style='padding:14px 0;font-weight:700;font-size:1.05em;color:#0f172a'>"
                f"{p['price']:.2f} EUR</div>",
                unsafe_allow_html=True,
            )
        with c3:
            if st.button(
                "+ In den Korb", key=f"add_{p['id']}", use_container_width=True
            ):
                add_to_cart(p["id"])
                st.rerun()


def render_cart_editor():
    st.markdown("### Warenkorb")
    cart = st.session_state.cart

    if not cart:
        st.markdown(
            "<div style='color:#94a3b8;padding:12px 0'>Noch keine Artikel im Warenkorb.</div>",
            unsafe_allow_html=True,
        )
        return

    for pid, qty in list(cart.items()):
        p = next((x for x in PRODUCTS if x["id"] == pid), None)
        if not p:
            continue
        line_total = p["price"] * qty

        c1, c2, c3, c4, c5, c6 = st.columns([4, 2, 1, 1, 1, 1])
        with c1:
            st.markdown(
                f"<div style='padding:6px 0;font-weight:600'>{p['emoji']} {p['name']}</div>",
                unsafe_allow_html=True,
            )
        with c2:
            st.markdown(
                f"<div style='padding:6px 0;color:#64748b;font-size:0.88em'>{p['price']:.2f} EUR/Stk</div>",
                unsafe_allow_html=True,
            )
        with c3:
            if st.button("➖", key=f"minus_{pid}"):
                remove_from_cart(pid)
                st.rerun()
        with c4:
            st.markdown(
                f"<div style='text-align:center;padding:6px 0;font-weight:800;font-size:1.05em'>{qty}</div>",
                unsafe_allow_html=True,
            )
        with c5:
            if st.button("➕", key=f"plus_{pid}"):
                add_to_cart(pid)
                st.rerun()
        with c6:
            if st.button("🗑️", key=f"del_{pid}"):
                delete_from_cart(pid)
                st.rerun()

        st.markdown(
            f"<div style='font-size:0.8em;color:#64748b;padding-bottom:6px;border-bottom:1px solid #f1f5f9'>"
            f"Zeilengesamt: <strong style='color:#1e293b'>{line_total:.2f} EUR</strong></div>",
            unsafe_allow_html=True,
        )

    # Versand
    st.markdown("")
    versand_names = [v["name"] for v in VERSAND_OPTIONEN]
    idx = (
        versand_names.index(st.session_state.versand)
        if st.session_state.versand in versand_names
        else 0
    )
    chosen = st.selectbox(
        "Versandoption", versand_names, index=idx, key="versand_select"
    )
    if chosen != st.session_state.versand:
        st.session_state.versand = chosen
        st.rerun()

    # Summenbox
    subtotal = cart_subtotal()
    vpreis = versand_preis()
    total = cart_total()
    st.markdown(
        f"<div class='total-box'>"
        f"<div style='display:flex;justify-content:space-between;margin-bottom:6px'>"
        f"<span style='color:#475569'>Zwischensumme ({cart_total_items()} Artikel)</span>"
        f"<span style='font-weight:600'>{subtotal:.2f} EUR</span></div>"
        f"<div style='display:flex;justify-content:space-between;margin-bottom:8px'>"
        f"<span style='color:#475569'>Versandkosten</span>"
        f"<span style='font-weight:600'>{vpreis:.2f} EUR</span></div>"
        f"<hr style='border:none;border-top:1.5px solid #bfdbfe;margin:8px 0'>"
        f"<div style='display:flex;justify-content:space-between'>"
        f"<span style='font-weight:800;font-size:1.1em;color:#1e40af'>Gesamtbetrag (inkl. MwSt.)</span>"
        f"<span style='font-weight:800;font-size:1.25em;color:#1e40af'>{total:.2f} EUR</span>"
        f"</div></div>",
        unsafe_allow_html=True,
    )


def render_order_summary_readonly():
    """Kompakte Bestellzusammenfassung fuer alle Zustände nach dem Warenkorb."""
    cart = st.session_state.cart
    if not cart:
        return

    st.markdown("#### Bestelluebersicht")

    for pid, qty in cart.items():
        p = next((x for x in PRODUCTS if x["id"] == pid), None)
        if not p:
            continue
        line = p["price"] * qty
        st.markdown(
            f"<div style='display:flex;justify-content:space-between;align-items:center;"
            f"padding:6px 10px;background:#f8fafc;border-radius:8px;margin-bottom:4px'>"
            f"<span>{p['emoji']} <strong>{p['name']}</strong></span>"
            f"<span style='color:#64748b;font-size:0.88em;margin:0 12px'>x{qty} &times; {p['price']:.2f} EUR</span>"
            f"<span style='font-weight:700;min-width:72px;text-align:right'>{line:.2f} EUR</span>"
            f"</div>",
            unsafe_allow_html=True,
        )

    subtotal = cart_subtotal()
    vpreis = versand_preis()
    total = cart_total()
    st.markdown(
        f"<div class='total-box' style='margin-top:8px'>"
        f"<div style='display:flex;justify-content:space-between;margin-bottom:5px'>"
        f"<span style='color:#475569'>Zwischensumme</span>"
        f"<span style='font-weight:600'>{subtotal:.2f} EUR</span></div>"
        f"<div style='display:flex;justify-content:space-between;margin-bottom:8px'>"
        f"<span style='color:#475569'>Versand ({st.session_state.versand})</span>"
        f"<span style='font-weight:600'>{vpreis:.2f} EUR</span></div>"
        f"<hr style='border:none;border-top:1.5px solid #bfdbfe;margin:6px 0'>"
        f"<div style='display:flex;justify-content:space-between'>"
        f"<span style='font-weight:800;color:#1e40af'>Gesamt (inkl. MwSt.)</span>"
        f"<span style='font-weight:800;font-size:1.15em;color:#1e40af'>{total:.2f} EUR</span>"
        f"</div></div>",
        unsafe_allow_html=True,
    )


def render_history():
    history = st.session_state.history
    if not history:
        st.caption("Noch keine Aktionen durchgefuehrt.")
        return
    for i, entry in enumerate(reversed(history)):
        num = len(history) - i
        bg = "#f8fafc" if i % 2 == 0 else "#f1f5f9"
        st.markdown(
            f"<div style='display:flex;align-items:center;gap:10px;padding:7px 10px;"
            f"border-radius:8px;background:{bg};margin-bottom:4px'>"
            f"<span style='color:#94a3b8;font-size:0.72em;min-width:22px'>#{num}</span>"
            f"<span style='color:#475569;font-size:0.82em'>{entry['action']}</span>"
            f"<span style='margin-left:auto;font-size:0.78em;color:#94a3b8;white-space:nowrap'>"
            f"-> {entry['state']}</span></div>",
            unsafe_allow_html=True,
        )


# ─────────────────────────────────────────────
# Hauptlayout
# ─────────────────────────────────────────────


def main():
    st.set_page_config(
        page_title="Bestellvorgang Simulator",
        page_icon="🛍",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    render_css()
    init_session()
    state_id = current_state_id()

    # ── Sidebar ──────────────────────────────
    with st.sidebar:
        st.markdown("## Bestellsimulator")
        st.markdown(f"**Bestellung:** `{st.session_state.order_id}`")

        if cart_total_items() > 0:
            st.markdown(
                f"<div style='background:#eff6ff;border:1px solid #bfdbfe;border-radius:8px;"
                f"padding:8px 12px;margin:8px 0;font-size:0.88em'>"
                f"🛒 <strong>{cart_total_items()} Artikel</strong>&nbsp;&nbsp;"
                f"<strong style='color:#1e40af'>{cart_total():.2f} EUR</strong></div>",
                unsafe_allow_html=True,
            )

        st.markdown("---")
        st.markdown("### Verlauf")
        render_history()
        st.markdown("---")
        if st.button("Neue Bestellung starten", use_container_width=True):
            reset_order()
            st.rerun()
        st.markdown("---")
        st.markdown(
            "<div style='font-size:0.75em;color:#64748b;line-height:1.7'>"
            "<strong style='color:#475569'>Technologie</strong><br>"
            "Python · Streamlit · python-statemachine<br><br>"
            "<strong style='color:#475569'>Zustaende</strong><br>"
            "Normaler Pfad: 8 &nbsp;|&nbsp; Sonderz.: 3"
            "</div>",
            unsafe_allow_html=True,
        )

    # ── Kopfzeile ────────────────────────────
    st.markdown("# Online-Bestellvorgang Simulator")
    st.markdown(f"Bestellnummer: **`{st.session_state.order_id}`**")
    st.markdown("---")

    # ── Fortschritt ──────────────────────────
    st.markdown("#### Fortschritt")
    render_progress_bar(state_id)
    st.markdown("")

    # ── Hauptinhalt je nach Zustand ──────────

    if state_id == "in_cart":
        col_shop, col_cart = st.columns([3, 2], gap="large")
        with col_shop:
            render_product_catalog()
        with col_cart:
            render_cart_editor()
            st.markdown("---")
            render_actions(state_id)

    elif state_id == "checkout_started":
        col_l, col_r = st.columns([3, 2], gap="large")
        with col_l:
            render_state_card(state_id)
            st.markdown("---")
            render_order_summary_readonly()
        with col_r:
            st.markdown("#### Lieferadresse")
            st.text_input("Vorname & Nachname", value="Max Mustermann", key="addr_name")
            st.text_input(
                "Strasse & Hausnummer", value="Musterstrasse 42", key="addr_street"
            )
            c1, c2 = st.columns([1, 2])
            with c1:
                st.text_input("PLZ", value="35390", key="addr_plz")
            with c2:
                st.text_input("Stadt", value="Giessen", key="addr_city")
            st.markdown("---")
            render_actions(state_id)

    elif state_id == "awaiting_payment":
        col_l, col_r = st.columns([3, 2], gap="large")
        with col_l:
            render_state_card(state_id)
            st.markdown("---")
            render_order_summary_readonly()
        with col_r:
            st.markdown("#### Zahlungsmethode")
            pm = st.radio(
                "",
                ["Kreditkarte", "Ueberweisung", "PayPal"],
                key="payment_method",
                label_visibility="collapsed",
            )
            if pm == "Kreditkarte":
                st.text_input("Kartennummer", value="4111 1111 1111 1111", key="cc_num")
                c1, c2 = st.columns(2)
                with c1:
                    st.text_input("Ablaufdatum", value="12/28", key="cc_exp")
                with c2:
                    st.text_input("CVV", value="", type="password", key="cc_cvv")
            elif pm == "PayPal":
                st.text_input("PayPal E-Mail", value="max@example.de", key="pp_email")
            else:
                st.info(
                    "Ueberweisung: Bankdaten werden nach Bestellabschluss angezeigt."
                )
            st.markdown("---")
            render_actions(state_id)

    else:
        col_l, col_r = st.columns([3, 2], gap="large")
        with col_l:
            render_state_card(state_id)
            if cart_total_items() > 0:
                st.markdown("---")
                render_order_summary_readonly()
            primary_acts = [a for a in ACTIONS.get(state_id, []) if a[2] == "primary"]
            if primary_acts:
                st.markdown("**Naechster Schritt:**")
                for trigger, _, _, _ in primary_acts:
                    st.markdown(
                        f"&nbsp;&nbsp;-> _{TRANSITION_LABELS.get(trigger, trigger)}_"
                    )
        with col_r:
            render_actions(state_id)

    # ── Workflow-Uebersicht ───────────────────
    with st.expander("Workflow-Uebersicht anzeigen", expanded=False):
        st.markdown(
            """
| Zustand | Ereignis | Naechster Zustand |
|:---|:---|:---|
| Warenkorb | Nutzer klickt "Zur Kasse" | Kasse geoeffnet |
| Kasse geoeffnet | Adresse & Versand gewaehlt | Warte auf Zahlung |
| Warte auf Zahlung | Zahlung erfolgreich (Webhook) | Bezahlt |
| Bezahlt | Lager bestaetigt Verfuegbarkeit | In Bearbeitung |
| In Bearbeitung | Paket an Logistik uebergeben | Versendet |
| Versendet | Zustellbestaetigung erhalten | Zugestellt |
| Zugestellt | Ruecksendefrist abgelaufen | Abgeschlossen |

**Sonderzu staende:**

| Zustand | Ausloser |
|:---|:---|
| Storniert | Nutzer abbricht oder Zahlung schlaegt fehl |
| Erstattet | Ruecksendung nach Lieferung/Bearbeitung |
| Zurueckgestellt | Artikel nicht verfuegbar, Support eingreifen |
        """
        )


if __name__ == "__main__":
    main()
