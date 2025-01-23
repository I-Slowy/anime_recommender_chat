import streamlit as st
from datetime import date
from collections import Counter

from scr.infra.anilist_web_client import get_next_episodes


def get_current_season():
    current_month = date.today().month
    if current_month in [1, 2, 3]:
        return 'WINTER'
    elif current_month in [4, 5, 6]:
        return 'SPRING'
    elif current_month in [7, 8, 9]:
        return 'SUMMER'
    else:
        return 'FALL'


def add_week_day(data):
    for item in data:
        item['dayOfWeek'] = item['nextAiringEpisode'].strftime('%A') if isinstance(item['nextAiringEpisode'], date) else 'Sem data de lançamento'
    return data


def count_most_frequent_weekday(data):
    weekdays = [item['dayOfWeek'] for item in data if item['dayOfWeek'] != 'Sem data de lançamento']
    weekday_counts = Counter(weekdays)
    return weekday_counts


def generate_day_html(data, day, empty_columns):
    html_content = ""
    if day == 'Saturday' or day == 'Sunday':
        html_class = "calendar-day weekend"
    else:
        html_class = "calendar-day"
    for item in data:
        if item['dayOfWeek'] == day:
            image_url = item['coverImage']['extraLarge']
            anime_title = item['titles']['romaji']
            html_content += f"""<div class="{html_class}">
                <a href="/?anime_name={anime_title}" target="_self">
                    <img src="{image_url}" alt="Thumb" title="{anime_title}">
                </a>
            </div>"""
    for _ in range(empty_columns):
        html_content += f"""                            <div class="{html_class}"></div>"""
    return html_content


def generate_html(data, current_season):
    weekday_counts = count_most_frequent_weekday(data)
    most_common_day, most_common_count = weekday_counts.most_common(1)[0]
    number_of_columns = most_common_count
    if current_season == 'WINTER':
        season = f'❄️ Inverno {date.today().year} ❄️'
        season_theme = '#4682B4'
    elif current_season == 'SPRING':
        season = f'🌸 Primavera {date.today().year} 🌸'
        season_theme = '#4CAF50'
    elif current_season == 'SUMMER':
        season = f'☀️️ Verão {date.today().year} ☀️️'
        season_theme = '#FFC107'
    else:
        season = f'🍁 Outono {date.today().year} 🍁'
        season_theme = '#ab1a34'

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
                background-color: #444;
                # border: 1px solid #555;
                box-shadow: 0 0 15px rgba(0, 0, 0, 0.1);
                border-radius: 8px;
                overflow: hidden;
            }
            .calendar-header {
    """
    html_content += f"""                background-color: {season_theme};"""
    html_content += """
                color: white;
                # padding: 6px 0;
                font-size: 28px;
                text-align: center;
                position: relative;
            }
            .calendar-body {
                display: grid;
    """
    html_content += f"""
                grid-template-columns: 44px repeat({number_of_columns}, 1fr);
    """
    html_content += """
                grid-gap: 1px;
                background-color: #555;
            }
            .calendar-week {
    """
    html_content += f"""                background: {season_theme};"""
    html_content += """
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
                background: #444;
                padding: 4px;
                min-height: 100px; /* Minimum height for better visibility */
                # border: 1px solid #777; /* Borda de separação */
            }
            .calendar-day img {
                max-width: 100%; /* Responsive images within the cells */
                height: auto; /* Maintain aspect ratio */
                display: block; /* Block display for better spacing */
                margin: 0 auto; /* Center the images */
            }
            .weekend {
                background: #666;
            }
        </style>
    </head>
    <body class="dark-mode">
    <div class="calendar-container">
        <div class="calendar">
        """
    html_content += f"""<div class="calendar-header">{season}</div>"""
    html_content += """
            <div class="calendar-body">
                <div class="calendar-week">Dom</div>""" + generate_day_html(data, 'Sunday', number_of_columns - weekday_counts['Sunday']) + """
                <div class="calendar-week">Seg</div>""" + generate_day_html(data, 'Monday', number_of_columns - weekday_counts['Monday']) + """
                <div class="calendar-week">Ter</div>""" + generate_day_html(data, 'Tuesday', number_of_columns - weekday_counts['Tuesday']) + """
                <div class="calendar-week">Qua</div>""" + generate_day_html(data, 'Wednesday', number_of_columns - weekday_counts['Wednesday']) + """
                <div class="calendar-week">Qui</div>""" + generate_day_html(data, 'Thursday', number_of_columns - weekday_counts['Thursday']) + """
                <div class="calendar-week">Sex</div>""" + generate_day_html(data, 'Friday', number_of_columns - weekday_counts['Friday']) + """
                <div class="calendar-week">Sáb</div>""" + generate_day_html(data, 'Saturday', number_of_columns - weekday_counts['Saturday']) + """
            </div>
        </div>
    </div>
    </body>
    """
    return html_content


current_season = get_current_season()
data = get_next_episodes(date.today().year, current_season, 'extraLarge')
data = add_week_day(data)
html_content = generate_html(data, current_season)
st.markdown(html_content, unsafe_allow_html=True)
no_date_animes = [item for item in data if item['nextAiringEpisode'] == 'Sem data de lançamento']
if no_date_animes:
    st.markdown("### Animes sem data de lançamento:")
    for anime in no_date_animes:
        st.markdown(f"[{anime['titles']['romaji']}]({anime['siteUrl']})")