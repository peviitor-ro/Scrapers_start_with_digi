#
#
# Config for Dynamic Get Method -> For Json format!
#
# Company ---> Funcom
# Link ------> https://jobs.funcom.com/jobs
#
# ------ IMPORTANT! ------
# if you need return soup object:
# you cand import from __utils -> GetHtmlSoup
# if you need return regex object:
# you cand import from __utils ->
# ---> get_data_with_regex(expression: str, object: str)
#
#
import json

from __utils import (
    GetRequestJson,
    GetStaticSoup,
    Item,
    UpdateAPI,
)


JOBS_FEED_URL = 'https://jobs.funcom.com/jobs.json'


def prepare_get_headers():
    '''
    ... prepare get headers for funcom's careersite feed
    '''

    headers = {
        'Accept': 'application/feed+json,application/json;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.7',
        'Connection': 'keep-alive',
        'Referer': 'https://jobs.funcom.com/jobs',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    }

    return headers


def get_job_locations(job_posting):
    '''
    ... normalize the JobPosting jobLocation field into a list of locations
    '''

    raw_locations = job_posting.get('jobLocation') or []

    if isinstance(raw_locations, dict):
        raw_locations = [raw_locations]

    locations = []
    for raw_location in raw_locations:
        address = (raw_location or {}).get('address') or {}
        locations.append({
            'city': str(address.get('addressLocality') or '').strip(),
            'county': str(address.get('addressRegion') or '').strip(),
            'country': str(address.get('addressCountry') or '').strip(),
        })

    return locations


def is_romania_job(job_posting):
    '''
    ... check if a job is located in Romania
    '''

    for location in get_job_locations(job_posting):
        location_data = ' '.join(location.values()).lower()

        if (
            location['country'].lower() in ('ro', 'romania')
            or 'romania' in location_data
            or 'bucure' in location_data
        ):
            return True

    return False


# use function for better resposnse
def get_job_type_data(remote_status: str):
    '''
    ... convert teamtailor remote status to peviitor job type
    '''

    remote_status = (remote_status or '').strip().lower()

    if not remote_status or 'no remote' in remote_status:
        return 'on-site'
    elif 'temporar' in remote_status:
        return 'hybrid'
    elif 'hybrid' in remote_status:
        return ['remote', 'hybrid']
    elif 'fully' in remote_status or 'remote' in remote_status:
        return 'remote'
    else:
        return 'on-site'


def get_remote_status(job_link: str):
    '''
    ... read the remote status from a job detail page
    '''

    soup = GetStaticSoup(job_link)

    for label in soup.find_all(['dt', 'span', 'div', 'strong']):
        if label.get_text(' ', strip=True).lower() != 'remote status':
            continue

        value = label.find_next_sibling('dd')
        if value and value.get_text(' ', strip=True):
            return value.get_text(' ', strip=True)

    h1 = soup.find('h1')
    if h1:
        title = h1.get_text(' ', strip=True)
        header_text = h1.parent.get_text(' ', strip=True) if h1.parent else ''
        before_title = header_text.split(title, 1)[0] if title in header_text else header_text

        for remote_status in (
            'Temporarily Remote',
            'Hybrid Remote',
            'Hybrid or Remote',
            'Fully Remote',
            'Remote',
            'Hybrid',
            'On-site',
            'Onsite',
        ):
            if remote_status.lower() in before_title.lower():
                return remote_status

    return ''


def get_job_posting(item):
    '''
    ... return the JobPosting JSON-LD object for a feed item
    '''

    job_posting = item.get('_jobposting')
    if isinstance(job_posting, dict) and job_posting:
        return job_posting

    job_link = item.get('url')
    if not job_link:
        return {}

    soup = GetStaticSoup(job_link)
    for script in soup.find_all('script', type='application/ld+json'):
        if not script.string:
            continue

        try:
            job_data = json.loads(script.string)
        except (TypeError, ValueError):
            continue

        if isinstance(job_data, list):
            job_data = next(
                (data for data in job_data
                 if isinstance(data, dict) and data.get('@type') == 'JobPosting'),
                None,
            )

        if isinstance(job_data, dict) and job_data.get('@type') == 'JobPosting':
            return job_data

    return {}


def scraper():
    '''
    ... scrape data from Funcom scraper.
    '''

    headers = prepare_get_headers()
    json_data = GetRequestJson(url=JOBS_FEED_URL, custom_headers=headers)

    if not isinstance(json_data, dict):
        return []

    job_list = []
    for item in json_data.get('items') or []:
        job_posting = get_job_posting(item)

        if not job_posting or not is_romania_job(job_posting):
            continue

        job_link = item.get('url')
        if not job_link:
            continue

        # get jobs items from response
        job_list.append(Item(
            job_title=job_posting.get('title') or item.get('title'),
            job_link=job_link,
            company='Funcom',
            country='Romania',
            county='Bucuresti',
            city='Bucuresti',
            remote=get_job_type_data(get_remote_status(job_link)),
        ).to_dict())

    return job_list


def main():
    '''
    ... Main:
    ---> call scraper()
    ---> update_jobs() and update_logo()
    '''

    company_name = "Funcom"
    logo_link = "https://pr.funcom.com/Content/Themes/Funcom/img/Funcom_R_logo_Horz_med.png"

    jobs = scraper()

    # uncomment if your scraper done
    UpdateAPI().update_jobs(company_name, jobs)
    UpdateAPI().update_logo(company_name, logo_link)


if __name__ == '__main__':
    main()
