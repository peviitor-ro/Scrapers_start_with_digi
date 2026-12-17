#
#
# Config for Dynamic Post Method -> For Json format!
#
# Company ---> Capex
# Link ------> https://capex.com/en/careers
#
# ------ IMPORTANT! ------
# if you need return soup object:
# you cand import from __utils -> GetHtmlSoup
# if you need return regex object:
# you cand import from __utils ->
# ---> get_data_with_regex(expression: str, object: str)
#
#
from __utils import (
    HackCloudFlare,
    get_county,
    Item,
    UpdateAPI,
)


def scraper():
    """
    ... scrape data from Capex scraper.
    """

    soup = HackCloudFlare("https://capex.com/en/careers")
    job_list = []

    if not soup:
        return job_list

    # The careers page no longer lists open positions; parse defensively in case
    # job links are added back in the future.
    for link in soup.select('a[href]'):
        href = (link.get("href") or "").strip()
        title = link.get_text(" ", strip=True)

        if not href or not title:
            continue

        href_lower = href.lower()
        title_lower = title.lower()
        if not any(keyword in href_lower for keyword in ("job", "career", "position", "apply")):
            continue
        if "career" in href_lower and title_lower in {"careers", "career", "join us"}:
            continue

        if href.startswith("/"):
            href = "https://capex.com" + href

        location = "Bucuresti"
        location_finish = get_county(location=location)

        job_list.append(
            Item(
                job_title=title,
                job_link=href,
                company="Capex",
                country="Romania",
                county=location_finish[0] if True in location_finish else None,
                city="all"
                if location.lower() == location_finish[0].lower()
                and True in location_finish
                and "bucuresti" != location.lower()
                else location,
                remote="on-site",
            ).to_dict()
        )

    return job_list


def main():
    '''
    ... Main:
    ---> call scraper()
    ---> update_jobs() and update_logo()
    '''

    company_name = "Capex"
    logo_link = "https://capex.com/assets/logo/capex-com-logo-red.svg"

    jobs = scraper()
    print(jobs)

    # uncomment if your scraper done
    UpdateAPI().update_jobs(company_name, jobs)
    UpdateAPI().update_logo(company_name, logo_link)

if __name__ == '__main__':
    main()
