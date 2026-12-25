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
# Company ---> KeborMed
# Link ------> https://kebormed.com/careers/index.html
#
#
from __utils import (
    GetStaticSoup,
    get_county,
    get_job_type,
    Item,
    UpdateAPI,
)


def scraper():
    '''
    ... scrape data from KeborMed scraper.
    '''
    base_url = "https://kebormed.com"
    soup = GetStaticSoup(f"{base_url}/careers/")
    if not soup:
        return []

    page_text = soup.get_text(" ", strip=True).lower()
    if "no open positions" in page_text or "no openings" in page_text or "no current openings" in page_text:
        return []

    job_list = []
    seen = set()

    # Current/legacy structure: job cards under #careers
    for job in soup.select('#careers a[href]'):
        title_el = job.select_one('div.text') or job.select_one('h2, h3, h4')
        title = title_el.get_text(" ", strip=True) if title_el else ''
        link = (job.get('href') or '').strip()
        if not title or not link:
            continue
        job_link = link if link.startswith('http') else base_url + link
        if job_link in seen:
            continue
        seen.add(job_link)
        job_list.append(Item(
            job_title=title,
            job_link=job_link,
            company='KeborMed',
            country='Romania',
            county='',
            city='',
            remote='remote',
        ).to_dict())

    # Fallback: standalone career detail links
    if not job_list:
        for anchor in soup.select('a[href*="/careers/"]'):
            href = (anchor.get('href') or '').strip()
            if not href or href.rstrip('/') in {f'{base_url}/careers', '/careers'}:
                continue
            if href.startswith('/'):
                href = base_url + href
            if not href.startswith(base_url + '/careers/'):
                continue
            title = anchor.get_text(" ", strip=True)
            if not title or len(title) < 3 or title.lower() in {'careers', 'learn more'}:
                continue
            if href in seen:
                continue
            seen.add(href)
            job_list.append(Item(
                job_title=title,
                job_link=href,
                company='KeborMed',
                country='Romania',
                county='',
                city='',
                remote='remote',
            ).to_dict())

    return job_list


def main():
    '''
    ... Main:
    ---> call scraper()
    ---> update_jobs() and update_logo()
    '''

    company_name = "KeborMed"
    logo_link = "https://kebormed.com/images/logo.svg"

    jobs = scraper()

    # uncomment if your scraper done
    UpdateAPI().update_jobs(company_name, jobs)
    UpdateAPI().update_logo(company_name, logo_link)


if __name__ == '__main__':
    main()
