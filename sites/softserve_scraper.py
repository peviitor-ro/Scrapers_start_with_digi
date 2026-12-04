#
#
# Config for Dynamic Get Method -> For Json format!
#
# Company ---> SoftServe
# Link ------> https://career.softserveinc.com/en-us/vacancies/country-romania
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
import time
from shutil import which

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

from __utils import (
    Item,
    UpdateAPI,
)

# The career site is behind Imperva/Incapsula. Plain requests get the challenge
# page, so the json API is fetched from a real browser session.
MAX_ATTEMPTS = 6
WAIT_BETWEEN_ATTEMPTS = 3
WAIT_BETWEEN_PAGES = 1
PAGE_LOAD_TIMEOUT = 60
CHALLENGE_WAIT = 8


def get_driver():
    '''
    ... start a browser that can pass the source website's JS challenge.
    '''
    options = Options()
    options.add_argument('--headless=new')
    options.add_argument('--disable-gpu')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--window-size=1280,2000')
    options.add_experimental_option('excludeSwitches', ['enable-automation'])
    options.add_experimental_option('useAutomationExtension', False)
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_argument(
        '--user-agent=Mozilla/5.0 (X11; Linux x86_64) '
        'AppleWebKit/537.36 (KHTML, like Gecko) '
        'Chrome/120.0.0.0 Safari/537.36'
    )

    driver_path = which('chromedriver') or '/usr/bin/chromedriver'
    driver = webdriver.Chrome(service=Service(driver_path), options=options)
    driver.set_page_load_timeout(PAGE_LOAD_TIMEOUT)
    return driver


def get_api_url(page):
    '''
    >>>>> Build the json API url for a given page.
    '''
    return f'https://career.softserveinc.com/en-us/vacancy/search?country[]=romania&page={page}'


def get_api_data(driver, page):
    '''
    >>>>> Request the json API from browser context and return the parsed payload.
    >>>>> None when the site keeps answering with the Incapsula challenge.
    '''
    url = get_api_url(page)

    for attempt in range(MAX_ATTEMPTS):
        try:
            data = driver.execute_script(
                """
                return fetch(arguments[0], {
                    headers: {'Accept': 'application/json, text/plain, */*'}
                }).then(r => r.text());
                """,
                url,
            )
            json_data = json.loads(data)
            if isinstance(json_data, dict) and isinstance(json_data.get('data'), list):
                return json_data
        except Exception:
            pass

        if attempt < MAX_ATTEMPTS - 1:
            time.sleep(WAIT_BETWEEN_ATTEMPTS * (attempt + 1))
            try:
                driver.get('https://career.softserveinc.com/en-us/vacancies/country-romania')
                time.sleep(CHALLENGE_WAIT)
            except Exception:
                pass

    return None


def scraper():
    '''
    ... scrape data from SoftServe scraper.
    '''

    job_list = []
    driver = get_driver()
    try:
        driver.get('https://career.softserveinc.com/en-us/vacancies/country-romania')
        time.sleep(CHALLENGE_WAIT)

        page = 1
        flag = True
        while flag:
            json_data = get_api_data(driver, page)

            if json_data is None:
                # the API is not answering right now -> stop with what we have
                break

            jobs_on_page = json_data.get('data', [])

            if jobs_on_page:
                for job in jobs_on_page:
                    #
                    job_type = job.get('remote')

                    # get jobs items from response
                    job_list.append(Item(
                        job_title=job.get('name'),
                        job_link=job.get('url'),
                        company='SoftServe',
                        country='Romania',
                        county='',
                        city='',
                        remote='remote' if job_type == 1 else 'on-site',
                    ).to_dict())
            else:
                flag = False

            # the API tells us how many pages hold results
            meta = json_data.get('meta') or {}
            last_page = meta.get('last_page')
            if last_page and page >= last_page:
                flag = False

            page += 1
            time.sleep(WAIT_BETWEEN_PAGES)
    finally:
        driver.quit()

    return job_list


def main():
    '''
    ... Main:
    ---> call scraper()
    ---> update_jobs() and update_logo()
    '''

    company_name = "SoftServe"
    logo_link = "https://upload.wikimedia.org/wikipedia/commons/thumb/d/da/SoftServe_logo_new.png/1200px-SoftServe_logo_new.png"

    jobs = scraper()

    # uncomment if your scraper done
    UpdateAPI().update_jobs(company_name, jobs)
    UpdateAPI().update_logo(company_name, logo_link)


if __name__ == '__main__':
    main()
