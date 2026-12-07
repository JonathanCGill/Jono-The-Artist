"""Set each page's sitemap <lastmod> to the date of its last commit.

MkDocs stamps every page with the build date, so without this every URL in
sitemap.xml claims to have changed on every deploy. Pages with no commit
history (new, uncommitted files) keep the build date.
"""

import subprocess


def on_page_markdown(markdown, page, config, files, **kwargs):
    path = page.file.abs_src_path
    try:
        date = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", path],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        date = ""
    if date:
        page.update_date = date
    return markdown
