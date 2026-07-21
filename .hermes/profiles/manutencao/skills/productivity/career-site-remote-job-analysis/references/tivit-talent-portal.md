# TIVIT Talent Portal Notes

Source URL used in session:

```text
https://web.tivit.com/talent/job-search
```

Observed behavior:

- Angular app title: `TIVIT People Talent`.
- Listing showed 71 total jobs across 9 pages.
- Cards contain title, location/work mode/contract type, and publication date.
- Direct API endpoint observed in browser resources:

```text
https://api.tivit.com/talent/api/job?Page=1&RecordsByPage=8&OrderByDesc=true&Timestamp=<ms>&Language=pt
```

- Direct terminal `requests` to the API returned `403 Access forbidden`; browser-rendered pagination worked.
- Next-page button text was `⟩`; previous-page button text was `⟨`.

Useful browser extraction approach:

```javascript
let pages = [];
for (let i = 0; i < 9; i++) {
  await new Promise(r => setTimeout(r, 600));
  pages.push(document.body.innerText);
  let next = [...document.querySelectorAll('button.pagination__button')]
    .find(b => b.innerText.includes('⟩'));
  if (!next) break;
  next.click();
}
return pages;
```

Session result snapshot:

- Total vacancies: 71.
- Remote vacancies found: 18.
- Best Ryan-fit remote roles were Cloud Operations, Middleware, Support, and Infrastructure-adjacent roles.

Do not store this as current truth forever; re-scrape the live site next time because jobs change quickly.
