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
    get_job_type,
    Item,
    UpdateAPI,
)

import time
import requests


def scraper():
    '''
    ... scrape data from RomSoft scraper.
    '''
    url = "https://www.rms.ro/careers/"

    try:
        soup = GetStaticSoup(url)
    except (requests.exceptions.ConnectTimeout, requests.exceptions.Timeout,
            requests.exceptions.ConnectionError):
        return []

    job_list = []
    for job in soup.select('div.awsm-job-listing-item.awsm-list-item'):
        title_el = job.select_one('h2.awsm-job-post-title')
        link_el = job.select_one('a.awsm-job-item, a.awsm-job-more, h2.awsm-job-post-title a, a[href]')
        if not title_el or not link_el or not link_el.get('href'):
            continue

        location_el = job.select_one('.awsm-job-specification-job-location, .awsm-job-specification-location')
        location_text = location_el.get_text(' ', strip=True) if location_el else ''

        city = ''
        county = ''
        if location_text:
            parts = [p.strip() for p in location_text.replace('Romania', '').split(',') if p.strip()]
            if parts:
                city = parts[0]
                county = get_county(city) or ''

        job_list.append(Item(
            job_title=title_el.get_text(strip=True),
            job_link=link_el['href'],
            company='RomSoft',
            country='Romania',
            county=county,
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
