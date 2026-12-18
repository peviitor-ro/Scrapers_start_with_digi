#
#
#  Basic for scraping data from static pages
#
# ------ IMPORTANT! ------
# if you need return soup object:
# you cand import from __utils -> GetHtmlSoup
# if you need return regex object:
# you cand import from __utils ->
# ---> get_data_with_regex(expression: str, object: str)
#
# Company ---> RomSoft
# Link ------> https://www.rms.ro/careers/
#
#
from __utils import (
    GetStaticSoup,
    get_county,
    Item,
    UpdateAPI,
)

import requests


def _fetch_jobs_from_api():
    session = requests.Session()
    headers = {
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'application/json',
        'Referer': 'https://www.rms.ro/careers/',
    }
    session.headers.update(headers)
    session.get('https://www.rms.ro/careers/', timeout=30)
    response = session.get(
        'https://www.rms.ro/wp-json/wp/v2/awsm_job_openings?per_page=100&status=publish&_fields=id,link,title,slug,job_specs',
        headers=headers,
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()
    return data if isinstance(data, list) else []


def _city_from_specs(specs):
    if not isinstance(specs, dict):
        return ''
    for key in ('job-location', 'location'):
        value = specs.get(key)
        if isinstance(value, list) and value:
            first = value[0]
            if isinstance(first, dict):
                name = (first.get('name') or '').strip()
                if name:
                    return name
            if isinstance(first, str) and first.strip():
                return first.strip()
    return ''


def scraper():
    '''
    ... scrape data from RomSoft scraper.
    '''
    job_list = []

    try:
        api_jobs = _fetch_jobs_from_api()
    except Exception:
        api_jobs = []

    for job in api_jobs:
        title = ((job.get('title') or {}).get('rendered') or '').strip()
        link = (job.get('link') or '').strip()
        if not title or not link:
            continue

        city = _city_from_specs(job.get('job_specs'))
        parts = [p.strip() for p in city.replace('Romania', '').split(',') if p.strip()]
        city = parts[0] if parts else ''

        remote = ''
        if not city and ('remote' in title.lower() or 'remote' in link.lower()):
            remote = 'remote'

        job_list.append(Item(
            job_title=title,
            job_link=link,
            company='RomSoft',
            country='Romania',
            county=get_county(city) or '',
            city=city,
            remote=remote,
        ).to_dict())

    if job_list:
        return job_list

    try:
        soup = GetStaticSoup("https://www.rms.ro/careers/")
    except (requests.exceptions.ConnectTimeout, requests.exceptions.Timeout,
            requests.exceptions.ConnectionError):
        return []

    for job in soup.select('div.awsm-job-listing-item.awsm-list-item'):
        title_el = job.select_one('h2.awsm-job-post-title')
        link_el = job.select_one('a.awsm-job-item, a.awsm-job-more, h2.awsm-job-post-title a, a[href]')
        if not title_el or not link_el or not link_el.get('href'):
            continue

        location_el = job.select_one('.awsm-job-specification-job-location, .awsm-job-specification-location')
        location_text = location_el.get_text(' ', strip=True) if location_el else ''

        city = ''
        if location_text:
            parts = [p.strip() for p in location_text.replace('Romania', '').split(',') if p.strip()]
            if parts:
                city = parts[0]

        job_list.append(Item(
            job_title=title_el.get_text(strip=True),
            job_link=link_el['href'],
            company='RomSoft',
            country='Romania',
            county=get_county(city) or '',
            city=city,
            remote='remote' if not city else '',
        ).to_dict())

    return job_list


def main():
    '''
    ... Main:
    ---> call scraper()
    ---> update_jobs() and update_logo()
    '''

    company_name = "RomSoft"
    logo_link = "https://www.rms.ro/wp-content/uploads/2021/09/logo.svg"

    jobs = scraper()

    # uncomment if your scraper done
    UpdateAPI().update_jobs(company_name, jobs)
    UpdateAPI().update_logo(company_name, logo_link)


if __name__ == '__main__':
    main()
