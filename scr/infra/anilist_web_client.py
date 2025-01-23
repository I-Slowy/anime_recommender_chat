from datetime import datetime, timedelta, timezone

import requests

from constantes import ANILIST_API_URI


def anilist_anime_search(anime_title):
    query = '''
    query ($search: String) {
      Page (page: 1, perPage: 1) {
        media(search: $search, type: ANIME) {
          id
          title { romaji english native }
          synonyms meanScore format episodes status
          startDate { year month day }
          description isAdult genres
          tags { name category rank }
          relations { nodes { id title { romaji english } } }
          trailer { id site }
          externalLinks { site type url isDisabled }
          coverImage { large }
          siteUrl
        }
      }
    }
    '''
    response = requests.post(url=ANILIST_API_URI, json={'query': query, 'variables': {'search': anime_title}})
    if response.status_code == 200:
        data = response.json()
        tool_response = {}
        for media in data['data']['Page']['media']:
            tool_response['id'] = media['id']
            tool_response['titles'] = media['title']
            tool_response['synonyms'] = media['synonyms']
            tool_response['meanScore'] = media['meanScore']
            tool_response['format'] = media['format']
            tool_response['episodes'] = media['episodes']
            tool_response['status'] = media['status']
            tool_response['startDate'] = media['startDate']
            tool_response['description'] = media['description']
            tool_response['isAdult'] = media['isAdult']
            tool_response['genres'] = media['genres']
            tags = []
            for tag in media['tags']:
                if tag['rank'] >= 60:
                    tags.append({'Name': tag['name'], 'Category': tag['category']})
            tool_response['tags'] = tags
            tool_response['relations'] = media['relations']
            tool_response['trailer'] = media['trailer']
            tool_response['externalLinks'] = media['externalLinks']
            if media['isAdult']:
                tool_response['coverImage'] = ('''Imagem bloqueada por conter possível conteúdo adulto... Forneça a URL
                da página no AniList e dê a dica ao usuário, que caso apareça a mensagem "404 Page Not Found-Chan", 
                ele pode ir em "Settings>Anime & Manga>18+ Content" e ativar a visualização de conteúdo adulto.''')
            else:
                tool_response['coverImage'] = media['coverImage']
            tool_response['siteUrl'] = media['siteUrl']
        return tool_response
    else:
        return {'Error: ': f'{response.status_code}: {response.headers} {response.text}'}


def anilist_character_search(character_name):
    query = '''
    query ($search: String) {
      Page (page: 1, perPage: 1) {
        characters (search: $search) {
          name { full native alternative }
          gender age
          dateOfBirth { day month year }
          bloodType description
          image { large }
          siteUrl
          media { nodes { id type title { romaji english } synonyms } }
        }
      }
    }
    '''
    try:
        response = requests.post(url=ANILIST_API_URI, json={'query': query, 'variables': {'search': character_name}})
        if response.status_code == 200:
            return response.json()
        else:
            return {'Error: ': f'{response.status_code}: {response.headers} {response.text}'}
    except Exception as e:
        return {'Error: ': f'{e}'}


def get_anime_by_media_id(anime_id):
    query = '''
    query ($id: Int) {
      Media (id: $id, type: ANIME) {
        id
        title { romaji english native }
        synonyms meanScore format episodes status
        startDate { year month day }
        description isAdult genres
        tags { name category rank }
        relations { nodes { id title { romaji english } } }
        trailer { id site }
        externalLinks { site type url isDisabled }
        coverImage { large }
        siteUrl
      }
    }
    '''
    response = requests.post(url=ANILIST_API_URI, json={'query': query, 'variables': {'id': anime_id}})
    if response.status_code == 200:
        data = response.json()
        tool_response = {}
        media = data['data']['Media']
        tool_response['id'] = media['id']
        tool_response['titles'] = media['title']
        tool_response['synonyms'] = media['synonyms']
        tool_response['meanScore'] = media['meanScore']
        tool_response['format'] = media['format']
        tool_response['episodes'] = media['episodes']
        tool_response['status'] = media['status']
        tool_response['startDate'] = media['startDate']
        tool_response['description'] = media['description']
        tool_response['isAdult'] = media['isAdult']
        tool_response['genres'] = media['genres']
        tags = []
        for tag in media['tags']:
            if tag['rank'] >= 60:
                tags.append({'Name': tag['name'], 'Category': tag['category']})
        tool_response['tags'] = tags
        tool_response['relations'] = media['relations']
        tool_response['trailer'] = media['trailer']
        tool_response['externalLinks'] = media['externalLinks']
        if media['isAdult']:
            tool_response['coverImage'] = ('''Imagem bloqueada por conter possível conteúdo adulto... Forneça a URL
            da página no AniList e dê a dica ao usuário, que caso apareça a mensagem "404 Page Not Found-Chan", 
            ele pode ir em "Settings>Anime & Manga>18+ Content" e ativar a visualização de conteúdo adulto.''')
        else:
            tool_response['coverImage'] = media['coverImage']
        tool_response['siteUrl'] = media['siteUrl']
        return tool_response
    else:
        return {'Error: ': f'{response.status_code}: {response.headers} {response.text}'}


def get_season_animes(ano, temporada):
    query = '''
    query ($year: Int, $season: MediaSeason) {
      Page (page: 1) {
        media (type: ANIME, isAdult: false, seasonYear: $year, season: $season) {
          id
          title { romaji english }
          synonyms genres status
          startDate { year month day }
          coverImage { large }
        }
      }
    }
    '''
    try:
        response = requests.post(url=ANILIST_API_URI,
                                 json={'query': query, 'variables': {'year': ano, 'season': temporada}})
        if response.status_code == 200:
            return response.json()
        else:
            return {'Error: ': f'{response.status_code}: {response.headers} {response.text}'}
    except Exception as e:
        return {'Error: ': f'{e}'}


def convert_unix_to_utc3(unix_timestamp):
    dt = datetime.fromtimestamp(unix_timestamp, tz=timezone.utc)
    dt_utc3 = dt.astimezone(timezone(timedelta(hours=-3)))
    return dt_utc3


def get_next_episodes(ano, temporada, cover_size='large'):
    query = '''
    query ($year: Int, $season: MediaSeason) {
      Page (page: 1) {
        media (type: ANIME, isAdult: false, seasonYear: $year, season: $season) {
          coverImage { ${cover_size} }
          nextAiringEpisode	{ airingAt }
          title { romaji, english }
          siteUrl
        }  
      }  
    }  
    '''
    try:
        response = requests.post(url=ANILIST_API_URI, json={'query': query.replace('${cover_size}', cover_size),
                                                            'variables': {'year': ano, 'season': temporada}})
        if response.status_code == 200:
            data = response.json()
            tool_response = []
            for media in data['data']['Page']['media']:
                if media['nextAiringEpisode'] is not None:
                    next_ep_date = convert_unix_to_utc3(media['nextAiringEpisode']['airingAt'])
                else:
                    next_ep_date = 'Sem data de lançamento'
                anime_info = {
                    'coverImage': media['coverImage'],
                    'nextAiringEpisode': next_ep_date,
                    'titles': media['title'],
                    'siteUrl': media['siteUrl']
                }
                tool_response.append(anime_info)
            return tool_response
        else:
            return {'Error: ': f'{response.status_code}: {response.headers} {response.text}'}
    except Exception as e:
        return {'Error: ': f'{e}'}


def get_anime_staff_by_media_id(anime_id):
    query = '''
    query ($id: Int) {
      Media (id: $id, type: ANIME) {
        staff {
          nodes {
            id
            name { full native }
            gender languageV2
            image { medium }
            primaryOccupations
          }
        }
      }
    }
    '''
    response = requests.post(url=ANILIST_API_URI, json={'query': query, 'variables': {'id': anime_id}})
    try:
        if response.status_code == 200:
            return response.json()
        else:
            return {'Error: ': f'{response.status_code}: {response.headers} {response.text}'}
    except Exception as e:
        return {'Error: ': f'{e}'}


def get_anime_studios_by_media_id(anime_id):
    query = '''
    query ($id: Int) {
      Media (id: $id, type: ANIME) {
        studios {
          nodes {
            id name isAnimationStudio
            media {
              nodes {
                id
                title { romaji english
                }
                type
              }
            }
          }
        }
      }
    }
    '''
    response = requests.post(url=ANILIST_API_URI, json={'query': query, 'variables': {'id': anime_id}})
    try:
        if response.status_code == 200:
            return response.json()
        else:
            return {'Error: ': f'{response.status_code}: {response.headers} {response.text}'}
    except Exception as e:
        return {'Error: ': f'{e}'}


def get_anime_recommendation_by_media_id(anime_id):
    query = '''
    query ($id: Int) {
      Media (id: $id, type: ANIME) {
        recommendations {
          nodes {
            rating
            mediaRecommendation {
              id
              title { romaji english }
              type genres
              coverImage { large }
            }
          }
        }
      }
    }
    '''
    response = requests.post(url=ANILIST_API_URI, json={'query': query, 'variables': {'id': anime_id}})
    try:
        if response.status_code == 200:
            data = response.json()
            tool_response = []
            for recommendation in data['data']['Media']['recommendations']['nodes']:
                if recommendation['rating'] >= 3:
                    recomendacao = {
                        'rating': recommendation['rating'],
                        'mediaRecommendation': recommendation['mediaRecommendation']
                    }
                    tool_response.append(recomendacao)
                    tool_response.sort(key=lambda x: x['rating'], reverse=True)
            return tool_response
        else:
            return {'Error: ': f'{response.status_code}: {response.headers} {response.text}'}
    except Exception as e:
        return {'Error: ': f'{e}'}


def get_anime_reviews_by_media_id(anime_id):
    query = '''
    query ($id: Int) {
      Media (id: $id, type: ANIME) {
        reviews (page: 1, perPage: 10, sort: RATING_DESC) {
          nodes { id rating score summary }
        }
      }
    }
    '''
    response = requests.post(url=ANILIST_API_URI, json={'query': query, 'variables': {'id': anime_id}})
    try:
        if response.status_code == 200:
            return response.json()
        else:
            return {'Error: ': f'{response.status_code}: {response.headers} {response.text}'}
    except Exception as e:
        return {'Error: ': f'{e}'}
