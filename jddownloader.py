"""
Judicial Decisions Downloader

Scope - Download judicial decisions from cylaw.org
Methodology -   1. Extract urls with units from main webpage to download all decisions.
                2. Filter and categorise urls. Export clean txt list file for each unit
                3. Use filtered urls to export urls from
                   decisions and convert html to txt for downloading

"""


import os
from os.path import basename
from os.path import join
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import as_completed
import requests
from bs4 import BeautifulSoup


# p stands for the path of the file to be saved. This may need to be static also
def save_decision(p, data):
    with open(p, 'w', encoding='utf-8') as file:
        file.write(data)


# This may need to be static...
def download_decisions(url):
    # Downloader...will use list from scan_webpage_urls()
    # Put text files in the proper directories
    with urlopen(url, timeout=120) as connection:
        soup = BeautifulSoup(connection.read(), 'lxml')
    return soup.get_text()


def download_decisions_to_file(url, p):
    # Returns the url and the path of the saved file, or None as path if the decision was skipped
    filename = basename(url)
    file_without_extension, file_extension = os.path.splitext(filename)
    # PDF files are not supported, so they are skipped without being downloaded
    if "pdf" in file_extension.lower():
        return url, None
    data = download_decisions(url)
    outpath = join(p, file_without_extension + ".txt")
    save_decision(outpath, data)
    return url, outpath


class JDDownloader:

    """TODO: Put some text here to say what this tool does

        Attributes
        ----------
        file_path : str
            Full path of file to be processed
        pro_sentences : List[str]
            TODO: Description of attribute

            


        Methods
        -------
        clearDSpaces()
        TODO: Description of method
        TODO: List all methods
    """

    __slots__ = ["urls_file", "domain", "base_urls", "category_urls", "decision_urls", "filters"]
    __author__ = "Iraklis Markelis"
    __copyright__ = "Copyright (C) 2023, Iraklis Markelis"
    __license__ = "GPL-3.0 License"
    __version__ = "1.00"
    __email__ = "imarkelis@upatras.gr"

    def __init__(self, urls_file, domain):

        """
        Parameters
        ----------
        file_path : str
            Full path of file to be processed
        """

        self.urls_file = urls_file  # List of urls comming from urls.txt
        self.domain = domain        # Website's domain name that were going to download decisions from
        self.base_urls = []         # List of basic webpages created from file using build_url_list()
        self.category_urls = []     # List of categorized webpages created from base_urls using scan_webpage_urls()
        self.decision_urls = []     # List of decision webpages created from category_urls
                                    # using scan_webpage_urls(url_list_filters=False). Can be used for building a log file.
        self.filters = []           # Used for filtering webpages exported links
        # self.full_path = [] # full path of folders created. Used in create folder method


    def build_url_list(self):
        # Build a url list by reading urls.txt file
        self.base_urls = []
        with open(self.urls_file, encoding='utf-8') as u_f:
            for line in u_f:
                self.base_urls.append(line.strip())
            u_f.seek(0, 0)
            u_f.close()

        return self.base_urls


    def scan_webpage_urls(self, url, contains="", url_list_filters=True, begin=1, end=None):
        # Read a list of urls and scan webpages for links to download
        reqs = requests.get(url, timeout=60)
        soup = BeautifulSoup(reqs.text, 'html.parser')
        # Build filters from urls.txt
        filters = self.filter_webpage_url()
        # List of temporary urls for filtering
        temp_urls = []

        for link in soup.find_all('a'):
            temp_urls.append(link.get('href'))
        urls = []
        if url_list_filters:
            for f in filters:
                for t_u in temp_urls:
                    print(t_u)
                    print(f)
                    if f in t_u:
                        urls.append(self.domain + t_u)                      
        else:
            for t_u in temp_urls:
                if t_u is not None:
                    if contains in t_u:
                        urls.append(self.domain + t_u)
        return urls[begin:end]


    def filter_webpage_url(self):
        # Filter all urls
        for b_u in self.base_urls:
            self.filters.append(b_u.removeprefix(self.domain))

        return self.filters


    def create_folders(self, start=1, end=-1):
        # Build folders for downloading and return a list of them
        folders = []
        full_path = []
        print('Building folders...')
        for b_u in self.base_urls:
            folder_name = b_u[b_u.rfind("/", b_u.rfind(self.domain)+start, len(b_u)+end):]
            folders.append(folder_name[start:end])
            path = join(os.getcwd(), folder_name[start:end])
            if os.path.isdir(path):
                print("Folder %s already exists" % folder_name[start:end])
            os.makedirs(path, exist_ok=True)
            full_path.append(path)
            print(full_path)

        return full_path


    def download_all_decisions(self, last=None):
        # Download every decision, or only those after the url given in last
        # Raises ValueError if last is given but is not found in any page
        folder_paths = self.create_folders()
        found = not last
        url_list = self.base_urls
        print(url_list)
        for u in url_list:
            decisions = self.scan_webpage_urls(u)
            for d in decisions:
                webpages = self.scan_webpage_urls(d, contains="cgi", url_list_filters=False, begin=0)
                temp_webpages = []
                for wp in webpages:
                    text_encoded = wp.replace(" ", "%20")
                    temp_webpages.append(text_encoded)
                webpages = temp_webpages
                print(webpages)
                if last and last in webpages:
                    index_number = webpages.index(last)
                    found = True
                else:
                    index_number = -1

                if found:
                    with ThreadPoolExecutor(max_workers=20) as exe:
                        futures = [exe.submit(download_decisions_to_file, wp, folder_paths[url_list.index(u)]) for wp in webpages[index_number+1:]]

                        for future in as_completed(futures):
                            wp, p = future.result()

                            if p is None:
                                print("Skipped %s" % wp)
                            else:
                                print("Downloaded %s to %s" % (wp, p))

        if not found:
            raise ValueError("Decision not found, nothing was downloaded: %s" % last)
