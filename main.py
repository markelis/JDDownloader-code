"""
Judicial Decisions Downloader

Scope - Download judicial decisions from cylaw.org
Methodology -   1. Extract urls with units from main webpage to download all decisions.
                2. Filter and categorise urls. Export clean txt list file for each unit
                3. Use filtered urls to export urls from decisions and convert html to txt for downloading
"""


from jddownloader import JDDownloader


if __name__ == '__main__':
    jdd = JDDownloader('urls.txt', 'http://cylaw.org')
    jdd.build_url_list()
    print(jdd.base_urls)
    jdd.download_all_decisions()
