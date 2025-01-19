import streamlit as st
from datetime import date
from collections import Counter

from scr.infra.web_client import get_next_episodes


def add_week_day(data):
    for item in data:
        item['dayOfWeek'] = item['nextAiringEpisode'].strftime('%A') if isinstance(item['nextAiringEpisode'], date) else 'Sem data de lançamento'
    return data


def count_most_frequent_weekday(data):
    weekdays = [item['dayOfWeek'] for item in data if item['dayOfWeek'] != 'Sem data de lançamento']
    weekday_counts = Counter(weekdays)
    return weekday_counts


def generate_html(data):
    weekday_counts = count_most_frequent_weekday(data)
    most_common_day, most_common_count = weekday_counts.most_common(1)[0]
    number_of_columns = most_common_count
    html_content = """
    <head>
        <meta charset="UTF-8">
        <style>
            .dark-mode {
                background-color: #333;
                color: #ccc;
            }

            .light-mode {
                background-color: #ddd;
                color: #333;
            }

            .calendar-container {
                display: flex;
                overflow-x: auto;
                gap: 20px;
                padding-bottom: 20px;
            }

            .calendar {
                flex: 1;
                max-width: 900%; /* Maximize width for better responsiveness */
                background-color: var(--container-background);
                border: 1px solid var(--container-border);
                box-shadow: 0 0 15px rgba(0, 0, 0, 0.1);
                border-radius: 8px;
                overflow: hidden;
            }
    
            .calendar-header {
                background-color: #ab1a34;
                color: white;
                padding: 6px 0;
                font-size: 28px;
                text-align: center;
                position: relative;
            }
    
            .calendar-body {
                display: grid;
    """
    html_content += f"""
                grid-template-columns: 46px repeat({number_of_columns}, 1fr);
    """
    html_content += """
                grid-gap: 1px;
                background-color: #555; /* Cor de fundo */
            }
    
            .calendar-week {
                background: #ab1a34;
                color: white;
                font-weight: bold;
                font-size: 18px;
                text-align: center;
                padding: 10px 0;
                display: flex;
                align-items: center;
                justify-content: center;
            }
    
            .calendar-day {
                display: flex;
                justify-content: center;
                align-items: center;
                background: var(--day-background);
                background: #444; /* Cor de fundo para o dia */
                padding: 10px;
                min-height: 100px; /* Minimum height for better visibility */
                # border: 1px solid #777; /* Borda de separação */
            }
    
            .weekend {
                background: #666; /* Cor de fundo para finais de semana */
            }

            .calendar-day img {
                max-width: 100%; /* Responsive images within the cells */
                height: auto; /* Maintain aspect ratio */
                display: block; /* Block display for better spacing */
                margin: 0 auto; /* Center the images */
            }
        </style>
    </head>
    <body class="dark-mode">
    <div class="calendar-container">
        <div class="calendar">
            <div class="calendar-header">
                🍁 Outono 2024 🍁
            </div>
            <div class="calendar-body">
                <div class="calendar-week">Dom</div>
    """
    for item in data:
        if item['dayOfWeek'] == 'Sunday':
            image_url = item['coverImage']['extraLarge']
            html_content += f"""<div class="calendar-day weekend">
                            <img src="{image_url}" alt="Thumb">
                        </div>"""
    empty_columns = number_of_columns - weekday_counts['Sunday']
    for _ in range(empty_columns):
        html_content += """                            <div class="calendar-day weekend"></div>"""
    html_content += """                <div class="calendar-week">Seg</div>"""
    for item in data:
        if item['dayOfWeek'] == 'Monday':
            image_url = item['coverImage']['extraLarge']
            html_content += f"""<div class="calendar-day">
                            <img src="{image_url}" alt="Thumb">
                        </div>"""
    empty_columns = number_of_columns - weekday_counts['Monday']
    for _ in range(empty_columns):
        html_content += """                            <div class="calendar-day"></div>"""
    html_content += """                <div class="calendar-week">Ter</div>"""
    for item in data:
        if item['dayOfWeek'] == 'Tuesday':
            image_url = item['coverImage']['extraLarge']
            html_content += f"""<div class="calendar-day">
                            <img src="{image_url}" alt="Thumb">
                        </div>"""
    empty_columns = number_of_columns - weekday_counts['Tuesday']
    for _ in range(empty_columns):
        html_content += """                            <div class="calendar-day"></div>"""
    html_content += """                <div class="calendar-week">Qua</div>"""
    for item in data:
        if item['dayOfWeek'] == 'Wednesday':
            image_url = item['coverImage']['extraLarge']
            html_content += f"""<div class="calendar-day">
                            <img src="{image_url}" alt="Thumb">
                        </div>"""
    empty_columns = number_of_columns - weekday_counts['Wednesday']
    for _ in range(empty_columns):
        html_content += """                            <div class="calendar-day"></div>"""
    html_content += """                <div class="calendar-week">Qui</div>"""
    for item in data:
        if item['dayOfWeek'] == 'Thursday':
            image_url = item['coverImage']['extraLarge']
            html_content += f"""<div class="calendar-day">
                            <img src="{image_url}" alt="Thumb">
                        </div>"""
    empty_columns = number_of_columns - weekday_counts['Thursday']
    for _ in range(empty_columns):
        html_content += """                            <div class="calendar-day"></div>"""
    html_content += """                <div class="calendar-week">Sex</div>"""
    for item in data:
        if item['dayOfWeek'] == 'Friday':
            image_url = item['coverImage']['extraLarge']
            html_content += f"""<div class="calendar-day">
                            <img src="{image_url}" alt="Thumb">
                        </div>"""
    empty_columns = number_of_columns - weekday_counts['Friday']
    for _ in range(empty_columns):
        html_content += """                            <div class="calendar-day"></div>"""
    html_content += """                <div class="calendar-week">Sáb</div>"""
    for item in data:
        if item['dayOfWeek'] == 'Saturday':
            image_url = item['coverImage']['extraLarge']
            html_content += f"""<div class="calendar-day weekend">
                            <img src="{image_url}" alt="Thumb">
                        </div>"""
    empty_columns = number_of_columns - weekday_counts['Saturday']
    for _ in range(empty_columns):
        html_content += """                            <div class="calendar-day weekend"></div>"""
    html_content += """
                </div>
            </div>
        </div>
        </body>
        </html>
    """
    return html_content


data = get_next_episodes(2025, 'WINTER', 'extraLarge')
data = add_week_day(data)
html_content = generate_html(data)
st.markdown(html_content, unsafe_allow_html=True)