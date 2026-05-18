@echo off
echo Starting all 13 spiders...
scrapy crawl pipedrive  -o data/pipedrive.json
scrapy crawl hubspot    -o data/hubspot.json
scrapy crawl zoho       -o data/zoho.json
scrapy crawl freshsales -o data/freshsales.json
scrapy crawl monday     -o data/monday.json
scrapy crawl close      -o data/close.json
scrapy crawl copper     -o data/copper.json
scrapy crawl nutshell   -o data/nutshell.json
scrapy crawl keap       -o data/keap.json
scrapy crawl insightly  -o data/insightly.json
scrapy crawl agile_crm  -o data/agile_crm.json
scrapy crawl streak     -o data/streak.json
scrapy crawl salesforce -o data/salesforce.json
echo All done! Check the data/ folder.
pause