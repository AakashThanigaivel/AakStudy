# AakStudy

A static, mobile-friendly interview study site generated from the Markdown notes in this folder. Each topic has its own HTML page, and available PDFs and the Python example are linked from the site.

## Deploy to Vercel

1. Import this folder (`AakStudy`) as the project in Vercel.
2. Select **Other** as the framework preset.
3. Leave the build command and output directory empty; the HTML pages are already generated.
4. Deploy.

The site is static and needs no server, package installation, or runtime API. To refresh pages after editing notes, run `python build_site.py` from this folder, then redeploy. The Databricks, ETL & AI Agents guide is available as a dedicated searchable topic and downloadable Markdown source.
