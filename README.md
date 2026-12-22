# JDDownloader

Judicial Decisions Downloader: a Python tool that collects decisions of the Greek Supreme Court (Areios Pagos) from [CyLaw](http://cylaw.org/areiospagos/) and saves each one as a plain text file.

It was written to build text collections for research on Greek judicial decisions. This repository holds the code only. It does not include any decisions.

## How it works

1. Reads the starting pages from `urls.txt`.
2. Creates a local folder for each starting page, for example `areiospagos/`.
3. Scans each starting page for links to its index pages.
4. Scans every index page for links to individual decisions.
5. Downloads the decisions in parallel, with up to 20 at a time, and extracts the text from the HTML.

Each decision keeps the name it has on CyLaw. `1968_1_0052.html` is saved as `areiospagos/1968_1_0052.txt`, in UTF-8.

## Requirements

- Python 3.9 or later
- `requests`, `beautifulsoup4` and `lxml`

## Installation

```bash
git clone https://github.com/markelis/JDDownloader-code.git
cd JDDownloader-code
pip install -r requirements.txt lxml
```

`lxml` is named separately because it is not listed in `requirements.txt` yet.

## Usage

```bash
python main.py
```

Or from your own code:

```python
from jddownloader import JDDownloader

jdd = JDDownloader("urls.txt", "http://cylaw.org")
jdd.build_url_list()
jdd.download_all_decisions()
```

### Choosing where to start

`download_all_decisions()` takes a `last` argument: the full URL of the last decision you already have. Downloading begins with the decision **after** it and continues to the end.

```python
jdd.download_all_decisions(
    last="http://cylaw.org/cgi-bin/open.pl?file=/areiospagos/1/1968/1968_1_0051.html"
)
```

The URL above is the default. The value must match a decision link on the site exactly. If it matches nothing, nothing is downloaded.

## Files

| File | Purpose |
|---|---|
| `main.py` | Runs the downloader with the default settings |
| `jddownloader.py` | The `JDDownloader` class and the download functions |
| `urls.txt` | Starting pages, one per line, each ending in `/` |
| `requirements.txt` | Python dependencies |

## Known limitations

- The output folder must not exist when a run starts, otherwise the run stops with `FileExistsError`. Before resuming with `last`, move or rename the existing folder.
- Decisions published as PDF are skipped, although the log reports them as downloaded.
- Failed downloads are not retried. A network error stops the run.
- The tool depends on the current structure of the CyLaw pages.

## Responsible use

- Check CyLaw's terms of use before downloading, and avoid putting unnecessary load on the site.
- Decisions may contain personal data, including the names of parties. Not every text is anonymised. Review and anonymise the material before you share or publish it, and follow the data protection law that applies to you.

JDDownloader is an independent project and is not affiliated with CyLaw or Areios Pagos.

## License

Released under the [GNU General Public License v3.0](LICENSE).

## Author

Iraklis Markelis, PhD candidate, University of Patras. [Website](https://markelis.github.io/) | [GitHub](https://github.com/markelis)
