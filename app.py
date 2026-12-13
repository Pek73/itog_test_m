import json
from pathlib import Path
import streamlit as st

st.set_page_config(page_title='Микробиология — тест-допуск', page_icon='🧫', layout='centered')
DATA = json.loads(Path(__file__).with_name('questions.json').read_text(encoding='utf-8'))

st.markdown('''<style>
.block-container{max-width:900px;padding-top:2rem;padding-bottom:3rem}
.main-title{font-size:2rem;font-weight:750;letter-spacing:-.04em;margin-bottom:.15rem}
.subtle{color:#7b8491;font-size:.94rem}
.qtext{font-size:1.28rem;font-weight:650;line-height:1.45;margin:.8rem 0 1.2rem}
div[data-testid="stMetric"]{border:1px solid rgba(128,128,128,.22);padding:12px 14px;border-radius:12px}
.stButton>button{border-radius:10px;min-height:2.7rem}
div[data-testid="stCheckbox"] label{width:100%;align-items:flex-start}
div[data-testid="stCheckbox"] label p{white-space:normal;overflow-wrap:anywhere;line-height:1.45}
div[data-testid="stCheckbox"]{width:100%}
</style>''', unsafe_allow_html=True)

if 'answers' not in st.session_state: st.session_state.answers = {}
if 'idx' not in st.session_state: st.session_state.idx = 0
if 'last_mode' not in st.session_state: st.session_state.last_mode = 'Тест №1'

st.markdown('<div class="main-title">Микробиология</div>', unsafe_allow_html=True)
st.markdown('<div class="subtle">Тест-допуск · ответы и статистика хранятся только в текущем сеансе</div>', unsafe_allow_html=True)
st.write('')
st.subheader('Выберите вид теста')
mode = st.radio(
    'Вид теста',
    ['Тест №1', 'Тест №2', 'Общий тест'],
    horizontal=True,
    label_visibility='visible',
)

if mode != st.session_state.last_mode:
    st.session_state.idx = 0
    st.session_state.last_mode = mode

if mode == 'Тест №1':
    questions = DATA['parts']['1']
    mode_key = 'test1'
    st.caption('Первая часть · 131 вопрос с учётом дополнительного вопроса без номера в PDF')
elif mode == 'Тест №2':
    questions = DATA['parts']['2']
    mode_key = 'test2'
    st.caption('Вторая часть · 167 вопросов · нумерация начинается с 1')
else:
    questions = DATA['all']
    mode_key = 'all'
    st.caption('Обе части · 298 вопросов')

st.session_state.idx = max(0, min(st.session_state.idx, len(questions)-1))
idx = st.session_state.idx
q = questions[idx]

# Session-wide progress
answered = st.session_state.answers
all_answered = len(answered)
all_correct = sum(1 for v in answered.values() if v['correct'])
col1,col2,col3 = st.columns(3)
col1.metric('Вопрос', f'{idx+1} / {len(questions)}')
col2.metric('Отвечено за сеанс', all_answered)
col3.metric('Верных ответов', f'{all_correct} / {all_answered}' if all_answered else '—')

st.progress((idx+1)/len(questions))
original = f' · №{q["num"]} в PDF' if q.get('num') else ' · дополнительный вопрос без номера в PDF'
st.markdown(f'<div class="subtle">Часть {q["part"]}{original}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="qtext">{q["question"]}</div>', unsafe_allow_html=True)

key = q['id']
record = answered.get(key)
labels = {o['letter']: f"{o['letter']}) {o['text']}" for o in q['options']}
correct_letters = [o['letter'] for o in q['options'] if o['correct']]

st.markdown('**Варианты ответа**')
if record is None:
    st.caption('Выберите один или несколько вариантов. После проверки выбор изменить нельзя.')
    selected_letters = []
else:
    selected_letters = record['selected']

# Один вариант на всю ширину: длинные формулировки не сжимаются в две колонки.
for option in q['options']:
    if record is None:
        checked = st.checkbox(
            f"{option['letter']}) {option['text']}",
            key=f'choice_{key}_{option["letter"]}',
        )
        if checked:
            selected_letters.append(option['letter'])
    else:
        st.checkbox(
            f"{option['letter']}) {option['text']}",
            value=option['letter'] in record['selected'],
            disabled=True,
            key=f'choice_{key}_{option["letter"]}',
        )

if record is None:
    if st.button('Проверить ответ', type='primary', use_container_width=True, disabled=not selected_letters):
        is_correct = sorted(selected_letters) == sorted(correct_letters)
        st.session_state.answers[key] = {'selected':selected_letters,'correct':is_correct}
        st.rerun()
else:
    st.divider()
    if record['correct']:
        st.success('Правильно')
    else:
        st.error('Неправильно')
    st.markdown('**Правильный ответ:** ' + ', '.join(correct_letters))
    if q.get('answer_note'):
        st.info(q['answer_note'])
    if st.button(
        'Следующий вопрос →' if idx < len(questions)-1 else 'Тест завершён',
        type='primary',
        use_container_width=True,
        disabled=idx == len(questions)-1,
    ):
        st.session_state.idx += 1
        st.rerun()

st.divider()
prev_col, jump_col, next_col = st.columns([1,2,1])
with prev_col:
    if st.button('← Назад', use_container_width=True, disabled=idx==0):
        st.session_state.idx -= 1
        st.rerun()
with jump_col:
    start = st.number_input('Перейти к вопросу', min_value=1, max_value=len(questions), value=idx+1, step=1, label_visibility='collapsed')
    if st.button('Перейти', use_container_width=True):
        st.session_state.idx = int(start)-1
        st.rerun()
with next_col:
    if st.button('Вперёд →', use_container_width=True, disabled=idx==len(questions)-1):
        st.session_state.idx += 1
        st.rerun()

st.divider()
st.subheader('Итог за текущий сеанс')
if all_answered:
    c1,c2,c3=st.columns(3)
    c1.metric('Всего отвечено', all_answered)
    c2.metric('Правильно', all_correct)
    c3.metric('Точность', f'{all_correct/all_answered*100:.1f}%')
    st.progress(all_correct/all_answered)
else:
    st.caption('Статистика появится после проверки первого ответа.')

st.caption('Правильные варианты исходных вопросов определены по жирному шрифту в PDF. Если жирным выделено несколько вариантов, засчитывается только полный набор. Вопрос о стадиях действия интерферонов дополнен вариантом d, поскольку в загруженном PDF он обрывается после варианта c.')
