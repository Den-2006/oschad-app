import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime

# --- КОНФІГУРАЦІЯ ТА ДАНІ ---
DATA_FILE = 'oschad_data.json'

def save_data():
    """Запис усіх даних у файл JSON"""
    data = {
        "cards": st.session_state.cards,
        "transactions": st.session_state.transactions.to_dict(orient="records"),
        "user_profile": st.session_state.user_profile
    }
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def load_data():
    """Завантаження даних при старті"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            st.session_state.cards = data.get("cards", [])
            st.session_state.transactions = pd.DataFrame(data.get("transactions", []))
            st.session_state.user_profile = data.get("user_profile", {"name": "Користувач", "email": "", "phone": "+380"})
    else:
        # Початкові дані для першого запуску (стиль картки: Темний графіт)
        st.session_state.cards = [{"id": 1, "name": "Моя Картка", "digits": "4242", "color": "linear-gradient(135deg, #1A1C20 0%, #3C4048 100%)", "initial_balance": 1500.0}]
        st.session_state.transactions = pd.DataFrame(columns=["card_id", "Дата", "Підстава", "Сума"])
        st.session_state.user_profile = {"name": "Клієнт", "email": "", "phone": "+380"}

# Ініціалізація сесії
if 'cards' not in st.session_state:
    load_data()

# Налаштування сторінки
st.set_page_config(page_title="Мобільний Ощад", layout="centered", initial_sidebar_state="expanded")

# --- СУЧАСНА СТИЛІЗАЦІЯ (CSS під новий Ощад) ---
st.markdown("""
    <style>
    /* Загальний фон */
    .stApp { background-color: #F5F7FA; font-family: 'Inter', 'Roboto', sans-serif; }
    
    /* Дизайн банківської картки */
    .oschad-card {
        padding: 24px; 
        border-radius: 24px; 
        color: white; 
        margin-bottom: 20px;
        box-shadow: 0 12px 24px rgba(0,0,0,0.12); 
        min-height: 170px;
        display: flex; 
        flex-direction: column; 
        justify-content: space-between;
        position: relative;
        overflow: hidden;
    }
    /* Блік на картці для об'єму */
    .oschad-card::after {
        content: ''; position: absolute; top: -50%; right: -20%;
        width: 250px; height: 250px; background: rgba(255,255,255,0.05);
        border-radius: 50%; pointer-events: none;
    }
    .c-name { font-size: 14px; opacity: 0.8; text-transform: uppercase; letter-spacing: 1px; }
    .c-balance { font-size: 34px; font-weight: 800; margin: 8px 0; }
    .c-details { display: flex; justify-content: space-between; align-items: flex-end; font-family: 'Courier New', monospace; font-size: 16px; opacity: 0.9; }
    
    /* Секція транзакцій */
    .history-title { font-size: 20px; font-weight: 700; margin: 20px 0 15px 0; color: #1A1C20; }
    .trans-item {
        background: white; 
        padding: 16px; 
        border-radius: 20px; 
        margin-bottom: 12px;
        display: flex; 
        justify-content: space-between; 
        align-items: center;
        box-shadow: 0 4px 12px rgba(0,0,0,0.03);
        border: 1px solid rgba(0,0,0,0.02);
        transition: transform 0.2s ease;
    }
    .trans-item:hover { transform: translateY(-2px); box-shadow: 0 6px 16px rgba(0,0,0,0.06); }
    .t-icon { width: 40px; height: 40px; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 20px; margin-right: 15px; }
    .t-icon.inc { background: #E8F5E9; color: #008A4B; }
    .t-icon.exp { background: #FFEBEE; color: #D32F2F; }
    .t-info { flex-grow: 1; }
    .t-title { font-weight: 600; font-size: 15px; color: #1A1C20; margin-bottom: 4px; }
    .t-date { font-size: 12px; color: #8A92A6; }
    .t-amount { font-weight: 700; font-size: 16px; }
    .t-amount.inc { color: #008A4B; }
    .t-amount.exp { color: #1A1C20; } /* У новому Ощаді витрати часто просто чорні, але залишимо логіку */
    
    /* Кнопки дій (Переказ, Поповнення) */
    .action-buttons { display: flex; gap: 10px; margin-bottom: 25px; }
    .action-btn { flex: 1; background: white; padding: 15px; border-radius: 16px; text-align: center; font-weight: 600; font-size: 14px; color: #1A1C20; box-shadow: 0 4px 12px rgba(0,0,0,0.03); cursor: pointer; }
    </style>
    """, unsafe_allow_html=True)

# --- БІЧНА ПАНЕЛЬ НАВІГАЦІЇ ---
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/1/1b/Oschadbank_logo.svg/512px-Oschadbank_logo.svg.png", width=160)
    st.markdown("<br>", unsafe_allow_html=True)
    menu_choice = st.radio("Навігація", ["📱 Головна", "👤 Профіль"])
    
    st.divider()
    if st.button("🚪 Вийти", use_container_width=True):
        st.session_state.clear()
        st.rerun()

# Перевірка на адміна (email == 888)
is_admin = str(st.session_state.user_profile.get("email")) == "888"

# Вкладки
tab_titles = [menu_choice, "⚙️ Адмін-панель"] if is_admin else [menu_choice]
tabs = st.tabs(tab_titles)

# --- ВКЛАДКА: ПРОФІЛЬ ---
if menu_choice == "👤 Профіль":
    with tabs[0]:
        st.markdown('<h3>Налаштування профілю</h3>', unsafe_allow_html=True)
        with st.form("profile_form"):
            name = st.text_input("Ваше ім'я", value=st.session_state.user_profile['name'])
            email = st.text_input("Електронна пошта", value=st.session_state.user_profile['email'])
            phone = st.text_input("Телефон", value=st.session_state.user_profile['phone'])
            
            if st.form_submit_button("Зберегти зміни"):
                st.session_state.user_profile = {"name": name, "email": email, "phone": phone}
                save_data()
                st.success("Дані збережено!")
                st.rerun()

# --- ВКЛАДКА: ГОЛОВНА (Мобільний Ощад) ---
elif menu_choice == "📱 Головна":
    with tabs[0]:
        # Привітання у стилі додатку
        st.markdown(f"<div style='font-size: 16px; color: #8A92A6; margin-bottom: 5px;'>Привіт, {st.session_state.user_profile['name']} 👋</div>", unsafe_allow_html=True)
        
        if not st.session_state.cards:
            st.info("У вас немає карток. Додайте їх у Профілі -> Адмін-панель.")
        else:
            for card in st.session_state.cards:
                df_t = st.session_state.transactions
                card_t = df_t[df_t['card_id'] == card['id']] if not df_t.empty else pd.DataFrame()
                current_bal = card['initial_balance'] + (card_t['Сума'].sum() if not card_t.empty else 0)
                
                # Рендер Картки
                st.markdown(f"""
                    <div class="oschad-card" style="background: {card['color']};">
                        <div class="c-name">{card['name']}</div>
                        <div class="c-balance">{current_bal:,.2f} ₴</div>
                        <div class="c-details">
                            <span>•••• {card['digits']}</span>
                            <span style="font-size: 24px;">💳</span>
                        </div>
                    </div>
                """, unsafe_allow_html=True)
                
                # Кнопки швидких дій (Імітація)
                st.markdown("""
                    <div class="action-buttons">
                        <div class="action-btn">🔄 Переказ</div>
                        <div class="action-btn">📱 Поповнення</div>
                    </div>
                """, unsafe_allow_html=True)
                
                # Історія операцій
                st.markdown('<div class="history-title">Останні операції</div>', unsafe_allow_html=True)
                
                if card_t.empty:
                    st.write("Транзакцій ще немає.")
                else:
                    # Показуємо останні 10 транзакцій
                    for _, row in card_t.head(10).iterrows():
                        is_income = row['Сума'] > 0
                        icon_class = "inc" if is_income else "exp"
                        icon_symbol = "↓" if is_income else "↑" # Вхідні - стрілка вниз, Вихідні - стрілка вгору
                        amount_class = "inc" if is_income else "exp"
                        prefix = "+" if is_income else ""
                        
                        st.markdown(f"""
                            <div class="trans-item">
                                <div style="display: flex; align-items: center; width: 100%;">
                                    <div class="t-icon {icon_class}">{icon_symbol}</div>
                                    <div class="t-info">
                                        <div class="t-title">{row['Підстава']}</div>
                                        <div class="t-date">{row['Дата']}</div>
                                    </div>
                                    <div class="t-amount {amount_class}">{prefix}{row['Сума']:,.2f} ₴</div>
                                </div>
                            </div>
                        """, unsafe_allow_html=True)
                st.markdown("<br><br>", unsafe_allow_html=True) # Відступ між картками

# --- ВКЛАДКА: АДМІН-ПАНЕЛЬ (Тільки для email: 888) ---
if is_admin and len(tabs) > 1:
    with tabs[1]:
        st.header("Налаштування Бекенду")
        
        # Вибір стилю картки для нової карти
        color_presets = {
            "Темний графіт (Default)": "linear-gradient(135deg, #1A1C20 0%, #3C4048 100%)",
            "Ощад Жовтий": "linear-gradient(135deg, #F9A826 0%, #FFD600 100%)",
            "Ощад Зелений": "linear-gradient(135deg, #006039 0%, #008A4B 100%)",
            "Преміум Синій": "linear-gradient(135deg, #0A192F 0%, #203A43 100%)"
        }

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("💳 Створити картку")
            with st.form("new_card"):
                c_name = st.text_input("Назва (напр. Зарплатна)")
                c_num = st.text_input("Останні 4 цифри", max_chars=4)
                c_color_name = st.selectbox("Дизайн картки", list(color_presets.keys()))
                c_bal = st.number_input("Початковий залишок", step=100.0)
                
                if st.form_submit_button("Додати"):
                    new_card = {
                        "id": int(datetime.now().timestamp()), 
                        "name": c_name, 
                        "digits": c_num, 
                        "color": color_presets[c_color_name], 
                        "initial_balance": c_bal
                    }
                    st.session_state.cards.append(new_card)
                    save_data()
                    st.rerun()
        
        with col2:
            st.subheader("💸 Внести транзакцію")
            if st.session_state.cards:
                with st.form("new_trans"):
                    target = st.selectbox("Виберіть картку", [c['id'] for c in st.session_state.cards], 
                                          format_func=lambda x: next(c['name'] for c in st.session_state.cards if c['id'] == x))
                    desc = st.text_input("Що купили / Звідки гроші?")
                    amount = st.number_input("Сума (з мінусом для витрат)", step=50.0)
                    
                    if st.form_submit_button("Провести"):
                        # Нові транзакції додаємо на початок таблиці
                        new_op = pd.DataFrame([{
                            "card_id": target, 
                            "Дата": datetime.now().strftime("%d.%m.%Y %H:%M"), 
                            "Підстава": desc, 
                            "Сума": amount
                        }])
                        st.session_state.transactions = pd.concat([new_op, st.session_state.transactions], ignore_index=True)
                        save_data()
                        st.rerun()
        
        st.divider()
        if st.button("❌ Видалити всі дані (Скинути додаток)", use_container_width=True):
            if os.path.exists(DATA_FILE): os.remove(DATA_FILE)
            st.session_state.clear()
            st.rerun()