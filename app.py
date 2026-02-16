import streamlit as st
import random
from datetime import datetime, timedelta
import time

# --- НАСТРОЙКИ СТИЛЯ (Minimalism) ---
st.set_page_config(page_title="Render Challenge", page_icon="🎨")

st.markdown("""
    <style>
    .main { background-color: #ffffff; }
    .stButton>button {
        width: 100%;
        border-radius: 10px;
        height: 3em;
        background-color: #000000;
        color: white;
        border: none;
    }
    .stButton>button:hover { background-color: #333; color: white; }
    div[data-testid="stExpander"] { border: none !important; box-shadow: none !important; }
    .reportview-container .main .block-container { padding-top: 2rem; }
    h1 { font-weight: 800; letter-spacing: -1px; }
    </style>
    """, unsafe_allow_html=True)

# --- ИНИЦИАЛИЗАЦИЯ СОСТОЯНИЯ ---
if 'pool' not in st.session_state:
    st.session_state.pool = []
if 'stats' not in st.session_state:
    st.session_state.stats = {"cool": 0, "fail": 0}
if 'current_task' not in st.session_state:
    st.session_state.current_task = None
if 'votes' not in st.session_state:
    st.session_state.votes = 0

def reset_session():
    st.session_state.current_task = None
    st.session_state.votes = 0
    st.session_state.pool = []

# --- ЛОГИКА ---
st.title("Render Challenge")

# Отображение статистики сверху
col_s1, col_s2 = st.columns(2)
col_s1.metric("Крутость ❤️", st.session_state.stats["cool"])
col_s2.metric("Лох-очки 💩", st.session_state.stats["fail"])

st.divider()

# ЭКРАН 1: Сбор ссылок
if st.session_state.current_task is None:
    st.subheader("Подготовка сеанса")
    
    link = st.text_input("Вставь ссылку на рендер (YouTube, ArtStation, etc.)", placeholder="https://...")
    
    if st.button("Добавить в пул"):
        if len(st.session_state.pool) < 20 and link:
            st.session_state.pool.append(link)
            st.toast(f"Добавлено! Всего: {len(st.session_state.pool)}")
        else:
            st.error("Лимит 20 ссылок или пустое поле")

    st.caption(f"Ссылок в очереди: {len(st.session_state.pool)} / 20")

    deadline_date = st.date_input("Дата дедлайна", datetime.now() + timedelta(days=1))
    deadline_time = st.time_input("Время дедлайна", datetime.now().time())
    
    full_deadline = datetime.combine(deadline_date, deadline_time)

    if st.button("ВЫБРАТЬ РАНДОМ", type="primary"):
        if st.session_state.pool:
            selected = random.choice(st.session_state.pool)
            st.session_state.current_task = {
                "link": selected,
                "deadline": full_deadline,
                "image": None,
                "done": False
            }
            st.rerun()
        else:
            st.warning("Сначала добавь ссылки!")

# ЭКРАН 2: Активное задание
else:
    task = st.session_state.current_task
    now = datetime.now()
    
    st.info(f"Твоя цель: [ОТКРЫТЬ РЕФЕРЕНС]({task['link']})")
    
    # Проверка дедлайна
    if now > task['deadline'] and not task['done']:
        st.error(f"ДЕДЛАЙН ПРОСРАН! ({task['deadline'].strftime('%H:%M %d.%m')})")
        if st.button("Признать поражение (+1 лох-очко)"):
            st.session_state.stats["fail"] += 1
            reset_session()
            st.rerun()
    else:
        st.write(f"⏳ Дедлайн: **{task['deadline'].strftime('%H:%M %d.%m')}**")
        
        if not task['done']:
            uploaded_file = st.file_uploader("Загрузи результат рендера", type=['png', 'jpg', 'jpeg'])
            if uploaded_file is not None:
                if st.button("ОТПРАВИТЬ НА ОЦЕНКУ"):
                    st.session_state.current_task['image'] = uploaded_file
                    st.session_state.current_task['done'] = True
                    st.rerun()
        else:
            st.success("Работа загружена! Время голосовать.")
            st.image(task['image'], caption="Ваш результат")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("❤️ Круто"):
                    st.session_state.votes += 1
                    if st.session_state.votes >= 2:
                        st.session_state.stats["cool"] += 1
                        st.balloons()
                        time.sleep(2)
                        reset_session()
                        st.rerun()
                    else:
                        st.toast("Нужно подтверждение второго игрока!")
            with col2:
                if st.button("💩 Какашка"):
                    st.toast("Очко не засчитано. Попробуйте в новом сеансе.")
                    time.sleep(1)
                    reset_session()
                    st.rerun()

# Автоматический сброс через день после дедлайна (если зашли на сайт)
if st.session_state.current_task:
    if now > st.session_state.current_task['deadline'] + timedelta(days=1):
        reset_session()
        st.rerun()