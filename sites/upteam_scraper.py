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
# Company ---> UpTeam
# Link ------> https://www.upteam.com/careers
#              (redirects to https://www.cloudgeometry.com/careers)
#
#
import re

import requests

from __utils import (
    GetStaticSoup,
    get_county,
    Item,
    UpdateAPI,
)

CAREERS_URL = "https://www.cloudgeometry.com/careers"
BASE_URL = "https://www.cloudgeometry.com"


def _normalize_text(text):
    return re.sub(r'\s+', ' ', text.replace('\u2060', '').replace('\xa0', ' ')).strip()


def get_location_data(job_text):
    '''
    ... normalize UpTeam/CloudGeometry job location.
    '''
    text = _normalize_text(job_text)
    text_lower = text.lower()
    is_remote = 'remote' in text_lower

    if 'cluj-napoca' in text_lower or 'cluj' in text_lower:
        county_data = get_county(location='Cluj')
        return 'Romania', county_data[0] if True in county_data else 'Cluj', 'Cluj-Napoca', 'remote' if is_remote else 'on-site'

    if 'bucuresti' in text_lower or 'bucharest' in text_lower:
        county_data = get_county(location='Bucuresti')
        return 'Romania', county_data[0] if True in county_data else 'Bucuresti', 'Bucuresti', 'remote' if is_remote else 'on-site'

    if 'romania' in text_lower:
        return 'Romania', '', 'Romania', 'remote' if is_remote else 'on-site'

    parts = [p.strip() for p in re.split(r'[·,]', text) if p.strip()]
    parts = [p for p in parts if p.lower() not in ('remote', 'full-time', 'part-time', 'contract', 'hybrid')]

    country = parts[-1] if parts else ''
    city = parts[0] if parts else ''

    if country.lower() in ('united states', 'usa', 'us'):
        country = 'United States'

    if city.lower() == country.lower():
        city = ''

    if not country and not city:
        if is_remote:
            return '', '', '', 'remote'
        return '', '', '', 'on-site'

    return country, '', city, 'remote' if is_remote else 'on-site'


def scraper():
    '''
    ... scrape data from UpTeam scraper.
    '''
    try:
        soup = GetStaticSoup(CAREERS_URL)
    except (requests.exceptions.ConnectTimeout, requests.exceptions.Timeout,
            requests.exceptions.ConnectionError):
        return []

    job_list = []
    seen_links = set()

    for job in soup.select('a.car-role[data-role], a[href*="/job/"], a[href*="/careers/apply?role="]'):
        href = job.get('href', '').strip()
        if not href:
            continue

        job_link = href if href.startswith('http') else BASE_URL + href
        if job_link in seen_links:
            continue

        title_tag = job.select_one('.t') or job.find('h2') or job.find('h3')
        title_text = _normalize_text(title_tag.get_text(' ', strip=True)) if title_tag else ''
        if not title_text:
            # fallback for apply cards where title may be in first text block
            title_text = _normalize_text(job.get_text(' ', strip=True))
        if not title_text:
            continue

        location_tag = job.select_one('.m.hidden.md\\:block') or job.select_one('.m')
        location_text = _normalize_text(location_tag.get_text(' ', strip=True)) if location_tag else ''
        if not location_text:
            text = _normalize_text(job.get_text(' ', strip=True))
            match = re.search(r'(Remote[^A-Z]*)', text)
            location_text = match.group(1).strip(' .') if match else ''
        location_text = location_text.split('·')[0].strip().strip(' ,')

        country, county, city, remote = get_location_data(location_text)

        # skip generic/empty cards
        if title_text.lower() in ('view role', 'apply'):
            continue

        seen_links.add(job_link)
        job_list.append(Item(
            job_title=title_text,
            job_link=job_link,
            company='UpTeam',
            country=country,
            county=county,
            city=city,
            remote=remote,
        ).to_dict())

    return job_list


def main():
    '''
    ... Main:
    ---> call scraper()
    ---> update_jobs() and update_logo()
    '''

    company_name = "UpTeam"
    logo_link = "https://global-uploads.webflow.com/6400e0ba2d1b077f024a81b0/6400edbf3cc188c78f15c3c1_UpTeam_logo.svg"

    jobs = scraper()

    UpdateAPI().update_jobs(company_name, jobs)
    UpdateAPI().update_logo(company_name, logo_link)


if __name__ == '__main__':
    main()
