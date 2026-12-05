import streamlit as st
import pandas as pd
import altair as alt
import sqlite3 as sl
from datetime import datetime
from pathlib import Path
import math

db_path = Path(__file__).with_name('offers_and_real_estate.db')

@st.cache_data
def load_table(table_name):
    connection = sl.connect(db_path)
    table = pd.read_sql_query(f'SELECT * FROM {table_name}', connection)
    connection.close()
    return table

def format_rub(value):
    return f"{value:,.0f} ₽".replace(',', ' ')

def get_list_rates(offer, term_months, option_higher_rate):
    if offer['program_category'] == 'акция':
        return [offer['interest_rate_min']] * 12 + [offer['interest_rate_max']] * (term_months - 12)
    if option_higher_rate:
        return [offer['interest_rate_max']] * term_months
    return [offer['interest_rate_min']] * term_months

def calculate_schedule(loan, list_rates):
    term_months = len(list_rates)
    principal_part = loan / term_months
    balance = loan
    list_months = []
    list_payments = []
    list_principals = []
    list_interests = []
    list_balances = []
    for month in range(1, term_months + 1):
        interest = balance * list_rates[month - 1] / 100 / 12
        balance = max(balance - principal_part, 0)
        list_months.append(month)
        list_payments.append(principal_part + interest)
        list_principals.append(principal_part)
        list_interests.append(interest)
        list_balances.append(balance)
    return pd.DataFrame({
        'Месяц': list_months,
        'Платёж': list_payments,
        'Основной долг': list_principals,
        'Проценты': list_interests,
        'Остаток долга': list_balances
    })

df_flats_all = load_table('properties')
df_offers = load_table('mortgage_offers')

if 'page' not in st.session_state:
    st.session_state.page = 0
if 'selected_flat' not in st.session_state:
    st.session_state.selected_flat = None

with st.sidebar:
    st.markdown("## Параметры расчета")
    martgage_term = st.slider("Время выплаты ипотеки (лет)", 5, 30, value=15)
    mouthly_income = st.number_input(
        label="Доход в месяц",
        min_value=0,
        value=50000,
        step=10000,
        format="%d"
    )
    monthly_debts = st.number_input(
        label="Платежи по другим кредитам в месяц",
        min_value=0,
        value=0,
        step=5000,
        format="%d"
    )
    down_payment = st.number_input(
        label="Первоначальный взнос",
        min_value=0,
        value=3000000,
        step=100000,
        format="%d"
    )
    preferential_mortgage = st.checkbox("Льготная ипотека")
    option_higher_rate = st.checkbox("Без зарплатного проекта и страховки (ставка выше)")

    st.markdown("## Какую недвижимость ищем")
    selected_region = st.selectbox("Регион", ['Все регионы'] + sorted(df_flats_all['region'].unique()))
    selected_deal_type = st.selectbox("Рынок", ['Любой', 'новостройка', 'вторичка'])
    selected_property_type = st.selectbox("Тип", ['Любой', 'квартира', 'апартаменты', 'дом', 'таунхаус'])

df_flats = df_flats_all[(df_flats_all['status'] == 'в продаже') & (df_flats_all['is_mortgage_eligible'] == 1)]
if selected_region != 'Все регионы':
    df_flats = df_flats[df_flats['region'] == selected_region]
if selected_deal_type != 'Любой':
    df_flats = df_flats[df_flats['deal_type'] == selected_deal_type]
if selected_property_type != 'Любой':
    df_flats = df_flats[df_flats['property_type'] == selected_property_type]

term_months = martgage_term * 12

list_matches = []
for _, flat in df_flats.iterrows():
    for _, offer in df_offers.iterrows():
        loan = flat['price'] - down_payment
        if not offer['is_active']:
            continue
        if preferential_mortgage and offer['program_category'] != 'госпрограмма':
            continue
        if flat['property_type'] not in offer['allowed_property_types'].split(','):
            continue
        if flat['deal_type'] not in offer['allowed_deal_types'].split(','):
            continue
        if term_months > offer['term_max_months']:
            continue
        if mouthly_income < offer['min_income']:
            continue
        if down_payment < flat['price'] * offer['down_payment_min_pct'] / 100:
            continue
        if loan < offer['loan_amount_min'] or loan > offer['loan_amount_max']:
            continue
        list_rates = get_list_rates(offer, term_months, option_higher_rate)
        schedule = calculate_schedule(loan, list_rates)
        first_payment = schedule['Платёж'].iloc[0]
        if monthly_debts + first_payment > mouthly_income * offer['max_dti_ratio']:
            continue
        if list_rates[0] == list_rates[-1]:
            rate_text = f"{list_rates[0]}%"
        else:
            rate_text = f"{list_rates[0]}% первый год, потом {list_rates[-1]}%"
        list_matches.append({
            'flat_id': int(flat['id']),
            'offer_id': int(offer['id']),
            'offer_label': f"{offer['bank_name']} — {offer['program_name']}",
            'loan': loan,
            'rate_text': rate_text,
            'first_payment': first_payment,
            'total_payment': schedule['Платёж'].sum()
        })

df_matches = pd.DataFrame(list_matches)
selected_offer_id = 0

with st.sidebar:
    st.markdown("## Предложение банка")
    if len(list_matches) > 0:
        dict_offer_labels = dict(zip(df_matches['offer_id'], df_matches['offer_label']))
        selected_offer_id = st.selectbox(
            "Предложение",
            [0] + list(dict_offer_labels.keys()),
            format_func=lambda offer_id: 'Любое подходящее' if offer_id == 0 else dict_offer_labels[offer_id]
        )
    else:
        st.info("Нет подходящих предложений. Измените параметры.")

if len(list_matches) > 0:
    df_selected = df_matches if selected_offer_id == 0 else df_matches[df_matches['offer_id'] == selected_offer_id]
    df_cards = df_selected.sort_values('total_payment').drop_duplicates('flat_id')
    df_cards = df_cards.merge(df_flats, left_on='flat_id', right_on='id').sort_values('price')
else:
    df_cards = pd.DataFrame(columns=['flat_id'])

st.markdown('# Доступная ипотека')

if st.session_state.selected_flat is not None and st.session_state.selected_flat not in list(df_cards['flat_id']):
    st.session_state.selected_flat = None

if st.session_state.selected_flat is not None:
    flat = df_cards[df_cards['flat_id'] == st.session_state.selected_flat].iloc[0]
    offer = df_offers[df_offers['id'] == flat['offer_id']].iloc[0]
    loan = flat['loan']
    list_rates = get_list_rates(offer, term_months, option_higher_rate)
    schedule = calculate_schedule(loan, list_rates)

    now = datetime.now()
    list_dates = []
    for month in schedule['Месяц']:
        year_of_payment = now.year + (now.month - 1 + month) // 12
        month_of_payment = (now.month - 1 + month) % 12 + 1
        list_dates.append(f"{month_of_payment:02d}.{year_of_payment}")
    schedule['Дата'] = list_dates

    total_payment = schedule['Платёж'].sum()
    overpayment = total_payment - loan
    first_payment = schedule['Платёж'].iloc[0]
    last_payment = schedule['Платёж'].iloc[-1]
    average_payment = schedule['Платёж'].mean()
    income_load = (monthly_debts + first_payment) / mouthly_income
    overpayment_percent = overpayment / loan

    if st.button('← Назад к каталогу'):
        st.session_state.selected_flat = None
        st.rerun()

    st.markdown(f"## {flat['property_type'].capitalize()}, {flat['address']}, {flat['city']}")
    rooms_text = 'Студия' if flat['rooms_count'] == 0 else f"{flat['rooms_count']}-комн."
    st.caption(f"{rooms_text}, {flat['total_area']} м², этаж {flat['floor']} из {flat['total_floors']}, {flat['year_built']} г., {flat['deal_type']}")
    st.markdown(f"**Предложение:** {flat['offer_label']}, ставка {flat['rate_text']}")

    col_info_1, col_info_2, col_info_3 = st.columns(3)
    with col_info_1:
        st.metric(label="Цена", value=format_rub(flat['price']))
    with col_info_2:
        st.metric(label="Первоначальный взнос", value=format_rub(down_payment), delta=f"{down_payment / flat['price']:.1%} от цены", delta_color="off")
    with col_info_3:
        st.metric(label="Сумма кредита", value=format_rub(loan))

    st.markdown('# График погашения')

    st.markdown('## Ежемесячный платеж')

    base_chart_payment = alt.Chart(schedule).encode(
        x = alt.X('Месяц:Q', axis=alt.Axis(format='d', title='Месяц выплаты', grid=True)),
        y = alt.Y('Платёж:Q', axis=alt.Axis(format=',.0f', title='Платёж (руб.)')),
    )

    chart_payment = alt.layer(
        base_chart_payment.mark_line(),
        base_chart_payment.mark_area(opacity=0.4)
    )

    base_chart_principal = alt.Chart(schedule).encode(
        x = alt.X('Месяц:Q', axis=alt.Axis(format='d', title='Месяц выплаты', grid=True)),
        y = alt.Y('Основной долг:Q', axis=alt.Axis(format=',.0f'))
    )

    chart_principal = alt.layer(
        base_chart_principal.mark_line(),
        base_chart_principal.mark_area(opacity=0.6)
    )

    chart_payment += chart_principal

    tooltip_payment = [
        alt.Tooltip('Дата:N', title='Дата платежа'),
        alt.Tooltip('Платёж:Q', format=',.0f', title='Платёж'),
        alt.Tooltip('Основной долг:Q', format=',.0f', title='Основной долг'),
        alt.Tooltip('Проценты:Q', format=',.0f', title='Проценты')
    ]

    chart_payment += base_chart_payment.mark_rule(opacity=0).encode(
        tooltip = tooltip_payment
    ).add_params(
        alt.selection_point(on='mouseover', nearest=True, fields=['Месяц'])
    )

    st.altair_chart(chart_payment.interactive(), use_container_width=True)

    col_payment_1, col_payment_2, col_payment_3 = st.columns(3)
    with col_payment_1:
        st.metric(label="Первый платёж", value=format_rub(first_payment))
    with col_payment_2:
        st.metric(label="Средний платёж", value=format_rub(average_payment))
    with col_payment_3:
        st.metric(label="Последний платёж", value=format_rub(last_payment))

    st.markdown('## Остаток долга')

    base_chart_balance = alt.Chart(schedule).encode(
        x = alt.X('Месяц:Q', axis=alt.Axis(format='d', title='Месяц выплаты', grid=True)),
        y = alt.Y('Остаток долга:Q', axis=alt.Axis(format=',.0f', title='Остаток долга (руб.)')),
    )

    chart_balance = alt.layer(
        base_chart_balance.mark_line(),
        base_chart_balance.mark_area(opacity=0.4)
    )

    tooltip_balance = [
        alt.Tooltip('Дата:N', title='Дата платежа'),
        alt.Tooltip('Остаток долга:Q', format=',.0f', title='Остаток долга')
    ]

    chart_balance += base_chart_balance.mark_rule(opacity=0).encode(
        tooltip = tooltip_balance
    ).add_params(
        alt.selection_point(on='mouseover', nearest=True, fields=['Месяц'])
    )

    st.altair_chart(chart_balance.interactive(), use_container_width=True)

    st.markdown(f"<b style= 'font-size:32px;'>Итог за {martgage_term} лет</b>", unsafe_allow_html=True)

    col_total_1, col_total_2 = st.columns(2)
    with col_total_1:
        st.metric(label="Всего выплатим", value=format_rub(total_payment))
        st.metric(label="Нагрузка на доход в первый месяц", value=f"{income_load:.1%}".replace('.', ','))
    with col_total_2:
        st.metric(label="Переплата", value=format_rub(overpayment))
        st.metric(label="Переплата к сумме кредита", value=f"{overpayment_percent:.1%}".replace('.', ','))
else:
    cards_per_page = 6
    pages_with_flats = math.ceil(len(df_cards) / cards_per_page)
    total_pages = pages_with_flats + 1
    st.session_state.page = min(st.session_state.page, total_pages - 1)
    page = st.session_state.page
    is_offers_page = page == total_pages - 1

    if len(df_cards) == 0:
        st.warning("Под ваши параметры нет подходящих квартир. Попробуйте увеличить взнос или доход.")

    col_prev, col_page, col_next = st.columns([1, 2, 1])
    with col_prev:
        if st.button('← Назад', disabled=page == 0):
            st.session_state.page -= 1
            st.rerun()
    with col_page:
        if is_offers_page:
            page_title = f"Предложения банков (страница {page + 1} из {total_pages})"
        else:
            page_title = f"Квартир подобрано: {len(df_cards)} (страница {page + 1} из {total_pages})"
        st.markdown(f"<div style='text-align:center'>{page_title}</div>", unsafe_allow_html=True)
    with col_next:
        if st.button('Вперёд →', disabled=is_offers_page):
            st.session_state.page += 1
            st.rerun()

    if not is_offers_page:
        df_page = df_cards.iloc[page * cards_per_page:(page + 1) * cards_per_page]
        list_cols = st.columns(3)
        for number, (_, flat) in enumerate(df_page.iterrows()):
            with list_cols[number % 3]:
                with st.container(border=True):
                    rooms_text = 'Студия' if flat['rooms_count'] == 0 else f"{flat['rooms_count']}-комн."
                    st.markdown(f"**{flat['property_type'].capitalize()}, {flat['deal_type']}**")
                    st.markdown(f"<b style= 'font-size:24px;'>{format_rub(flat['price'])}</b>", unsafe_allow_html=True)
                    st.caption(f"{flat['address']}, {flat['city']}")
                    st.write(f"{rooms_text}, {flat['total_area']} м², этаж {flat['floor']} из {flat['total_floors']}, {flat['year_built']} г.")
                    st.write(f"{flat['offer_label']}, ставка {flat['rate_text']}")
                    st.write(f"Первый платёж: {format_rub(flat['first_payment'])}")
                    if st.button('Выбрать', key=f"select_{flat['flat_id']}"):
                        st.session_state.selected_flat = int(flat['flat_id'])
                        st.rerun()
    else:
        st.markdown('## Предложения банков')
        if len(list_matches) == 0:
            st.write("Нет предложений, подходящих под ваши параметры.")
        else:
            list_offer_rows = []
            for offer_id in dict_offer_labels:
                offer = df_offers[df_offers['id'] == offer_id].iloc[0]
                if offer['interest_rate_min'] == offer['interest_rate_max']:
                    rate_range = f"{offer['interest_rate_min']}%"
                else:
                    rate_range = f"{offer['interest_rate_min']}–{offer['interest_rate_max']}%"
                list_offer_rows.append({
                    'Банк': offer['bank_name'],
                    'Программа': offer['program_name'],
                    'Категория': offer['program_category'],
                    'Ставка': rate_range,
                    'Мин. взнос': f"{offer['down_payment_min_pct']}%",
                    'Макс. срок (лет)': int(offer['term_max_months'] / 12),
                    'Сумма кредита': f"{format_rub(offer['loan_amount_min'])} – {format_rub(offer['loan_amount_max'])}",
                    'Мин. доход': format_rub(offer['min_income']),
                    'Макс. нагрузка': f"{offer['max_dti_ratio']:.0%}",
                    'Подходящих квартир': df_matches[df_matches['offer_id'] == offer_id]['flat_id'].nunique()
                })
            st.dataframe(pd.DataFrame(list_offer_rows), hide_index=True)